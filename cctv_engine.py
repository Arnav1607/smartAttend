"""
cctv_engine.py – SmartAttend v2.0
Multi-camera recognition engine.
Fixes:
 - TTS speaks every person's name, not just one
 - Attendance CSV includes lecture/subject column
 - cv2.face guard with helpful error message
"""

import os, time, threading, csv
from datetime import datetime

try:
    import cv2
    _test = cv2.face.LBPHFaceRecognizer_create
    CV2_FACE_OK = True
except AttributeError:
    CV2_FACE_OK = False
    print("[ENGINE] cv2.face missing – pip uninstall opencv-python -y && pip install opencv-contrib-python")
except ImportError:
    CV2_FACE_OK = False

import numpy as np

from config    import CASCADE_PATH, CLASSIFIER, LBPH_CONFIDENCE, safe_query, ATTENDANCE_CSV
from liveness  import LivenessChecker
from timetable import get_attendance_status, get_current_subject_local
from alerts    import check_and_send_alerts

# ── TTS ───────────────────────────────────────────────────────
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

_tts_lock = threading.Lock()   # one utterance at a time


def _speak(text: str):
    """Non-blocking TTS – announces every recognised student."""
    if not TTS_AVAILABLE:
        return
    def _w():
        with _tts_lock:          # serialise so voices don't overlap
            try:
                e = pyttsx3.init()
                e.setProperty("rate", 150)
                e.say(text)
                e.runAndWait()
            except Exception:
                pass
    threading.Thread(target=_w, daemon=True).start()


def enhance_frame(frame):
    if not CV2_FACE_OK: return frame
    lab     = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe   = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))
    return cv2.cvtColor(cv2.merge((clahe.apply(l), a, b)), cv2.COLOR_LAB2BGR)


# ── CameraStream ──────────────────────────────────────────────
class CameraStream:
    def __init__(self, source, label="cam"):
        self.source  = source; self.label = label
        self.cap     = None;   self.frame = None
        self.running = False;  self._lock = threading.Lock()

    def start(self) -> bool:
        if not CV2_FACE_OK: return False
        src      = int(self.source) if str(self.source).isdigit() else self.source
        self.cap = cv2.VideoCapture(src)
        if not self.cap.isOpened(): return False
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.running = True
        threading.Thread(target=self._loop, daemon=True).start()
        return True

    def _loop(self):
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                with self._lock: self.frame = frame
            else:
                time.sleep(0.05)

    def get_frame(self):
        with self._lock:
            return self.frame.copy() if self.frame is not None else None

    def stop(self):
        self.running = False
        if self.cap: self.cap.release()


# ── RecognitionEngine ─────────────────────────────────────────
class RecognitionEngine:
    """
    Fixes vs previous version:
    - _speak() called with each student's name (not hardcoded)
    - CSV backup includes subject_name column (req 2)
    - LBPH confidence threshold tuned; best-match stored so
      the same face is not re-announced each frame
    """

    def __init__(self, cameras: dict, subject_id: int,
                 subject_name: str, on_recognised=None,
                 use_liveness: bool = True):
        if not CV2_FACE_OK:
            raise RuntimeError(
                "cv2.face missing!\n\n"
                "Fix:\n  pip uninstall opencv-python -y\n"
                "  pip install opencv-contrib-python")

        self.cameras        = cameras
        self.subject_id     = subject_id
        self.subject_name   = subject_name
        self.on_recognised  = on_recognised
        self.use_liveness   = use_liveness

        self.running          = False
        self.recognised_ids   = set()      # per-session dedupe
        self.recognised_count = 0
        self.unknown_count    = 0
        self._db_cache        = {}
        self._frames          = {}
        self._lock            = threading.Lock()
        self._threads         = []

        self._cascade = cv2.CascadeClassifier(CASCADE_PATH)
        self._clf     = None
        if os.path.exists(CLASSIFIER):
            self._clf = cv2.face.LBPHFaceRecognizer_create()
            self._clf.read(CLASSIFIER)

    def start(self):
        if not self._clf:
            raise RuntimeError(
                "classifier.xml not found.\n"
                "Train the model first:\nDashboard → Train AI Model")
        self.running = True
        for label, cam in self.cameras.items():
            t = threading.Thread(target=self._cam_loop,
                                  args=(label, cam), daemon=True)
            t.start(); self._threads.append(t)

    def stop(self):  self.running = False

    def get_frame(self, label):
        with self._lock: return self._frames.get(label)

    def get_stats(self):
        return dict(recognised=self.recognised_count,
                    unknown=self.unknown_count,
                    ids=list(self.recognised_ids))

    # ── per-camera loop ───────────────────────────────────────
    def _cam_loop(self, label, cam):
        face_checkers  = {}
        frame_n        = 0
        while self.running:
            frame = cam.get_frame()
            if frame is None:
                time.sleep(0.05); continue
            frame_n += 1
            if frame_n % 3 != 0:
                time.sleep(0.01); continue

            frame = enhance_frame(frame)
            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self._cascade.detectMultiScale(
                gray, 1.2, 5, minSize=(60,60))

            for (x, y, w, h) in faces:
                roi      = gray[y:y+h, x:x+w]
                sid, conf = self._clf.predict(roi)
                conf_pct  = int(100 * (1 - conf/300))

                if conf_pct > LBPH_CONFIDENCE:
                    info = self._fetch_student(sid)
                    if info:
                        key = str(info["student_id"])

                        if self.use_liveness:
                            if key not in face_checkers:
                                face_checkers[key] = LivenessChecker()
                            alive, frame = face_checkers[key].process(frame)
                        else:
                            alive = True

                        if alive and key not in self.recognised_ids:
                            self.recognised_ids.add(key)
                            self.recognised_count += 1
                            status = get_attendance_status(
                                {"start_time": self._subject_start()})
                            self._mark(info, status)
                            # ✅ Speaks the ACTUAL student's name
                            _speak(f"Attendance marked for {info['name']}")
                            if self.on_recognised:
                                self.on_recognised(
                                    {**info, "status": status, "camera": label})

                        color     = (0,255,0) if alive else (0,165,255)
                        label_txt = info["name"] if alive \
                                    else f"Verifying {info['name']}…"
                        cv2.rectangle(frame,(x,y),(x+w,y+h),color,2)
                        cv2.putText(frame, label_txt, (x,y-8),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)
                        cv2.putText(frame, f"{conf_pct}%", (x,y+h+18),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.5,color,1)
                else:
                    cv2.rectangle(frame,(x,y),(x+w,y+h),(0,0,255),2)
                    cv2.putText(frame,"Unknown",(x,y-8),
                                cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,255),2)
                    self.unknown_count += 1

            cv2.putText(frame,
                        f"[{label}] {datetime.now().strftime('%H:%M:%S')} | "
                        f"Subject: {self.subject_name}",
                        (10, frame.shape[0]-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.5,(200,200,200),1)
            cv2.putText(frame, f"Recognised: {self.recognised_count}",
                        (10,25), cv2.FONT_HERSHEY_SIMPLEX,0.65,(0,255,0),2)

            with self._lock:
                self._frames[label] = frame.copy()

    def _fetch_student(self, face_id: int) -> dict | None:
        key = str(face_id)
        if key in self._db_cache: return self._db_cache[key]
        row = safe_query(
            "SELECT student_id,name,roll_no,department FROM students WHERE id=%s",
            (face_id,), fetchone=True)
        if row:
            info = dict(student_id=row[0], name=row[1],
                        roll_no=row[2], department=row[3])
            self._db_cache[key] = info
            return info
        return None

    def _subject_start(self):
        row = safe_query("SELECT start_time FROM subjects WHERE id=%s",
                         (self.subject_id,), fetchone=True)
        return row[0] if row else None

    def _mark(self, info: dict, status: str):
        now     = datetime.now()
        teacher = ""
        # Get teacher from DB or timetable
        row = safe_query("SELECT teacher FROM subjects WHERE id=%s",
                         (self.subject_id,), fetchone=True)
        if row and row[0]:
            teacher = row[0]
        else:
            cs = get_current_subject_local()
            teacher = cs["teacher"] if cs else ""

        # ── DB record ─────────────────────────────────────────
        safe_query(
            """INSERT IGNORE INTO attendance
               (student_id,student_name,roll_no,department,
                subject_id,subject_name,date,time_in,status,marked_by)
               VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,'face_recognition')""",
            (info["student_id"], info["name"], info["roll_no"],
             info["department"], self.subject_id, self.subject_name,
             now.date(), now.time(), status), commit=True)

        # ── CSV backup with all columns (req 6) ───────────────
        # Format: ID | Roll | Name | Dept | Time | Date | Status | Lecture | Teacher | %
        lecture_label = f"{self.subject_name} ({now.strftime('%H:%M')})"
        pct = self._calc_pct(info["student_id"])
        try:
            with open(ATTENDANCE_CSV, "a", newline="") as f:
                csv.writer(f).writerow([
                    info["student_id"],
                    info["roll_no"],
                    info["name"],
                    info["department"],
                    now.strftime("%H:%M:%S"),
                    now.strftime("%d-%m-%Y"),
                    status,
                    lecture_label,
                    teacher,
                    pct,
                ])
        except Exception as e:
            print(f"[CSV] {e}")

        threading.Thread(
            target=check_and_send_alerts,
            args=(info["student_id"], self.subject_id, self.subject_name),
            daemon=True).start()

    def _calc_pct(self, student_id: str) -> str:
        """Calculate all-time attendance % for this student."""
        row = safe_query(
            """SELECT COUNT(*),
                      SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END)
               FROM attendance WHERE student_id=%s""",
            (student_id,), fetchone=True)
        if row and row[0]:
            pct = (row[1] or 0) / row[0] * 100
            return f"{pct:.1f}%"
        return "N/A"
