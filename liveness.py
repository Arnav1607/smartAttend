"""
liveness.py – SmartAttend v2.0
Anti-spoofing via blink detection (mediapipe face mesh).
Gracefully disabled when mediapipe is absent or incompatible.
"""

import cv2
import time

MP_AVAILABLE  = False
_mp_face_mesh = None
LEFT_EYE      = [159, 145, 33,  133]
RIGHT_EYE     = [386, 374, 362, 263]

try:
    import mediapipe as mp
    _solutions    = getattr(mp, "solutions", None)
    if _solutions:
        _mp_face_mesh = getattr(_solutions, "face_mesh", None)
    if _mp_face_mesh:
        MP_AVAILABLE = True
    else:
        print("[LIVENESS] mediapipe installed but face_mesh unavailable.")
except ImportError:
    print("[LIVENESS] mediapipe not installed – liveness disabled.")

EAR_THRESHOLD   = 0.20
BLINK_FRAMES    = 2
REQUIRED_BLINKS = 1


def _ear(landmarks, indices, w, h):
    pts  = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in indices]
    vert = abs(pts[0][1] - pts[1][1])
    horz = abs(pts[2][0] - pts[3][0]) + 1e-6
    return vert / horz


class LivenessChecker:
    def __init__(self):
        self.available  = MP_AVAILABLE
        self._face_mesh = None
        if MP_AVAILABLE and _mp_face_mesh:
            try:
                self._face_mesh = _mp_face_mesh.FaceMesh(
                    max_num_faces=1, refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5)
            except Exception as e:
                print(f"[LIVENESS] FaceMesh init failed: {e}")
                self.available = False
        self.reset()

    def reset(self):
        self.blink_count    = 0
        self._closed_frames = 0
        self._passed        = False
        self._start         = time.time()

    def process(self, frame):
        """Returns (liveness_passed: bool, annotated_frame)."""
        if not self.available or not self._face_mesh:
            return True, frame          # disabled – always pass
        if self._passed:
            return True, frame

        h, w      = frame.shape[:2]
        rgb       = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result    = self._face_mesh.process(rgb)
        annotated = frame.copy()
        timed_out = (time.time() - self._start) > 10

        if result.multi_face_landmarks:
            lm    = result.multi_face_landmarks[0].landmark
            l_ear = _ear(lm, LEFT_EYE,  w, h)
            r_ear = _ear(lm, RIGHT_EYE, w, h)
            ear   = (l_ear + r_ear) / 2.0

            if ear < EAR_THRESHOLD:
                self._closed_frames += 1
            else:
                if self._closed_frames >= BLINK_FRAMES:
                    self.blink_count += 1
                self._closed_frames = 0

            if self.blink_count >= REQUIRED_BLINKS:
                self._passed = True

            txt   = (f"LIVE ({self.blink_count}/{REQUIRED_BLINKS})"
                     if self._passed
                     else f"Blink: {self.blink_count}/{REQUIRED_BLINKS}")
            color = (0, 255, 0) if self._passed else (0, 180, 255)
            cv2.putText(annotated, txt,         (20, 40), cv2.FONT_HERSHEY_DUPLEX, 0.8, color, 2)
            cv2.putText(annotated, f"EAR:{ear:.2f}", (20, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200,200,200), 1)
        else:
            cv2.putText(annotated, "No face detected", (20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)

        if timed_out and not self._passed:
            cv2.putText(annotated, "TIMEOUT – please blink",
                        (20, h-30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

        return self._passed, annotated

    def close(self):
        if self._face_mesh:
            try: self._face_mesh.close()
            except Exception: pass
