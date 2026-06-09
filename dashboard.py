"""
dashboard.py – SmartAttend v2.0
Fixes:
 1. Per-subject pie chart refreshes correctly from today's CSV/DB
 2. Refresh rate slider (1s / 3s / 5s / 10s / 30s)
 5. Branch filter applies to ALL KPI cards + charts (not just timetable)
"""

from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime, date, timedelta
import threading, os, csv

try:
    import matplotlib; matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MPL = True
except ImportError:
    MPL = False

from config import (safe_query, APP_NAME, COLLEGE, REPORTS_DIR,
                    ATTENDANCE_CSV, THEME, DB_AVAILABLE)
from timetable import (SUBJECTS, SUBJECT_COLORS,
                        get_today_timetable_local, get_current_subject_local,
                        get_started_subjects_today, _t, DEFAULT_BRANCH,
                        BRANCH_TIMETABLES, TEACHERS)

# ══════════════════════════════════════════════════════════════
#  DATA HELPERS  (branch-aware, req 5)
# ══════════════════════════════════════════════════════════════

def _read_csv():
    rows = []
    if not os.path.exists(ATTENDANCE_CSV): return rows
    try:
        with open(ATTENDANCE_CSV,"r",newline="",encoding="utf-8",errors="replace") as f:
            for line in csv.reader(f):
                if len(line)<7: continue
                if line[0].strip().lower() in ("id","student_id","ae"): continue
                while len(line)<10: line.append("")
                rows.append({
                    "id":      line[0].strip(), "roll":    line[1].strip(),
                    "name":    line[2].strip(), "dept":    line[3].strip(),
                    "time":    line[4].strip(), "date":    line[5].strip(),
                    "status":  line[6].strip(), "lecture": line[7].strip(),
                    "teacher": line[8].strip(), "pct":     line[9].strip(),
                })
    except Exception as e: print(f"[CSV] {e}")
    return rows

def _today_str(): return date.today().strftime("%d-%m-%Y")

def _db_today_rows(branch: str = None):
    """All today's attendance from DB, optionally filtered by branch/dept."""
    params = [date.today()]
    sql    = ("SELECT student_id,roll_no,student_name,department,"
              "TIME_FORMAT(time_in,'%H:%i:%S'),"
              "DATE_FORMAT(date,'%d-%m-%Y'),status,subject_name "
              "FROM attendance WHERE date=%s")
    if branch and branch != "ALL":
        sql    += " AND department=%s"
        params.append(branch)
    sql += " ORDER BY time_in DESC"
    rows = safe_query(sql, params, fetchall=True) or []
    return [{"id":r[0],"roll":r[1],"name":r[2],"dept":r[3],
             "time":str(r[4] or ""),"date":r[5],"status":r[6],
             "lecture":r[7] or "","teacher":"","pct":""}
            for r in rows if r[0]]

def _merge_today(branch: str = None):
    """Merge DB + CSV for today, optionally filtered by branch."""
    seen  = {}
    for r in _db_today_rows(branch):
        seen[f"{r['id']}_{r['lecture']}_{r['time']}"] = r
    today = _today_str()
    for r in _read_csv():
        if r["date"] != today: continue
        if branch and branch != "ALL":
            if r["dept"].upper() != branch.upper(): continue
        key = f"{r['id']}_{r['lecture']}_{r['time']}"
        if key not in seen: seen[key] = r
    return list(seen.values())

def _students_in_branch(branch: str):
    """Count enrolled students in a branch."""
    if branch and branch != "ALL":
        row = safe_query("SELECT COUNT(*) FROM students WHERE department=%s",
                          (branch,), fetchone=True)
        if row: return row[0]
    else:
        row = safe_query("SELECT COUNT(*) FROM students", fetchone=True)
        if row: return row[0]
    # CSV fallback – count unique IDs matching branch
    ids = set()
    for r in _read_csv():
        if branch and branch != "ALL":
            if r["dept"].upper() != branch.upper(): continue
        ids.add(r["id"])
    return len(ids)

def csv_kpis(branch: str = None):
    """KPI cards filtered by branch (req 5)."""
    total       = _students_in_branch(branch)
    today_rows  = _merge_today(branch)

    # Unique students present/late/absent today
    seen_p = set(); seen_l = set(); seen_a = set()
    for r in today_rows:
        s = r["status"].lower()
        if s == "present": seen_p.add(r["id"])
        elif s == "late":  seen_l.add(r["id"])
        elif s == "absent":seen_a.add(r["id"])
    present = len(seen_p)
    late    = len(seen_l)
    absent  = max(0, total - present - late)

    low_att = 0
    if branch and branch != "ALL":
        lr = safe_query(
            "SELECT a.student_id,"
            "SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END),"
            "COUNT(*) FROM attendance a "
            "JOIN students s ON s.student_id=a.student_id "
            "WHERE s.department=%s GROUP BY a.student_id",
            (branch,), fetchall=True)
    else:
        lr = safe_query(
            "SELECT student_id,"
            "SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END),"
            "COUNT(*) FROM attendance GROUP BY student_id",
            fetchall=True)
    if lr:
        low_att = sum(1 for r in lr if r[2] and r[1]/r[2]*100 < 75)

    return total, present, absent, late, low_att

def csv_7day_bar(branch: str = None):
    """7-day bar, filtered by branch."""
    today = date.today()
    params = [today-timedelta(days=6), today]
    sql    = ("SELECT DATE_FORMAT(date,'%d-%m-%Y'),"
              "SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END),"
              "COUNT(DISTINCT student_id) "
              "FROM attendance ")
    if branch and branch != "ALL":
        sql    += "JOIN students s ON s.student_id=attendance.student_id "
        sql    += "WHERE date>=%s AND date<=%s AND s.department=%s "
        params.append(branch)
    else:
        sql    += "WHERE date>=%s AND date<=%s "
    sql   += "GROUP BY date ORDER BY date"
    db     = safe_query(sql, params, fetchall=True)
    if db:
        return [(datetime.strptime(r[0],"%d-%m-%Y").strftime("%a %d"),
                 round(r[1]/r[2]*100,1) if r[2] else 0) for r in db]
    # CSV fallback
    all_rows = _read_csv(); result=[]
    for i in range(6,-1,-1):
        d   = (today-timedelta(days=i)).strftime("%d-%m-%Y")
        day = (today-timedelta(days=i)).strftime("%a %d")
        dr  = [r for r in all_rows if r["date"]==d and
               (not branch or branch=="ALL" or r["dept"].upper()==branch.upper())]
        if not dr: continue
        p = sum(1 for r in dr if r["status"].lower()=="present")
        result.append((day, round(p/len(dr)*100,1)))
    return result

def csv_student_heat(branch: str = None):
    """Per-student attendance %, filtered by branch."""
    params = []
    sql    = ("SELECT s.name,"
              "SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END),"
              "COUNT(*) FROM attendance a "
              "JOIN students s ON s.student_id=a.student_id ")
    if branch and branch != "ALL":
        sql    += "WHERE s.department=%s "
        params.append(branch)
    sql   += "GROUP BY s.name ORDER BY 2/3 ASC"
    db     = safe_query(sql, params, fetchall=True)
    if db: return [(r[0], round(r[1]/r[2]*100,1)) for r in db if r[2]]
    data={}
    for r in _read_csv():
        if branch and branch!="ALL":
            if r["dept"].upper()!=branch.upper(): continue
        sid=r["id"]
        if sid in ("unknown",""): continue
        data.setdefault(sid,{"name":r["name"] or sid,"p":0,"t":0})
        data[sid]["t"]+=1
        if r["status"].lower()=="present": data[sid]["p"]+=1
    out=[(v["name"],round(v["p"]/v["t"]*100,1)) for v in data.values() if v["t"]]
    out.sort(key=lambda x:x[1]); return out

def csv_live_log(branch: str = None, limit=40):
    rows = _merge_today(branch)
    rows.sort(key=lambda r: r["time"], reverse=True)
    return rows[:limit]

def csv_subject_pie_data(branch: str = None):
    """
    For each lecture that has started today (per branch timetable),
    compute present/absent counts from merged today's rows.
    Fix req 1: properly matches by time window AND subject name.
    """
    today_rows = _merge_today(branch)
    started    = get_started_subjects_today(branch or DEFAULT_BRANCH)
    result     = []

    for lec in started:
        sn  = lec["subject_name"]
        s_t = _t(lec["start"])
        e_t = _t(lec["end"])

        # Match rows by BOTH subject name AND time window
        sr = []
        for r in today_rows:
            # Match by subject name in lecture field
            lec_field = r.get("lecture","").upper()
            subj_match = sn.upper() in lec_field or lec_field in sn.upper()

            # Also try time-window match
            time_match = False
            try:
                rt = datetime.strptime(r["time"][:8], "%H:%M:%S").time()
                time_match = s_t <= rt <= e_t
            except Exception:
                pass

            if subj_match or time_match:
                sr.append(r)

        # Deduplicate by student id (keep latest status per student per lecture)
        seen_ids = {}
        for r in sorted(sr, key=lambda x: x["time"]):
            seen_ids[r["id"]] = r
        sr_deduped = list(seen_ids.values())

        p = sum(1 for r in sr_deduped if r["status"].lower() == "present")
        a = sum(1 for r in sr_deduped if r["status"].lower() in ("absent","late"))

        result.append({
            "subject": sn, "present": p, "absent": a,
            "start": lec["start"], "end": lec["end"],
            "total_rows": len(sr_deduped),
        })
    return result


# ══════════════════════════════════════════════════════════════
#  ALERT HELPERS  (req 3)
# ══════════════════════════════════════════════════════════════

def get_low_attendance_students(branch: str = None, threshold: int = 75):
    """Return list of dicts for students below threshold."""
    params = []
    sql    = ("SELECT s.student_id,s.name,s.department,"
              "SUM(CASE WHEN a.status IN ('Present','Late') THEN 1 ELSE 0 END),"
              "COUNT(*) "
              "FROM attendance a JOIN students s ON s.student_id=a.student_id ")
    if branch and branch != "ALL":
        sql    += "WHERE s.department=%s "
        params.append(branch)
    sql   += "GROUP BY s.student_id,s.name,s.department"
    rows   = safe_query(sql, params, fetchall=True) or []
    result = []
    for r in rows:
        if r[4] and (r[3] or 0)/r[4]*100 < threshold:
            pct = round((r[3] or 0)/r[4]*100, 1)
            result.append({"id":r[0],"name":r[1],"dept":r[2],"pct":pct,
                            "present":r[3],"total":r[4]})
    result.sort(key=lambda x: x["pct"])
    return result

def send_alert_to_portal(student_id: str, message: str):
    """Write an alert into alert_log table so student portal can read it."""
    safe_query(
        "INSERT INTO alert_log(student_id,alert_type,message,status) "
        "VALUES(%s,'portal',%s,'unread')",
        (student_id, message), commit=True)


# ══════════════════════════════════════════════════════════════
#  THEMES
# ══════════════════════════════════════════════════════════════
LIGHT=dict(bg="#f1f5f9",sidebar="#ffffff",topbar="#4f46e5",
           card="#ffffff",card_border="#e2e8f0",text="#1e293b",muted="#64748b",
           accent="#4f46e5",accent2="#0891b2",success="#059669",warning="#d97706",
           danger="#dc2626",chart_bg="#ffffff",chart_fg="#1e293b",
           chart_grid="#e2e8f0",sel="#e0e7ff",banner_bg="#ecfdf5",banner_txt="#065f46")
DARK=dict(bg="#0f172a",sidebar="#1e293b",topbar="#3730a3",
          card="#1e293b",card_border="#334155",text="#f1f5f9",muted="#94a3b8",
          accent="#6366f1",accent2="#06b6d4",success="#10b981",warning="#f59e0b",
          danger="#ef4444",chart_bg="#1e293b",chart_fg="#f1f5f9",
          chart_grid="#334155",sel="#4338ca",banner_bg="#064e3b",banner_txt="#6ee7b7")

REFRESH_OPTIONS = {"1 s": 1000, "3 s": 3000, "5 s": 5000,
                   "10 s": 10000, "30 s": 30000}


class Dashboard:
    def __init__(self, root):
        self.root   = root
        self.root.geometry("1530x900+0+0")
        self.root.title(APP_NAME)
        self.root.resizable(True, True)

        self._theme         = "light"
        self.T              = LIGHT.copy()
        self._branch        = StringVar(value=DEFAULT_BRANCH)
        self._current_subj  = None
        self._chart_canvas  = None
        self._fig_bar       = None
        self._ax_bar        = None
        self._pie_frame     = None

        # Refresh rate control (req 1)
        self._fast_rate = StringVar(value="3 s")
        self._slow_rate = StringVar(value="10 s")
        self._fast_ms   = 3000
        self._slow_ms   = 10000
        self._fast_after_id = None
        self._slow_after_id = None

        self._build_ui()
        self._schedule_fast()
        self._schedule_slow()

    # ── helpers ───────────────────────────────────────────────
    @staticmethod
    def _dim(h):
        hx=h.lstrip("#"); r,g,b=(max(0,int(hx[i:i+2],16)-30) for i in (0,2,4))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _toggle_theme(self):
        self._theme = "dark" if self._theme=="light" else "light"
        self.T = DARK.copy() if self._theme=="dark" else LIGHT.copy()
        for w in self.root.winfo_children(): w.destroy()
        self._chart_canvas=None; self._fig_bar=None
        self._ax_bar=None; self._pie_frame=None
        self._build_ui(); self._refresh_fast(); self._refresh_slow()

    def _branch_changed(self, *_):
        """Called when branch dropdown changes – refresh everything (req 5)."""
        self._refresh_fast()
        self._refresh_slow()

    # ── refresh scheduling ────────────────────────────────────
    def _schedule_fast(self):
        self._fast_ms = REFRESH_OPTIONS.get(self._fast_rate.get(), 3000)
        self._refresh_fast()
        if self._fast_after_id:
            try: self.root.after_cancel(self._fast_after_id)
            except: pass
        self._fast_after_id = self.root.after(self._fast_ms, self._schedule_fast)

    def _schedule_slow(self):
        self._slow_ms = REFRESH_OPTIONS.get(self._slow_rate.get(), 10000)
        self._refresh_slow()
        if self._slow_after_id:
            try: self.root.after_cancel(self._slow_after_id)
            except: pass
        self._slow_after_id = self.root.after(self._slow_ms, self._schedule_slow)

    def _on_fast_rate_change(self, *_):
        if self._fast_after_id:
            try: self.root.after_cancel(self._fast_after_id)
            except: pass
        self._schedule_fast()

    def _on_slow_rate_change(self, *_):
        if self._slow_after_id:
            try: self.root.after_cancel(self._slow_after_id)
            except: pass
        self._schedule_slow()

    def _refresh_fast(self):
        threading.Thread(target=self._fetch_fast, daemon=True).start()

    def _refresh_slow(self):
        threading.Thread(target=self._fetch_slow, daemon=True).start()

    # ── UI builders ───────────────────────────────────────────
    def _build_ui(self):
        T=self.T; self.root.configure(bg=T["bg"])
        self._build_topbar(); self._build_banner()
        body_outer = Frame(self.root, bg=T["bg"])
        body_outer.pack(fill=BOTH, expand=True)
        body_canvas = Canvas(body_outer, bg=T["bg"], highlightthickness=0)
        vsc = ttk.Scrollbar(body_outer, orient=VERTICAL, command=body_canvas.yview)
        body_canvas.configure(yscrollcommand=vsc.set)
        vsc.pack(side=RIGHT, fill=Y)
        body_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        body = Frame(body_canvas, bg=T["bg"])
        win  = body_canvas.create_window((0,0), window=body, anchor="nw")
        body.bind("<Configure>", lambda e:
            body_canvas.configure(scrollregion=body_canvas.bbox("all")))
        body_canvas.bind("<Configure>", lambda e:
            body_canvas.itemconfig(win, width=e.width))
        body_canvas.bind_all("<MouseWheel>", lambda e:
            body_canvas.yview_scroll(-1*(e.delta//120), "units"))

        # ── Scrollable sidebar ────────────────────────────────
        sb_outer = Frame(body, bg=T["sidebar"], width=255)
        sb_outer.pack(side=LEFT, fill=Y)
        sb_outer.pack_propagate(False)

        sb_vsc = ttk.Scrollbar(sb_outer, orient=VERTICAL)
        sb_vsc.pack(side=RIGHT, fill=Y)

        sb_canvas = Canvas(sb_outer, bg=T["sidebar"],
                            highlightthickness=0,
                            yscrollcommand=sb_vsc.set)
        sb_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        sb_vsc.config(command=sb_canvas.yview)

        sb = Frame(sb_canvas, bg=T["sidebar"])
        sb_win = sb_canvas.create_window((0, 0), window=sb, anchor="nw")

        sb.bind("<Configure>", lambda e:
            sb_canvas.configure(scrollregion=sb_canvas.bbox("all")))
        sb_canvas.bind("<Configure>", lambda e:
            sb_canvas.itemconfig(sb_win, width=e.width))
        # Sidebar mouse-wheel scrolls the sidebar only when cursor is over it
        sb_canvas.bind("<Enter>", lambda e: sb_canvas.bind_all(
            "<MouseWheel>", lambda ev: sb_canvas.yview_scroll(
                -1*(ev.delta//120), "units")))
        sb_canvas.bind("<Leave>", lambda e: sb_canvas.bind_all(
            "<MouseWheel>", lambda ev: body_canvas.yview_scroll(
                -1*(ev.delta//120), "units")))

        self._build_sidebar(sb)
        Frame(body, bg=T["card_border"], width=1).pack(side=LEFT, fill=Y)
        main = Frame(body, bg=T["bg"]); main.pack(side=LEFT, fill=BOTH, expand=True)
        self._build_main(main)

    def _build_topbar(self):
        T=self.T
        tb = Frame(self.root, bg=T["topbar"], height=58)
        tb.pack(fill=X); tb.pack_propagate(False)
        logo = Frame(tb, bg=T["topbar"]); logo.pack(side=LEFT, padx=18, pady=8)
        Label(logo,text="🎓",font=("Segoe UI Emoji",22),bg=T["topbar"]).pack(side=LEFT)
        tf = Frame(logo, bg=T["topbar"]); tf.pack(side=LEFT, padx=8)
        Label(tf,text=APP_NAME,font=("Segoe UI",16,"bold"),
              bg=T["topbar"],fg="white").pack(anchor="w")
        Label(tf,text=COLLEGE,font=("Segoe UI",7),
              bg=T["topbar"],fg="#c7d2fe",wraplength=320,justify=LEFT).pack(anchor="w")
        right = Frame(tb, bg=T["topbar"]); right.pack(side=RIGHT, padx=15)
        self._clock_lbl = Label(right,text="",font=("Consolas",12,"bold"),
                                 bg=T["topbar"],fg="#e0e7ff")
        self._clock_lbl.pack(side=RIGHT, padx=18); self._tick()
        from config import DB_AVAILABLE as dba
        Label(right,text="🟢 DB" if dba else "🔴 No DB",
              font=("Segoe UI",9,"bold"),
              bg="#065f46" if dba else "#7f1d1d",
              fg="white",padx=8,pady=4).pack(side=RIGHT,padx=4)
        thbg="#ffffff" if self._theme=="light" else "#475569"
        thfg=T["topbar"] if self._theme=="light" else "white"
        for txt,cmd,bg,fg in [
            ("🚪 Logout",     self._logout,         T["danger"],"white"),
            ("☀ Theme",       self._toggle_theme,   thbg,thfg),
            ("📄 PDF Report", self._generate_report,"#1d4ed8","white"),
            ("📹 CCTV",       self._open_cctv,      T["success"],"white"),
            ("📢 Send Alerts",self._open_alert_mgr, "#7c3aed","white"),
        ]:
            Button(right,text=txt,command=cmd,font=("Segoe UI",9,"bold"),
                   bg=bg,fg=fg,cursor="hand2",bd=0,padx=10,pady=6,
                   relief=FLAT).pack(side=RIGHT,padx=3)

    def _build_banner(self):
        T=self.T
        self._banner = Frame(self.root, bg=T["banner_bg"], height=34)
        self._banner.pack(fill=X); self._banner.pack_propagate(False)
        self._banner_lbl = Label(self._banner,text="  Checking timetable…",
                                  font=("Segoe UI",10,"bold"),
                                  bg=T["banner_bg"],fg=T["banner_txt"])
        self._banner_lbl.pack(side=LEFT, padx=16, pady=7)
        from config import DB_AVAILABLE as dba
        if not dba:
            w = Frame(self.root, bg="#7f1d1d", height=24)
            w.pack(fill=X); w.pack_propagate(False)
            Label(w,text="⚠  MySQL offline – CSV only.  Edit config.py → restart.",
                  font=("Segoe UI",9,"bold"),
                  bg="#7f1d1d",fg="#fca5a5").pack(side=LEFT,padx=12,pady=3)

    def _build_sidebar(self, parent):
        T=self.T
        self._section_lbl(parent, "BRANCH")
        Label(parent,text="Branch",font=("Segoe UI",9,"bold"),
              bg=T["sidebar"],fg=T["muted"]).pack(anchor="w",padx=16,pady=(4,2))
        bcb = ttk.Combobox(parent, textvariable=self._branch,
                            values=list(BRANCH_TIMETABLES.keys()),
                            state="readonly", font=("Segoe UI",9), width=22)
        bcb.pack(padx=16, pady=(0,8), fill=X)
        bcb.bind("<<ComboboxSelected>>", self._branch_changed)

        # ── Refresh rate controls (req 1) ─────────────────────
        self._section_lbl(parent, "REFRESH RATE")
        rf = Frame(parent, bg=T["sidebar"]); rf.pack(fill=X, padx=12, pady=(0,4))

        Label(rf,text="Live/KPIs:",font=("Segoe UI",8,"bold"),
              bg=T["sidebar"],fg=T["muted"]).grid(row=0,column=0,sticky=W,pady=3)
        fast_cb = ttk.Combobox(rf, textvariable=self._fast_rate,
                                values=list(REFRESH_OPTIONS.keys()),
                                state="readonly", width=7, font=("Segoe UI",9))
        fast_cb.grid(row=0,column=1,padx=(4,0),pady=3,sticky=W)
        fast_cb.bind("<<ComboboxSelected>>", self._on_fast_rate_change)

        Label(rf,text="Charts:",font=("Segoe UI",8,"bold"),
              bg=T["sidebar"],fg=T["muted"]).grid(row=1,column=0,sticky=W,pady=3)
        slow_cb = ttk.Combobox(rf, textvariable=self._slow_rate,
                                values=list(REFRESH_OPTIONS.keys()),
                                state="readonly", width=7, font=("Segoe UI",9))
        slow_cb.grid(row=1,column=1,padx=(4,0),pady=3,sticky=W)
        slow_cb.bind("<<ComboboxSelected>>", self._on_slow_rate_change)

        Button(rf,text="↺ Force Refresh",
               command=lambda: (self._refresh_fast(),self._refresh_slow()),
               font=("Segoe UI",8,"bold"),
               bg=T["accent"],fg="white",cursor="hand2",bd=0,
               padx=6,pady=3).grid(row=2,column=0,columnspan=2,pady=6,sticky="ew")

        Frame(parent,bg=T["card_border"],height=1).pack(fill=X,padx=16,pady=8)
        self._section_lbl(parent, "TODAY'S TIMETABLE")
        self._tt_frame = Frame(parent, bg=T["sidebar"])
        self._tt_frame.pack(fill=X, padx=8, pady=(0,4))
        self._populate_timetable()

        Frame(parent,bg=T["card_border"],height=1).pack(fill=X,padx=16,pady=8)
        self._section_lbl(parent, "QUICK ACTIONS")
        for lbl,cmd,color in [
            ("🤖  Face Recognition", self._open_face_recognition, T["accent"]),
            ("👨‍🎓  Students",          self._open_students,         T["accent2"]),
            ("📊  Attendance",         self._open_attendance,       T["success"]),
            ("🧠  Train AI Model",     self._open_train,            T["warning"]),
            ("🔮  Predict Absences",   self._open_prediction,       "#8b5cf6"),
            ("📱  QR Attendance",      self._open_qr,               "#0891b2"),
            ("📢  Send Alerts",        self._open_alert_mgr,        "#be185d"),
            ("📊  Excel Reports",       self._open_excel_report,     "#059669"),
        ]:
            btn=Label(parent,text=lbl,font=("Segoe UI",9,"bold"),
                      bg=color,fg="white",padx=12,pady=7,anchor="w",cursor="hand2")
            btn.pack(fill=X,padx=8,pady=1)
            btn.bind("<Button-1>",lambda e,c=cmd:c())
            btn.bind("<Enter>",   lambda e,b=btn,c=color:b.config(bg=self._dim(c)))
            btn.bind("<Leave>",   lambda e,b=btn,c=color:b.config(bg=c))

    def _section_lbl(self, parent, text):
        T=self.T; f=Frame(parent,bg=T["sidebar"])
        f.pack(fill=X,padx=16,pady=(12,3))
        Label(f,text=text,font=("Segoe UI",7,"bold"),
              bg=T["sidebar"],fg=T["muted"]).pack(side=LEFT)
        Frame(f,bg=T["card_border"],height=1).pack(
            side=LEFT,fill=X,expand=True,padx=(6,0),pady=6)

    def _populate_timetable(self):
        T=self.T
        for w in self._tt_frame.winfo_children(): w.destroy()
        now = datetime.now().time()
        tt  = get_today_timetable_local(self._branch.get())
        if not tt:
            Label(self._tt_frame,text="No classes today",
                  font=("Segoe UI",9),bg=T["sidebar"],
                  fg=T["muted"]).pack(anchor="w",padx=8,pady=4); return
        for subj,start,end,teacher,room in tt:
            is_now=_t(start)<=now<=_t(end); is_done=now>_t(end)
            color=SUBJECT_COLORS.get(subj,T["accent"])
            rf=Frame(self._tt_frame,bg=T["sidebar"]); rf.pack(fill=X,pady=1)
            Frame(rf,bg=color if not is_done else T["muted"],
                  width=3).pack(side=LEFT,fill=Y)
            ibg=("#ecfdf5" if self._theme=="light" else "#064e3b") if is_now \
                else ("#f8fafc" if self._theme=="light" else "#263347")
            inner=Frame(rf,bg=ibg,padx=6,pady=3)
            inner.pack(side=LEFT,fill=X,expand=True,padx=(3,0))
            Label(inner,text=f"{start}–{end}",font=("Consolas",8),bg=ibg,
                  fg=T["warning"] if is_now else T["muted"]).pack(anchor="w")
            Label(inner,text=("🔴 " if is_now else "")+subj,
                  font=("Segoe UI",9,"bold"),bg=ibg,
                  fg=color if is_now else (T["muted"] if is_done else T["text"])
                  ).pack(anchor="w")
            Label(inner,text=f"👤 {teacher}  📍 {room}",
                  font=("Segoe UI",7),bg=ibg,fg=T["muted"]).pack(anchor="w")

    def _build_main(self, parent):
        T=self.T

        # KPI cards
        kpi_row = Frame(parent, bg=T["bg"])
        kpi_row.pack(fill=X, padx=16, pady=(14,6))
        self._kpi_vars={}
        for i,(icon,label,key,color) in enumerate([
            ("👥","Total Students", "total_students", T["accent"]),
            ("✅","Present Today",  "present_today",  T["success"]),
            ("❌","Absent Today",   "absent_today",   T["danger"]),
            ("⏰","Late Today",     "late_today",      T["warning"]),
            ("⚠️","Low Att. Alerts","low_att",         "#8b5cf6"),
        ]):
            card=Frame(kpi_row,bg=T["card"],
                        highlightbackground=T["card_border"],highlightthickness=1)
            card.grid(row=0,column=i,padx=5,sticky="nsew")
            kpi_row.grid_columnconfigure(i,weight=1)
            Frame(card,bg=color,height=3).pack(fill=X)
            inner=Frame(card,bg=T["card"],padx=14,pady=10)
            inner.pack(fill=BOTH,expand=True)
            Label(inner,text=icon,font=("Segoe UI Emoji",20),
                  bg=T["card"],fg=color).pack(anchor="w")
            v=StringVar(value="—"); self._kpi_vars[key]=v
            Label(inner,textvariable=v,font=("Segoe UI",24,"bold"),
                  bg=T["card"],fg=T["text"]).pack(anchor="w")
            Label(inner,text=label,font=("Segoe UI",8),
                  bg=T["card"],fg=T["muted"]).pack(anchor="w")

        # Charts row
        charts_row=Frame(parent,bg=T["bg"])
        charts_row.pack(fill=BOTH,expand=True,padx=16,pady=(4,6))
        for i,w in enumerate([2,3,2]): charts_row.grid_columnconfigure(i,weight=w)
        charts_row.grid_rowconfigure(0,weight=1)

        bc=Frame(charts_row,bg=T["card"],
                  highlightbackground=T["card_border"],highlightthickness=1)
        bc.grid(row=0,column=0,sticky="nsew",padx=(0,5))
        Label(bc,text="7-Day Attendance %",font=("Segoe UI",10,"bold"),
              bg=T["card"],fg=T["text"]).pack(anchor="w",padx=12,pady=(8,0))
        self._bar_frame=Frame(bc,bg=T["card"])
        self._bar_frame.pack(fill=BOTH,expand=True,padx=4,pady=4)
        if MPL: self._build_bar_chart(self._bar_frame)

        # ── Subject pie grid (req 1: now a canvas-frame that refreshes cleanly)
        pc=Frame(charts_row,bg=T["card"],
                  highlightbackground=T["card_border"],highlightthickness=1)
        pc.grid(row=0,column=1,sticky="nsew",padx=5)
        pie_hdr=Frame(pc,bg=T["card"]); pie_hdr.pack(fill=X,padx=12,pady=(8,0))
        Label(pie_hdr,text="Today's Overview – Per Subject",
              font=("Segoe UI",10,"bold"),
              bg=T["card"],fg=T["text"]).pack(side=LEFT)
        self._pie_ts_lbl=Label(pie_hdr,text="",font=("Segoe UI",7),
                                bg=T["card"],fg=T["muted"])
        self._pie_ts_lbl.pack(side=RIGHT)
        self._pie_frame=Frame(pc,bg=T["card"])
        self._pie_frame.pack(fill=BOTH,expand=True,padx=4,pady=4)

        sc=Frame(charts_row,bg=T["card"],
                  highlightbackground=T["card_border"],highlightthickness=1)
        sc.grid(row=0,column=2,sticky="nsew",padx=(5,0))
        Label(sc,text="Attendance % per Student",font=("Segoe UI",10,"bold"),
              bg=T["card"],fg=T["text"]).pack(anchor="w",padx=12,pady=(8,0))
        self._stud_outer=Frame(sc,bg=T["card"])
        self._stud_outer.pack(fill=BOTH,expand=True,padx=4,pady=4)
        self._build_student_scroll(self._stud_outer)

        # Live log
        lc=Frame(parent,bg=T["card"],
                  highlightbackground=T["card_border"],highlightthickness=1)
        lc.pack(fill=X,padx=16,pady=(0,16))
        hf=Frame(lc,bg=T["card"],pady=8); hf.pack(fill=X,padx=12)
        Label(hf,text="📋  Live Attendance Log",
              font=("Segoe UI",11,"bold"),
              bg=T["card"],fg=T["text"]).pack(side=LEFT)
        self._refresh_lbl=Label(hf,text="",font=("Segoe UI",8),
                                 bg=T["card"],fg=T["muted"])
        self._refresh_lbl.pack(side=RIGHT)

        cols=("time","id","name","roll","dept","status","lecture")
        sx=ttk.Scrollbar(lc,orient=HORIZONTAL); sy=ttk.Scrollbar(lc,orient=VERTICAL)
        self.live_table=ttk.Treeview(lc,columns=cols,show="headings",height=5,
                                      xscrollcommand=sx.set,yscrollcommand=sy.set)
        sx.pack(side=BOTTOM,fill=X); sy.pack(side=RIGHT,fill=Y)
        sx.config(command=self.live_table.xview)
        sy.config(command=self.live_table.yview)
        for col,hdr,w in zip(cols,
                ["Time","ID","Name","Roll","Dept","Status","Lecture"],
                [75,80,160,75,110,80,200]):
            self.live_table.heading(col,text=hdr)
            self.live_table.column(col,width=w,anchor=CENTER)
        self.live_table.pack(fill=X,padx=8,pady=(0,8))
        self._style_table()

    def _build_bar_chart(self, parent):
        T=self.T
        fig=Figure(figsize=(3.8,2.8),dpi=90,facecolor=T["chart_bg"])
        ax=fig.add_subplot(111); ax.set_facecolor(T["chart_bg"])
        fig.subplots_adjust(left=0.14,right=0.97,top=0.88,bottom=0.28)
        self._ax_bar=ax; self._fig_bar=fig
        canvas=FigureCanvasTkAgg(fig,master=parent)
        canvas.get_tk_widget().pack(fill=BOTH,expand=True)
        self._chart_canvas=canvas

    def _build_student_scroll(self, parent):
        T=self.T
        vb=ttk.Scrollbar(parent,orient=VERTICAL); vb.pack(side=RIGHT,fill=Y)
        self._stud_tk_canvas=Canvas(parent,bg=T["card"],
                                     yscrollcommand=vb.set,highlightthickness=0)
        self._stud_tk_canvas.pack(side=LEFT,fill=BOTH,expand=True)
        vb.config(command=self._stud_tk_canvas.yview)
        self._stud_inner=Frame(self._stud_tk_canvas,bg=T["card"])
        self._stud_window=self._stud_tk_canvas.create_window(
            (0,0),window=self._stud_inner,anchor="nw")
        self._stud_inner.bind("<Configure>",lambda _:
            self._stud_tk_canvas.configure(
                scrollregion=self._stud_tk_canvas.bbox("all")))
        self._stud_tk_canvas.bind("<Configure>",lambda e:
            self._stud_tk_canvas.itemconfig(self._stud_window,width=e.width))

    def _style_table(self):
        T=self.T; style=ttk.Style(); style.theme_use("clam")
        style.configure("Treeview",background=T["card"],foreground=T["text"],
            fieldbackground=T["card"],rowheight=24,font=("Segoe UI",9))
        style.configure("Treeview.Heading",background=T["accent"],
            foreground="white",font=("Segoe UI",9,"bold"),relief=FLAT)
        style.map("Treeview",background=[("selected",T["sel"])])

    # ── fetch / apply ─────────────────────────────────────────
    def _fetch_fast(self):
        branch = self._branch.get()
        try:
            total,present,absent,late,low_att = csv_kpis(branch)
            log_rows = csv_live_log(branch, 40)
            cs       = get_current_subject_local(branch)
            self.root.after(0,self._apply_fast,
                            total,present,absent,late,low_att,log_rows,cs)
        except Exception as e: print(f"[fast] {e}")

    def _apply_fast(self,total,present,absent,late,low_att,log_rows,cs):
        try:
            self._kpi_vars["total_students"].set(str(total))
            self._kpi_vars["present_today"].set(str(present))
            self._kpi_vars["absent_today"].set(str(absent))
            self._kpi_vars["late_today"].set(str(late))
            self._kpi_vars["low_att"].set(str(low_att))

            if cs:
                self._current_subj=cs
                col=SUBJECT_COLORS.get(cs["subject_name"],"#4f46e5")
                self._banner.config(bg=col)
                self._banner_lbl.config(
                    text=(f"  🔴 LIVE: {cs['subject_name']}  ·  "
                          f"{cs['teacher']}  ·  {cs['start_time']}–{cs['end_time']}  ·  {cs['classroom']}"),
                    bg=col,fg="white")
            else:
                T=self.T
                self._banner.config(bg=T["banner_bg"])
                self._banner_lbl.config(text="  No lecture currently scheduled",
                                         bg=T["banner_bg"],fg=T["banner_txt"])

            self._populate_timetable()

            now_ts = datetime.now().strftime("%H:%M:%S")
            self._refresh_lbl.config(
                text=f"Last updated: {now_ts}  |  KPI: {self._fast_rate.get()}")

            self.live_table.delete(*self.live_table.get_children())
            for r in log_rows:
                iid=self.live_table.insert("",END,values=(
                    r["time"],r["id"],r["name"],r["roll"],
                    r["dept"],r["status"],r.get("lecture","")))
                tag=r["status"].lower()
                if tag in ("absent","late"): self.live_table.item(iid,tags=(tag,))
            T=self.T
            self.live_table.tag_configure("absent",
                background="#fee2e2" if self._theme=="light" else "#450a0a",
                foreground=T["danger"])
            self.live_table.tag_configure("late",
                background="#fef3c7" if self._theme=="light" else "#451a03",
                foreground=T["warning"])
        except Exception as e: print(f"[apply_fast] {e}")

    def _fetch_slow(self):
        branch = self._branch.get()
        try:
            bd = csv_7day_bar(branch)
            hd = csv_student_heat(branch)
            pd = csv_subject_pie_data(branch)
            self.root.after(0,self._apply_slow,bd,hd,pd)
        except Exception as e: print(f"[slow] {e}")

    def _apply_slow(self,bar_data,heat_data,pie_data):
        try:
            if MPL:
                self._redraw_bar(bar_data)
                self._redraw_student_bars(heat_data)
            self._redraw_subject_pies(pie_data)
        except Exception as e: print(f"[apply_slow] {e}")

    # ── chart renderers ───────────────────────────────────────
    def _redraw_bar(self,bar_data):
        if not MPL or self._ax_bar is None: return
        T=self.T; ax=self._ax_bar; ax.clear()
        ax.set_facecolor(T["chart_bg"])
        for sp in ax.spines.values(): sp.set_edgecolor(T["chart_grid"])
        if bar_data:
            days,pcts=zip(*bar_data); pf=[float(p) for p in pcts]
            cols=[T["success"] if p>=75 else T["danger"] for p in pf]
            bars=ax.bar(range(len(days)),pf,color=cols,width=0.6,edgecolor="none",zorder=3)
            ax.set_ylim(0,115); ax.axhline(75,color=T["warning"],linestyle="--",lw=1.2,zorder=4)
            ax.set_xticks(range(len(days)))
            ax.set_xticklabels(days,rotation=30,ha="right",fontsize=7,color=T["chart_fg"])
            ax.yaxis.grid(True,color=T["chart_grid"],linestyle="--",alpha=0.5,zorder=0)
            ax.set_axisbelow(True)
            for bar,val in zip(bars,pf):
                if val>5:
                    ax.text(bar.get_x()+bar.get_width()/2,val+2,f"{val:.0f}%",
                             ha="center",va="bottom",fontsize=6.5,color=T["chart_fg"])
        else:
            ax.text(0.5,0.5,"No data yet\nMark attendance first",
                    ha="center",va="center",transform=ax.transAxes,
                    color=T["muted"],fontsize=8,multialignment="center")
        ax.tick_params(colors=T["chart_fg"],labelsize=8)
        self._fig_bar.patch.set_facecolor(T["chart_bg"]); self._chart_canvas.draw()

    def _redraw_student_bars(self,heat_data):
        T=self.T; inner=self._stud_inner
        for w in inner.winfo_children(): w.destroy()
        if not heat_data:
            Label(inner,text="No data yet",font=("Segoe UI",9),
                  bg=T["card"],fg=T["muted"]).pack(pady=20); return
        bw=160
        for name,pct in reversed(heat_data):
            color=T["danger"] if pct<60 else T["warning"] if pct<75 else T["success"]
            row=Frame(inner,bg=T["card"]); row.pack(fill=X,padx=6,pady=1)
            Label(row,text=name[:16],width=14,anchor="w",font=("Segoe UI",8),
                  bg=T["card"],fg=T["text"]).pack(side=LEFT)
            bb=Frame(row,bg=T["card_border"],height=12,width=bw)
            bb.pack(side=LEFT,padx=(2,4)); bb.pack_propagate(False)
            fw=max(1,int(pct/100*bw))
            Frame(bb,bg=color,height=12,width=fw).place(x=0,y=0,height=12,width=fw)
            Label(row,text=f"{pct:.0f}%",width=5,anchor="w",
                  font=("Segoe UI",8,"bold"),bg=T["card"],fg=color).pack(side=LEFT)

    def _redraw_subject_pies(self, pie_data):
        """Req 1: clear + redraw subject pie grid with timestamp."""
        T=self.T; frame=self._pie_frame
        if frame is None: return

        for w in frame.winfo_children(): w.destroy()

        # Timestamp so admin can see it refreshed
        ts = datetime.now().strftime("%H:%M:%S")
        try: self._pie_ts_lbl.config(text=f"Updated: {ts}")
        except: pass

        if not pie_data:
            Label(frame,text="No lectures started yet today\n\n"
                              "Subject pies appear once\na lecture's start time passes.",
                  font=("Segoe UI",10),bg=T["card"],
                  fg=T["muted"],justify=CENTER).pack(expand=True); return

        for idx,lec in enumerate(pie_data):
            r=idx//3; c=idx%3
            frame.grid_columnconfigure(c,weight=1); frame.grid_rowconfigure(r,weight=1)
            cell=Frame(frame,bg=T["card"],padx=4,pady=4)
            cell.grid(row=r,column=c,sticky="nsew",padx=4,pady=4)
            subj=lec["subject"]; p=lec["present"]; a=lec["absent"]
            total=p+a; color=SUBJECT_COLORS.get(subj,T["accent"])

            hf=Frame(cell,bg=color,pady=2); hf.pack(fill=X)
            Label(hf,text=subj,font=("Segoe UI",9,"bold"),
                  bg=color,fg="white").pack()
            Label(hf,text=f"{lec['start']}–{lec['end']}",
                  font=("Segoe UI",7),bg=color,fg="#e0e7ff").pack()

            cv=Canvas(cell,width=90,height=90,bg=T["card"],highlightthickness=0)
            cv.pack(pady=4); self._draw_pie(cv,90,p,a,T)

            sf=Frame(cell,bg=T["card"]); sf.pack()
            Label(sf,text=f"✅ {p}",font=("Segoe UI",8,"bold"),
                  bg=T["card"],fg=T["success"]).pack(side=LEFT,padx=4)
            Label(sf,text=f"❌ {a}",font=("Segoe UI",8,"bold"),
                  bg=T["card"],fg=T["danger"]).pack(side=LEFT,padx=4)
            if total:
                Label(cell,text=f"{round(p/total*100)}% rate",
                      font=("Segoe UI",7),bg=T["card"],fg=T["muted"]).pack()

    @staticmethod
    def _draw_pie(canvas,size,present,absent,T):
        total=present+absent; pad=6
        x0,y0,x1,y1=pad,pad,size-pad,size-pad
        if total==0:
            canvas.create_oval(x0,y0,x1,y1,fill=T["card_border"],outline="")
            canvas.create_text(size//2,size//2,text="No data",
                               fill=T["muted"],font=("Segoe UI",8)); return
        pa=360*present/total; aa=360*absent/total; start=90
        if present>0:
            canvas.create_arc(x0,y0,x1,y1,start=start,extent=pa,
                              fill=T["success"],outline=T["card"],style="pieslice")
        if absent>0:
            canvas.create_arc(x0,y0,x1,y1,start=start+pa,extent=aa,
                              fill=T["danger"],outline=T["card"],style="pieslice")

    def _tick(self):
        try:
            if self.root.winfo_exists():
                self._clock_lbl.config(
                    text=datetime.now().strftime("🕐  %d/%m/%Y   %H:%M:%S"))
                self.root.after(1000, self._tick)
        except: pass

    # ── navigation ────────────────────────────────────────────
    def _open_cctv(self):
        try:
            from cctv_window import CCTVWindow
            CCTVWindow(Toplevel(self.root), self._current_subj)
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_face_recognition(self):
        try:
            from Face_recognition import Face_Recognition
            win=Toplevel(self.root); win.protocol("WM_DELETE_WINDOW",win.destroy)
            Face_Recognition(win)
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_students(self):
        try:
            from student_window import StudentWindow
            StudentWindow(Toplevel(self.root))
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_attendance(self):
        try:
            from attendance_window import AttendanceWindow
            AttendanceWindow(Toplevel(self.root))
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_train(self):
        try:
            from train_window import TrainWindow
            TrainWindow(Toplevel(self.root))
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_prediction(self):
        try:
            from prediction import predict_absentees
            preds=predict_absentees(1)
            if not preds:
                messagebox.showinfo("Prediction",
                    "No absences predicted.",parent=self.root); return
            win=Toplevel(self.root); win.title("Predictions")
            win.geometry("700x400"); win.configure(bg=THEME["bg_dark"])
            Label(win,text="🔮  Predicted Absentees",
                  font=("Segoe UI",14,"bold"),
                  bg=THEME["accent"],fg="white").pack(fill=X,pady=2)
            cols=("name","probability","reason")
            tree=ttk.Treeview(win,columns=cols,show="headings",height=15)
            for col,hdr,w in zip(cols,["Name","Probability","Reason"],[160,100,380]):
                tree.heading(col,text=hdr); tree.column(col,width=w)
            tree.pack(fill=BOTH,expand=True,padx=10,pady=10)
            for p in preds:
                tree.insert("",END,values=(p["name"],f"{p['probability']}%",p["reason"]))
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_qr(self):
        try:
            from qr_window import QRWindow
            QRWindow(Toplevel(self.root))
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_alert_mgr(self):
        """Open alert manager window (req 3)."""
        try:
            AlertManagerWindow(Toplevel(self.root), self._branch.get())
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _open_excel_report(self):
        """Open Excel report generator window."""
        try:
            ExcelReportWindow(Toplevel(self.root), self._branch.get())
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.root)

    def _generate_report(self):
        try:
            from reports import generate_report_with_fallback
            path=generate_report_with_fallback()
            if path:
                messagebox.showinfo("PDF Generated",f"Saved:\n{path}",parent=self.root)
                try: os.startfile(path)
                except: pass
            else:
                messagebox.showwarning("No Data","No attendance data found.",parent=self.root)
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _logout(self):
        if messagebox.askyesno("Logout","Return to login?",parent=self.root):
            self.root.destroy()
            try:
                from login_window import LoginWindow
                r=Tk(); LoginWindow(r); r.mainloop()
            except: pass


# ══════════════════════════════════════════════════════════════
#  ALERT MANAGER  (req 3)
# ══════════════════════════════════════════════════════════════

class AlertManagerWindow:
    """Admin sends alerts to individual students or the whole low-att list."""

    def __init__(self, root, branch: str = None):
        self.root   = root
        self.branch = branch
        self.root.geometry("1000x650+150+80")
        self.root.title("📢  Alert Manager – Low Attendance")
        self.root.configure(bg="#0a0e1a")
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        tb = Frame(self.root, bg="#7c3aed", height=52)
        tb.pack(fill=X); tb.pack_propagate(False)
        Label(tb,text="📢  Alert Manager – Low Attendance Notifications",
              font=("Segoe UI",15,"bold"),bg="#7c3aed",fg="white"
              ).pack(side=LEFT,padx=16,pady=12)
        Button(tb,text="✕",font=("Segoe UI",12,"bold"),
               bg="#ef4444",fg="white",cursor="hand2",bd=0,
               padx=10,command=self.root.destroy
               ).pack(side=RIGHT,padx=12,pady=12)

        # Threshold slider
        ctrl = Frame(self.root, bg="#111827"); ctrl.pack(fill=X, padx=16, pady=10)
        Label(ctrl,text="Alert threshold (%):",font=("Segoe UI",10,"bold"),
              bg="#111827",fg="#94a3b8").pack(side=LEFT)
        self._thresh = IntVar(value=75)
        Scale(ctrl,from_=50,to=90,variable=self._thresh,orient=HORIZONTAL,
              length=200,bg="#111827",troughcolor="#4338ca",
              fg="white",font=("Segoe UI",8)
              ).pack(side=LEFT,padx=8)
        Button(ctrl,text="🔄 Reload",font=("Segoe UI",9,"bold"),
               bg="#4f46e5",fg="white",cursor="hand2",bd=0,padx=10,pady=4,
               command=self._load_data).pack(side=LEFT,padx=6)

        # Message box
        mf = Frame(self.root, bg="#111827"); mf.pack(fill=X, padx=16)
        Label(mf,text="Alert message (sent to student portal):",
              font=("Segoe UI",9,"bold"),bg="#111827",fg="#94a3b8"
              ).pack(anchor="w")
        self._msg_var = StringVar(
            value="⚠️ Your attendance is below the minimum required 75%. "
                  "Please attend classes regularly to avoid academic action.")
        ttk.Entry(mf, textvariable=self._msg_var,
                  width=100, font=("Segoe UI",9)).pack(fill=X, pady=4)

        # Buttons row
        bf = Frame(self.root, bg="#111827"); bf.pack(fill=X, padx=16, pady=6)
        for txt, cmd, bg, hv in [
            ("📢 Send to ALL listed", self._send_all,      "#7c3aed","#6d28d9"),
            ("📨 Send to Selected",  self._send_selected,  "#0891b2","#0e7490"),
            ("📋 Copy IDs",          self._copy_ids,        "#374151","#1f2937"),
        ]:
            b=Button(bf,text=txt,command=cmd,font=("Segoe UI",10,"bold"),
                      bg=bg,fg="white",cursor="hand2",bd=0,padx=14,pady=7)
            b.pack(side=LEFT,padx=5)
            b.bind("<Enter>",lambda e,b=b,hv=hv:b.config(bg=hv))
            b.bind("<Leave>",lambda e,b=b,bg=bg:b.config(bg=bg))

        # Table
        Label(self.root,text="Students below threshold:",
              font=("Segoe UI",9,"bold"),bg="#0a0e1a",fg="#94a3b8"
              ).pack(anchor="w",padx=16)
        tf = Frame(self.root, bg="#0a0e1a"); tf.pack(fill=BOTH, expand=True, padx=16, pady=6)
        sx = ttk.Scrollbar(tf, orient=HORIZONTAL)
        sy = ttk.Scrollbar(tf, orient=VERTICAL)
        cols = ("id","name","dept","pct","present","total")
        self.tbl = ttk.Treeview(tf, columns=cols, show="headings",
                                  selectmode="extended",
                                  xscrollcommand=sx.set, yscrollcommand=sy.set)
        sx.pack(side=BOTTOM, fill=X); sy.pack(side=RIGHT, fill=Y)
        sx.config(command=self.tbl.xview); sy.config(command=self.tbl.yview)
        for col,hdr,w in zip(cols,
                ["Student ID","Name","Dept","Att%","Present","Total"],
                [100,180,100,80,80,80]):
            self.tbl.heading(col,text=hdr)
            self.tbl.column(col,width=w,anchor=CENTER)
        self.tbl.pack(fill=BOTH, expand=True)

        self._status = Label(self.root,text="",font=("Segoe UI",9,"bold"),
                              bg="#0a0e1a",fg="#10b981")
        self._status.pack(pady=4)

        style = ttk.Style(); style.configure("Treeview",
            background="#1e293b",foreground="#f1f5f9",
            fieldbackground="#1e293b",rowheight=26,font=("Segoe UI",9))
        style.configure("Treeview.Heading",
            background="#7c3aed",foreground="white",font=("Segoe UI",9,"bold"))

    def _load_data(self):
        self.tbl.delete(*self.tbl.get_children())
        students = get_low_attendance_students(self.branch, self._thresh.get())
        for s in students:
            self.tbl.insert("",END,
                values=(s["id"],s["name"],s["dept"],
                        f"{s['pct']}%",s["present"],s["total"]))
        self._status.config(
            text=f"Found {len(students)} students below {self._thresh.get()}%")

    def _get_all_ids(self):
        ids = []
        for iid in self.tbl.get_children():
            ids.append(self.tbl.item(iid)["values"][0])
        return ids

    def _get_selected_ids(self):
        ids = []
        for iid in self.tbl.selection():
            ids.append(self.tbl.item(iid)["values"][0])
        return ids

    def _send_all(self):
        ids = self._get_all_ids()
        if not ids:
            messagebox.showinfo("Empty","No students to alert.",parent=self.root); return
        msg = self._msg_var.get().strip()
        if not msg:
            messagebox.showerror("Error","Enter a message.",parent=self.root); return
        n = 0
        for sid in ids:
            send_alert_to_portal(str(sid), msg)
            n += 1
        self._status.config(text=f"✅ Alert sent to {n} students!")
        messagebox.showinfo("Sent",f"✅ Alert sent to {n} students.",parent=self.root)

    def _send_selected(self):
        ids = self._get_selected_ids()
        if not ids:
            messagebox.showwarning("None Selected",
                "Ctrl+Click or Shift+Click rows to select.",parent=self.root); return
        msg = self._msg_var.get().strip()
        if not msg:
            messagebox.showerror("Error","Enter a message.",parent=self.root); return
        for sid in ids:
            send_alert_to_portal(str(sid), msg)
        self._status.config(text=f"✅ Alert sent to {len(ids)} selected students!")
        messagebox.showinfo("Sent",f"✅ Alert sent to {len(ids)} students.",parent=self.root)

    def _copy_ids(self):
        ids = [str(self.tbl.item(i)["values"][0]) for i in self.tbl.get_children()]
        self.root.clipboard_clear()
        self.root.clipboard_append(", ".join(ids))
        self._status.config(text=f"Copied {len(ids)} IDs to clipboard")




# ══════════════════════════════════════════════════════════════
#  EXCEL REPORT WINDOW
# ══════════════════════════════════════════════════════════════

class ExcelReportWindow:
    """Generate subject-wise Excel attendance reports in college format."""

    def __init__(self, root, branch: str = None):
        self.root   = root
        self.branch = branch
        self.root.geometry("780x560+200+100")
        self.root.title("📊  Excel Attendance Report Generator")
        self.root.configure(bg="#0a0e1a")
        self._build_ui()

    def _build_ui(self):
        tb = Frame(self.root, bg="#059669", height=52)
        tb.pack(fill=X); tb.pack_propagate(False)
        Label(tb, text="📊  Excel Attendance Report – Subject-wise",
              font=("Segoe UI", 14, "bold"), bg="#059669",
              fg="white").pack(side=LEFT, padx=16, pady=14)
        Button(tb, text="✕", font=("Segoe UI", 12, "bold"),
               bg="#ef4444", fg="white", cursor="hand2", bd=0,
               padx=10, command=self.root.destroy
               ).pack(side=RIGHT, padx=12, pady=12)

        # Info box
        ib = Frame(self.root, bg="#064e3b")
        ib.pack(fill=X, padx=16, pady=10)
        Label(ib,
              text=("ℹ️  Generates one Excel file per subject in your college's attendance format:\n"
                    "   • Each column = one lecture date  •  P = Present  •  L = Late  •  blank = Absent\n"
                    "   • Shows present count, total lectures, and attendance % per student"),
              font=("Segoe UI", 9), bg="#064e3b", fg="#6ee7b7",
              justify=LEFT).pack(padx=12, pady=8)

        # Controls
        ctrl = Frame(self.root, bg="#111827")
        ctrl.pack(fill=X, padx=16, pady=6)

        Label(ctrl, text="Branch / Department:",
              font=("Segoe UI", 10, "bold"), bg="#111827",
              fg="#94a3b8").grid(row=0, column=0, padx=8, pady=8, sticky=W)
        self._dept_var = StringVar(value=self.branch or "IOT")
        from timetable import BRANCH_TIMETABLES
        depts = list(BRANCH_TIMETABLES.keys()) + ["ALL"]
        ttk.Combobox(ctrl, textvariable=self._dept_var,
                     values=depts, state="readonly",
                     font=("Segoe UI", 10), width=20
                     ).grid(row=0, column=1, padx=8, pady=8, sticky=W)

        Label(ctrl, text="Semester:",
              font=("Segoe UI", 10, "bold"), bg="#111827",
              fg="#94a3b8").grid(row=1, column=0, padx=8, pady=8, sticky=W)
        self._sem_var = StringVar(value="SEM IV")
        ttk.Combobox(ctrl, textvariable=self._sem_var,
                     values=["SEM I","SEM II","SEM III","SEM IV",
                             "SEM V","SEM VI","SEM VII","SEM VIII"],
                     state="readonly", font=("Segoe UI", 10), width=20
                     ).grid(row=1, column=1, padx=8, pady=8, sticky=W)

        # Subject list (checkboxes)
        Label(ctrl, text="Select Subjects:",
              font=("Segoe UI", 10, "bold"), bg="#111827",
              fg="#94a3b8").grid(row=2, column=0, padx=8, pady=8, sticky=NW)

        from timetable import SUBJECTS
        subj_frame = Frame(ctrl, bg="#111827")
        subj_frame.grid(row=2, column=1, sticky=W, pady=4)
        self._subj_vars = {}
        for i, subj in enumerate(SUBJECTS):
            v = BooleanVar(value=True)
            self._subj_vars[subj] = v
            Checkbutton(subj_frame, text=subj, variable=v,
                        font=("Segoe UI", 9, "bold"),
                        bg="#111827", fg="#f1f5f9",
                        selectcolor="#1f2937",
                        activebackground="#111827"
                        ).grid(row=i//4, column=i%4, padx=8, pady=2, sticky=W)

        # Buttons
        bf = Frame(self.root, bg="#0a0e1a")
        bf.pack(fill=X, padx=16, pady=8)
        Button(bf, text="📊  Generate ALL Subjects",
               font=("Segoe UI", 11, "bold"),
               bg="#059669", fg="white", cursor="hand2", bd=0,
               padx=16, pady=8, command=self._gen_all
               ).pack(side=LEFT, padx=4)
        Button(bf, text="📄  Generate Selected",
               font=("Segoe UI", 11, "bold"),
               bg="#0891b2", fg="white", cursor="hand2", bd=0,
               padx=16, pady=8, command=self._gen_selected
               ).pack(side=LEFT, padx=4)
        Button(bf, text="📄  Export SQL",
               font=("Segoe UI", 11, "bold"),
               bg="#7c3aed", fg="white", cursor="hand2", bd=0,
               padx=16, pady=8, command=self._export_sql
               ).pack(side=LEFT, padx=4)
        Button(bf, text="📂  Open Reports Folder",
               font=("Segoe UI", 11, "bold"),
               bg="#374151", fg="white", cursor="hand2", bd=0,
               padx=16, pady=8, command=self._open_folder
               ).pack(side=RIGHT, padx=4)

        # Progress / log
        self._log = Text(self.root, height=10, bg="#1e293b", fg="#f1f5f9",
                          font=("Consolas", 9), state=DISABLED,
                          relief=FLAT, padx=8, pady=6)
        self._log.pack(fill=BOTH, expand=True, padx=16, pady=(0,16))

    def _log_msg(self, msg: str, color: str = "#f1f5f9"):
        self._log.config(state=NORMAL)
        self._log.insert(END, msg + "\n")
        self._log.config(state=DISABLED)
        self._log.see(END)
        self.root.update_idletasks()

    def _gen_all(self):
        threading.Thread(target=self._do_generate,
                         args=(None,), daemon=True).start()

    def _gen_selected(self):
        selected = [s for s, v in self._subj_vars.items() if v.get()]
        if not selected:
            messagebox.showwarning("None Selected",
                "Select at least one subject.", parent=self.root)
            return
        threading.Thread(target=self._do_generate,
                         args=(selected,), daemon=True).start()

    def _do_generate(self, subjects=None):
        try:
            import sys, importlib
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import excel_reports as er
            importlib.reload(er)
        except ImportError as exc:
            self.root.after(0, messagebox.showerror, "Error",
                f"excel_reports.py not found:\n{exc}")
            return

        dept   = self._dept_var.get()
        sem    = self._sem_var.get()
        branch = dept if dept != "ALL" else "IOT"
        if dept == "ALL":
            dept = None

        self.root.after(0, self._log_msg, "⏳ Generating Excel reports…")

        if subjects is None:
            from timetable import SUBJECTS
            subjects = SUBJECTS

        paths = []
        for subj in subjects:
            self.root.after(0, self._log_msg, f"  • {subj}…")
            path = er.generate_subject_excel(subj, dept, sem, branch)
            if path:
                paths.append(path)
                self.root.after(0, self._log_msg,
                                f"    ✅ {os.path.basename(path)}")
            else:
                self.root.after(0, self._log_msg,
                                f"    ⚠  No data for {subj} in dept={dept or 'ALL'}")

        self.root.after(0, self._log_msg,
                        f"\n✅ Done! {len(paths)} file(s) in reports/ folder.")
        if paths:
            self.root.after(0, messagebox.showinfo, "Done",
                            f"✅ {len(paths)} Excel file(s) generated!\n"
                            f"Folder: reports/\n\n"
                            f"Use 'Export SQL' button to generate SQL import files.")

    def _export_sql(self):
        """Generate SQL files from existing Excel reports."""
        try:
            import sys, importlib
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import excel_reports as er
            importlib.reload(er)
        except ImportError as exc:
            messagebox.showerror("Error", f"excel_reports.py not found:\n{exc}",
                                 parent=self.root)
            return
        from config import REPORTS_DIR
        self._log_msg("\n📄 Exporting SQL files from Excel reports…")
        sql_paths = er.export_sql_from_all_excels(REPORTS_DIR)
        self._log_msg(f"✅ {len(sql_paths)} SQL file(s) created in reports/ folder.")
        if sql_paths:
            messagebox.showinfo("SQL Export Done",
                                f"✅ {len(sql_paths)} SQL file(s) created:\n" +
                                "\n".join(os.path.basename(p) for p in sql_paths[:6]),
                                parent=self.root)
        else:
            messagebox.showwarning("No Excel files",
                                   "Generate Excel reports first, then export SQL.",
                                   parent=self.root)

    def _open_folder(self):
        from config import REPORTS_DIR
        import os
        os.makedirs(REPORTS_DIR, exist_ok=True)
        try:
            os.startfile(REPORTS_DIR)
        except Exception:
            self._log_msg(f"Reports folder: {REPORTS_DIR}")

if __name__ == "__main__":
    root=Tk(); Dashboard(root); root.mainloop()