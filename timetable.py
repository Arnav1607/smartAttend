"""
timetable.py – SmartAttend v2.0
IOT branch timetable (from uploaded image).
Subjects: OS, DBMS, MDM, CT, DT, OE, BMD only.
Saturday support added.
"""

from datetime import datetime, time as dtime, date
from config   import safe_query, LATE_GRACE_MINS

# ── Subject colours ───────────────────────────────────────────
SUBJECT_COLORS = {
    "OS":               "#4f46e5",
    "DBMS":             "#0891b2",
    "MDM":              "#059669",
    "CT":               "#d97706",
    "DT":               "#dc2626",
    "OE":               "#8b5cf6",
    "BMD":              "#be185d",
    "Mini Project":     "#0f766e",
    "Student Activity": "#92400e",
    "DBMS Lab":         "#0891b2",
    "MDM Lab":          "#059669",
    "OS Lab":           "#4f46e5",
}

# Only IOT subjects (req 3)
SUBJECTS = ["OS", "DBMS", "MDM", "CT", "DT", "OE", "BMD"]

TEACHERS = {
    "OS":               "Prof. Archana khelurkar",
    "DBMS":             "Prof. Smita Wadekar",
    "MDM":              "Prof. Asma Shaik",
    "CT":               "Prof. Mohini Tithe",
    "DT":               "Prof. Aasha kantekar",
    "OE":               "Prof. shaik sir",
    "BMD":              "Prof. Aditi jadhav",
    "Mini Project":     "All Faculty",
    "Student Activity": "—",
    "DBMS Lab":         "Prof. Smita Wadekar",
    "MDM Lab":          "Prof. Asma Shaik",
    "OS Lab":           "Prof. Junaid",
}

# ══════════════════════════════════════════════════════════════
#  IOT BRANCH TIMETABLE  (from uploaded image, with Saturday)
# ══════════════════════════════════════════════════════════════
TIMETABLE_IOT = {
    0: [  # Monday
        ("OS",              "09:30","10:30", TEACHERS["OS"],            "412"),
        ("DBMS",            "10:30","11:30", TEACHERS["DBMS"],          "412"),
        ("CT",              "11:30","12:30", TEACHERS["CT"],            "412"),
        ("OE",              "13:00","14:00", TEACHERS["OE"],            "412"),
        ("OE",              "14:00","15:00", TEACHERS["OE"],            "412"),
        ("MDM Lab",         "15:00","17:00", TEACHERS["MDM Lab"],       "403"),
    ],
    1: [  # Tuesday
        ("DBMS",            "09:30","10:30", TEACHERS["DBMS"],          "412"),
        ("BMD",             "10:30","11:30", TEACHERS["BMD"],           "412"),
        ("CT",              "11:30","12:30", TEACHERS["CT"],            "412"),
        ("DBMS Lab",        "13:00","15:00", TEACHERS["DBMS Lab"],      "406"),
        ("Mini Project",    "15:00","17:00", TEACHERS["Mini Project"],  "407/404"),
    ],
    2: [  # Wednesday
        ("DT",              "09:30","10:30", TEACHERS["DT"],            "412"),
        ("MDM",             "10:30","11:30", TEACHERS["MDM"],           "412"),
        ("CT",              "11:30","12:30", TEACHERS["CT"],            "412"),
        ("DT",              "13:00","15:00", TEACHERS["DT"],            "405"),
        ("OS",              "15:00","16:00", TEACHERS["OS"],            "412"),
        ("Student Activity","16:00","17:00", "—",                       "—"),
    ],
    3: [  # Thursday
        ("BMD",             "09:30","11:30", TEACHERS["BMD"],           "404"),
        ("MDM",             "11:30","12:30", TEACHERS["MDM"],           "412"),
        ("DBMS",            "13:00","14:00", TEACHERS["DBMS"],          "412"),
        ("DT",              "14:00","15:00", TEACHERS["DT"],            "412"),
        ("Mini Project",    "15:00","17:00", TEACHERS["Mini Project"],  "407/404"),
    ],
    4: [  # Friday
        ("OS",              "09:30","10:30", TEACHERS["OS"],            "412"),
        ("BMD",             "10:30","11:30", TEACHERS["BMD"],           "412"),
        ("MDM",             "11:30","12:30", TEACHERS["MDM"],           "412"),
        ("OS Lab",          "13:00","15:00", TEACHERS["OS Lab"],        "407"),
        ("Student Activity","15:00","17:00", "—",                       "—"),
    ],
    5: [  # Saturday
        ("OS",              "09:30","10:30", TEACHERS["OS"],            "412"),
        ("DBMS",            "10:30","11:30", TEACHERS["DBMS"],          "412"),
        ("CT",              "11:30","12:30", TEACHERS["CT"],            "412"),
        ("Mini Project",    "13:00","15:00", TEACHERS["Mini Project"],  "407/404"),
        ("BMD",             "15:00","17:00", TEACHERS["BMD"],           "404"),
    ],
}

TIMETABLE_COMPUTER = {
    0: [("OS","09:00","10:00",TEACHERS["OS"],"A101"),
        ("DBMS","10:00","11:00",TEACHERS["DBMS"],"A102"),
        ("MDM","11:15","12:15",TEACHERS["MDM"],"B201"),
        ("CT","13:00","14:00",TEACHERS["CT"],"B202"),
        ("DT","14:00","15:00",TEACHERS["DT"],"C301")],
    1: [("DBMS","09:00","10:00",TEACHERS["DBMS"],"A102"),
        ("CT","10:00","11:00",TEACHERS["CT"],"B202"),
        ("OE","11:15","12:15",TEACHERS["OE"],"D401"),
        ("OS","13:00","14:00",TEACHERS["OS"],"A101"),
        ("MDM","14:00","15:00",TEACHERS["MDM"],"B201")],
    2: [("DT","09:00","10:00",TEACHERS["DT"],"C301"),
        ("OE","10:00","11:00",TEACHERS["OE"],"D401"),
        ("OS","11:15","12:15",TEACHERS["OS"],"A101"),
        ("DBMS","13:00","14:00",TEACHERS["DBMS"],"A102"),
        ("CT","14:00","15:00",TEACHERS["CT"],"B202")],
    3: [("MDM","09:00","10:00",TEACHERS["MDM"],"B201"),
        ("OS","10:00","11:00",TEACHERS["OS"],"A101"),
        ("DT","11:15","12:15",TEACHERS["DT"],"C301"),
        ("OE","13:00","14:00",TEACHERS["OE"],"D401"),
        ("DBMS","14:00","15:00",TEACHERS["DBMS"],"A102")],
    4: [("CT","09:00","10:00",TEACHERS["CT"],"B202"),
        ("DT","10:00","11:00",TEACHERS["DT"],"C301"),
        ("MDM","11:15","12:15",TEACHERS["MDM"],"B201"),
        ("OE","13:00","14:00",TEACHERS["OE"],"D401"),
        ("OS","14:00","15:00",TEACHERS["OS"],"A101")],
    5: [("DBMS","09:00","10:00",TEACHERS["DBMS"],"A102"),
        ("CT","10:00","11:00",TEACHERS["CT"],"B202"),
        ("OS","11:15","12:15",TEACHERS["OS"],"A101"),
        ("MDM","13:00","14:00",TEACHERS["MDM"],"B201"),
        ("DT","14:00","15:00",TEACHERS["DT"],"C301")],
}

TIMETABLE_AIML = {
    0: [("OS","09:00","10:00",TEACHERS["OS"],"E501"),
        ("CT","10:00","11:00",TEACHERS["CT"],"E502"),
        ("MDM","11:15","12:15",TEACHERS["MDM"],"E503"),
        ("DT","13:00","14:00",TEACHERS["DT"],"E504")],
    1: [("DBMS","09:00","10:00",TEACHERS["DBMS"],"E501"),
        ("OE","10:00","11:00",TEACHERS["OE"],"E502"),
        ("CT","11:15","12:15",TEACHERS["CT"],"E503"),
        ("OS","13:00","14:00",TEACHERS["OS"],"E501")],
    2: [("MDM","09:00","10:00",TEACHERS["MDM"],"E503"),
        ("DT","10:00","11:00",TEACHERS["DT"],"E504"),
        ("DBMS","11:15","12:15",TEACHERS["DBMS"],"E501"),
        ("OE","13:00","14:00",TEACHERS["OE"],"E502")],
    3: [("CT","09:00","10:00",TEACHERS["CT"],"E503"),
        ("OS","10:00","11:00",TEACHERS["OS"],"E501"),
        ("MDM","11:15","12:15",TEACHERS["MDM"],"E503"),
        ("DT","13:00","14:00",TEACHERS["DT"],"E504")],
    4: [("DBMS","09:00","10:00",TEACHERS["DBMS"],"E501"),
        ("CT","10:00","11:00",TEACHERS["CT"],"E503"),
        ("OE","11:15","12:15",TEACHERS["OE"],"E502"),
        ("OS","13:00","14:00",TEACHERS["OS"],"E501")],
    5: [("DT","09:00","10:00",TEACHERS["DT"],"E504"),
        ("MDM","10:00","11:00",TEACHERS["MDM"],"E503"),
        ("CT","11:15","12:15",TEACHERS["CT"],"E503"),
        ("DBMS","13:00","14:00",TEACHERS["DBMS"],"E501"),
        ("OE","14:00","15:00",TEACHERS["OE"],"E502")],
}

TIMETABLE_AIDS = {
    0: [("OS","09:00","10:00",TEACHERS["OS"],"F601"),
        ("DBMS","10:00","11:00",TEACHERS["DBMS"],"F602"),
        ("CT","13:00","14:00",TEACHERS["CT"],"F603")],
    1: [("MDM","09:00","10:00",TEACHERS["MDM"],"F601"),
        ("DT","10:00","11:00",TEACHERS["DT"],"F602"),
        ("OE","13:00","14:00",TEACHERS["OE"],"F603")],
    2: [("CT","09:00","10:00",TEACHERS["CT"],"F603"),
        ("OS","10:00","11:00",TEACHERS["OS"],"F601"),
        ("DBMS","13:00","14:00",TEACHERS["DBMS"],"F602")],
    3: [("DT","09:00","10:00",TEACHERS["DT"],"F602"),
        ("MDM","10:00","11:00",TEACHERS["MDM"],"F601"),
        ("CT","13:00","14:00",TEACHERS["CT"],"F603")],
    4: [("OE","09:00","10:00",TEACHERS["OE"],"F603"),
        ("DBMS","10:00","11:00",TEACHERS["DBMS"],"F602"),
        ("OS","13:00","14:00",TEACHERS["OS"],"F601")],
    5: [("CT","09:00","10:00",TEACHERS["CT"],"F603"),
        ("MDM","10:00","11:00",TEACHERS["MDM"],"F601"),
        ("DT","13:00","14:00",TEACHERS["DT"],"F602"),
        ("OE","14:00","15:00",TEACHERS["OE"],"F603")],
}

TIMETABLE_CIVIL = {
    0: [("CT","09:00","10:00",TEACHERS["CT"],"G701"),
        ("MDM","10:00","11:00",TEACHERS["MDM"],"G702"),
        ("DT","13:00","14:00",TEACHERS["DT"],"G703")],
    1: [("OS","09:00","10:00",TEACHERS["OS"],"G701"),
        ("CT","10:00","11:00",TEACHERS["CT"],"G701"),
        ("OE","13:00","14:00",TEACHERS["OE"],"G703")],
    2: [("DBMS","09:00","10:00",TEACHERS["DBMS"],"G702"),
        ("DT","10:00","11:00",TEACHERS["DT"],"G703"),
        ("MDM","13:00","14:00",TEACHERS["MDM"],"G702")],
    3: [("CT","09:00","10:00",TEACHERS["CT"],"G701"),
        ("OS","10:00","11:00",TEACHERS["OS"],"G701"),
        ("DBMS","13:00","14:00",TEACHERS["DBMS"],"G702")],
    4: [("OE","09:00","10:00",TEACHERS["OE"],"G703"),
        ("MDM","10:00","11:00",TEACHERS["MDM"],"G702"),
        ("CT","13:00","14:00",TEACHERS["CT"],"G701")],
    5: [("DT","09:00","10:00",TEACHERS["DT"],"G703"),
        ("DBMS","10:00","11:00",TEACHERS["DBMS"],"G702"),
        ("OS","13:00","14:00",TEACHERS["OS"],"G701")],
}

BRANCH_TIMETABLES = {
    "IOT":      TIMETABLE_IOT,
    "COMPUTER": TIMETABLE_COMPUTER,
    "AIML":     TIMETABLE_AIML,
    "AIDS":     TIMETABLE_AIDS,
    "CIVIL":    TIMETABLE_CIVIL,
}

DEFAULT_BRANCH = "IOT"


def _t(s: str) -> dtime:
    return datetime.strptime(s[:5], "%H:%M").time()


def get_today_timetable_local(branch: str = DEFAULT_BRANCH):
    tt = BRANCH_TIMETABLES.get(branch, TIMETABLE_IOT)
    return tt.get(date.today().weekday(), [])


def get_current_subject_local(branch: str = DEFAULT_BRANCH) -> dict | None:
    now = datetime.now().time()
    for subj, start, end, teacher, room in get_today_timetable_local(branch):
        if _t(start) <= now <= _t(end):
            return dict(subject_name=subj, teacher=teacher,
                        start_time=start, end_time=end, classroom=room)
    return None


def get_started_subjects_today(branch: str = DEFAULT_BRANCH) -> list[dict]:
    now = datetime.now().time()
    return [
        dict(subject_name=subj, start=start, end=end,
             teacher=teacher, room=room)
        for subj, start, end, teacher, room in get_today_timetable_local(branch)
        if _t(start) <= now
    ]


def get_current_lecture_label(branch: str = DEFAULT_BRANCH) -> str:
    cs = get_current_subject_local(branch)
    if cs:
        return f"{cs['subject_name']} ({cs['start_time']}–{cs['end_time']})"
    return ""


def get_current_subject(department: str = None) -> dict | None:
    now    = datetime.now()
    day    = now.strftime("%A")
    t      = now.time()
    sql    = ("SELECT id,subject_code,subject_name,teacher,"
              "start_time,end_time,classroom,department "
              "FROM subjects WHERE day_of_week=%s "
              "AND start_time<=%s AND end_time>%s")
    params = [day, t, t]
    if department:
        sql += " AND department=%s"; params.append(department)
    sql   += " ORDER BY start_time LIMIT 1"
    row    = safe_query(sql, params, fetchone=True)
    if row:
        return dict(id=row[0], subject_code=row[1], subject_name=row[2],
                    teacher=row[3], start_time=row[4], end_time=row[5],
                    classroom=row[6], department=row[7])
    return get_current_subject_local()


def get_attendance_status(subject: dict) -> str:
    now   = datetime.now().time()
    start = subject.get("start_time")
    if start is None: return "Present"
    if hasattr(start, "seconds"):
        h, rem = divmod(start.seconds, 3600); m, _ = divmod(rem, 60)
        start  = dtime(h, m)
    elif isinstance(start, str):
        start  = _t(start)
    start_mins = start.hour*60 + start.minute
    now_mins   = now.hour*60   + now.minute
    return "Late" if (now_mins - start_mins) > LATE_GRACE_MINS else "Present"


def get_all_subjects() -> list:
    # Only IOT subjects (req 3) when DB not available
    db = safe_query(
        "SELECT id,subject_code,subject_name,department,teacher "
        "FROM subjects WHERE subject_code IN ('OS','DBMS','MDM','CT','DT','OE','BMD') "
        "ORDER BY subject_name", fetchall=True)
    return db or []


def get_today_timetable(department: str = None) -> list:
    day    = datetime.now().strftime("%A")
    sql    = ("SELECT subject_code,subject_name,teacher,"
              "start_time,end_time,classroom "
              "FROM subjects WHERE day_of_week=%s "
              "AND subject_code IN ('OS','DBMS','MDM','CT','DT','OE','BMD')")
    params = [day]
    if department:
        sql += " AND department=%s"; params.append(department)
    sql   += " ORDER BY start_time"
    rows   = safe_query(sql, params, fetchall=True)
    if rows: return rows
    return get_today_timetable_local(department or DEFAULT_BRANCH)
