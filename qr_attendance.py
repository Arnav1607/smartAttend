"""
qr_attendance.py – SmartAttend v2.0
QR code generation and webcam scanner for attendance fallback.
Called from: dashboard.py → _open_qr()
"""

import os, threading
from datetime import datetime

from config import safe_query, DATA_DIR
from alerts import check_and_send_alerts

try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False

try:
    import cv2
    CV_AVAILABLE = True
except ImportError:
    CV_AVAILABLE = False


def generate_student_qr(student_id: str) -> str | None:
    """Generate a QR PNG for a student. Returns file path or None."""
    if not QR_AVAILABLE:
        print("[QR] Install: pip install qrcode[pil]")
        return None
    data = f"SMARTATTEND::{student_id}"
    qr   = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)
    img  = qr.make_image(fill_color="black", back_color="white")
    path = os.path.join(DATA_DIR, f"qr_{student_id}.png")
    img.save(path)
    return path


def mark_qr_attendance(student_id: str, subject_id: int,
                        subject_name: str, status: str = "Present") -> bool:
    """Write an attendance record from a QR scan. Returns False if already marked."""
    now  = datetime.now()
    rows = safe_query(
        "SELECT id FROM attendance WHERE student_id=%s AND subject_id=%s AND date=%s",
        (student_id, subject_id, now.date()), fetchone=True)
    if rows:
        return False
    safe_query(
        """INSERT INTO attendance
               (student_id,subject_id,subject_name,date,time_in,status,marked_by)
           VALUES(%s,%s,%s,%s,%s,%s,'qr_scan')""",
        (student_id, subject_id, subject_name,
         now.date(), now.time(), status), commit=True)
    threading.Thread(
        target=check_and_send_alerts,
        args=(student_id, subject_id, subject_name),
        daemon=True).start()
    return True


def scan_qr_camera(subject_id: int, subject_name: str,
                   on_scan_callback=None):
    """
    Open webcam, decode QR codes, mark attendance.
    Blocks until ESC is pressed.
    on_scan_callback(student_id, status) fires on each successful scan.
    """
    if not CV_AVAILABLE:
        print("[QR] OpenCV not available.")
        return

    detector = cv2.QRCodeDetector()
    cap      = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        data, _, _ = detector.detectAndDecode(frame)
        if data and data.startswith("SMARTATTEND::"):
            sid    = data.split("::")[1]
            marked = mark_qr_attendance(sid, subject_id, subject_name)
            msg    = f"✓ {sid} – Present" if marked else f"⟳ {sid} – Already Marked"
            color  = (0, 255, 0) if marked else (0, 165, 255)
            cv2.putText(frame, msg, (30, 60), cv2.FONT_HERSHEY_DUPLEX, 1, color, 2)
            if marked and on_scan_callback:
                on_scan_callback(sid, "Present")

        cv2.putText(frame, "QR Attendance | ESC to exit",
                    (10, frame.shape[0]-15),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200,200,200), 1)
        cv2.imshow("QR Attendance Scanner", frame)
        if cv2.waitKey(1) == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
