"""
attendance_window.py – SmartAttend v2.0
Fix req 2: allows multiple attendance records per student per day
(one per subject/lecture), with subject column as part of unique key.
"""

from tkinter import *
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import csv, os

from config import safe_query, ATTENDANCE_CSV, APP_NAME
from timetable import get_current_lecture_label, SUBJECTS, SUBJECT_COLORS

COLS = [
    ("ID",      0,  75), ("Roll",    1,  65), ("Name",    2, 145),
    ("Dept",    3,  90), ("Time",    4,  80), ("Date",    5,  95),
    ("Status",  6,  75), ("Lecture", 7, 185), ("Teacher", 8, 115),
    ("Att%",    9,  60),
]


class AttendanceWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title(f"{APP_NAME} – Attendance Management")

        now = datetime.now()
        self.var_id      = StringVar()
        self.var_roll    = StringVar()
        self.var_name    = StringVar()
        self.var_dep     = StringVar()
        self.var_time    = StringVar(value=now.strftime("%H:%M:%S"))
        self.var_date    = StringVar(value=now.strftime("%d-%m-%Y"))
        self.var_status  = StringVar(value="Select Status")
        self.var_lecture = StringVar(value=get_current_lecture_label())
        self.var_teacher = StringVar()

        self._build_ui()
        self.fetch_data()

    def _build_ui(self):
        # Title bar
        title_bar = Frame(self.root, bg="#1e293b", height=55)
        title_bar.pack(fill=X); title_bar.pack_propagate(False)
        Label(title_bar,text="📊  ATTENDANCE MANAGEMENT",
              font=("Helvetica",24,"bold"),bg="#1e293b",
              fg="#06b6d4").place(relx=0.5,rely=0.5,anchor="center")
        self._dt_lbl = Label(title_bar,text="",font=("Arial",11,"bold"),
                              bg="#1e293b",fg="#fbbf24")
        self._dt_lbl.place(x=1310, y=15)
        Button(title_bar,text="✕ Close",font=("Segoe UI",10,"bold"),
               bg="#ef4444",fg="white",cursor="hand2",bd=0,
               padx=10,command=self.root.destroy).place(x=1455,y=13)
        self._tick()

        bg = Frame(self.root, bg="#0a0e27"); bg.pack(fill=BOTH,expand=True)

        # Stat cards
        stats = Frame(bg, bg="#0a0e27",height=65); stats.pack(fill=X,padx=20,pady=10)
        stats.pack_propagate(False)
        self._stat_lbls={}
        for x,bg2,key,init in [
            (0,"#1e3a8a","total","📊 Total: 0"),
            (295,"#065f46","present","✅ Present: 0"),
            (590,"#7f1d1d","absent","❌ Absent: 0"),
            (885,"#713f12","late","⏰ Late: 0"),
        ]:
            card=Frame(stats,bg=bg2,bd=2,relief=RAISED)
            card.place(x=x,y=0,width=278,height=55)
            lbl=Label(card,text=init,font=("Helvetica",13,"bold"),bg=bg2,fg="white")
            lbl.pack(pady=14); self._stat_lbls[key]=lbl

        split=Frame(bg,bg="#0a0e27"); split.pack(fill=BOTH,expand=True,padx=20,pady=5)

        # ── Left form ─────────────────────────────────────────
        lf=LabelFrame(split,text="  📝 Entry Form  ",
                       font=("Helvetica",13,"bold"),fg="#2563eb",
                       bg="#f8fafc",relief=RIDGE,bd=2,width=540)
        lf.pack(side=LEFT,fill=Y,padx=(0,8)); lf.pack_propagate(False)

        ef=Frame(lf,bg="#ffffff"); ef.pack(fill=X,padx=10,pady=8)
        fields=[
            ("Student ID",  self.var_id),
            ("Roll Number", self.var_roll),
            ("Name",        self.var_name),
            ("Department",  self.var_dep),
            ("Time",        self.var_time),
            ("Date (dd-mm-YYYY)", self.var_date),
            ("Lecture/Subject",   self.var_lecture),
            ("Teacher",     self.var_teacher),
        ]
        for i,(lbl,var) in enumerate(fields):
            Label(ef,text=f"{lbl}:",font=("Helvetica",11,"bold"),
                  bg="#ffffff",fg="#475569"
                  ).grid(row=i,column=0,padx=16,pady=8,sticky=W)
            ttk.Entry(ef,textvariable=var,width=28,font=("Helvetica",10)
                      ).grid(row=i,column=1,padx=10,pady=8,sticky=W)

        Label(ef,text="Status:",font=("Helvetica",11,"bold"),
              bg="#ffffff",fg="#475569"
              ).grid(row=8,column=0,padx=16,pady=8,sticky=W)
        st=ttk.Combobox(ef,textvariable=self.var_status,
                         values=["Select Status","Present","Absent","Late"],
                         state="readonly",width=26,font=("Helvetica",10))
        st.current(0); st.grid(row=8,column=1,padx=10,pady=8,sticky=W)

        # ── info box about multi-subject (req 2) ──────────────
        ib=Frame(lf,bg="#dbeafe",bd=1,relief=GROOVE)
        ib.pack(fill=X,padx=10,pady=(0,6))
        Label(ib,
              text="ℹ️  Multiple subjects per day: each subject is tracked\n"
                   "   separately. A student can be Present in OS and Absent\n"
                   "   in DBMS on the same day – no proxy is possible.",
              font=("Helvetica",9),bg="#dbeafe",fg="#1e40af",
              justify=LEFT).pack(padx=8,pady=6)

        bf1=Frame(lf,bg="#f8fafc"); bf1.pack(fill=X,padx=10,pady=4)
        for txt,bg3,hv,cmd in [
            ("💾 Save",   "#10b981","#059669",self._save),
            ("🔄 Update", "#3b82f6","#2563eb",self._update),
            ("↺ Reset",  "#f59e0b","#d97706",self._reset),
        ]:
            b=Button(bf1,text=txt,font=("Helvetica",11,"bold"),
                      bg=bg3,fg="white",cursor="hand2",bd=0,
                      activebackground=hv,command=cmd,width=11,pady=6)
            b.pack(side=LEFT,padx=5)
            b.bind("<Enter>",lambda e,b=b,hv=hv:b.config(bg=hv))
            b.bind("<Leave>",lambda e,b=b,bg=bg3:b.config(bg=bg3))

        bf2=Frame(lf,bg="#f8fafc"); bf2.pack(fill=X,padx=10,pady=4)
        for txt,bg3,hv,cmd in [
            ("📥 Import","#8b5cf6","#7c3aed",self._import),
            ("📤 Export","#06b6d4","#0891b2",self._export),
        ]:
            b=Button(bf2,text=txt,font=("Helvetica",11,"bold"),
                      bg=bg3,fg="white",cursor="hand2",bd=0,
                      activebackground=hv,command=cmd,width=14,pady=6)
            b.pack(side=LEFT,padx=5)
            b.bind("<Enter>",lambda e,b=b,hv=hv:b.config(bg=hv))
            b.bind("<Leave>",lambda e,b=b,bg=bg3:b.config(bg=bg3))

        # ── Right table ───────────────────────────────────────
        rf=LabelFrame(split,text="  📋 Attendance Records  ",
                       font=("Helvetica",13,"bold"),fg="#7c3aed",
                       bg="#f8fafc",relief=RIDGE,bd=2)
        rf.pack(side=LEFT,fill=BOTH,expand=True)

        sf=Frame(rf,bg="#e0e7ff",bd=1,relief=FLAT)
        sf.pack(fill=X,padx=8,pady=8)
        Label(sf,text="🔍",font=("Arial",13),bg="#e0e7ff"
              ).pack(side=LEFT,padx=6,pady=8)
        self._search_by=StringVar(value="Select")
        self._search_txt=StringVar()
        ttk.Combobox(sf,textvariable=self._search_by,
                     values=["Select","ID","Roll","Name","Status","Lecture"],
                     state="readonly",width=10,font=("Helvetica",10)
                     ).pack(side=LEFT,padx=4)
        ttk.Entry(sf,textvariable=self._search_txt,width=18,font=("Helvetica",10)
                  ).pack(side=LEFT,padx=4)

        def _btn(txt,cmd,bg,hv):
            b=Button(sf,text=txt,font=("Helvetica",10,"bold"),
                      bg=bg,fg="white",cursor="hand2",bd=0,command=cmd,padx=8,pady=4)
            b.pack(side=LEFT,padx=4)
            b.bind("<Enter>",lambda e:b.config(bg=hv))
            b.bind("<Leave>",lambda e:b.config(bg=bg))

        _btn("Search",   self._search,    "#4f46e5","#4338ca")
        _btn("Show All", self.fetch_data, "#64748b","#475569")

        Label(sf,text="  Date:",font=("Helvetica",10,"bold"),
              bg="#e0e7ff",fg="#1e40af").pack(side=LEFT,padx=(12,4))
        self._date_filter=StringVar(value=date.today().strftime("%d-%m-%Y"))
        ttk.Entry(sf,textvariable=self._date_filter,width=12,font=("Helvetica",10)
                  ).pack(side=LEFT,padx=4)
        _btn("Filter Date",self._filter_date,"#d97706","#b45309")

        tf=Frame(rf,bg="#ffffff"); tf.pack(fill=BOTH,expand=True,padx=8,pady=(0,8))
        sx=ttk.Scrollbar(tf,orient=HORIZONTAL)
        sy=ttk.Scrollbar(tf,orient=VERTICAL)
        col_keys=[c[0] for c in COLS]
        self.tbl=ttk.Treeview(tf,columns=col_keys,show="headings",
                               xscrollcommand=sx.set,yscrollcommand=sy.set)
        sx.pack(side=BOTTOM,fill=X); sy.pack(side=RIGHT,fill=Y)
        sx.config(command=self.tbl.xview); sy.config(command=self.tbl.yview)
        for label,_,width in COLS:
            self.tbl.heading(label,text=label)
            self.tbl.column(label,width=width,anchor=CENTER,minwidth=40)
        self.tbl.pack(fill=BOTH,expand=True)
        self.tbl.bind("<ButtonRelease>",self._on_select)
        self.tbl.tag_configure("present",background="#f0fdf4",foreground="#166534")
        self.tbl.tag_configure("absent", background="#fef2f2",foreground="#991b1b")
        self.tbl.tag_configure("late",   background="#fffbeb",foreground="#92400e")

        style=ttk.Style(); style.theme_use("clam")
        style.configure("Treeview",background="#ffffff",foreground="#1e293b",
                        fieldbackground="#ffffff",rowheight=26,font=("Helvetica",9))
        style.configure("Treeview.Heading",font=("Helvetica",10,"bold"),
                        background="#7c3aed",foreground="white",relief=FLAT)
        style.map("Treeview",background=[("selected","#a78bfa")])

    def _tick(self):
        try:
            self._dt_lbl.config(text=datetime.now().strftime("🕐 %d/%m/%Y %H:%M:%S"))
            self.root.after(1000,self._tick)
        except: pass

    def _update_stats(self, rows):
        p=sum(1 for r in rows if str(r[6]).lower()=="present")
        a=sum(1 for r in rows if str(r[6]).lower()=="absent")
        l=sum(1 for r in rows if str(r[6]).lower()=="late")
        t=len(rows)
        self._stat_lbls["total"].config(text=f"📊 Total: {t}")
        self._stat_lbls["present"].config(text=f"✅ Present: {p}")
        self._stat_lbls["absent"].config(text=f"❌ Absent: {a}")
        self._stat_lbls["late"].config(text=f"⏰ Late: {l}")

    def _populate(self, rows):
        self.tbl.delete(*self.tbl.get_children())
        for r in rows:
            r=list(r);
            while len(r)<10: r.append("")
            tag=str(r[6]).lower()
            if tag not in ("present","absent","late"): tag=""
            self.tbl.insert("",END,values=r[:10],tags=(tag,))
        self._update_stats(rows)

    # ── Data sources ──────────────────────────────────────────
    def _db_rows(self, where_sql="", params=()):
        """Each row = one attendance record per student per subject per day."""
        sql=("SELECT a.student_id,a.roll_no,a.student_name,a.department,"
             "TIME_FORMAT(a.time_in,'%H:%i:%S'),"
             "DATE_FORMAT(a.date,'%d-%m-%Y'),"
             "a.status,a.subject_name,"
             "COALESCE(s.teacher,'') AS teacher,'' AS pct "
             "FROM attendance a "
             "LEFT JOIN subjects s ON s.subject_name=a.subject_name "
             +where_sql+
             " ORDER BY a.date DESC,a.time_in DESC LIMIT 1000")
        return safe_query(sql,params,fetchall=True) or []

    def _csv_rows(self,date_filter=None):
        rows=[]
        if not os.path.exists(ATTENDANCE_CSV): return rows
        try:
            with open(ATTENDANCE_CSV,"r",newline="",encoding="utf-8",errors="replace") as f:
                for line in csv.reader(f):
                    if len(line)<7: continue
                    if line[0].strip().lower() in ("id","student_id","ae"): continue
                    while len(line)<10: line.append("")
                    if date_filter and line[5].strip()!=date_filter: continue
                    rows.append(line[:10])
        except Exception as e: print(f"[CSV read] {e}")
        return rows

    def fetch_data(self):
        rows=self._db_rows()
        if not rows: rows=self._csv_rows()
        self._populate(rows)

    def _filter_date(self):
        d=self._date_filter.get().strip()
        rows=self._db_rows("WHERE DATE_FORMAT(date,'%d-%m-%Y')=%s",(d,))
        if not rows: rows=self._csv_rows(date_filter=d)
        self._populate(rows)

    def _search(self):
        by=self._search_by.get(); txt=self._search_txt.get().strip()
        if by=="Select" or not txt:
            messagebox.showerror("Error","Select filter and text.",parent=self.root); return
        col_map={"ID":"student_id","Roll":"roll_no","Name":"student_name",
                 "Status":"status","Lecture":"subject_name"}
        csv_idx={"ID":0,"Roll":1,"Name":2,"Status":6,"Lecture":7}
        rows=[]
        db_col=col_map.get(by)
        if db_col:
            rows=self._db_rows(f"WHERE {db_col} LIKE %s",(f"%{txt}%",))
        if not rows:
            ci=csv_idx.get(by,0)
            rows=[r for r in self._csv_rows() if txt.lower() in str(r[ci]).lower()]
        self._populate(rows)

    def _on_select(self,_=None):
        item=self.tbl.item(self.tbl.focus())["values"]
        if not item: return
        item=list(item)+[""]*(10-len(item))
        self.var_id.set(item[0]);    self.var_roll.set(item[1])
        self.var_name.set(item[2]);  self.var_dep.set(item[3])
        self.var_time.set(item[4]);  self.var_date.set(item[5])
        self.var_status.set(item[6]); self.var_lecture.set(item[7])
        self.var_teacher.set(item[8])

    # ── CRUD ─────────────────────────────────────────────────
    def _save(self):
        if not self.var_id.get() or self.var_status.get()=="Select Status":
            messagebox.showerror("Error","ID and Status required.",parent=self.root); return
        d_str=self.var_date.get()
        try:   d=datetime.strptime(d_str,"%d-%m-%Y").date()
        except: d=date.today()
        lecture=self.var_lecture.get().strip() or "General"

        # ── Multi-subject per day (req 2):
        # Unique key is (student_id, subject_name, date) – NOT just (student_id, date)
        exists=safe_query(
            "SELECT id FROM attendance "
            "WHERE student_id=%s AND subject_name=%s AND date=%s",
            (self.var_id.get(),lecture,d), fetchone=True)
        if exists:
            ans=messagebox.askyesno("Already Marked",
                f"Attendance for {self.var_id.get()} in '{lecture}' on {d} already exists.\n"
                "Update status?",parent=self.root)
            if ans:
                safe_query("UPDATE attendance SET status=%s "
                           "WHERE student_id=%s AND subject_name=%s AND date=%s",
                           (self.var_status.get(),self.var_id.get(),lecture,d),commit=True)
                messagebox.showinfo("Updated","Status updated.",parent=self.root)
                self.fetch_data(); return
            else:
                return

        # New record
        safe_query(
            "INSERT INTO attendance "
            "(student_id,roll_no,student_name,department,"
            "subject_name,time_in,date,status,marked_by) "
            "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'manual')",
            (self.var_id.get(),self.var_roll.get(),self.var_name.get(),
             self.var_dep.get(),lecture,self.var_time.get(),d,
             self.var_status.get()),commit=True)

        # CSV (append – multi-lecture OK)
        with open(ATTENDANCE_CSV,"a",newline="",encoding="utf-8") as f:
            csv.writer(f).writerow([
                self.var_id.get(),self.var_roll.get(),
                self.var_name.get(),self.var_dep.get(),
                self.var_time.get(),d_str,
                self.var_status.get(),lecture,
                self.var_teacher.get(),"N/A"])
        messagebox.showinfo("Saved","Attendance saved!",parent=self.root)
        self.fetch_data(); self._reset()

    def _update(self):
        if not self.var_id.get():
            messagebox.showerror("Error","Select a record.",parent=self.root); return
        d_str=self.var_date.get()
        try:   d=datetime.strptime(d_str,"%d-%m-%Y").date()
        except: d=date.today()
        lecture=self.var_lecture.get().strip()
        safe_query(
            "UPDATE attendance SET status=%s "
            "WHERE student_id=%s AND subject_name=%s AND date=%s",
            (self.var_status.get(),self.var_id.get(),lecture,d),commit=True)
        # CSV update
        if os.path.exists(ATTENDANCE_CSV):
            with open(ATTENDANCE_CSV,"r") as f: data=list(csv.reader(f))
            for row in data:
                if (row and row[0]==self.var_id.get() and
                        (len(row)<=7 or row[7]==lecture) and
                        (len(row)<=5 or row[5]==d_str)):
                    row[6]=self.var_status.get(); break
            with open(ATTENDANCE_CSV,"w",newline="") as f:
                csv.writer(f).writerows(data)
        messagebox.showinfo("Updated","Record updated.",parent=self.root)
        self.fetch_data()

    def _reset(self):
        now=datetime.now()
        for v in (self.var_id,self.var_roll,self.var_name,self.var_dep,
                  self.var_teacher): v.set("")
        self.var_status.set("Select Status")
        self.var_time.set(now.strftime("%H:%M:%S"))
        self.var_date.set(now.strftime("%d-%m-%Y"))
        self.var_lecture.set(get_current_lecture_label())

    def _import(self):
        path=filedialog.askopenfilename(title="Select CSV",
            filetypes=[("CSV","*.csv"),("All","*.*")])
        if not path: return
        try:
            import shutil; shutil.copy2(path,ATTENDANCE_CSV)
            messagebox.showinfo("Done","CSV imported!",parent=self.root)
            self.fetch_data()
        except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)

    def _export(self):
        if not os.path.exists(ATTENDANCE_CSV):
            messagebox.showwarning("No Data","No data to export.",parent=self.root); return
        path=filedialog.asksaveasfilename(title="Save CSV",defaultextension=".csv",
            filetypes=[("CSV","*.csv")])
        if path:
            try:
                import shutil; shutil.copy2(ATTENDANCE_CSV,path)
                messagebox.showinfo("Exported",f"Saved:\n{path}",parent=self.root)
            except Exception as e: messagebox.showerror("Error",str(e),parent=self.root)


if __name__ == "__main__":
    root=Tk()
    AttendanceWindow(root)
    root.mainloop()