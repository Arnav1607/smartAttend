"""
student_portal.py – SmartAttend v2.0
Fully redesigned premium UI with:
 - Gradient-style cards
 - Admin alert notification panel
 - Per-subject attendance breakdown
 - Donut-style attendance ring (canvas)
 - Animated stats
"""

from tkinter import *
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv, os, math

from config import safe_query, ATTENDANCE_CSV, APP_NAME
from timetable import SUBJECT_COLORS

# ── colour palette ────────────────────────────────────────────
C = dict(
    bg        = "#060d1f",
    surface   = "#0e1a35",
    card1     = "#111f3e",
    card2     = "#0f2847",
    border    = "#1e3a6e",
    accent    = "#3b82f6",
    accent2   = "#06b6d4",
    purple    = "#8b5cf6",
    green     = "#10b981",
    yellow    = "#f59e0b",
    red       = "#ef4444",
    text      = "#f1f5f9",
    muted     = "#64748b",
    muted2    = "#94a3b8",
    alert_bg  = "#7f1d1d",
    alert_fg  = "#fca5a5",
    present   = "#10b981",
    absent    = "#ef4444",
    late      = "#f59e0b",
)


def _hover(btn, n, h):
    btn.bind("<Enter>", lambda _: btn.config(bg=h))
    btn.bind("<Leave>", lambda _: btn.config(bg=n))


def _card(parent, bg=None, **kw):
    bg = bg or C["card1"]
    return Frame(parent, bg=bg, **kw)


class StudentPortal:
    def __init__(self, root, student_row):
        self.root = root
        self.root.geometry("1530x860+0+0")
        self.root.configure(bg=C["bg"])
        self.root.protocol("WM_DELETE_WINDOW", self.logout)

        s = student_row
        self.student_id   = str(s[1])  if len(s) > 1  else ""
        self.student_name = str(s[2])  if len(s) > 2  else "Student"
        self.roll         = str(s[3])  if len(s) > 3  else ""
        self.dept         = str(s[4])  if len(s) > 4  else ""
        self.course       = str(s[5])  if len(s) > 5  else ""
        self.semester     = str(s[7])  if len(s) > 7  else ""
        self.division     = str(s[8])  if len(s) > 8  else ""
        self.email        = str(s[11]) if len(s) > 11 else "N/A"
        self.phone        = str(s[12]) if len(s) > 12 else "N/A"

        self.root.title(f"Student Portal – {self.student_name}")

        self._pct_float = 0.0
        self._pending_alert_ids = []
        self._build_ui()
        self.root.after(300, self._load_everything)

    # ══════════════════════════════════════════════════════════
    #  BUILD UI
    # ══════════════════════════════════════════════════════════
    def _build_ui(self):
        # ── TOP NAV BAR ───────────────────────────────────────
        nav = Frame(self.root, bg=C["surface"], height=60)
        nav.pack(fill=X); nav.pack_propagate(False)

        # Left – branding
        left_nav = Frame(nav, bg=C["surface"])
        left_nav.pack(side=LEFT, padx=20, pady=10)
        Label(left_nav, text="🎓", font=("Segoe UI Emoji", 24),
              bg=C["surface"]).pack(side=LEFT)
        tf = Frame(left_nav, bg=C["surface"]); tf.pack(side=LEFT, padx=8)
        Label(tf, text="SmartAttend v2.0", font=("Segoe UI", 14, "bold"),
              bg=C["surface"], fg=C["text"]).pack(anchor="w")
        Label(tf, text="Student Self-Service Portal",
              font=("Segoe UI", 8), bg=C["surface"],
              fg=C["muted2"]).pack(anchor="w")

        # Right – clock + logout
        right_nav = Frame(nav, bg=C["surface"])
        right_nav.pack(side=RIGHT, padx=20, pady=10)
        self._clock = Label(right_nav, text="", font=("Consolas", 11, "bold"),
                             bg=C["surface"], fg=C["accent2"])
        self._clock.pack(side=RIGHT, padx=12)
        self._tick()
        lb = Button(right_nav, text="🚪  Logout",
                    font=("Segoe UI", 10, "bold"),
                    bg=C["red"], fg="white", cursor="hand2",
                    bd=0, padx=14, pady=6, command=self.logout)
        lb.pack(side=RIGHT); _hover(lb, C["red"], "#dc2626")

        # Student name in centre
        Label(nav, text=f"👨‍🎓  {self.student_name.upper()}",
              font=("Segoe UI", 18, "bold"),
              bg=C["surface"], fg=C["accent"]
              ).place(relx=0.5, rely=0.5, anchor="center")

        # ── ALERT BANNER (hidden until alerts arrive) ──────────
        self._alert_outer = Frame(self.root, bg=C["alert_bg"], height=0)
        self._alert_outer.pack(fill=X); self._alert_outer.pack_propagate(False)
        alert_inner = Frame(self._alert_outer, bg=C["alert_bg"])
        alert_inner.pack(fill=X, padx=16, pady=6)
        Label(alert_inner, text="📢", font=("Segoe UI Emoji", 14),
              bg=C["alert_bg"]).pack(side=LEFT)
        self._alert_txt = Label(alert_inner, text="",
                                 font=("Segoe UI", 10, "bold"),
                                 bg=C["alert_bg"], fg=C["alert_fg"],
                                 wraplength=1300, justify=LEFT)
        self._alert_txt.pack(side=LEFT, padx=8)
        dis_btn = Button(alert_inner, text="✓ Dismiss All",
                         font=("Segoe UI", 9, "bold"),
                         bg="#991b1b", fg="white", cursor="hand2",
                         bd=0, padx=10, pady=3,
                         command=self._dismiss_alerts)
        dis_btn.pack(side=RIGHT, padx=4); _hover(dis_btn, "#991b1b", "#7f1d1d")

        inbox_btn = Button(alert_inner, text="📬 View All Alerts",
                           font=("Segoe UI", 9, "bold"),
                           bg="#7c3aed", fg="white", cursor="hand2",
                           bd=0, padx=10, pady=3,
                           command=self._open_alert_inbox)
        inbox_btn.pack(side=RIGHT, padx=4); _hover(inbox_btn, "#7c3aed", "#6d28d9")

        # ── SCROLLABLE BODY ───────────────────────────────────
        body_canvas = Canvas(self.root, bg=C["bg"], highlightthickness=0)
        vsc = ttk.Scrollbar(self.root, orient=VERTICAL,
                             command=body_canvas.yview)
        body_canvas.configure(yscrollcommand=vsc.set)
        vsc.pack(side=RIGHT, fill=Y)
        body_canvas.pack(fill=BOTH, expand=True)
        body = Frame(body_canvas, bg=C["bg"])
        win  = body_canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda e:
            body_canvas.configure(scrollregion=body_canvas.bbox("all")))
        body_canvas.bind("<Configure>", lambda e:
            body_canvas.itemconfig(win, width=e.width))
        body_canvas.bind_all("<MouseWheel>", lambda e:
            body_canvas.yview_scroll(-1*(e.delta//120), "units"))

        # ── ROW 1: KPI CARDS ──────────────────────────────────
        row1 = Frame(body, bg=C["bg"])
        row1.pack(fill=X, padx=24, pady=(20, 10))
        for i in range(5): row1.grid_columnconfigure(i, weight=1)

        # Attendance ring card
        ring_card = _card(row1, bg=C["card1"],
                           highlightbackground=C["border"],
                           highlightthickness=1)
        ring_card.grid(row=0, column=0, sticky="nsew", padx=(0,8), ipady=10)
        Label(ring_card, text="My Attendance",
              font=("Segoe UI", 10, "bold"),
              bg=C["card1"], fg=C["muted2"]).pack(pady=(12,0))
        self._ring_canvas = Canvas(ring_card, width=130, height=130,
                                    bg=C["card1"], highlightthickness=0)
        self._ring_canvas.pack()
        self._ring_pct_lbl = Label(ring_card, text="—%",
                                    font=("Segoe UI", 10, "bold"),
                                    bg=C["card1"], fg=C["text"])
        self._ring_pct_lbl.pack(pady=(0,10))

        # 4 stat cards
        stats = [
            ("✅ Present",   "present_lbl",  C["green"],  "0"),
            ("❌ Absent",    "absent_lbl",   C["red"],    "0"),
            ("⏰ Late",      "late_lbl",     C["yellow"], "0"),
            ("📚 Subjects",  "subject_lbl",  C["purple"], "0"),
        ]
        for i, (title, attr, color, val) in enumerate(stats):
            card = _card(row1, bg=C["card1"],
                          highlightbackground=C["border"],
                          highlightthickness=1)
            card.grid(row=0, column=i+1, sticky="nsew", padx=(0,8), ipady=6)
            Frame(card, bg=color, height=3).pack(fill=X)
            inner = Frame(card, bg=C["card1"], padx=16, pady=10)
            inner.pack(fill=BOTH, expand=True)
            Label(inner, text=title, font=("Segoe UI", 9),
                  bg=C["card1"], fg=C["muted2"]).pack(anchor="w")
            v = StringVar(value=val)
            lbl = Label(inner, textvariable=v,
                         font=("Segoe UI", 32, "bold"),
                         bg=C["card1"], fg=color)
            lbl.pack(anchor="w")
            setattr(self, attr, v)

        # ── ROW 2: MAIN CONTENT ───────────────────────────────
        row2 = Frame(body, bg=C["bg"])
        row2.pack(fill=BOTH, expand=True, padx=24, pady=(0,10))
        row2.grid_columnconfigure(0, weight=3)
        row2.grid_columnconfigure(1, weight=2)
        row2.grid_rowconfigure(0, weight=1)

        # LEFT – attendance records table
        left_card = _card(row2, bg=C["card1"],
                           highlightbackground=C["border"],
                           highlightthickness=1)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0,10))
        self._build_attendance_table(left_card)

        # RIGHT – profile + subject breakdown
        right_col = Frame(row2, bg=C["bg"])
        right_col.grid(row=0, column=1, sticky="nsew")
        right_col.grid_rowconfigure(0, weight=2)
        right_col.grid_rowconfigure(1, weight=3)

        # Profile card
        profile_card = _card(right_col, bg=C["card1"],
                              highlightbackground=C["border"],
                              highlightthickness=1)
        profile_card.grid(row=0, column=0, sticky="nsew", pady=(0,10))
        self._build_profile_card(profile_card)

        # Subject breakdown card
        subj_card = _card(right_col, bg=C["card1"],
                           highlightbackground=C["border"],
                           highlightthickness=1)
        subj_card.grid(row=1, column=0, sticky="nsew")
        self._build_subject_card(subj_card)

        # ── ROW 3: QUICK ACTIONS ──────────────────────────────
        row3 = Frame(body, bg=C["bg"])
        row3.pack(fill=X, padx=24, pady=(0,20))
        actions = [
            ("📥  Download My Report",  C["accent"],  self.download_report),
            ("📷  Request Face Update", C["purple"],  self.request_face_update),
            ("🔄  Refresh Data",        C["green"],   self._load_everything),
            ("👤  View Full Profile",   C["accent2"], self.view_profile),
        ]
        for txt, color, cmd in actions:
            b = Button(row3, text=txt, font=("Segoe UI", 11, "bold"),
                        bg=color, fg="white", cursor="hand2",
                        bd=0, padx=20, pady=10, command=cmd)
            b.pack(side=LEFT, padx=(0,10))
            b.bind("<Enter>", lambda e, b=b, c=color:
                   b.config(bg=self._dim(c)))
            b.bind("<Leave>", lambda e, b=b, c=color: b.config(bg=c))

    # ── ATTENDANCE TABLE ──────────────────────────────────────
    def _build_attendance_table(self, parent):
        hdr = Frame(parent, bg=C["card1"])
        hdr.pack(fill=X, padx=16, pady=(14,6))
        Label(hdr, text="📋  My Attendance Records",
              font=("Segoe UI", 12, "bold"),
              bg=C["card1"], fg=C["text"]).pack(side=LEFT)

        # Filter bar
        ff = Frame(parent, bg=C["card2"])
        ff.pack(fill=X, padx=16, pady=(0,8))
        Label(ff, text="Filter:", font=("Segoe UI", 9, "bold"),
              bg=C["card2"], fg=C["muted2"]).pack(side=LEFT, padx=8, pady=6)
        self._filter_var = StringVar(value="All")
        opts = ["All","Present","Absent","Late"]
        for opt in opts:
            rb = Radiobutton(ff, text=opt, variable=self._filter_var,
                              value=opt, command=self._apply_filter,
                              font=("Segoe UI", 9),
                              bg=C["card2"], fg=C["text"],
                              activebackground=C["card2"],
                              selectcolor=C["surface"],
                              indicatoron=0, padx=10, pady=4,
                              bd=0, cursor="hand2",
                              relief=FLAT)
            rb.pack(side=LEFT, padx=2, pady=4)

        # Table
        tf = Frame(parent, bg=C["card1"])
        tf.pack(fill=BOTH, expand=True, padx=16, pady=(0,16))
        sx = ttk.Scrollbar(tf, orient=HORIZONTAL)
        sy = ttk.Scrollbar(tf, orient=VERTICAL)
        cols = ("date","time","subject","status","teacher")
        self.tbl = ttk.Treeview(tf, columns=cols, show="headings",
                                  height=16,
                                  xscrollcommand=sx.set,
                                  yscrollcommand=sy.set)
        sx.pack(side=BOTTOM, fill=X); sy.pack(side=RIGHT, fill=Y)
        sx.config(command=self.tbl.xview); sy.config(command=self.tbl.yview)
        for col, hdr_txt, w in zip(
                cols, ["Date","Time","Subject","Status","Teacher"],
                [120, 90, 220, 100, 220]):
            self.tbl.heading(col, text=hdr_txt)
            self.tbl.column(col, width=w, anchor=CENTER)
        self.tbl.pack(fill=BOTH, expand=True)

        self.tbl.tag_configure("present",
            background="#064e3b", foreground="#6ee7b7")
        self.tbl.tag_configure("absent",
            background="#450a0a", foreground="#fca5a5")
        self.tbl.tag_configure("late",
            background="#451a03", foreground="#fde68a")

        style = ttk.Style(); style.theme_use("clam")
        style.configure("Treeview",
            background=C["card1"], foreground=C["text"],
            fieldbackground=C["card1"],
            rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
            background=C["accent"], foreground="white",
            font=("Segoe UI", 10, "bold"), relief=FLAT)
        style.map("Treeview",
            background=[("selected", C["border"])],
            foreground=[("selected", "white")])

    # ── PROFILE CARD ──────────────────────────────────────────
    def _build_profile_card(self, parent):
        Label(parent, text="👤  My Profile",
              font=("Segoe UI", 12, "bold"),
              bg=C["card1"], fg=C["text"]).pack(anchor="w", padx=16, pady=(14,8))

        details = [
            ("🆔", "Student ID",  self.student_id),
            ("📋", "Roll No",     self.roll),
            ("🏛️", "Department",  self.dept),
            ("📚", "Course",      self.course),
            ("📅", "Semester",    self.semester),
            ("🔤", "Division",    self.division),
            ("📧", "Email",       self.email),
            ("📱", "Phone",       self.phone),
        ]
        grid = Frame(parent, bg=C["card1"])
        grid.pack(fill=X, padx=16, pady=(0,12))
        for i, (icon, label, val) in enumerate(details):
            r = i // 2; c = (i % 2) * 3
            Label(grid, text=icon, font=("Segoe UI Emoji", 11),
                  bg=C["card1"]).grid(row=r, column=c, padx=(0,4), pady=4, sticky=W)
            Label(grid, text=f"{label}:", font=("Segoe UI", 9),
                  bg=C["card1"], fg=C["muted2"]).grid(row=r, column=c+1,
                  padx=(0,6), pady=4, sticky=W)
            Label(grid, text=str(val)[:22], font=("Segoe UI", 9, "bold"),
                  bg=C["card1"], fg=C["text"]).grid(row=r, column=c+2,
                  padx=(0,16), pady=4, sticky=W)

    # ── SUBJECT BREAKDOWN CARD ────────────────────────────────
    def _build_subject_card(self, parent):
        hdr = Frame(parent, bg=C["card1"])
        hdr.pack(fill=X, padx=16, pady=(14,6))
        Label(hdr, text="📊  Per-Subject Attendance",
              font=("Segoe UI", 12, "bold"),
              bg=C["card1"], fg=C["text"]).pack(side=LEFT)
        self._subj_refresh_btn = Button(hdr, text="↺",
                                         font=("Segoe UI", 11, "bold"),
                                         bg=C["card2"], fg=C["accent"],
                                         cursor="hand2", bd=0, padx=6, pady=2,
                                         command=self._load_subject_breakdown)
        self._subj_refresh_btn.pack(side=RIGHT)

        self._subj_container = Frame(parent, bg=C["card1"])
        self._subj_container.pack(fill=BOTH, expand=True,
                                    padx=16, pady=(0,14))

    # ══════════════════════════════════════════════════════════
    #  DATA LOADING
    # ══════════════════════════════════════════════════════════
    def _load_everything(self):
        self._load_kpis()
        self._load_attendance()
        self._load_subject_breakdown()
        self._check_alerts()

    def _load_kpis(self):
        pct_str, p, a, l = self._calc_pct()
        self._pct_float = float(pct_str)
        self.present_lbl.set(str(p))
        self.absent_lbl.set(str(a))
        self.late_lbl.set(str(l))

        # Count distinct subjects
        subj_row = safe_query(
            "SELECT COUNT(DISTINCT subject_name) FROM attendance "
            "WHERE student_id=%s", (self.student_id,), fetchone=True)
        self.subject_lbl.set(str(subj_row[0] if subj_row else 0))

        self._ring_pct_lbl.config(text=f"{pct_str}%")
        self._draw_ring(self._pct_float)

    def _load_attendance(self, status_filter="All"):
        self.tbl.delete(*self.tbl.get_children())
        rows = safe_query(
            "SELECT DATE_FORMAT(date,'%d-%m-%Y'),TIME_FORMAT(time_in,'%H:%i:%S'),"
            "subject_name,status,'' "
            "FROM attendance WHERE student_id=%s ORDER BY date DESC,time_in DESC",
            (self.student_id,), fetchall=True)

        if not rows:
            if os.path.exists(ATTENDANCE_CSV):
                rows_csv = []
                with open(ATTENDANCE_CSV,"r",encoding="utf-8",errors="replace") as f:
                    for row in csv.reader(f):
                        if len(row)>=7 and row[0]==self.student_id:
                            rows_csv.append((row[5],row[4],
                                             row[7] if len(row)>7 else "",
                                             row[6],
                                             row[8] if len(row)>8 else ""))
                rows = rows_csv

        for r in (rows or []):
            s = str(r[3]).lower()
            if status_filter != "All" and s != status_filter.lower():
                continue
            tag = s if s in ("present","absent","late") else ""
            self.tbl.insert("", END, values=r, tags=(tag,))

    def _apply_filter(self):
        self._load_attendance(self._filter_var.get())

    def _load_subject_breakdown(self):
        for w in self._subj_container.winfo_children():
            w.destroy()

        rows = safe_query(
            "SELECT subject_name,"
            "SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END),"
            "SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END),"
            "COUNT(*) "
            "FROM attendance WHERE student_id=%s "
            "GROUP BY subject_name ORDER BY subject_name",
            (self.student_id,), fetchall=True)

        if not rows:
            Label(self._subj_container,
                  text="No subject data yet.\nMark attendance to see breakdown.",
                  font=("Segoe UI", 9), bg=C["card1"],
                  fg=C["muted"], justify=CENTER).pack(expand=True)
            return

        for subj, p, a, total in rows:
            if not total: continue
            pct = round((p or 0) / total * 100)
            color = (C["green"] if pct >= 75 else
                     C["yellow"] if pct >= 60 else C["red"])
            subj_color = SUBJECT_COLORS.get(subj, C["accent"])

            row_f = Frame(self._subj_container, bg=C["card2"])
            row_f.pack(fill=X, pady=2)

            # Subject tag
            tag_f = Frame(row_f, bg=subj_color, width=6)
            tag_f.pack(side=LEFT, fill=Y)

            inner = Frame(row_f, bg=C["card2"], padx=8, pady=4)
            inner.pack(side=LEFT, fill=X, expand=True)

            top = Frame(inner, bg=C["card2"]); top.pack(fill=X)
            Label(top, text=subj, font=("Segoe UI", 10, "bold"),
                  bg=C["card2"], fg=C["text"]).pack(side=LEFT)
            Label(top, text=f"{pct}%", font=("Segoe UI", 10, "bold"),
                  bg=C["card2"], fg=color).pack(side=RIGHT)

            # Mini progress bar
            bar_bg = Frame(inner, bg=C["border"], height=6)
            bar_bg.pack(fill=X, pady=(2,0))
            bar_bg.pack_propagate(False)
            # Use after to get correct width
            def _draw_bar(bar_bg=bar_bg, pct=pct, color=color):
                w = bar_bg.winfo_width()
                if w < 10: w = 300
                fw = max(2, int(pct/100*w))
                Frame(bar_bg, bg=color, height=6, width=fw).place(
                    x=0, y=0, height=6, width=fw)
            bar_bg.after(50, _draw_bar)

            # Stats
            stats_f = Frame(inner, bg=C["card2"]); stats_f.pack(fill=X)
            Label(stats_f, text=f"✅ {p or 0}",
                  font=("Segoe UI", 8), bg=C["card2"],
                  fg=C["green"]).pack(side=LEFT, padx=(0,8))
            Label(stats_f, text=f"❌ {a or 0}",
                  font=("Segoe UI", 8), bg=C["card2"],
                  fg=C["red"]).pack(side=LEFT, padx=(0,8))
            Label(stats_f, text=f"Total: {total}",
                  font=("Segoe UI", 8), bg=C["card2"],
                  fg=C["muted2"]).pack(side=RIGHT)

    # ══════════════════════════════════════════════════════════
    #  ATTENDANCE RING (canvas donut chart)
    # ══════════════════════════════════════════════════════════
    def _draw_ring(self, pct: float):
        c = self._ring_canvas
        c.delete("all")
        size   = 130
        pad    = 14
        x0,y0  = pad, pad
        x1,y1  = size-pad, size-pad
        thick  = 18          # ring thickness

        # Background ring
        c.create_arc(x0,y0,x1,y1, start=0, extent=359.9,
                     outline=C["border"], style="arc", width=thick)

        if pct > 0:
            # Filled arc (green if >=75, yellow if >=60, red otherwise)
            color = (C["green"]  if pct >= 75 else
                     C["yellow"] if pct >= 60 else C["red"])
            extent = min(359.9, pct/100*360)
            c.create_arc(x0,y0,x1,y1, start=90, extent=-extent,
                         outline=color, style="arc", width=thick)

        # Centre text
        mid = size // 2
        c.create_text(mid, mid-8, text=f"{pct:.0f}",
                       font=("Segoe UI", 20, "bold"),
                       fill=C["text"])
        c.create_text(mid, mid+12, text="%",
                       font=("Segoe UI", 10),
                       fill=C["muted2"])

    # ══════════════════════════════════════════════════════════
    #  ALERTS (req 3)
    # ══════════════════════════════════════════════════════════
    def _check_alerts(self):
        rows = safe_query(
            "SELECT id,message,sent_at FROM alert_log "
            "WHERE student_id=%s AND status='unread' "
            "ORDER BY sent_at DESC LIMIT 10",
            (self.student_id,), fetchall=True)
        if not rows:
            self._alert_outer.config(height=0); return
        self._pending_alert_ids = [r[0] for r in rows]
        cnt  = len(rows)
        msgs = rows[0][1][:80] + ("…" if len(rows[0][1]) > 80 else "")
        self._alert_txt.config(
            text=f"  [{cnt} UNREAD]  {msgs}")
        self._alert_outer.config(height=44)

    def _dismiss_alerts(self):
        for aid in self._pending_alert_ids:
            safe_query("UPDATE alert_log SET status='read' WHERE id=%s",
                        (aid,), commit=True)
        self._pending_alert_ids = []
        self._alert_outer.config(height=0)

    def _open_alert_inbox(self):
        """Open full alert inbox window."""
        AlertInboxWindow(Toplevel(self.root), self.student_id)

    # ══════════════════════════════════════════════════════════
    #  HELPERS
    # ══════════════════════════════════════════════════════════
    @staticmethod
    def _dim(h):
        hx = h.lstrip("#")
        r,g,b = (max(0,int(hx[i:i+2],16)-30) for i in (0,2,4))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _calc_pct(self):
        row = safe_query(
            "SELECT SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END),"
            "SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END),"
            "SUM(CASE WHEN status='Late' THEN 1 ELSE 0 END),"
            "COUNT(*) FROM attendance WHERE student_id=%s",
            (self.student_id,), fetchone=True)
        if row and row[3]:
            p=int(row[0] or 0); a=int(row[1] or 0); l=int(row[2] or 0)
            return f"{(p/row[3])*100:.1f}", p, a, l
        p=a=l=0
        if os.path.exists(ATTENDANCE_CSV):
            with open(ATTENDANCE_CSV,"r",encoding="utf-8",errors="replace") as f:
                for r2 in csv.reader(f):
                    if len(r2)>=7 and r2[0]==self.student_id:
                        s=r2[6].strip().lower()
                        if s=="present": p+=1
                        elif s=="absent": a+=1
                        elif s=="late":   l+=1
        total = p+a+l
        return (f"{(p+l)/total*100:.1f}" if total else "0.0"), p, a, l

    def _tick(self):
        try:
            self._clock.config(
                text=datetime.now().strftime("🕐 %d/%m/%Y  %H:%M:%S"))
            self.root.after(1000, self._tick)
        except: pass

    # ══════════════════════════════════════════════════════════
    #  ACTIONS
    # ══════════════════════════════════════════════════════════
    def view_profile(self):
        pct, p, a, l = self._calc_pct()
        messagebox.showinfo("My Profile",
            f"📋  STUDENT PROFILE\n{'─'*32}\n"
            f"👤 Name:       {self.student_name}\n"
            f"🆔 ID:         {self.student_id}\n"
            f"📋 Roll:       {self.roll}\n"
            f"🏛️ Department: {self.dept}\n"
            f"📚 Course:     {self.course}\n"
            f"📅 Semester:   {self.semester}\n"
            f"🔤 Division:   {self.division}\n"
            f"📊 Attendance: {pct}%\n"
            f"✅ Present:    {p}   ❌ Absent: {a}   ⏰ Late: {l}",
            parent=self.root)

    def download_report(self):
        path = filedialog.asksaveasfilename(
            title="Save My Report", defaultextension=".csv",
            filetypes=[("CSV","*.csv"),("All","*.*")])
        if not path: return
        rows = safe_query(
            "SELECT DATE_FORMAT(date,'%d-%m-%Y'),TIME_FORMAT(time_in,'%H:%i:%S'),"
            "subject_name,status FROM attendance "
            "WHERE student_id=%s ORDER BY date,time_in",
            (self.student_id,), fetchall=True)
        with open(path,"w",newline="") as f:
            w = csv.writer(f)
            w.writerow(["Date","Time","Subject","Status"])
            if rows:
                w.writerows(rows)
            else:
                if os.path.exists(ATTENDANCE_CSV):
                    with open(ATTENDANCE_CSV,"r") as src:
                        for row in csv.reader(src):
                            if len(row)>=7 and row[0]==self.student_id:
                                w.writerow([row[5],row[4],
                                            row[7] if len(row)>7 else "",
                                            row[6]])
        messagebox.showinfo("Downloaded",f"✅ Report saved:\n{path}",
                            parent=self.root)

    def request_face_update(self):
        messagebox.showinfo("Face Update Request",
            "📷 Your request has been sent to the administrator.\n"
            "You will be notified once approved.",
            parent=self.root)

    def logout(self):
        if messagebox.askyesno("Logout","Are you sure?",parent=self.root):
            self.root.destroy()
            from login_window import LoginWindow
            r = Tk(); LoginWindow(r); r.mainloop()




# ══════════════════════════════════════════════════════════════
#  ALERT INBOX WINDOW
# ══════════════════════════════════════════════════════════════

class AlertInboxWindow:
    """Full alert inbox for student – shows all admin messages."""

    def __init__(self, root, student_id: str):
        self.root       = root
        self.student_id = student_id
        self.root.geometry("760x520+250+150")
        self.root.title("📬 My Alerts – SmartAttend")
        self.root.configure(bg="#060d1f")
        self._build_ui()
        self._load_alerts()

    def _build_ui(self):
        tb = Frame(self.root, bg="#7c3aed", height=50)
        tb.pack(fill=X); tb.pack_propagate(False)
        Label(tb, text="📬  My Alerts & Admin Messages",
              font=("Segoe UI", 15, "bold"), bg="#7c3aed",
              fg="white").pack(side=LEFT, padx=16, pady=13)
        Button(tb, text="✕", font=("Segoe UI", 12, "bold"),
               bg="#ef4444", fg="white", cursor="hand2", bd=0,
               padx=10, command=self.root.destroy
               ).pack(side=RIGHT, padx=12, pady=12)

        # Filter row
        ff = Frame(self.root, bg="#0e1a35")
        ff.pack(fill=X, padx=16, pady=8)
        self._filter = StringVar(value="All")
        for val, txt in [("All","All Messages"),("unread","Unread"),("read","Read")]:
            rb = Radiobutton(ff, text=txt, variable=self._filter, value=val,
                             command=self._load_alerts,
                             font=("Segoe UI", 9, "bold"),
                             bg="#0e1a35", fg="white",
                             selectcolor="#1e3a6e",
                             activebackground="#0e1a35",
                             indicatoron=0, padx=12, pady=4,
                             bd=0, cursor="hand2", relief=FLAT)
            rb.pack(side=LEFT, padx=4, pady=4)

        Button(ff, text="✓ Mark All Read",
               font=("Segoe UI", 9, "bold"),
               bg="#059669", fg="white", cursor="hand2", bd=0,
               padx=12, pady=4, command=self._mark_all_read
               ).pack(side=RIGHT, padx=4)

        # Alert list (scrollable)
        self._list_frame_outer = Frame(self.root, bg="#060d1f")
        self._list_frame_outer.pack(fill=BOTH, expand=True, padx=16, pady=(0,16))

        vsc = ttk.Scrollbar(self._list_frame_outer, orient=VERTICAL)
        vsc.pack(side=RIGHT, fill=Y)
        self._canvas = Canvas(self._list_frame_outer, bg="#060d1f",
                              highlightthickness=0,
                              yscrollcommand=vsc.set)
        self._canvas.pack(side=LEFT, fill=BOTH, expand=True)
        vsc.config(command=self._canvas.yview)
        self._list_frame = Frame(self._canvas, bg="#060d1f")
        self._win = self._canvas.create_window((0,0), window=self._list_frame, anchor="nw")
        self._list_frame.bind("<Configure>", lambda e:
            self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<Configure>", lambda e:
            self._canvas.itemconfig(self._win, width=e.width))
        self._canvas.bind_all("<MouseWheel>", lambda e:
            self._canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._status_lbl = Label(self.root, text="",
                                  font=("Segoe UI", 9),
                                  bg="#060d1f", fg="#64748b")
        self._status_lbl.pack(pady=(0,8))

    def _load_alerts(self):
        for w in self._list_frame.winfo_children():
            w.destroy()

        filt = self._filter.get()
        if filt == "All":
            rows = safe_query(
                "SELECT id,message,sent_at,status,alert_type FROM alert_log "
                "WHERE student_id=%s ORDER BY sent_at DESC",
                (self.student_id,), fetchall=True) or []
        else:
            rows = safe_query(
                "SELECT id,message,sent_at,status,alert_type FROM alert_log "
                "WHERE student_id=%s AND status=%s ORDER BY sent_at DESC",
                (self.student_id, filt), fetchall=True) or []

        if not rows:
            Label(self._list_frame, text="No alerts found.",
                  font=("Segoe UI", 11), bg="#060d1f",
                  fg="#64748b").pack(pady=40)
            self._status_lbl.config(text="No alerts")
            return

        unread = sum(1 for r in rows if r[3] == "unread")
        self._status_lbl.config(text=f"{len(rows)} messages  |  {unread} unread")

        for aid, msg, sent_at, status, atype in rows:
            is_unread = status == "unread"
            card_bg   = "#1e3a6e" if is_unread else "#0e1a35"
            border_c  = "#6366f1" if is_unread else "#1e3a6e"

            card = Frame(self._list_frame, bg=card_bg,
                         highlightbackground=border_c, highlightthickness=1)
            card.pack(fill=X, pady=4, ipady=2)

            # Left accent bar
            Frame(card, bg="#7c3aed" if is_unread else "#374151",
                  width=4).pack(side=LEFT, fill=Y)

            inner = Frame(card, bg=card_bg, padx=12, pady=8)
            inner.pack(side=LEFT, fill=X, expand=True)

            # Header row
            hf = Frame(inner, bg=card_bg)
            hf.pack(fill=X)
            icon = "🔔" if is_unread else "✓"
            Label(hf, text=f"{icon} Admin Alert",
                  font=("Segoe UI", 10, "bold"),
                  bg=card_bg,
                  fg="#f1f5f9" if is_unread else "#94a3b8"
                  ).pack(side=LEFT)
            ts = str(sent_at)[:19] if sent_at else ""
            Label(hf, text=ts,
                  font=("Segoe UI", 8),
                  bg=card_bg, fg="#64748b").pack(side=RIGHT)

            # Message
            Label(inner, text=str(msg),
                  font=("Segoe UI", 9),
                  bg=card_bg,
                  fg="#e0e7ff" if is_unread else "#94a3b8",
                  wraplength=650, justify=LEFT, anchor="w"
                  ).pack(fill=X, pady=(4,0))

            # Mark read button
            if is_unread:
                Button(inner, text="Mark as Read",
                       font=("Segoe UI", 8),
                       bg="#4f46e5", fg="white", cursor="hand2", bd=0,
                       padx=8, pady=2,
                       command=lambda _id=aid: self._mark_read(_id)
                       ).pack(anchor="e", pady=(4,0))

    def _mark_read(self, alert_id: int):
        safe_query("UPDATE alert_log SET status='read' WHERE id=%s",
                   (alert_id,), commit=True)
        self._load_alerts()

    def _mark_all_read(self):
        safe_query("UPDATE alert_log SET status='read' WHERE student_id=%s",
                   (self.student_id,), commit=True)
        self._load_alerts()

if __name__ == "__main__":
    sample = [0,"CS001","Arnav Kadam","01","IOT","BE","2024-25",
              "SEM 5","A","Male","15/08/2003","arnav@email.com","9876543210"]
    root = Tk()
    StudentPortal(root, sample)
    root.mainloop()