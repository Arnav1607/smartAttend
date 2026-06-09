"""
Face_recognition.py – SmartAttend v2.0
Fix req 4: Unknown faces show "ID:? Name:Unknown Conf:xx%" instead of "??"
Improved: multi-sample voting, CLAHE, adjustable confidence slider.
"""

from tkinter import *
from tkinter import messagebox
from datetime import datetime
import os, threading, csv

from config    import CASCADE_PATH, CLASSIFIER, ATTENDANCE_CSV, DB_CONFIG, \
                      APP_NAME, LBPH_CONFIDENCE
from timetable import get_current_subject_local, get_current_lecture_label

try:
    import cv2
    _test  = cv2.face.LBPHFaceRecognizer_create
    CV2_OK = True
except AttributeError:
    CV2_OK   = False
    _CV2_MSG = ("cv2.face NOT found!\n\n"
                "Fix:\n  pip uninstall opencv-python -y\n"
                "  pip install opencv-contrib-python")
except ImportError:
    CV2_OK   = False
    _CV2_MSG = "pip install opencv-contrib-python"

try:
    import mysql.connector
    def _db(): return mysql.connector.connect(**DB_CONFIG)
    DB_OK = True
except ImportError:
    DB_OK = False
    def _db(): raise RuntimeError("mysql-connector-python not installed")

try:
    import pyttsx3
    TTS_OK = True
except ImportError:
    TTS_OK = False

_tts_lock = threading.Lock()

def _speak(text):
    if not TTS_OK: return
    def _w():
        with _tts_lock:
            try:
                e=pyttsx3.init(); e.setProperty("rate",150)
                e.say(text); e.runAndWait()
            except: pass
    threading.Thread(target=_w, daemon=True).start()

BG_DARK = "#0f172a"; SURFACE = "#1e293b"; ACCENT = "#8b5cf6"
SUCCESS = "#10b981"; DANGER  = "#ef4444"; WARNING = "#fbbf24"
TEXT    = "#f1f5f9"; MUTED   = "#94a3b8"


class Face_Recognition:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Face Recognition – Live Detection")
        self.root.configure(bg=BG_DARK)

        self.recognition_active  = False
        self.recognized_ids: set = set()
        self.recognized_count    = 0
        self.unknown_count       = 0
        self.recognition_thread  = None
        self.video_cap           = None
        self._conf_threshold     = IntVar(value=LBPH_CONFIDENCE)

        self._build_ui()
        self._check_model_status()

    def _build_ui(self):
        tf = Frame(self.root, bg=SURFACE, height=55)
        tf.pack(fill=X); tf.pack_propagate(False)
        Label(tf,text="FACE RECOGNITION – LIVE DETECTION",
              font=("Arial",22,"bold"),bg=SURFACE,fg=ACCENT
              ).pack(side=LEFT,padx=30,pady=14)
        self._clock_lbl=Label(tf,text="",font=("Arial",10,"bold"),
                               bg=SURFACE,fg=WARNING)
        self._clock_lbl.pack(side=RIGHT,padx=20); self._tick()

        sb=Frame(self.root,bg=SURFACE,height=60)
        sb.pack(fill=X,padx=20,pady=(10,0)); sb.pack_propagate(False)
        self.status_text=Label(sb,text="● Ready",
                                font=("Arial",13,"bold"),bg=SURFACE,fg=WARNING)
        self.status_text.place(x=20,y=18)
        self.recognized_label=Label(sb,text="✅ Recognised: 0",
                                     font=("Arial",12,"bold"),bg=SURFACE,fg=SUCCESS)
        self.recognized_label.place(x=480,y=20)
        self.unknown_label=Label(sb,text="❌ Unknown: 0",
                                  font=("Arial",12,"bold"),bg=SURFACE,fg=DANGER)
        self.unknown_label.place(x=760,y=20)
        self.model_badge=Label(sb,text="",font=("Arial",10,"bold"),
                                bg=SURFACE,fg=MUTED)
        self.model_badge.place(x=1020,y=20)
        lec=get_current_lecture_label()
        Label(sb,text=f"📚 {lec}" if lec else "📚 No lecture",
              font=("Arial",9,"bold"),bg=SURFACE,fg="#06b6d4"
              ).place(x=1020,y=40)

        main=Frame(self.root,bg=BG_DARK)
        main.pack(fill=BOTH,expand=True,padx=20,pady=10)

        # Camera feed
        left_lf=LabelFrame(main,text="  📹 Live Feed  ",
                            font=("Arial",13,"bold"),fg="#3b82f6",
                            bg="#f8fafc",relief=RIDGE,bd=3)
        left_lf.place(x=0,y=0,width=895,height=660)
        cam_f=Frame(left_lf,bg="#000000",bd=2,relief=SUNKEN)
        cam_f.place(x=10,y=10,width=865,height=560)
        self.camera_label=Label(cam_f,
            text="📷\n\nCamera feed appears here\nwhen recognition starts",
            font=("Arial",15,"bold"),bg="#000000",fg="#60a5fa")
        self.camera_label.pack(expand=True)
        lf2=Frame(left_lf,bg="#f8fafc"); lf2.place(x=10,y=580,width=865,height=70)
        Label(lf2,text="Last detected:",font=("Arial",9,"bold"),
              bg="#f8fafc",fg="#475569").pack(side=LEFT,padx=8)
        self._log_var=StringVar(value="—")
        Label(lf2,textvariable=self._log_var,font=("Arial",9),
              bg="#f8fafc",fg="#334155",wraplength=750,justify=LEFT
              ).pack(side=LEFT,padx=8)

        # Controls
        right_lf=LabelFrame(main,text="  🎮 Controls  ",
                             font=("Arial",13,"bold"),fg=ACCENT,
                             bg="#f8fafc",relief=RIDGE,bd=3)
        right_lf.place(x=910,y=0,width=585,height=660)

        # Confidence slider
        cb=Frame(right_lf,bg="#e0e7ff",bd=2,relief=GROOVE)
        cb.place(x=10,y=10,width=555,height=90)
        Label(cb,text="🎚  Confidence Threshold",
              font=("Arial",12,"bold"),bg="#e0e7ff",fg="#1e40af").pack(pady=(6,2))
        Label(cb,text="Lower = more permissive  |  Higher = stricter (fewer false matches)",
              font=("Arial",8),bg="#e0e7ff",fg="#4338ca").pack()
        Scale(cb,from_=50,to=95,variable=self._conf_threshold,
              orient=HORIZONTAL,length=400,bg="#e0e7ff",
              troughcolor="#c7d2fe",fg="#1e293b",font=("Arial",9)
              ).pack()

        # Status
        sb2=Frame(right_lf,bg="#f1f5f9",bd=2,relief=GROOVE)
        sb2.place(x=10,y=110,width=555,height=70)
        Label(sb2,text="📊 System Status",font=("Arial",11,"bold"),
              bg="#f1f5f9",fg="#475569").pack(pady=4)
        self.model_status_lbl=Label(sb2,text="Checking…",
                                     font=("Arial",10),bg="#f1f5f9",fg="#64748b")
        self.model_status_lbl.pack()

        # Stats
        st=Frame(right_lf,bg="#fef3c7",bd=2,relief=GROOVE)
        st.place(x=10,y=190,width=555,height=70)
        Label(st,text="📈 Session Stats",font=("Arial",11,"bold"),
              bg="#fef3c7",fg="#92400e").pack(pady=4)
        self._session_lbl=Label(st,text="Present: 0  |  Unknown: 0",
                                 font=("Arial",10),bg="#fef3c7",fg="#78350f")
        self._session_lbl.pack()

        # Unknown faces note (req 4)
        uf=Frame(right_lf,bg="#fdf4ff",bd=2,relief=GROOVE)
        uf.place(x=10,y=270,width=555,height=60)
        Label(uf,
              text="ℹ️  Unknown faces display  ID:?  Name:Unknown  Conf:xx%\n"
                   "   Recognised faces show  ID · Name · Branch  on the frame.",
              font=("Arial",8),bg="#fdf4ff",fg="#7c3aed",justify=LEFT
              ).pack(padx=8,pady=6)

        # Voting info
        mv=Frame(right_lf,bg="#dcfce7",bd=2,relief=GROOVE)
        mv.place(x=10,y=340,width=555,height=40)
        Label(mv,text="🗳  5-frame multi-sample voting per face",
              font=("Arial",9,"bold"),bg="#dcfce7",fg="#166534").pack(pady=8)

        # Start
        sw=Frame(right_lf,bg="#dcfce7",bd=3,relief=RAISED)
        sw.place(x=10,y=390,width=555,height=78)
        self.start_btn=Button(sw,text="▶  Start Recognition",
                               font=("Arial",13,"bold"),bg=SUCCESS,fg="white",
                               cursor="hand2",bd=0,command=self.start_recognition,
                               width=26,height=2)
        self.start_btn.place(x=60,y=12)

        # Stop
        stw=Frame(right_lf,bg="#fee2e2",bd=3,relief=RAISED)
        stw.place(x=10,y=480,width=555,height=78)
        self.stop_btn=Button(stw,text="⏹  Stop Recognition",
                              font=("Arial",13,"bold"),bg=DANGER,fg="white",
                              cursor="hand2",bd=0,command=self.stop_recognition,
                              width=26,height=2,state=DISABLED)
        self.stop_btn.place(x=60,y=12)

        Button(right_lf,text="📋 View Attendance CSV",
               font=("Arial",10,"bold"),bg="#334155",fg="white",
               cursor="hand2",bd=0,command=self._open_csv
               ).place(x=10,y=570,width=555,height=40)
        Button(right_lf,text="📤 Export Attendance CSV",
               font=("Arial",10,"bold"),bg="#1e3a8a",fg="white",
               cursor="hand2",bd=0,command=self._export_csv
               ).place(x=10,y=615,width=555,height=40)

    def _tick(self):
        self._clock_lbl.config(
            text=datetime.now().strftime("🕐 %d/%m/%Y  %H:%M:%S"))
        self.root.after(1000, self._tick)

    def _on_ui(self, fn, *a, **kw):
        self.root.after(0, lambda: fn(*a, **kw))

    def _check_model_status(self):
        if not CV2_OK:
            self.model_status_lbl.config(
                text="❌ cv2.face missing – pip install opencv-contrib-python",fg=DANGER)
            self.model_badge.config(text="❌ cv2.face",fg=DANGER); return
        clf_ok = os.path.exists(CLASSIFIER); haar_ok = os.path.exists(CASCADE_PATH)
        if clf_ok and haar_ok:
            self.model_status_lbl.config(text="✅ Model ready",fg=SUCCESS)
            self.model_badge.config(text="✅ OK",fg=SUCCESS)
        elif not clf_ok:
            self.model_status_lbl.config(
                text="❌ classifier.xml missing – Train first",fg=DANGER)
        else:
            self.model_status_lbl.config(
                text="❌ Haar cascade missing – run setup_check.py",fg=DANGER)

    def _write_csv(self, sid, roll, name, dept, lecture, teacher, pct):
        today    = datetime.now().strftime("%d-%m-%Y")
        time_str = datetime.now().strftime("%H:%M:%S")
        try:
            # For multi-subject per day (req 2): allow same student on same day
            # if different lecture. Check by (sid, date, lecture)
            already=False
            if os.path.exists(ATTENDANCE_CSV):
                with open(ATTENDANCE_CSV,"r") as f:
                    for line in f:
                        p=line.strip().split(",")
                        if (len(p)>=8 and p[0]==sid and p[5]==today
                                and p[7]==lecture):
                            already=True; break
            if not already:
                with open(ATTENDANCE_CSV,"a",newline="") as f:
                    csv.writer(f).writerow(
                        [sid,roll,name,dept,time_str,today,
                         "Present",lecture,teacher,pct])
        except Exception as e:
            print(f"[CSV] {e}")

    def _calc_pct(self, sid):
        if not os.path.exists(ATTENDANCE_CSV): return "N/A"
        try:
            p=t=0
            with open(ATTENDANCE_CSV,"r") as f:
                for row in csv.reader(f):
                    if len(row)>=7 and row[0]==sid:
                        t+=1
                        if row[6].lower()=="present": p+=1
            return f"{p/t*100:.1f}%" if t else "N/A"
        except: return "N/A"

    # ── Recognition loop ──────────────────────────────────────
    def face_recognition(self):
        if not CV2_OK:
            self._on_ui(messagebox.showerror,"cv2.face Missing",_CV2_MSG)
            self.recognition_active=False; self._on_ui(self.stop_recognition); return

        SAMPLES=5; vote_buffers={}

        def _preprocess(roi):
            roi=cv2.resize(roi,(200,200))
            roi=cv2.equalizeHist(roi)
            clahe=cv2.createCLAHE(clipLimit=2.5,tileGridSize=(8,8))
            return clahe.apply(roi)

        def _fetch(face_id, cursor):
            cursor.execute(
                "SELECT student_id,name,roll_no,department "
                "FROM students WHERE id=%s",(face_id,))
            row=cursor.fetchone()
            if row: return str(row[0]),str(row[2] or ""),str(row[1]),str(row[3] or "")
            return None,None,None,None

        def draw(frame, cascade, clf, cursor):
            gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
            gray_e=cv2.equalizeHist(gray)
            faces=cascade.detectMultiScale(
                gray_e,scaleFactor=1.08,minNeighbors=6,minSize=(90,90))
            thresh=self._conf_threshold.get()

            for (x,y,w,h) in faces:
                roi=_preprocess(gray[y:y+h,x:x+w])
                fid,conf=clf.predict(roi)
                conf_pct=int(100*(1-conf/300))

                # Multi-sample voting
                fkey=f"{x//50}_{y//50}"
                vote_buffers.setdefault(fkey,[]).append((fid,conf_pct))
                if len(vote_buffers[fkey])>SAMPLES: vote_buffers[fkey].pop(0)
                buf=vote_buffers[fkey]
                if len(buf)>=3:
                    from collections import Counter
                    best_id=Counter(b[0] for b in buf).most_common(1)[0][0]
                    avg_conf=sum(b[1] for b in buf if b[0]==best_id)/max(
                        1,sum(1 for b in buf if b[0]==best_id))
                    fid=best_id; conf_pct=int(avg_conf)

                if conf_pct>thresh and cursor:
                    sid,roll,name,dept=_fetch(fid,cursor)
                    if name:
                        if sid not in self.recognized_ids:
                            self.recognized_ids.add(sid)
                            self.recognized_count+=1
                            self._on_ui(self._update_counts)
                            lec=get_current_lecture_label()
                            cs=get_current_subject_local()
                            teacher=cs["teacher"] if cs else ""
                            pct=self._calc_pct(sid)
                            self._write_csv(sid,roll,name,dept,lec,teacher,pct)
                            _speak(f"Attendance marked for {name}")
                            self._on_ui(self._log_det,name,sid,dept,lec)

                        # ── Req 4: show ID · Name · Branch on frame ──────
                        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),3)
                        cv2.putText(frame,f"ID:{sid}",(x,y-58),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)
                        cv2.putText(frame,f"Name:{name}",(x,y-34),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,255,0),2)
                        cv2.putText(frame,f"Branch:{dept}",(x,y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.65,(0,255,100),2)
                        cv2.putText(frame,f"Conf:{conf_pct}%",(x,y+h+18),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.55,(200,255,200),1)
                    else:
                        # Face recognised by LBPH but not in DB
                        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,165,255),3)
                        cv2.putText(frame,"ID:? Name:Not in DB",(x,y-8),
                                    cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,165,0),2)
                else:
                    # ── Req 4: unknown shows ID:? Name:Unknown Conf:xx% ──
                    cv2.rectangle(frame,(x,y),(x+w,y+h),(0,0,255),3)
                    cv2.putText(frame,f"ID:? Name:Unknown",(x,y-32),
                                cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,80,255),2)
                    cv2.putText(frame,f"Conf:{conf_pct}%  (thresh:{thresh}%)",(x,y-8),
                                cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,80,255),2)
                    self.unknown_count+=1
                    self._on_ui(self._update_counts)
            return frame

        conn=cur=None
        try:
            fc=cv2.CascadeClassifier(CASCADE_PATH)
            if fc.empty(): raise FileNotFoundError("Haar cascade not found.")
            clf=cv2.face.LBPHFaceRecognizer_create(radius=1,neighbors=8,
                                                     grid_x=8,grid_y=8)
            clf.read(CLASSIFIER)
            try: conn=_db(); cur=conn.cursor()
            except: pass

            self.video_cap=cv2.VideoCapture(0)
            if not self.video_cap.isOpened():
                raise RuntimeError("Cannot access camera.")
            self.video_cap.set(cv2.CAP_PROP_FRAME_WIDTH,1280)
            self.video_cap.set(cv2.CAP_PROP_FRAME_HEIGHT,720)

            while self.recognition_active:
                ret,frame=self.video_cap.read()
                if not ret: raise RuntimeError("Camera stopped.")
                frame=draw(frame,fc,clf,cur)
                cv2.imshow("SmartAttend – Face Recognition  (ESC to stop)",frame)
                if cv2.waitKey(1)==27:
                    self.recognition_active=False; break

        except Exception as e:
            self._on_ui(messagebox.showerror,"Error",f"Recognition failed:\n{e}")
            self.recognition_active=False
        finally:
            if self.video_cap and self.video_cap.isOpened():
                self.video_cap.release()
            if cur:
                try: cur.close()
                except: pass
            if conn:
                try: conn.close()
                except: pass
            cv2.destroyAllWindows()
            self.recognition_thread=None
            self._on_ui(self.stop_recognition)

    def start_recognition(self):
        if not CV2_OK:
            messagebox.showerror("cv2.face Missing",_CV2_MSG,parent=self.root); return
        if not os.path.exists(CLASSIFIER):
            messagebox.showerror("Model Missing",
                "classifier.xml not found!\n\n"
                "Steps:\n1. Students → Take Photo Sample (100 photos)\n"
                "2. Dashboard → Train AI Model → Start Training",parent=self.root); return
        if not os.path.exists(CASCADE_PATH):
            messagebox.showerror("File Missing",
                "haarcascade_frontalface_default.xml not found!\n"
                "Run setup_check.py to auto-copy it.",parent=self.root); return
        if self.recognition_active: return

        self.recognition_active=True
        self.recognized_ids.clear()
        self.recognized_count=self.unknown_count=0
        self._update_counts()
        self.start_btn.config(state=DISABLED)
        self.stop_btn.config(state=NORMAL)
        self.status_text.config(text="🔴 Active",fg=SUCCESS)
        self.camera_label.config(
            text="📹\n\nRecognition running…\nPress ESC to stop")
        self.recognition_thread=threading.Thread(
            target=self.face_recognition,daemon=True)
        self.recognition_thread.start()

    def stop_recognition(self):
        self.recognition_active=False
        self.start_btn.config(state=NORMAL)
        self.stop_btn.config(state=DISABLED)
        self.status_text.config(text="● Ready",fg=WARNING)
        self.camera_label.config(
            text="📷\n\nCamera stopped\nClick Start to begin")

    def _update_counts(self):
        self.recognized_label.config(text=f"✅ Recognised: {self.recognized_count}")
        self.unknown_label.config(text=f"❌ Unknown: {self.unknown_count}")
        self._session_lbl.config(
            text=f"Present: {self.recognized_count}  |  Unknown: {self.unknown_count}")

    def _log_det(self, name, sid, dept, lecture):
        self._log_var.set(
            f"[{datetime.now().strftime('%H:%M:%S')}]  "
            f"ID:{sid}  Name:{name}  Branch:{dept}  |  {lecture}")

    def _open_csv(self):
        if os.path.exists(ATTENDANCE_CSV): os.startfile(ATTENDANCE_CSV)
        else: messagebox.showinfo("No Data","attendance.csv not found.",parent=self.root)

    def _export_csv(self):
        from tkinter import filedialog
        if not os.path.exists(ATTENDANCE_CSV):
            messagebox.showwarning("No Data","Nothing to export.",parent=self.root); return
        dest=filedialog.asksaveasfilename(title="Save",defaultextension=".csv",
            filetypes=[("CSV","*.csv")])
        if dest:
            import shutil; shutil.copy2(ATTENDANCE_CSV,dest)
            messagebox.showinfo("Exported",f"✅ Saved:\n{dest}",parent=self.root)


if __name__ == "__main__":
    root=Tk(); Face_Recognition(root); root.mainloop()
