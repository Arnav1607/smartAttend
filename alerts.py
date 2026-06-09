"""
alerts.py – SmartAttend v2.0
Email + WhatsApp alerts for low attendance.
Imported by: cctv_engine.py, qr_attendance.py
"""

import smtplib
import threading
from email.mime.multipart import MIMEMultipart
from email.mime.text      import MIMEText
from datetime             import datetime

from config import EMAIL_CONFIG, ATTENDANCE_THRESHOLD, COLLEGE, safe_query


# ── Internal send helpers ─────────────────────────────────────

def _send_email(to_addr: str, subject: str, html_body: str):
    def _worker():
        try:
            msg            = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"]    = EMAIL_CONFIG["sender"]
            msg["To"]      = to_addr
            msg.attach(MIMEText(html_body, "html"))
            with smtplib.SMTP(EMAIL_CONFIG["smtp_host"],
                              EMAIL_CONFIG["smtp_port"]) as s:
                s.starttls()
                s.login(EMAIL_CONFIG["sender"], EMAIL_CONFIG["password"])
                s.sendmail(EMAIL_CONFIG["sender"], to_addr, msg.as_string())
            safe_query(
                "INSERT INTO alert_log(student_id,alert_type,message,status) "
                "VALUES(%s,'email',%s,'sent')",
                (to_addr, subject), commit=True)
        except Exception as e:
            print(f"[EMAIL] {e}")
    threading.Thread(target=_worker, daemon=True).start()


def _send_whatsapp(phone: str, message: str):
    def _worker():
        try:
            import pywhatkit as pwk
            now = datetime.now()
            pwk.sendwhatmsg(f"+91{phone}", message,
                            now.hour, now.minute + 1,
                            wait_time=20, tab_close=True)
            safe_query(
                "INSERT INTO alert_log(student_id,alert_type,message,status) "
                "VALUES(%s,'whatsapp',%s,'sent')",
                (phone, message), commit=True)
        except Exception as e:
            print(f"[WHATSAPP] {e}")
    threading.Thread(target=_worker, daemon=True).start()


# ── Email template ────────────────────────────────────────────

def _low_att_email(student_name, student_id, subject_name, percentage):
    return f"""
    <html><body style="font-family:Arial;background:#f4f4f4;padding:20px;">
      <div style="max-width:600px;margin:auto;background:white;border-radius:12px;
                  overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,.1);">
        <div style="background:#6366f1;padding:30px;text-align:center;">
          <h1 style="color:white;margin:0;">⚠️ Attendance Alert</h1>
          <p style="color:#c7d2fe;margin:5px 0 0;">{COLLEGE}</p>
        </div>
        <div style="padding:30px;">
          <p>Dear Parent / Guardian,</p>
          <p>Automated alert from <b>SmartAttend</b>:</p>
          <table style="width:100%;border-collapse:collapse;margin:20px 0;">
            <tr style="background:#f0f0ff;"><td style="padding:10px;border:1px solid #ddd;"><b>Student</b></td><td style="padding:10px;border:1px solid #ddd;">{student_name}</td></tr>
            <tr><td style="padding:10px;border:1px solid #ddd;"><b>ID</b></td><td style="padding:10px;border:1px solid #ddd;">{student_id}</td></tr>
            <tr style="background:#f0f0ff;"><td style="padding:10px;border:1px solid #ddd;"><b>Subject</b></td><td style="padding:10px;border:1px solid #ddd;">{subject_name}</td></tr>
            <tr><td style="padding:10px;border:1px solid #ddd;"><b>Attendance</b></td>
                <td style="padding:10px;border:1px solid #ddd;color:#ef4444;">
                  <b>{percentage:.1f}%</b> (Min required: {ATTENDANCE_THRESHOLD}%)
                </td></tr>
          </table>
          <div style="background:#fef2f2;border-left:4px solid #ef4444;padding:15px;border-radius:4px;">
            <p style="margin:0;color:#991b1b;">⚠️ Immediate attendance improvement required.</p>
          </div>
          <p style="color:#64748b;font-size:13px;margin-top:20px;">
            Automated message from SmartAttend. Do not reply.
          </p>
        </div>
      </div>
    </body></html>"""


# ── Public API ────────────────────────────────────────────────

def check_and_send_alerts(student_id: str, subject_id: int, subject_name: str):
    """
    Calculate attendance % for a student in a subject.
    Fire email + WhatsApp if below ATTENDANCE_THRESHOLD.
    Called (in background thread) from cctv_engine and qr_attendance.
    """
    row = safe_query(
        """SELECT s.name, s.email, s.parent_email, s.parent_phone,
                  COUNT(*) AS total,
                  SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END) AS present
           FROM   attendance a
           JOIN   students   s ON s.student_id = a.student_id
           WHERE  a.student_id=%s AND a.subject_id=%s
           GROUP  BY s.name, s.email, s.parent_email, s.parent_phone""",
        (student_id, subject_id), fetchone=True)

    if not row or not row[4]:
        return

    name, email, p_email, p_phone, total, present = row
    pct = (present / total) * 100

    if pct < ATTENDANCE_THRESHOLD:
        html   = _low_att_email(name, student_id, subject_name, pct)
        target = p_email or email
        if target:
            _send_email(target,
                        f"⚠️ Low Attendance – {name} – {subject_name}",
                        html)
        if p_phone:
            msg = (f"ALERT: {name}'s attendance in {subject_name} is "
                   f"{pct:.1f}% (below {ATTENDANCE_THRESHOLD}%). "
                   f"Please ensure regular attendance. – {COLLEGE}")
            _send_whatsapp(p_phone, msg)
