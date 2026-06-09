"""
reports.py – SmartAttend v2.0
PDF report generation – uses DB if available, falls back to CSV.
Fixes req 3: report actually includes student data from either source.
"""

import os, csv
from datetime import datetime, date

from config import COLLEGE, DEPT, REPORTS_DIR, safe_query, ATTENDANCE_CSV

try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False
    print("[REPORTS] Install: pip install fpdf2")

from timetable import TEACHERS


class _Report(FPDF if FPDF_AVAILABLE else object):

    def __init__(self, subject_name, report_date, teacher):
        if not FPDF_AVAILABLE: return
        super().__init__()
        self.subject_name = subject_name
        self.report_date  = report_date
        self.teacher      = teacher
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        self.set_font("Helvetica","B",16)
        self.set_fill_color(99,102,241); self.set_text_color(255,255,255)
        self.cell(0,12,COLLEGE,align="C",fill=True,new_x="LMARGIN",new_y="NEXT")
        self.set_font("Helvetica","",11)
        self.set_fill_color(224,231,255); self.set_text_color(55,65,81)
        self.cell(0,8,DEPT,align="C",fill=True,new_x="LMARGIN",new_y="NEXT")
        self.ln(4)
        self.set_font("Helvetica","B",13); self.set_text_color(30,30,30)
        self.cell(0,8,"ATTENDANCE REPORT",align="C",new_x="LMARGIN",new_y="NEXT")
        self.ln(2)
        self.set_font("Helvetica","",10); self.set_text_color(80,80,80)
        self.cell(65,6,f"Subject : {self.subject_name}")
        self.cell(65,6,f"Date    : {self.report_date}")
        self.cell(0, 6,f"Teacher : {self.teacher}",new_x="LMARGIN",new_y="NEXT")
        self.cell(0, 6,f"Generated : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                  new_x="LMARGIN",new_y="NEXT")
        self.ln(4)
        self.set_draw_color(99,102,241); self.set_line_width(0.5)
        self.line(self.l_margin,self.get_y(),self.w-self.r_margin,self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-20); self.set_font("Helvetica","I",8)
        self.set_text_color(150,150,150)
        self.cell(0,5,f"SmartAttend v2.0  |  Page {self.page_no()}",
                  align="C",new_x="LMARGIN",new_y="NEXT")
        self.cell(0,5,"Authorised Signature: ___________________________",align="R")

    def add_table(self, rows, stats):
        # Stats row
        self.set_font("Helvetica","B",10)
        self.set_fill_color(240,245,255); self.set_text_color(30,30,30)
        for label,val in stats.items():
            self.cell(55,7,f"{label}: {val}",fill=True)
        self.ln(10)
        # Header
        headers = ["#","Roll","Name","Status","Time","Lecture"]
        widths  = [12, 28,    80,    25,      28,    27]
        self.set_font("Helvetica","B",9)
        self.set_fill_color(99,102,241); self.set_text_color(255,255,255)
        for h,w in zip(headers,widths):
            self.cell(w,8,h,border=1,fill=True,align="C")
        self.ln()
        # Rows
        self.set_font("Helvetica","",8)
        for idx,(roll,name,status,time_in,lecture) in enumerate(rows,1):
            color={"Present":(240,255,244),"Absent":(255,240,240),
                   "Late":(255,251,235)}.get(status,(255,255,255))
            self.set_fill_color(*color); self.set_text_color(30,30,30)
            vals=[str(idx),str(roll or ""),str(name or ""),
                  str(status or ""),str(time_in or "—"),str(lecture or "")]
            for v,w in zip(vals,widths):
                self.cell(w,7,v[:30],border=1,fill=True,
                          align="C" if w<50 else "L")
            self.ln()


def _csv_rows_for_report(report_date_str: str):
    """Read CSV and return rows matching the date."""
    rows = []
    if not os.path.exists(ATTENDANCE_CSV):
        return rows
    with open(ATTENDANCE_CSV,"r",newline="",encoding="utf-8") as f:
        for line in csv.reader(f):
            if len(line) < 7: continue
            if line[0].strip().lower() in ("id","student_id","ae"): continue
            if line[5].strip() == report_date_str:
                rows.append({
                    "roll":    line[1].strip(),
                    "name":    line[2].strip(),
                    "status":  line[6].strip(),
                    "time_in": line[4].strip(),
                    "lecture": line[7].strip() if len(line)>7 else "",
                })
    return rows


def generate_report(subject_id: int = 1, report_date: str = None) -> str | None:
    """Generate PDF for a subject. Falls back to CSV if DB unavailable."""
    if not FPDF_AVAILABLE: return None
    if report_date is None:
        report_date = date.today().strftime("%d/%m/%Y")

    # Try DB first
    sub = safe_query("SELECT subject_name,teacher FROM subjects WHERE id=%s",
                     (subject_id,), fetchone=True)
    subject_name = sub[0] if sub else "General"
    teacher      = sub[1] if sub else TEACHERS.get("OS","Faculty")

    db_rows = safe_query(
        """SELECT s.roll_no,s.name,a.status,a.time_in,a.subject_name
           FROM   attendance a
           JOIN   students   s ON s.student_id=a.student_id
           WHERE  a.subject_id=%s
             AND  DATE_FORMAT(a.date,'%%d/%%m/%%Y')=%s
           ORDER  BY s.roll_no""",
        (subject_id, report_date), fetchall=True)

    if db_rows:
        rows_fmt = [(r[0],r[1],r[2],str(r[3] or "—"),r[4] or subject_name)
                    for r in db_rows]
    else:
        # CSV fallback
        # Normalise date format: accept dd/mm/YYYY or dd-mm-YYYY
        date_csv = report_date.replace("/","-")
        csv_raw  = _csv_rows_for_report(date_csv)
        if not csv_raw:
            # Try the other separator
            date_csv2 = report_date.replace("-","/")
            csv_raw   = _csv_rows_for_report(date_csv2)
        rows_fmt = [(r["roll"],r["name"],r["status"],r["time_in"],r["lecture"])
                    for r in csv_raw]

    total   = len(rows_fmt)
    present = sum(1 for r in rows_fmt if r[2] in ("Present","Late"))
    absent  = total - present
    pct     = f"{(present/total*100):.1f}%" if total else "N/A"
    stats   = {"Total":total,"Present":present,"Absent":absent,"Rate":pct}

    pdf = _Report(subject_name, report_date, teacher)
    pdf.add_page()
    pdf.add_table(rows_fmt, stats)

    fname = (f"Attendance_{subject_name.replace(' ','_')}"
             f"_{report_date.replace('/','_').replace('-','_')}.pdf")
    fpath = os.path.join(REPORTS_DIR, fname)
    pdf.output(fpath)
    return fpath


def generate_report_with_fallback() -> str | None:
    """
    Generate a report with all available data regardless of DB state.
    Called from dashboard._generate_report().
    """
    if not FPDF_AVAILABLE: return None

    today_str = date.today().strftime("%d/%m/%Y")

    # If DB has subjects, use subject_id=1; otherwise CSV-only report
    sub = safe_query("SELECT id,subject_name,teacher FROM subjects LIMIT 1",
                     fetchone=True)
    if sub:
        return generate_report(sub[0], today_str)

    # Pure CSV report
    date_csv = today_str.replace("/","-")
    csv_raw  = _csv_rows_for_report(date_csv)
    if not csv_raw:
        csv_raw = _csv_rows_for_report(today_str)
    if not csv_raw:
        # Try all dates (not just today)
        all_rows = []
        if os.path.exists(ATTENDANCE_CSV):
            with open(ATTENDANCE_CSV,"r",newline="",encoding="utf-8") as f:
                for line in csv.reader(f):
                    if len(line)<7 or line[0].strip().lower() in ("id","student_id"): continue
                    all_rows.append({
                        "roll":    line[1].strip(),
                        "name":    line[2].strip(),
                        "status":  line[6].strip(),
                        "time_in": line[4].strip(),
                        "lecture": line[7].strip() if len(line)>7 else "",
                    })
        csv_raw = all_rows

    if not csv_raw: return None

    rows_fmt = [(r["roll"],r["name"],r["status"],r["time_in"],r["lecture"])
                for r in csv_raw]
    total   = len(rows_fmt)
    present = sum(1 for r in rows_fmt if r[2] in ("Present","Late"))
    absent  = total - present
    pct     = f"{(present/total*100):.1f}%" if total else "N/A"
    stats   = {"Total":total,"Present":present,"Absent":absent,"Rate":pct}

    pdf = _Report("All Subjects", today_str, "—")
    pdf.add_page()
    pdf.add_table(rows_fmt, stats)

    fname = f"Attendance_Report_{today_str.replace('/','_').replace('-','_')}.pdf"
    fpath = os.path.join(REPORTS_DIR, fname)
    pdf.output(fpath)
    return fpath
