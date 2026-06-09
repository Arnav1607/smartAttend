"""
excel_reports.py – SmartAttend v2.0
Generates subject-wise Excel attendance reports in college register format.

Features:
  • Reads from BOTH attendance.csv AND MySQL DB (whichever has data)
  • Shows lecture start/end times from timetable
  • All totals are live COUNTIF formulas (auto-update when you edit P/L)
  • Exports a companion SQL INSERT file so data can be loaded into DB
  • Works even when DB is offline (pure CSV fallback)

Usage (standalone):
    python excel_reports.py

Called from dashboard.py ExcelReportWindow
"""

import os, csv, re
from datetime import datetime, date, timedelta
from collections import defaultdict

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    OPENPYXL_OK = True
except ImportError:
    OPENPYXL_OK = False
    print("[EXCEL] Install: pip install openpyxl")

try:
    from config import safe_query, COLLEGE, DEPT, REPORTS_DIR, ATTENDANCE_CSV
except ImportError:
    safe_query    = lambda *a, **k: None
    COLLEGE       = "SMT. Indira Gandhi College of Engineering"
    DEPT          = "Department of IOT and Cyber Security"
    REPORTS_DIR   = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
    ATTENDANCE_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.csv")

try:
    from timetable import TEACHERS, TIMETABLE_IOT, BRANCH_TIMETABLES, DEFAULT_BRANCH
except ImportError:
    TEACHERS = {
        "OS":"Dr. Sharma","DBMS":"Prof. Mehta","MDM":"Dr. Kulkarni",
        "CT":"Prof. Joshi","DT":"Dr. Patil","OE":"Dr. Rao","BMD":"Prof. Nair",
    }
    TIMETABLE_IOT      = {}
    BRANCH_TIMETABLES  = {"IOT": TIMETABLE_IOT}
    DEFAULT_BRANCH     = "IOT"

os.makedirs(REPORTS_DIR, exist_ok=True)


# ── Subject time map from timetable ──────────────────────────
def _build_time_map(branch="IOT"):
    tt = BRANCH_TIMETABLES.get(branch, TIMETABLE_IOT)
    time_map = {}
    for day_slots in tt.values():
        for entry in day_slots:
            subj, start, end = entry[0], entry[1], entry[2]
            if subj not in time_map:
                time_map[subj] = (start, end)
    return time_map


# ═══════════════════════════════════════════════════════════════
#  DATA LOADING
# ═══════════════════════════════════════════════════════════════

def _normalise_date(s):
    s = str(s).strip()
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%y"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def _clean_subject(sub):
    if not sub:
        return ""

    sub = sub.strip().upper()

    if "OS" in sub:
        return "OS"
    elif "DBMS" in sub:
        return "DBMS"
    elif "MDM" in sub:
        return "MDM"
    elif "CT" in sub:
        return "CT"
    elif "DT" in sub:
        return "DT"
    elif "OE" in sub:
        return "OE"
    elif "BMD" in sub:
        return "BMD"

    return sub


def load_attendance_csv(dept_filter=None):
    rows = []
    if not os.path.exists(ATTENDANCE_CSV):
        return rows
    with open(ATTENDANCE_CSV, "r", encoding="utf-8", errors="replace", newline="") as f:
        for line in csv.reader(f):
            if not line or len(line) < 7:
                continue
            if line[0].strip().lower() in ("id", "student_id", "ae", ""):
                continue

            sid  = line[0].strip()
            roll = line[1].strip()
            name = line[2].strip()
            dept = line[3].strip()

            # Detect shifted format (col4 is subject name, not time)
            if len(line) >= 8 and not re.match(r"^\d{2}:\d{2}", line[4]):
                subj_raw = line[4].strip()
                time_str = line[5].strip() if len(line) > 5 else ""
                date_str = line[6].strip() if len(line) > 6 else ""
                status   = line[7].strip() if len(line) > 7 else "Present"
            else:
                time_str = line[4].strip()
                date_str = line[5].strip()
                status   = line[6].strip()
                subj_raw = line[7].strip() if len(line) > 7 else ""

            d = _normalise_date(date_str)
            if d is None:
                continue

            subject = _clean_subject(subj_raw)
            status  = status.strip().capitalize()
            if status not in ("Present", "Absent", "Late"):
                status = "Present"

            if dept_filter and dept_filter != "ALL":
                if dept.upper() != dept_filter.upper():
                    continue

            rows.append({
                "student_id": sid, "roll": roll, "name": name, "dept": dept,
                "time_in": time_str, "date": d, "status": status, "subject": subject,
            })
    return rows


def load_attendance_db(dept_filter=None):
    params = []
    sql = ("SELECT a.student_id, s.roll_no, s.name, s.department, "
           "a.time_in, a.date, a.status, a.subject_name "
           "FROM attendance a LEFT JOIN students s ON s.student_id=a.student_id ")
    if dept_filter and dept_filter != "ALL":
        sql += "WHERE s.department=%s "
        params.append(dept_filter)
    sql += "ORDER BY a.date, a.student_id"
    db_rows = safe_query(sql, params, fetchall=True)
    if not db_rows:
        return []
    result = []
    for r in db_rows:
        d = r[5]
        if isinstance(d, str):
            d = _normalise_date(d)
        if d is None:
            continue
        result.append({
            "student_id": str(r[0]), "roll": str(r[1] or ""),
            "name": str(r[2] or ""), "dept": str(r[3] or ""),
            "time_in": str(r[4] or ""), "date": d,
            "status": str(r[6] or "Present"),
            "subject": _clean_subject(str(r[7] or "")),
        })
    return result


def merge_attendance(dept_filter=None):
    seen = {}
    for r in load_attendance_db(dept_filter) + load_attendance_csv(dept_filter):
        r["subject"] = _clean_subject(r.get("subject", ""))
        r["dept"] = r.get("dept", "").strip().upper()
        key = (r["student_id"], r["date"], r["subject"])
        if key not in seen:
            seen[key] = r
    return list(seen.values())


def get_students_for_dept(dept, fallback_rows):
    params = (dept,) if dept and dept != "ALL" else ()
    sql = ("SELECT student_id, name, roll_no FROM students "
           + ("WHERE department=%s " if params else "")
           + "ORDER BY CAST(roll_no AS UNSIGNED), roll_no")
    db = safe_query(sql, params, fetchall=True) or []
    if db:
        return [{"student_id": str(r[0]), "name": str(r[1] or ""), "roll": str(r[2] or "")}
                for r in db]
    seen = {}
    for r in fallback_rows:
        sid = r["student_id"]
        if sid not in seen:
            seen[sid] = {"student_id": sid, "name": r["name"], "roll": r["roll"]}
    def sk(s):
        try:    return (0, int(s["roll"]))
        except: return (1, s["roll"])
    return sorted(seen.values(), key=sk)


# ═══════════════════════════════════════════════════════════════
#  STYLE HELPERS
# ═══════════════════════════════════════════════════════════════

def _S(c="CBD5E1"):
    return Side(border_style="thin", color=c)

def _border(c="CBD5E1"):
    s = _S(c)
    return Border(left=s, right=s, top=s, bottom=s)

def _fill(c):
    return PatternFill("solid", fgColor=c)

def _ctr():
    return Alignment(horizontal="center", vertical="center", wrap_text=True)

def _lft():
    return Alignment(horizontal="left", vertical="center")


# ═══════════════════════════════════════════════════════════════
#  EXCEL GENERATION
# ═══════════════════════════════════════════════════════════════

def generate_subject_excel(subject_name, department=None, semester="SEM IV", branch="IOT"):
    """
    Generate one Excel file for a subject.
    All Total columns use COUNTIF formulas – they update automatically when you edit marks.
    Returns file path or None.
    """
    if not OPENPYXL_OK:
        print("[EXCEL] openpyxl not installed. Run: pip install openpyxl")
        return None

    dept = department or DEFAULT_BRANCH

    # Load and filter data
    all_rows  = merge_attendance(dept if dept != "ALL" else None)
    subj_rows = [
        r for r in all_rows
        if _clean_subject(r["subject"]) == _clean_subject(subject_name)
]

    if not subj_rows:
        return None

    # Time info
    time_map           = _build_time_map(branch)
    start_time, end_time = time_map.get(subject_name, ("—", "—"))
    teacher = TEACHERS.get(subject_name, "")
    if not teacher:
        row = safe_query("SELECT teacher FROM subjects WHERE subject_name=%s LIMIT 1",
                         (subject_name,), fetchone=True)
        if row:
            teacher = row[0] or ""

    # Lecture dates
    lec_dates = sorted(set(r["date"] for r in subj_rows))

    # Attendance map
    att_map = defaultdict(dict)
    for r in subj_rows:
        sid = r["student_id"]
        d   = r["date"]
        cur = att_map[sid].get(d, "")
        if r["status"] == "Present":
            att_map[sid][d] = "Present"
        elif r["status"] == "Late" and cur != "Present":
            att_map[sid][d] = "Late"
        elif not cur:
            att_map[sid][d] = r["status"]

    # Student list
    students = get_students_for_dept(dept, subj_rows)
    if not students:
        seen = {}
        for r in subj_rows:
            if r["student_id"] not in seen:
                seen[r["student_id"]] = {"student_id": r["student_id"],
                                          "name": r["name"], "roll": r["roll"]}
        students = sorted(seen.values(),
                          key=lambda s: (int(s["roll"]) if s["roll"].isdigit() else 0))

    n_lec = len(lec_dates)
    n_stu = len(students)
    FIXED = 7   # RN, Name, ID, TotalP, TotalL, TotalAbsent, Att%
    TC    = FIXED + n_lec

    wb = Workbook()
    ws = wb.active
    ws.title = subject_name[:31]

    # ── Title rows ────────────────────────────────────────────
    ws.merge_cells(f"A1:{get_column_letter(TC)}1")
    c = ws["A1"]; c.value = COLLEGE
    c.font = Font(name="Arial", size=13, bold=True, color="FFFFFF")
    c.fill = _fill("312E81"); c.alignment = _ctr()
    ws.row_dimensions[1].height = 22

    ws.merge_cells(f"A2:{get_column_letter(TC)}2")
    c = ws["A2"]; c.value = DEPT
    c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    c.fill = _fill("4338CA"); c.alignment = _ctr()
    ws.row_dimensions[2].height = 15

    ws.merge_cells(f"A3:{get_column_letter(TC)}3")
    c = ws["A3"]; c.value = "ATTENDANCE REPORT – AY 2025-26"
    c.font = Font(name="Arial", size=11, bold=True, color="1E3A5F")
    c.fill = _fill("E0E7FF"); c.alignment = _ctr()
    ws.row_dimensions[3].height = 15

    # ── Rows 4-11: meta + lecture header rows ─────────────────
    # Row 4: Lecture numbers
    ws.cell(4, 1, "Lecture Number >").font = Font(name="Arial", size=9, bold=True, color="475569")
    ws.row_dimensions[4].height = 14
    for li, _ in enumerate(lec_dates):
        col = FIXED + 1 + li
        c   = ws.cell(4, col, li + 1)
        c.font = Font(name="Arial", size=8, bold=True, color="FFFFFF")
        c.fill = _fill("4F46E5"); c.alignment = _ctr(); c.border = _border()

    # Row 5: Dates
    ws.cell(5, 1, "DATE →").font = Font(name="Arial", size=9, bold=True, color="475569")
    ws.row_dimensions[5].height = 20
    for li, d in enumerate(lec_dates):
        col = FIXED + 1 + li
        c   = ws.cell(5, col, d.strftime("%d-%m-%y"))
        c.font = Font(name="Arial", size=7, bold=True, color="1E3A5F")
        c.fill = _fill("C7D2FE"); c.alignment = _ctr(); c.border = _border()

    # Row 6: Start times
    ws.cell(6, 1, "START TIME →").font = Font(name="Arial", size=9, bold=True, color="065F46")
    ws.row_dimensions[6].height = 16
    for li in range(n_lec):
        col = FIXED + 1 + li
        c   = ws.cell(6, col, start_time)
        c.font = Font(name="Arial", size=7, color="065F46")
        c.fill = _fill("DCFCE7"); c.alignment = _ctr(); c.border = _border()

    # Row 7: End times
    ws.cell(7, 1, "END TIME →").font = Font(name="Arial", size=9, bold=True, color="92400E")
    ws.row_dimensions[7].height = 16
    for li in range(n_lec):
        col = FIXED + 1 + li
        c   = ws.cell(7, col, end_time)
        c.font = Font(name="Arial", size=7, color="92400E")
        c.fill = _fill("FEF3C7"); c.alignment = _ctr(); c.border = _border()

    # Rows 8-11: meta info
    for r, (k, v) in enumerate([
        ("Subject:",        f"{subject_name}"),
        ("Department:",     dept),
        ("SEM:",            semester),
        ("Teacher (TH/PR):", teacher),
    ], start=8):
        ws.cell(r, 1, k).font = Font(name="Arial", size=9, bold=True, color="475569")
        ws.cell(r, 2, v).font = Font(name="Arial", size=9, color="1E293B")
        ws.row_dimensions[r].height = 14

    # ── Row 12: Column header row ─────────────────────────────
    HDR_ROW = 12
    ws.row_dimensions[HDR_ROW].height = 36
    for ci, lbl in enumerate(["RN","STUDENT NAME","Student ID",
                               "Total\nPresent","Total\nLate",
                               "Total\nAbsent","Att %"], 1):
        c = ws.cell(HDR_ROW, ci, lbl)
        c.font = Font(name="Arial", size=9, bold=True, color="FFFFFF")
        c.fill = _fill("4F46E5"); c.alignment = _ctr(); c.border = _border()
    for li in range(n_lec):
        col = FIXED + 1 + li
        c   = ws.cell(HDR_ROW, col, "")
        c.fill = _fill("6366F1"); c.border = _border()

    # ── Data rows ─────────────────────────────────────────────
    DR = HDR_ROW + 1
    for si, stu in enumerate(students):
        row   = DR + si
        ws.row_dimensions[row].height = 18
        sid   = stu["student_id"]
        roll  = stu["roll"] or str(si + 1)
        name  = stu["name"]
        s_att = att_map.get(sid, {})

        rbg = "FFFFFF" if si % 2 == 0 else "F8FAFC"

        # Lecture marks
        for li, d in enumerate(lec_dates):
            col    = FIXED + 1 + li
            status = s_att.get(d, "")
            if status == "Present":
                mark, cbg, fc = "P", "D1FAE5", "065F46"
            elif status == "Late":
                mark, cbg, fc = "L", "FEF3C7", "92400E"
            else:
                mark, cbg, fc = "", rbg, "CBD5E1"
            c = ws.cell(row, col, mark)
            c.font = Font(name="Arial", size=9, bold=bool(mark), color=fc)
            c.fill = _fill(cbg); c.alignment = _ctr(); c.border = _border()

        # COUNTIF formula columns – auto-update when P/L changes
        fc1 = get_column_letter(FIXED + 1)
        fcN = get_column_letter(FIXED + n_lec)
        rng = f"{fc1}{row}:{fcN}{row}"

        total_p_f   = f'=COUNTIF({rng},"P")'
        total_l_f   = f'=COUNTIF({rng},"L")'
        total_abs_f = f"={n_lec}-D{row}-E{row}"
        pct_f       = f'=IF({n_lec}=0,"N/A",TEXT((D{row}+E{row})/{n_lec},"0.0%"))'

        # Check for low attendance (for row colouring)
        rp  = sum(1 for v in s_att.values() if v == "Present")
        rl  = sum(1 for v in s_att.values() if v == "Late")
        pct = (rp + rl) / n_lec * 100 if n_lec else 100
        low = pct < 75 and (rp + rl) > 0

        for ci, val in enumerate([roll, name, sid,
                                   total_p_f, total_l_f, total_abs_f, pct_f], 1):
            c = ws.cell(row, ci, val)
            c.fill      = _fill("FEE2E2" if low else rbg)
            c.alignment = _ctr() if ci != 2 else _lft()
            c.border    = _border()
            if ci == 1:
                c.font = Font(name="Arial", size=9, color="1E293B")
            elif ci == 2:
                c.font = Font(name="Arial", size=9, bold=True,
                              color="991B1B" if low else "1E293B")
            elif ci == 3:
                c.font = Font(name="Arial", size=8, color="475569")
            elif ci == 4:
                c.font = Font(name="Arial", size=9, bold=True, color="065F46")
            elif ci == 5:
                c.font = Font(name="Arial", size=9, bold=True, color="92400E")
            elif ci == 6:
                c.font = Font(name="Arial", size=9, bold=True, color="991B1B")
            elif ci == 7:
                c.font = Font(name="Arial", size=9, bold=True,
                              color="991B1B" if low else "065F46")

    # ── Summary rows ──────────────────────────────────────────
    SR = DR + n_stu
    ws.row_dimensions[SR].height = 20
    ws.cell(SR, 2, "Total 'P' Present per Lecture ↓")
    for ci in range(1, FIXED + 1):
        c = ws.cell(SR, ci)
        c.font = Font(name="Arial", size=9, bold=True, color="1E3A5F")
        c.fill = _fill("E0E7FF"); c.alignment = _ctr(); c.border = _border()
    for li in range(n_lec):
        col = FIXED + 1 + li
        cl  = get_column_letter(col)
        c   = ws.cell(SR, col, f'=COUNTIF({cl}{DR}:{cl}{DR+n_stu-1},"P")')
        c.font = Font(name="Arial", size=9, bold=True, color="065F46")
        c.fill = _fill("DCFCE7"); c.alignment = _ctr(); c.border = _border()

    LR = SR + 1
    ws.row_dimensions[LR].height = 18
    ws.cell(LR, 2, "Total 'L' Late per Lecture ↓")
    for ci in range(1, FIXED + 1):
        c = ws.cell(LR, ci)
        c.font = Font(name="Arial", size=8, bold=True, color="92400E")
        c.fill = _fill("FEF3C7"); c.alignment = _ctr(); c.border = _border()
    for li in range(n_lec):
        col = FIXED + 1 + li
        cl  = get_column_letter(col)
        c   = ws.cell(LR, col, f'=COUNTIF({cl}{DR}:{cl}{DR+n_stu-1},"L")')
        c.font = Font(name="Arial", size=8, bold=True, color="92400E")
        c.fill = _fill("FEF3C7"); c.alignment = _ctr(); c.border = _border()

    # ── Legend & note ─────────────────────────────────────────
    leg = LR + 2
    for lc, lt, fc in [
        (1, "LEGEND:",                                  "1E3A5F"),
        (2, "P = Present  (counted in Att%)",           "065F46"),
        (4, "L = Late  (also counted in Att%)",         "92400E"),
        (6, "blank = Absent",                           "991B1B"),
        (8, "Red rows = below 75%",                     "DC2626"),
    ]:
        ws.cell(leg, lc, lt).font = Font(name="Arial", size=8, bold=True, color=fc)

    ws.cell(leg + 1, 1,
            f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}  "
            f"|  Lectures: {n_lec}  |  Students: {n_stu}"
            ).font = Font(name="Arial", size=8, italic=True, color="94A3B8")

    # ── Column widths ─────────────────────────────────────────
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 9
    ws.column_dimensions["E"].width = 7
    ws.column_dimensions["F"].width = 9
    ws.column_dimensions["G"].width = 8
    for li in range(n_lec):
        ws.column_dimensions[get_column_letter(FIXED + 1 + li)].width = 5.5

    ws.freeze_panes = ws.cell(DR, FIXED + 1)

    # ── Save ──────────────────────────────────────────────────
    dept_tag = f"_{dept}" if dept else ""
    fname    = (f"Attendance_{subject_name.replace(' ','_').replace('/','_')}"
                f"{dept_tag}_{date.today().strftime('%d%m%Y')}.xlsx")
    fpath    = os.path.join(REPORTS_DIR, fname)
    wb.save(fpath)
    return fpath


def generate_all_subjects_excel(department=None, semester="SEM IV",
                                 branch="IOT", subjects=None):
    if not OPENPYXL_OK:
        return []
    dept     = department or DEFAULT_BRANCH
    all_rows = merge_attendance(dept if dept != "ALL" else None)

    if subjects is None:
        detected = sorted(set(r["subject"] for r in all_rows if r["subject"].strip()))
        if not detected:
            try:
                from timetable import SUBJECTS
                detected = SUBJECTS
            except ImportError:
                detected = list(TEACHERS.keys())
        subjects = detected

    paths = []
    for subj in subjects:
        path = generate_subject_excel(subj, dept, semester, branch)
        if path:
            paths.append(path)
    return paths


# ═══════════════════════════════════════════════════════════════
#  SQL EXPORT  (read an Excel file → generate SQL inserts)
# ═══════════════════════════════════════════════════════════════

def export_sql_from_excel(xlsx_path):
    """
    Read a generated Excel attendance file and produce .sql INSERT statements.
    Returns path to .sql file or None.
    """
    try:
        from openpyxl import load_workbook
        wb = load_workbook(xlsx_path, data_only=True)
    except Exception as e:
        print(f"[SQL] Cannot open {xlsx_path}: {e}")
        return None

    ws   = wb.active
    rows = list(ws.iter_rows(values_only=True))

    # Find header row ("STUDENT NAME" column)
    hdr_row_idx = None
    for ri, row in enumerate(rows):
        if row and any("STUDENT NAME" in str(v) for v in row if v):
            hdr_row_idx = ri
            break
    if hdr_row_idx is None:
        print(f"[SQL] Cannot find header in {xlsx_path}")
        return None

    FIXED = 7  # RN, Name, ID, TotalP, TotalL, TotalAbs, Att%

    # Get lecture dates from row 5 (index 4)
    lec_dates = []
    if len(rows) > 4:
        date_row = rows[4]  # row 5 = index 4
        for ci in range(FIXED, len(date_row)):
            v = date_row[ci]
            if v:
                d = _normalise_date(str(v))
                lec_dates.append(d)
            else:
                lec_dates.append(None)

    # Get start/end times from rows 6 and 7 (index 5 and 6)
    start_time = "09:30:00"
    end_time   = "10:30:00"
    if len(rows) > 5:
        st = rows[5][FIXED] if rows[5] and len(rows[5]) > FIXED else None
        if st and str(st) not in ("—", "None", ""):
            start_time = str(st) + ":00" if len(str(st)) == 5 else str(st)
    if len(rows) > 6:
        et = rows[6][FIXED] if rows[6] and len(rows[6]) > FIXED else None
        if et and str(et) not in ("—", "None", ""):
            end_time = str(et) + ":00" if len(str(et)) == 5 else str(et)

    # Get meta from rows 8-11 (index 7-10)
    subject_name = ""
    dept         = "IOT"
    teacher      = ""
    semester     = "SEM IV"
    for row in rows[7:12]:
        if not row or not row[0]:
            continue
        key = str(row[0]).strip()
        val = str(row[1]).strip() if row[1] else ""
        if "Subject:" in key:
            subject_name = val.split(" – ")[0].strip() if " – " in val else val
        elif "Department:" in key:
            dept = val
        elif "SEM:" in key:
            semester = val
        elif "Teacher" in key:
            teacher = val

    # Build INSERT values
    insert_values = []
    DR = hdr_row_idx + 1

    for ri in range(DR, len(rows)):
        row = rows[ri]
        if not row or not row[0]:
            continue
        roll = str(row[0] or "").strip()
        name = str(row[1] or "").strip()
        sid  = str(row[2] or "").strip()

        if not name or name.upper().startswith("TOTAL") or name.upper().startswith("LEGEND"):
            break
        if not sid:
            continue

        for li, d in enumerate(lec_dates):
            if d is None:
                continue
            col_idx = FIXED + li
            if col_idx >= len(row):
                break
            mark = str(row[col_idx] or "").strip().upper()
            if mark not in ("P", "L"):
                continue
            status   = "Present" if mark == "P" else "Late"
            esc_name = name.replace("'", "''")
            insert_values.append(
                f"  ('{sid}', '{esc_name}', '{roll}', '{dept}', "
                f"'{subject_name}', '{d.strftime('%Y-%m-%d')}', "
                f"'{start_time}', '{status}', 'excel_import')"
            )

    if not insert_values:
        print(f"[SQL] No P/L marks found in {xlsx_path}")
        return None

    sql_lines = [
        "-- ============================================================",
        f"--  SmartAttend – Attendance INSERT for: {subject_name}",
        f"--  Department: {dept}   Semester: {semester}   Teacher: {teacher}",
        f"--  Generated: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
        "-- ============================================================",
        "",
        "USE smartattend;",
        "",
        "-- Ensure subject record exists",
        f"INSERT IGNORE INTO subjects (subject_code, subject_name, department, semester, teacher)",
        f"  VALUES ('{subject_name}', '{subject_name}', '{dept}', '{semester}', '{teacher}');",
        "",
        "-- Attendance records  (INSERT IGNORE avoids duplicates)",
        "INSERT IGNORE INTO attendance",
        "  (student_id, student_name, roll_no, department,",
        "   subject_name, date, time_in, status, marked_by)",
        "VALUES",
        ",\n".join(insert_values) + ";",
        "",
        "-- Quick verification",
        f"SELECT student_id, student_name, COUNT(*) AS lec_present",
        f"  FROM attendance",
        f"  WHERE subject_name='{subject_name}' AND marked_by='excel_import'",
        f"  GROUP BY student_id, student_name ORDER BY student_id;",
    ]

    sql_path = xlsx_path.replace(".xlsx", "_import.sql")
    with open(sql_path, "w", encoding="utf-8") as f:
        f.write("\n".join(sql_lines))

    return sql_path


def export_sql_from_all_excels(reports_dir=None):
    rdir  = reports_dir or REPORTS_DIR
    paths = []
    for fname in sorted(os.listdir(rdir)):
        if fname.startswith("Attendance_") and fname.endswith(".xlsx"):
            fpath = os.path.join(rdir, fname)
            sql_p = export_sql_from_excel(fpath)
            if sql_p:
                paths.append(sql_p)
    return paths


# ═══════════════════════════════════════════════════════════════
#  STANDALONE  (run directly to test)
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    dept = sys.argv[1] if len(sys.argv) > 1 else "IOT"
    print(f"\nSmartAttend Excel Report Generator")
    print(f"Department : {dept}")
    print(f"Output dir : {REPORTS_DIR}")
    print(f"CSV path   : {ATTENDANCE_CSV}\n")

    all_rows = merge_attendance(dept)

    subj_list = sorted(set(
        _clean_subject(r["subject"])
        for r in all_rows
        if r["subject"]
    ))

    created = []
for s in subj_list:
    print(f"[INFO] Processing {s}...", end=" ", flush=True)
    p = generate_subject_excel(s, dept)

    if p:
        print(f"[SUCCESS] {os.path.basename(p)}")
        created.append(p)

        sql_p = export_sql_from_excel(p)
        if sql_p:
            print(f"    [EXPORT] SQL -> {os.path.basename(sql_p)}")
    else:
        print("[WARNING] No data found")

print(f"\n[DONE] {len(created)} file(s) generated in reports/")
