"""
student_window.py – SmartAttend v2.0
Improved face capture: captures 100 photos with quality checks,
shows live preview inside the window, progress bar.
"""

from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
import cv2, os, threading, numpy as np

from config import safe_query, DATA_DIR, THEME, APP_NAME, CASCADE_PATH

CASCADE_XML = CASCADE_PATH
if not os.path.exists(CASCADE_XML):
    try:
        CASCADE_XML = os.path.join(cv2.data.haarcascades,
                                   "haarcascade_frontalface_default.xml")
    except Exception:
        CASCADE_XML = ""


class StudentWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x820+0+0")
        self.root.title(f"{APP_NAME} – Student Management")
        self.root.configure(bg=THEME["bg_dark"])

        self.var_id      = StringVar(); self.var_name    = StringVar()
        self.var_roll    = StringVar(); self.var_dep     = StringVar()
        self.var_course  = StringVar(); self.var_year    = StringVar()
        self.var_sem     = StringVar(); self.var_div     = StringVar()
        self.var_gender  = StringVar(); self.var_dob     = StringVar()
        self.var_email   = StringVar(); self.var_phone   = StringVar()
        self.var_address = StringVar(); self.var_teacher = StringVar()
        self.var_pphone  = StringVar(); self.var_pemail  = StringVar()
        self.var_photo   = StringVar(value="No")

        self.capture_running = False
        self._cam_img_ref    = None
        self._build_ui()

    def _build_ui(self):
        T = THEME
        bar = Frame(self.root, bg=T["accent"], height=52)
        bar.pack(fill=X); bar.pack_propagate(False)
        Label(bar, text="👨‍🎓  Student Management – Face Enrolment",
              font=("Segoe UI",18,"bold"), bg=T["accent"],
              fg="white").pack(side=LEFT, padx=18, pady=12)
        Button(bar, text="✕ Close", font=("Segoe UI",10,"bold"),
               bg=T["danger"], fg="white", cursor="hand2", bd=0,
               padx=10, command=self.root.destroy
               ).pack(side=RIGHT, padx=12, pady=12)

        main = Frame(self.root, bg=T["bg_dark"])
        main.pack(fill=BOTH, expand=True, padx=10, pady=8)

        # ── LEFT: form ────────────────────────────────────────
        lf = LabelFrame(main, text="  Student Details  ",
                         font=("Segoe UI",11,"bold"), fg=T["accent2"],
                         bg=T["bg_mid"], bd=2, width=600)
        lf.pack(side=LEFT, fill=Y, padx=(0,6))
        lf.pack_propagate(False)
        self._build_form(lf)

        # ── CENTRE: face capture preview ──────────────────────
        cf = LabelFrame(main, text="  📸 Face Capture  ",
                         font=("Segoe UI",11,"bold"), fg="#8b5cf6",
                         bg=T["bg_mid"], bd=2, width=440)
        cf.pack(side=LEFT, fill=Y, padx=(0,6))
        cf.pack_propagate(False)
        self._build_capture(cf)

        # ── RIGHT: table ──────────────────────────────────────
        rf = LabelFrame(main, text="  Student Records  ",
                         font=("Segoe UI",11,"bold"), fg=T["accent"],
                         bg=T["bg_mid"], bd=2)
        rf.pack(side=LEFT, fill=BOTH, expand=True)
        self._build_table(rf)

    # ── Form ─────────────────────────────────────────────────
    def _build_form(self, parent):
        T = THEME
        combo_cfg = {
            "Department":
                (self.var_dep,  ["Select","IOT","COMPUTER","AIML","AIDS","CIVIL"]),
            "Course":
                (self.var_course,["Select","FY","SY","TY","BE"]),
            "Year":
                (self.var_year, ["Select","2022-23","2023-24","2024-25","2025-26"]),
            "Semester":
                (self.var_sem,  ["Select","SEM 1","SEM 2","SEM 3",
                                  "SEM 4","SEM 5","SEM 6","SEM 7","SEM 8"]),
            "Division":
                (self.var_div,  ["Select","A","B","C","D"]),
            "Gender":
                (self.var_gender,["Select","Male","Female","Other"]),
        }
        fields = [
            ("Student ID",  self.var_id,     0,0), ("Name",  self.var_name,   0,2),
            ("Department",  None,            1,0), ("Course",None,            1,2),
            ("Year",        None,            2,0), ("Semester",None,          2,2),
            ("Division",    None,            3,0), ("Roll No",self.var_roll,  3,2),
            ("Gender",      None,            4,0), ("DOB",   self.var_dob,    4,2),
            ("Email",       self.var_email,  5,0), ("Phone", self.var_phone,  5,2),
            ("Parent Phone",self.var_pphone, 6,0), ("Parent Email",self.var_pemail,6,2),
            ("Address",     self.var_address,7,0), ("Teacher",self.var_teacher,7,2),
        ]
        ef = Frame(parent, bg=T["bg_mid"]); ef.pack(fill=X, padx=8, pady=8)
        for label,var,r,c in fields:
            Label(ef, text=label, font=("Segoe UI",9,"bold"),
                  bg=T["bg_mid"], fg=T["text_muted"]
                  ).grid(row=r,column=c,padx=(10,4),pady=6,sticky=W)
            if label in combo_cfg:
                v,vals = combo_cfg[label]
                cb = ttk.Combobox(ef, textvariable=v, values=vals,
                                  state="readonly", width=16,
                                  font=("Segoe UI",9))
                cb.current(0); cb.grid(row=r,column=c+1,padx=(0,10),pady=6,sticky=W)
            else:
                ttk.Entry(ef, textvariable=var, width=18,
                          font=("Segoe UI",9)
                          ).grid(row=r,column=c+1,padx=(0,10),pady=6,sticky=W)

        # Photo radio
        rf2 = Frame(parent, bg=T["bg_mid"]); rf2.pack(fill=X, padx=12, pady=4)
        Label(rf2, text="Photo:", font=("Segoe UI",10,"bold"),
              bg=T["bg_mid"], fg=T["text_muted"]).pack(side=LEFT, padx=(0,8))
        for val,txt in [("Yes","✅ Yes"),("No","❌ No")]:
            Radiobutton(rf2, text=txt, variable=self.var_photo, value=val,
                        font=("Segoe UI",10), bg=T["bg_mid"], fg="white",
                        selectcolor="#1f2937",
                        activebackground=T["bg_mid"]).pack(side=LEFT, padx=6)

        # CRUD buttons
        bf1 = Frame(parent, bg=T["bg_mid"]); bf1.pack(fill=X, padx=8, pady=6)
        for txt,cmd,bg in [("💾 Save",self._save,T["success"]),
                            ("🔄 Update",self._update,T["accent"]),
                            ("🗑 Delete",self._delete,T["danger"]),
                            ("↺ Reset",self._reset,T["warning"])]:
            Button(bf1, text=txt, command=cmd, font=("Segoe UI",9,"bold"),
                   bg=bg, fg="white", cursor="hand2", bd=0,
                   padx=10, pady=6).pack(side=LEFT, padx=4)

    # ── Face capture panel ────────────────────────────────────
    def _build_capture(self, parent):
        T = THEME

        # Live camera preview canvas
        self._cam_canvas = Canvas(parent, bg="#000000",
                                   width=400, height=300,
                                   highlightthickness=2,
                                   highlightbackground="#8b5cf6")
        self._cam_canvas.pack(padx=10, pady=10)
        self._cam_canvas.create_text(200,150,
            text="Camera preview\nappears here",
            fill="#64748b", font=("Segoe UI",12), justify=CENTER)

        # Progress bar + counter
        pf = Frame(parent, bg=T["bg_mid"]); pf.pack(fill=X, padx=10)
        Label(pf, text="Capture progress:",
              font=("Segoe UI",9,"bold"), bg=T["bg_mid"],
              fg=T["text_muted"]).pack(anchor="w")
        self._progress = ttk.Progressbar(pf, mode="determinate",
                                          maximum=100, length=400)
        self._progress.pack(fill=X, pady=4)
        self._prog_lbl = Label(pf, text="0 / 100 photos",
                                font=("Segoe UI",9), bg=T["bg_mid"],
                                fg=T["text_muted"])
        self._prog_lbl.pack(anchor="e")

        # Tips
        tip_frame = Frame(parent, bg="#1a2744", bd=1, relief=GROOVE)
        tip_frame.pack(fill=X, padx=10, pady=6)
        Label(tip_frame, text="📋  Capture Tips for Better Recognition:",
              font=("Segoe UI",9,"bold"), bg="#1a2744",
              fg="#93c5fd").pack(anchor="w", padx=8, pady=(6,2))
        for tip in ["• Keep face well-lit and centred",
                    "• Slowly turn head left/right/up/down",
                    "• Include different expressions",
                    "• Remove glasses if possible",
                    "• 100 photos = much better accuracy"]:
            Label(tip_frame, text=tip, font=("Segoe UI",8),
                  bg="#1a2744", fg="#94a3b8").pack(anchor="w", padx=12)
        Label(tip_frame, text="", bg="#1a2744").pack()

        # Capture buttons
        self._cap_btn = Button(parent,
            text="📸  Start Face Capture (100 photos)",
            font=("Segoe UI",10,"bold"),
            bg="#8b5cf6", fg="white", cursor="hand2", bd=0,
            pady=9, command=self._start_capture)
        self._cap_btn.pack(fill=X, padx=10, pady=4)

        self._upd_btn = Button(parent,
            text="🔄  Update Face Sample",
            font=("Segoe UI",10,"bold"),
            bg="#06b6d4", fg="white", cursor="hand2", bd=0,
            pady=9, command=self._update_photo)
        self._upd_btn.pack(fill=X, padx=10, pady=4)

        self._status_lbl = Label(parent, text="",
                                  font=("Segoe UI",9),
                                  bg=T["bg_mid"], fg=T["success"],
                                  wraplength=400, justify=CENTER)
        self._status_lbl.pack(pady=4)

    # ── Table ────────────────────────────────────────────────
    def _build_table(self, parent):
        T = THEME
        sf = Frame(parent, bg=T["bg_card"]); sf.pack(fill=X, padx=8, pady=8)
        self._search_by  = StringVar(value="Select")
        self._search_txt = StringVar()
        ttk.Combobox(sf, textvariable=self._search_by,
                     values=["Select","Student ID","Name","Roll No","Phone","Email"],
                     state="readonly", width=13,
                     font=("Segoe UI",9)).pack(side=LEFT,padx=6,pady=6)
        ttk.Entry(sf, textvariable=self._search_txt,
                  width=18, font=("Segoe UI",9)).pack(side=LEFT,padx=4)
        Button(sf, text="🔎 Search", command=self._search,
               font=("Segoe UI",9,"bold"),
               bg=T["accent2"], fg="white", bd=0,
               padx=8, pady=4, cursor="hand2").pack(side=LEFT,padx=4)
        Button(sf, text="Show All", command=self._fetch,
               font=("Segoe UI",9,"bold"),
               bg=T["text_muted"], fg="white", bd=0,
               padx=8, pady=4, cursor="hand2").pack(side=LEFT,padx=4)

        cols = ("id","name","roll","dep","course","sem","div","gender",
                "email","phone","teacher","photo")
        sx   = ttk.Scrollbar(parent, orient=HORIZONTAL)
        sy   = ttk.Scrollbar(parent, orient=VERTICAL)
        self.table = ttk.Treeview(parent, columns=cols, show="headings",
                                   xscrollcommand=sx.set, yscrollcommand=sy.set)
        sx.pack(side=BOTTOM,fill=X); sy.pack(side=RIGHT,fill=Y)
        sx.config(command=self.table.xview); sy.config(command=self.table.yview)
        for col,hdr,w in zip(cols,
                ["ID","Name","Roll","Dept","Course","Sem","Div","Gender",
                 "Email","Phone","Teacher","Photo"],
                [70,140,60,90,70,60,50,65,145,95,110,55]):
            self.table.heading(col,text=hdr)
            self.table.column(col,width=w,anchor=CENTER)
        self.table.pack(fill=BOTH,expand=True,padx=8,pady=(0,8))
        self.table.bind("<ButtonRelease>",self._on_select)

        style = ttk.Style(); style.configure("Treeview",
            background=T["bg_card"],foreground=T["text_main"],
            fieldbackground=T["bg_card"],rowheight=26,font=("Segoe UI",9))
        style.configure("Treeview.Heading",
            background=T["accent"],foreground="white",
            font=("Segoe UI",9,"bold"))
        style.map("Treeview",background=[("selected",T["accent2"])])
        self._fetch()

    # ── DB ops ────────────────────────────────────────────────
    def _save(self):
        if not self.var_id.get() or not self.var_name.get():
            messagebox.showerror("Error","ID and Name required.",parent=self.root); return
        r = safe_query(
            """INSERT INTO students
               (student_id,name,roll_no,department,course,year,semester,
                division,gender,dob,email,phone,address,teacher,
                parent_phone,parent_email,photo_status)
               VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (self.var_id.get(),self.var_name.get(),self.var_roll.get(),
             self.var_dep.get(),self.var_course.get(),self.var_year.get(),
             self.var_sem.get(),self.var_div.get(),self.var_gender.get(),
             self.var_dob.get(),self.var_email.get(),self.var_phone.get(),
             self.var_address.get(),self.var_teacher.get(),
             self.var_pphone.get(),self.var_pemail.get(),
             self.var_photo.get()), commit=True)
        if r:
            messagebox.showinfo("Saved","Student saved!",parent=self.root)
            self._fetch(); self._reset()
        else:
            messagebox.showerror("Error",
                "Could not save. Check DB connection.",parent=self.root)

    def _update(self):
        if not self.var_id.get():
            messagebox.showerror("Error","Select a student.",parent=self.root); return
        safe_query(
            """UPDATE students SET name=%s,roll_no=%s,department=%s,course=%s,
               year=%s,semester=%s,division=%s,gender=%s,dob=%s,email=%s,
               phone=%s,address=%s,teacher=%s,parent_phone=%s,parent_email=%s,
               photo_status=%s WHERE student_id=%s""",
            (self.var_name.get(),self.var_roll.get(),self.var_dep.get(),
             self.var_course.get(),self.var_year.get(),self.var_sem.get(),
             self.var_div.get(),self.var_gender.get(),self.var_dob.get(),
             self.var_email.get(),self.var_phone.get(),self.var_address.get(),
             self.var_teacher.get(),self.var_pphone.get(),self.var_pemail.get(),
             self.var_photo.get(),self.var_id.get()), commit=True)
        messagebox.showinfo("Updated","Student updated!",parent=self.root)
        self._fetch()

    def _delete(self):
        if not self.var_id.get():
            messagebox.showerror("Error","Select a student.",parent=self.root); return
        if messagebox.askyesno("Confirm","Delete this student?",parent=self.root):
            safe_query("DELETE FROM students WHERE student_id=%s",
                       (self.var_id.get(),),commit=True)
            messagebox.showinfo("Deleted","Student removed.",parent=self.root)
            self._fetch(); self._reset()

    def _reset(self):
        for v in (self.var_id,self.var_name,self.var_roll,self.var_dob,
                  self.var_email,self.var_phone,self.var_address,
                  self.var_teacher,self.var_pphone,self.var_pemail):
            v.set("")
        for v in (self.var_dep,self.var_course,self.var_year,
                  self.var_sem,self.var_div,self.var_gender):
            v.set("Select")
        self.var_photo.set("No")

    def _fetch(self):
        rows = safe_query(
            "SELECT student_id,name,roll_no,department,course,semester,"
            "division,gender,email,phone,teacher,photo_status "
            "FROM students ORDER BY name", fetchall=True) or []
        self.table.delete(*self.table.get_children())
        for r in rows:
            self.table.insert("",END,values=r)

    def _search(self):
        by  = self._search_by.get(); txt = self._search_txt.get().strip()
        if by=="Select" or not txt:
            messagebox.showerror("Error","Select filter and text.",
                                  parent=self.root); return
        col = {"Student ID":"student_id","Name":"name","Roll No":"roll_no",
               "Phone":"phone","Email":"email"}.get(by,"student_id")
        rows = safe_query(
            f"SELECT student_id,name,roll_no,department,course,semester,"
            f"division,gender,email,phone,teacher,photo_status "
            f"FROM students WHERE {col} LIKE %s",
            (f"%{txt}%",), fetchall=True) or []
        self.table.delete(*self.table.get_children())
        for r in rows: self.table.insert("",END,values=r)

    def _on_select(self,_=None):
        row = self.table.item(self.table.focus())["values"]
        if not row: return
        self.var_id.set(row[0]);   self.var_name.set(row[1])
        self.var_roll.set(row[2]); self.var_dep.set(row[3])
        self.var_course.set(row[4]);self.var_sem.set(row[5])
        self.var_div.set(row[6]);  self.var_gender.set(row[7])
        self.var_email.set(row[8]);self.var_phone.set(row[9])
        self.var_teacher.set(row[10]);self.var_photo.set(row[11])

    # ── Face capture (improved – req 6) ──────────────────────
    def _start_capture(self):
        if not self.var_id.get():
            messagebox.showerror("Error","Enter Student ID first.",
                                  parent=self.root); return
        if self.capture_running:
            messagebox.showwarning("Busy","Capture already running.",
                                    parent=self.root); return
        threading.Thread(target=self._capture_thread,
                         args=(self.var_id.get(), False), daemon=True).start()

    def _update_photo(self):
        if not self.var_id.get():
            messagebox.showerror("Error","Select a student first.",
                                  parent=self.root); return
        if self.capture_running:
            messagebox.showwarning("Busy","Capture already running.",
                                    parent=self.root); return
        threading.Thread(target=self._capture_thread,
                         args=(self.var_id.get(), True), daemon=True).start()

    def _capture_thread(self, student_id: str, update_mode: bool):
        """
        Improved capture:
        - 100 photos (vs 50 before)
        - Quality filter: skip blurry frames (Laplacian variance < 80)
        - Multi-angle prompt on screen
        - Live preview streamed into _cam_canvas
        - CLAHE preprocessing before saving
        """
        self.capture_running = True
        TARGET = 100

        self.root.after(0, self._status_lbl.config,
                        {"text":"📸 Starting camera…","fg":"#fbbf24"})
        self.root.after(0, self._cap_btn.config,  {"state":DISABLED})
        self.root.after(0, self._upd_btn.config,  {"state":DISABLED})
        self.root.after(0, self._progress.config, {"value":0})

        try:
            cascade = cv2.CascadeClassifier(CASCADE_XML)
            if cascade.empty():
                raise FileNotFoundError("Haar cascade not found.")

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                raise RuntimeError("Cannot open camera.")

            os.makedirs(DATA_DIR, exist_ok=True)

            # If update mode, remove old photos for this student
            if update_mode:
                for f in os.listdir(DATA_DIR):
                    if f.startswith(f"user.{student_id}."):
                        os.remove(os.path.join(DATA_DIR, f))

            clahe   = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))
            img_id  = 0
            angles  = ["Look STRAIGHT", "Turn LEFT", "Turn RIGHT",
                       "Look UP", "Look DOWN", "SMILE ☺",
                       "Look STRAIGHT (no glasses if any)"]

            while img_id < TARGET:
                ret, frame = cap.read()
                if not ret: break

                gray   = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray_e = cv2.equalizeHist(gray)
                faces  = cascade.detectMultiScale(
                    gray_e, scaleFactor=1.1, minNeighbors=5,
                    minSize=(100,100))

                angle_hint = angles[min(img_id//(TARGET//len(angles)),
                                        len(angles)-1)]

                for (x,y,w,h) in faces:
                    roi = gray[y:y+h, x:x+w]
                    # Quality check: skip blurry frames
                    blur = cv2.Laplacian(roi, cv2.CV_64F).var()
                    if blur < 60:
                        cv2.putText(frame,"⚠ Blurry – move closer",
                                    (x,y-8),cv2.FONT_HERSHEY_SIMPLEX,
                                    0.7,(0,0,255),2)
                        continue

                    img_id += 1
                    # Preprocess before saving
                    roi_enh = clahe.apply(cv2.resize(roi,(200,200)))
                    fname   = os.path.join(DATA_DIR,
                                f"user.{student_id}.{img_id}.jpg")
                    cv2.imwrite(fname, roi_enh)

                    cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)
                    cv2.putText(frame,f"✓ {img_id}/{TARGET}",
                                (x,y-8),cv2.FONT_HERSHEY_SIMPLEX,
                                0.7,(0,255,0),2)
                    break   # one face per frame

                # Overlay instructions
                cv2.putText(frame, angle_hint,
                            (10, frame.shape[0]-45),
                            cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,255,255),2)
                cv2.putText(frame,
                            f"Captured: {img_id}/{TARGET}  |  Press ESC to stop",
                            (10, frame.shape[0]-15),
                            cv2.FONT_HERSHEY_SIMPLEX,0.55,(200,200,200),1)

                # Stream preview into the tkinter canvas
                self._stream_to_canvas(frame)

                # Update progress bar
                pct = int(img_id/TARGET*100)
                self.root.after(0, self._progress.config, {"value":pct})
                self.root.after(0, self._prog_lbl.config,
                                {"text":f"{img_id} / {TARGET} photos"})
                self.root.after(0, self._status_lbl.config,
                    {"text":f"📸 Capturing… {angle_hint}",
                     "fg":"#06b6d4"})

                if cv2.waitKey(1) == 27:  # ESC
                    break

            cap.release()
            cv2.destroyAllWindows()

            if img_id >= TARGET * 0.5:   # at least 50% done = success
                safe_query(
                    "UPDATE students SET photo_status='Yes' WHERE student_id=%s",
                    (student_id,), commit=True)
                self.root.after(0, self._fetch)
                self.root.after(0, self._status_lbl.config,
                    {"text":f"✅ {img_id} photos captured!\n"
                             "Run Train AI Model to activate recognition.",
                     "fg":"#10b981"})
                self.root.after(0, self._progress.config, {"value":100})
                self.root.after(0, self._prog_lbl.config,
                                {"text":f"{img_id} / {TARGET} photos"})
                self.root.after(0, messagebox.showinfo, "Capture Done",
                    f"✅ {img_id} photos captured for {student_id}\n\n"
                    "NEXT STEP:\n"
                    "Dashboard → 🧠 Train AI Model → Start Training\n\n"
                    "This updates the recognition model with the new face.")
            else:
                self.root.after(0, self._status_lbl.config,
                    {"text":f"⚠ Only {img_id} photos. Ensure face is visible.",
                     "fg":"#f59e0b"})

        except Exception as e:
            self.root.after(0, messagebox.showerror, "Error", str(e))
            self.root.after(0, self._status_lbl.config,
                            {"text":f"❌ {e}","fg":"#ef4444"})
        finally:
            self.capture_running = False
            self.root.after(0, self._cap_btn.config, {"state":NORMAL})
            self.root.after(0, self._upd_btn.config, {"state":NORMAL})
            # Clear camera preview
            self.root.after(0, self._cam_canvas.delete, "all")
            self.root.after(0, self._cam_canvas.create_text,
                            200,150, *({"text":"Capture complete",
                                        "fill":"#10b981",
                                        "font":("Segoe UI",12)},))

    def _stream_to_canvas(self, frame):
        """Convert OpenCV frame → PhotoImage and display in canvas."""
        try:
            from PIL import Image, ImageTk
            h, w = frame.shape[:2]
            scale = min(400/w, 300/h)
            nw, nh = int(w*scale), int(h*scale)
            rgb    = cv2.cvtColor(cv2.resize(frame,(nw,nh)), cv2.COLOR_BGR2RGB)
            img    = Image.fromarray(rgb)
            tk_img = ImageTk.PhotoImage(img)
            self._cam_img_ref = tk_img   # prevent GC
            self.root.after(0, self._draw_cam, tk_img, nw, nh)
        except Exception:
            pass

    def _draw_cam(self, tk_img, w, h):
        self._cam_canvas.config(width=w, height=h)
        self._cam_canvas.delete("all")
        self._cam_canvas.create_image(0, 0, anchor="nw", image=tk_img)
