# SmartAttend v2.0 – Complete Setup & Connection Guide

## File Map & Import Chain

```
main.py
 └── login_window.py
       ├── config.py              (DB, paths, THEME, safe_query)
       ├── dashboard.py
       │     ├── config.py
       │     ├── timetable.py     (SUBJECTS, SUBJECT_COLORS, local timetable helpers)
       │     ├── reports.py       (generate_report → fpdf2)
       │     ├── Face_recognition.py
       │     ├── student_window.py
       │     ├── attendance_window.py
       │     ├── train_window.py
       │     ├── cctv_window.py
       │     │     ├── cctv_engine.py
       │     │     │     ├── liveness.py       (mediapipe blink detection)
       │     │     │     ├── timetable.py      (get_attendance_status)
       │     │     │     └── alerts.py         (email + WhatsApp)
       │     │     └── timetable.py
       │     ├── prediction.py    (RandomForest absence prediction)
       │     └── qr_attendance.py (QR generate + scan)
       └── student_portal.py      (student self-service)
```

---

## Quick Start (3 Steps)

### Step 1 – Install Python packages
```bash
pip install -r requirements.txt
```

### Step 2 – Setup MySQL database
```bash
mysql -u root -p < database_setup.sql
mysql -u root -p < demo_data.sql
```

### Step 3 – Run
```bash
python main.py
```
Login: **admin / admin123**

---

## Detailed Setup

### MySQL Password
Edit `config.py` line ~22:
```python
DB_CONFIG = dict(
    host     = "127.0.0.1",
    user     = "root",
    password = "root",      # ← change to your MySQL password
    database = "smartattend",
    port     = 3306,
)
```

### Email Alerts
Edit `config.py`:
```python
EMAIL_CONFIG = dict(
    smtp_host = "smtp.gmail.com",
    smtp_port = 587,
    sender    = "your_gmail@gmail.com",
    password  = "xxxx xxxx xxxx xxxx",   # Gmail App Password
)
```
**Getting a Gmail App Password:** myaccount.google.com → Security → App Passwords

### Face Photos (required for recognition)
1. Dashboard → Students → Add student → `📸 Take Photo Sample`
2. Camera opens; 50 face shots captured automatically
3. Dashboard → Train AI Model → `🧠 Start Training`
4. `classifier.xml` generated → recognition is ready

---

## Module Reference

| File | Purpose | Key exports |
|------|---------|-------------|
| `config.py` | DB, paths, theme, safe_query | `safe_query`, `THEME`, `APP_NAME`, `DB_CONFIG`, `ATTENDANCE_CSV` |
| `main.py` | Entry point | – |
| `login_window.py` | Login UI | `LoginWindow` |
| `dashboard.py` | Main dashboard | `Dashboard` |
| `timetable.py` | Subject schedule | `SUBJECTS`, `SUBJECT_COLORS`, `get_current_subject_local()`, `get_attendance_status()` |
| `cctv_window.py` | 2×2 camera grid | `CCTVWindow` |
| `cctv_engine.py` | Recognition engine | `CameraStream`, `RecognitionEngine` |
| `liveness.py` | Blink anti-spoof | `LivenessChecker` |
| `alerts.py` | Email+WhatsApp | `check_and_send_alerts()` |
| `Face_recognition.py` | Single-cam recognition | `Face_Recognition` |
| `student_window.py` | Student CRUD | `StudentWindow` |
| `attendance_window.py` | Attendance records | `AttendanceWindow` |
| `train_window.py` | LBPH training | `TrainWindow` |
| `student_portal.py` | Student self-service | `StudentPortal` |
| `reports.py` | PDF generation | `generate_report()` |
| `prediction.py` | ML absence forecast | `predict_absentees()` |
| `qr_attendance.py` | QR attendance | `generate_student_qr()`, `scan_qr_camera()` |
| `setup_check.py` | Diagnostics | run standalone |

---

## IP/CCTV Camera Setup

### USB Webcam (Testing)
Source field: `0` (built-in) or `1` (2nd USB)

### Phone as IP Camera (Free Demo)
1. Install **IP Webcam** app on Android
2. Open app → Start Server
3. Note IP shown (e.g. `http://192.168.1.15:8080`)
4. CCTV Monitor → Source: `http://192.168.1.15:8080/video`

### Real IP Cameras (RTSP)
| Brand | URL |
|-------|-----|
| Hikvision | `rtsp://admin:PASS@IP:554/Streaming/Channels/101` |
| Dahua | `rtsp://admin:PASS@IP:554/cam/realmonitor?channel=1&subtype=0` |
| CP Plus | `rtsp://admin:PASS@IP:554/stream1` |
| TP-Link Tapo | `rtsp://USER:PASS@IP:554/stream1` |
| Reolink | `rtsp://admin:PASS@IP:554//h264Preview_01_main` |
| Phone (IP Webcam) | `rtsp://IP:8080/video` |

---

## Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Student | (student_id from DB) | (student_id) |

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| MySQL not connecting | `net start mysql` (Admin CMD) or check XAMPP |
| Wrong password | Edit `config.py` → `DB_CONFIG["password"]` |
| No database | `mysql -u root -p < database_setup.sql` |
| classifier.xml missing | Take photos → Train AI Model |
| haarcascade missing | Copy from old project or OpenCV install dir |
| Camera not opening | Try source `0`, `1`, `2`; check if used by another app |
| Liveness not working | Ensure well-lit face; blink clearly once |
| Charts not showing | `pip install matplotlib` |
| PDF report fails | `pip install fpdf2` |
