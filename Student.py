"""
Student.py – SmartAttend
Student management with full photo capture using the uploaded UI style.
"""

from tkinter import *
from tkinter import ttk, messagebox
import mysql.connector
import cv2
import os
import threading

# ── DB config – update password/port to match your setup ─────
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "root"
DB_NAME = "attendance_management"
DB_PORT = 3306          # change to 3307 if needed

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
DATA_DIR    = os.path.join(BASE_DIR, "data")
CASCADE_XML = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")

# ── Colour palette (matches your uploaded UI) ─────────────────
BG_COLOR      = "#0f172a"
SURFACE_COLOR = "#1e293b"
ACCENT_COLOR  = "#6366f1"
SUCCESS_COLOR = "#10b981"
ERROR_COLOR   = "#ef4444"
WARNING_COLOR = "#f59e0b"
TEXT_COLOR    = "#f1f5f9"
TEXT_MUTED    = "#94a3b8"
BORDER_COLOR  = "#334155"


def _db():
    return mysql.connector.connect(
        host=DB_HOST, user=DB_USER,
        password=DB_PASS, database=DB_NAME, port=DB_PORT)


def _btn(parent, text, cmd, bg=ACCENT_COLOR, fg="white", width=12):
    b = Button(parent, text=text, command=cmd,
               font=("Segoe UI", 10, "bold"),
               bg=bg, fg=fg, cursor="hand2",
               bd=0, padx=10, pady=7, width=width,
               activebackground=bg, relief=FLAT)
    b.bind("<Enter>", lambda _: b.config(bg=_darken(bg)))
    b.bind("<Leave>", lambda _: b.config(bg=bg))
    return b


def _darken(hex_col):
    """Simple darkening for hover."""
    h = hex_col.lstrip("#")
    r, g, b = (max(0, int(h[i:i+2], 16) - 25) for i in (0, 2, 4))
    return f"#{r:02x}{g:02x}{b:02x}"


def _entry(parent, var, width=28):
    e = Entry(parent, textvariable=var, width=width,
              font=("Segoe UI", 10),
              bg="#1f2937", fg=TEXT_COLOR,
              insertbackground=TEXT_COLOR,
              relief=FLAT, bd=6)
    return e


def _combo(parent, var, values, width=18):
    cb = ttk.Combobox(parent, textvariable=var,
                      values=values, state="readonly",
                      width=width, font=("Segoe UI", 10))
    cb.current(0)
    return cb


class Student:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1530x790+0+0")
        self.root.title("Student Management")
        self.root.configure(bg=BG_COLOR)

        # ── Form variables ────────────────────────────────────
        self.var_DEP     = StringVar()
        self.var_Course  = StringVar()
        self.var_Year    = StringVar()
        self.var_SEM     = StringVar()
        self.var_ID      = StringVar()
        self.var_Name    = StringVar()
        self.var_Div     = StringVar()
        self.var_Roll_No = StringVar()
        self.var_Gender  = StringVar()
        self.var_DOB     = StringVar()
        self.var_Email   = StringVar()
        self.var_Phone   = StringVar()
        self.var_Address = StringVar()
        self.var_Teacher = StringVar()
        self.var_Photo   = StringVar(value="No")

        self.search_var    = StringVar()
        self.search_txt    = StringVar()
        self.capture_running = False

        self._build_ui()
        self.fetch_data()

    # ══════════════════════════════════════════════════════════
    #   UI
    # ══════════════════════════════════════════════════════════
    def _build_ui(self):
        # ── Header bar ───────────────────────────────────────
        header = Frame(self.root, bg=SURFACE_COLOR, height=60)
        header.pack(fill=X)
        header.pack_propagate(False)
        Label(header, text="👨‍🎓  STUDENT MANAGEMENT",
              font=("Segoe UI", 16, "bold"),
              bg=SURFACE_COLOR, fg=TEXT_COLOR).pack(side=LEFT, padx=40, pady=15)

        self._clock_lbl = Label(header, text="",
                                font=("Segoe UI", 10),
                                bg=SURFACE_COLOR, fg=TEXT_MUTED)
        self._clock_lbl.pack(side=RIGHT, padx=20)
        self._tick()

        # ── Body ─────────────────────────────────────────────
        body = Frame(self.root, bg=BG_COLOR)
        body.pack(fill=BOTH, expand=True, padx=20, pady=15)

        # ── LEFT: form card ───────────────────────────────────
        form_card = Frame(body, bg=SURFACE_COLOR, padx=25, pady=20)
        form_card.pack(side=LEFT, fill=Y, padx=(0, 15))

        Label(form_card, text="Registration Details",
              font=("Segoe UI", 13, "bold"),
              bg=SURFACE_COLOR, fg=ACCENT_COLOR
              ).grid(row=0, column=0, columnspan=2, sticky=W, pady=(0, 15))

        # Field definitions: (label, variable, row, combo_values or None)
        fields = [
            ("Department",  self.var_DEP,     1,  ["Select","IOT","COMPUTER","AIDS","AIML","CIVIL","MECHANICAL"]),
            ("Course",      self.var_Course,  2,  ["Select","FY","SY","TY","BE"]),
            ("Year",        self.var_Year,    3,  ["Select","2022-23","2023-24","2024-25","2025-26"]),
            ("Semester",    self.var_SEM,     4,  ["Select","SEM 1","SEM 2","SEM 3","SEM 4","SEM 5","SEM 6","SEM 7","SEM 8"]),
            ("Student ID",  self.var_ID,      5,  None),
            ("Name",        self.var_Name,    6,  None),
            ("Roll No",     self.var_Roll_No, 7,  None),
            ("Division",    self.var_Div,     8,  ["Select","A","B","C","D"]),
            ("Gender",      self.var_Gender,  9,  ["Select","Male","Female","Other"]),
            ("DOB",         self.var_DOB,     10, None),
            ("Email",       self.var_Email,   11, None),
            ("Phone",       self.var_Phone,   12, None),
            ("Address",     self.var_Address, 13, None),
            ("Teacher",     self.var_Teacher, 14, None),
        ]

        for lbl, var, row, vals in fields:
            Label(form_card, text=lbl,
                  font=("Segoe UI", 10),
                  bg=SURFACE_COLOR, fg=TEXT_MUTED
                  ).grid(row=row, column=0, sticky=W, pady=5, padx=(0, 12))
            if vals:
                _combo(form_card, var, vals).grid(row=row, column=1, sticky=W, pady=5)
            else:
                _entry(form_card, var).grid(row=row, column=1, sticky=W, pady=5)

        # Photo radio buttons
        rf = Frame(form_card, bg=SURFACE_COLOR)
        rf.grid(row=15, column=0, columnspan=2, sticky=W, pady=8)
        Label(rf, text="Photo Sample:",
              font=("Segoe UI", 10),
              bg=SURFACE_COLOR, fg=TEXT_MUTED).pack(side=LEFT, padx=(0, 10))
        for val, txt in [("Yes", "✅ Yes"), ("No", "❌ No")]:
            Radiobutton(rf, text=txt, variable=self.var_Photo, value=val,
                        font=("Segoe UI", 10),
                        bg=SURFACE_COLOR, fg=TEXT_COLOR,
                        selectcolor=BORDER_COLOR,
                        activebackground=SURFACE_COLOR).pack(side=LEFT, padx=6)

        # Action buttons row 1
        btn_f1 = Frame(form_card, bg=SURFACE_COLOR)
        btn_f1.grid(row=16, column=0, columnspan=2, sticky=W, pady=(12, 4))
        _btn(btn_f1, "💾 Save",   self.add_data,    SUCCESS_COLOR).pack(side=LEFT, padx=4)
        _btn(btn_f1, "🔄 Update", self.update_data, ACCENT_COLOR ).pack(side=LEFT, padx=4)
        _btn(btn_f1, "🗑 Delete", self.delete_data, ERROR_COLOR  ).pack(side=LEFT, padx=4)
        _btn(btn_f1, "↺ Reset",  self.reset_data,  WARNING_COLOR).pack(side=LEFT, padx=4)

        # Action buttons row 2 – photo capture
        btn_f2 = Frame(form_card, bg=SURFACE_COLOR)
        btn_f2.grid(row=17, column=0, columnspan=2, sticky=W, pady=4)
        _btn(btn_f2, "📸 Take Photo Sample",   self.generate_dataset,    "#8b5cf6", width=20).pack(side=LEFT, padx=4)
        _btn(btn_f2, "🔄 Update Photo Sample", self.update_photo_sample, "#06b6d4", width=20).pack(side=LEFT, padx=4)

        # Photo status indicator
        self._photo_status = Label(form_card, text="",
                                    font=("Segoe UI", 9),
                                    bg=SURFACE_COLOR, fg=SUCCESS_COLOR)
        self._photo_status.grid(row=18, column=0, columnspan=2, sticky=W, pady=2)

        # ── RIGHT: search + table ─────────────────────────────
        table_card = Frame(body, bg=SURFACE_COLOR)
        table_card.pack(side=RIGHT, fill=BOTH, expand=True)

        # Search bar
        search_frame = Frame(table_card, bg=SURFACE_COLOR)
        search_frame.pack(fill=X, padx=15, pady=15)

        Label(search_frame, text="🔍  Search:",
              font=("Segoe UI", 10, "bold"),
              bg=SURFACE_COLOR, fg=TEXT_COLOR).pack(side=LEFT)

        _combo(search_frame, self.search_var,
               ["Select", "Student ID", "Name", "Roll No", "Phone", "Email"],
               width=14).pack(side=LEFT, padx=6)

        _entry(search_frame, self.search_txt, width=22).pack(side=LEFT, padx=4)

        _btn(search_frame, "Search",   self.search_data, ACCENT_COLOR, width=10).pack(side=LEFT, padx=4)
        _btn(search_frame, "Show All", self.fetch_data,  BORDER_COLOR, width=10).pack(side=LEFT, padx=4)

        # Treeview
        cols = ("ID", "Name", "Dept", "Course", "Year", "Sem",
                "Roll", "Div", "Gender", "DOB", "Email", "Phone",
                "Address", "Teacher", "Photo")

        sx = ttk.Scrollbar(table_card, orient=HORIZONTAL)
        sy = ttk.Scrollbar(table_card, orient=VERTICAL)

        self.student_table = ttk.Treeview(
            table_card, columns=cols, show="headings",
            xscrollcommand=sx.set, yscrollcommand=sy.set)

        sx.pack(side=BOTTOM, fill=X)
        sy.pack(side=RIGHT,  fill=Y)
        sx.config(command=self.student_table.xview)
        sy.config(command=self.student_table.yview)

        hdrs   = ["ID","Name","Dept","Course","Year","Sem",
                  "Roll","Div","Gender","DOB","Email","Phone",
                  "Address","Teacher","Photo"]
        widths = [70, 130, 90, 70, 80, 70,
                  70, 50, 70, 90, 140, 100,
                  120, 110, 60]
        for col, hdr, w in zip(cols, hdrs, widths):
            self.student_table.heading(col, text=hdr)
            self.student_table.column(col, width=w, anchor=CENTER)

        self.student_table.pack(fill=BOTH, expand=True, padx=10, pady=(0, 10))
        self.student_table.bind("<ButtonRelease>", self.get_cursor)

        # Table styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background=SURFACE_COLOR,
                        foreground=TEXT_COLOR,
                        fieldbackground=SURFACE_COLOR,
                        rowheight=26,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background=ACCENT_COLOR,
                        foreground="white",
                        font=("Segoe UI", 10, "bold"),
                        relief=FLAT)
        style.map("Treeview",
                  background=[("selected", "#4f46e5")],
                  foreground=[("selected", "white")])

    # ══════════════════════════════════════════════════════════
    #   DATABASE OPERATIONS
    # ══════════════════════════════════════════════════════════
    def add_data(self):
        if not self.var_ID.get() or not self.var_Name.get() or self.var_DEP.get() == "Select":
            messagebox.showerror("Error", "Department, Student ID and Name are required.",
                                 parent=self.root)
            return
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute(
                "INSERT INTO student(Dep,Course,Year,Sem,ID,Name,Div,Roll_No,"
                "Gender,DOB,Email,Phone,Address,Teacher,Photo) "
                "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (self.var_DEP.get(), self.var_Course.get(), self.var_Year.get(),
                 self.var_SEM.get(), self.var_ID.get(), self.var_Name.get(),
                 self.var_Div.get(), self.var_Roll_No.get(), self.var_Gender.get(),
                 self.var_DOB.get(), self.var_Email.get(), self.var_Phone.get(),
                 self.var_Address.get(), self.var_Teacher.get(), self.var_Photo.get()))
            conn.commit(); conn.close()
            self.fetch_data()
            messagebox.showinfo("Success", "✅ Student added successfully!", parent=self.root)
        except mysql.connector.IntegrityError:
            messagebox.showerror("Error", "Student ID already exists!", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.root)

    def fetch_data(self):
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute(
                "SELECT ID,Name,Dep,Course,Year,Sem,Roll_No,Div,"
                "Gender,DOB,Email,Phone,Address,Teacher,Photo FROM student")
            rows = cur.fetchall(); conn.close()
            self.student_table.delete(*self.student_table.get_children())
            for row in rows:
                self.student_table.insert("", END, values=row)
        except Exception as e:
            print(f"[Student] fetch error: {e}")

    def get_cursor(self, _=None):
        row = self.student_table.item(self.student_table.focus())["values"]
        if not row:
            return
        (self.var_ID.set(row[0]),      self.var_Name.set(row[1]),
         self.var_DEP.set(row[2]),     self.var_Course.set(row[3]),
         self.var_Year.set(row[4]),    self.var_SEM.set(row[5]),
         self.var_Roll_No.set(row[6]), self.var_Div.set(row[7]),
         self.var_Gender.set(row[8]),  self.var_DOB.set(row[9]),
         self.var_Email.set(row[10]),  self.var_Phone.set(row[11]),
         self.var_Address.set(row[12]),self.var_Teacher.set(row[13]),
         self.var_Photo.set(row[14]))

    def update_data(self):
        if not self.var_ID.get():
            messagebox.showerror("Error", "Select a student first.", parent=self.root)
            return
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute(
                "UPDATE student SET Dep=%s,Course=%s,Year=%s,Sem=%s,Name=%s,"
                "Div=%s,Roll_No=%s,Gender=%s,DOB=%s,Email=%s,Phone=%s,"
                "Address=%s,Teacher=%s,Photo=%s WHERE ID=%s",
                (self.var_DEP.get(), self.var_Course.get(), self.var_Year.get(),
                 self.var_SEM.get(), self.var_Name.get(), self.var_Div.get(),
                 self.var_Roll_No.get(), self.var_Gender.get(), self.var_DOB.get(),
                 self.var_Email.get(), self.var_Phone.get(), self.var_Address.get(),
                 self.var_Teacher.get(), self.var_Photo.get(), self.var_ID.get()))
            conn.commit(); conn.close()
            self.fetch_data()
            messagebox.showinfo("Updated", "✅ Student updated!", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.root)

    def delete_data(self):
        if not self.var_ID.get():
            messagebox.showerror("Error", "Select a student first.", parent=self.root)
            return
        if not messagebox.askyesno("Confirm", "Delete this student record?", parent=self.root):
            return
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute("DELETE FROM student WHERE ID=%s", (self.var_ID.get(),))
            conn.commit(); conn.close()
            self.fetch_data()
            self.reset_data()
            messagebox.showinfo("Deleted", "Student removed.", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.root)

    def reset_data(self):
        for v in (self.var_ID, self.var_Name, self.var_Roll_No, self.var_DOB,
                  self.var_Email, self.var_Phone, self.var_Address, self.var_Teacher):
            v.set("")
        for v in (self.var_DEP, self.var_Course, self.var_Year, self.var_SEM,
                  self.var_Div, self.var_Gender):
            v.set("Select")
        self.var_Photo.set("No")
        self._photo_status.config(text="")

    def search_data(self):
        by  = self.search_var.get()
        txt = self.search_txt.get().strip()
        if by == "Select" or not txt:
            messagebox.showerror("Error", "Select a filter and enter search text.",
                                 parent=self.root)
            return
        col_map = {
            "Student ID": "ID", "Name": "Name",
            "Roll No": "Roll_No", "Phone": "Phone", "Email": "Email"}
        col = col_map.get(by, "ID")
        try:
            conn = _db(); cur = conn.cursor()
            cur.execute(
                f"SELECT ID,Name,Dep,Course,Year,Sem,Roll_No,Div,"
                f"Gender,DOB,Email,Phone,Address,Teacher,Photo "
                f"FROM student WHERE {col} LIKE %s",
                (f"%{txt}%",))
            rows = cur.fetchall(); conn.close()
            self.student_table.delete(*self.student_table.get_children())
            for row in rows:
                self.student_table.insert("", END, values=row)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.root)

    # ══════════════════════════════════════════════════════════
    #   PHOTO / FACE DATASET CAPTURE
    # ══════════════════════════════════════════════════════════
    def _load_cascade(self):
        path = CASCADE_XML
        if not os.path.exists(path):
            path = os.path.join(cv2.data.haarcascades,
                                "haarcascade_frontalface_default.xml")
        fc = cv2.CascadeClassifier(path)
        if fc.empty():
            raise FileNotFoundError("haarcascade_frontalface_default.xml not found.")
        return fc

    def _capture_images(self, student_id: str, success_msg: str):
        """Background thread: opens webcam, captures 50 face samples."""
        cap = None
        try:
            fc  = self._load_cascade()
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self._ui(messagebox.showerror, "Camera Error",
                         "Cannot access webcam.", parent=self.root)
                return

            os.makedirs(DATA_DIR, exist_ok=True)
            img_id = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = fc.detectMultiScale(gray, 1.3, 5)

                for (x, y, w, h) in faces:
                    img_id += 1
                    face = cv2.resize(gray[y:y+h, x:x+w], (450, 450))

                    # Save as user.<student_id>.<img_id>.jpg
                    fname = os.path.join(DATA_DIR,
                                         f"user.{student_id}.{img_id}.jpg")
                    cv2.imwrite(fname, face)

                    # Overlay counter on preview
                    cv2.putText(face, f"Captured: {img_id}/50",
                                (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                                0.9, (255, 255, 255), 2)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, f"Capturing {img_id}/50", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                cv2.imshow("Face Capture – Press Enter to finish early", frame)

                key = cv2.waitKey(1)
                if key == 13 or img_id >= 50:   # Enter or 50 images
                    break

            if img_id > 0:
                # Update photo status in DB
                try:
                    conn = _db(); cur = conn.cursor()
                    cur.execute("UPDATE student SET Photo='Yes' WHERE ID=%s",
                                (student_id,))
                    conn.commit(); conn.close()
                except Exception:
                    pass
                self._ui(self._photo_status.config,
                         text=f"✅ {img_id} photos captured for ID {student_id}")
                self._ui(messagebox.showinfo, "Done", success_msg)
                self._ui(self.fetch_data)
            else:
                self._ui(messagebox.showwarning, "No Photos",
                         "No face detected. Make sure your face is visible.",
                         parent=self.root)

        except Exception as e:
            self._ui(messagebox.showerror, "Error", str(e))
        finally:
            if cap and cap.isOpened():
                cap.release()
            cv2.destroyAllWindows()
            self._ui(self._finish_capture)

    def _ui(self, fn, *args, **kwargs):
        """Schedule a call on the Tk main thread."""
        self.root.after(0, lambda: fn(*args, **kwargs))

    def _finish_capture(self):
        self.capture_running = False

    def _start_capture(self, student_id: str, msg: str):
        if self.capture_running:
            messagebox.showwarning("Busy",
                                   "Camera is already capturing. Please wait.",
                                   parent=self.root)
            return
        self.capture_running = True
        self._photo_status.config(text="📸 Capturing… look at the camera")
        threading.Thread(target=self._capture_images,
                         args=(student_id, msg), daemon=True).start()

    def generate_dataset(self):
        """Take fresh photo sample for the entered student."""
        if not self.var_ID.get() or not self.var_Name.get():
            messagebox.showerror("Error",
                                 "Enter Student ID and Name before taking photos.",
                                 parent=self.root)
            return
        self._start_capture(self.var_ID.get(),
                            f"✅ Photo sample captured for {self.var_Name.get()}!\n"
                            f"You can now train the model.")

    def update_photo_sample(self):
        """Recapture photos for a student already in the DB."""
        if not self.var_ID.get():
            messagebox.showerror("Error",
                                 "Select a student first.",
                                 parent=self.root)
            return
        self._start_capture(self.var_ID.get(),
                            f"✅ Photo sample updated for ID {self.var_ID.get()}!")

    # ── Clock ─────────────────────────────────────────────────
    def _tick(self):
        from datetime import datetime
        self._clock_lbl.config(
            text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.root.after(1000, self._tick)


# ── Standalone run ────────────────────────────────────────────
if __name__ == "__main__":
    root = Tk()
    Student(root)
    root.mainloop()
