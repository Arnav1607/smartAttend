"""
qr_window.py – SmartAttend v2.0
QR attendance manager with 4 demo students (req 4) + on/off scanner.
"""

from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
import threading, os, csv

from config    import ATTENDANCE_CSV, APP_NAME, safe_query, DATA_DIR
from timetable import get_current_subject_local, get_current_lecture_label

try:
    import qrcode
    from PIL import Image, ImageTk
    QR_OK = True
except ImportError:
    QR_OK = False

try:
    import cv2
    CV_OK = True
except ImportError:
    CV_OK = False

# ── 4 demo students (req 4) ───────────────────────────────────
DEMO_STUDENTS = [
    {"id": "IT001", "name": "Arnav",   "roll": "01", "dept": "IOT"},
    {"id": "IT002", "name": "Kaushal", "roll": "02", "dept": "IOT"},
    {"id": "IT003", "name": "Raj",     "roll": "03", "dept": "IOT"},
    {"id": "IT004", "name": "Kshitij", "roll": "04", "dept": "IOT"},
]

BG = "#0a0e1a"; SURFACE = "#1e293b"; ACCENT = "#6366f1"
SUCCESS = "#10b981"; DANGER = "#ef4444"; WARNING = "#f59e0b"
TEXT = "#f1f5f9"; MUTED = "#94a3b8"

QR_DIR = os.path.join(DATA_DIR, "qr_codes")
os.makedirs(QR_DIR, exist_ok=True)


class QRWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("1200x720+80+50")
        self.root.title(f"{APP_NAME} – QR Attendance Manager")
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._scanning    = False
        self._scan_thread = None
        self._cap         = None
        self._qr_img_ref  = None
        self._scanned_ids = set()
        self._scanned_new = 0
        self._scanned_dup = 0
        self._generated_img = None

        self._build_ui()
        self._load_students()
        # Pre-generate QR for all 4 demo students on open
        if QR_OK:
            self.root.after(500, self._pregenerate_demos)

    def _build_ui(self):
        tb = Frame(self.root, bg=ACCENT, height=52)
        tb.pack(fill=X); tb.pack_propagate(False)
        Label(tb, text="📱  QR Attendance Manager",
              font=("Segoe UI",18,"bold"), bg=ACCENT,
              fg="white").pack(side=LEFT, padx=18, pady=12)
        Button(tb, text="✕ Close", font=("Segoe UI",10,"bold"),
               bg=DANGER, fg="white", cursor="hand2", bd=0,
               padx=10, command=self._on_close
               ).pack(side=RIGHT, padx=12, pady=12)

        main = Frame(self.root, bg=BG)
        main.pack(fill=BOTH, expand=True, padx=12, pady=10)

        # ── Left: generator ───────────────────────────────────
        left = LabelFrame(main, text="  🎯 Generate QR Code  ",
                           font=("Segoe UI",12,"bold"), fg="#06b6d4",
                           bg=SURFACE, bd=2)
        left.place(x=0, y=0, width=480, height=680)

        # Demo students quick-gen buttons
        Label(left, text="Quick Generate – Demo Students:",
              font=("Segoe UI",10,"bold"), bg=SURFACE,
              fg=MUTED).pack(anchor="w", padx=14, pady=(14,4))

        demo_frame = Frame(left, bg=SURFACE)
        demo_frame.pack(fill=X, padx=14, pady=(0,8))
        colors = [ACCENT, SUCCESS, WARNING, "#8b5cf6"]
        for i, s in enumerate(DEMO_STUDENTS):
            r = i // 2; c = i % 2
            demo_frame.grid_columnconfigure(c, weight=1)
            bg2 = colors[i]
            b = Button(demo_frame, text=f"👤 {s['name']}\n({s['id']})",
                        font=("Segoe UI",10,"bold"),
                        bg=bg2, fg="white", cursor="hand2", bd=0,
                        pady=8, command=lambda s=s: self._gen_for(s))
            b.grid(row=r, column=c, padx=4, pady=3, sticky="ew")
            b.bind("<Enter>", lambda e, b=b, hv=self._dim(bg2): b.config(bg=hv))
            b.bind("<Leave>", lambda e, b=b, bg=bg2: b.config(bg=bg))

        Frame(left, bg="#334155", height=1).pack(fill=X, padx=14, pady=6)

        # Manual select
        Label(left, text="Or select from DB:",
              font=("Segoe UI",10,"bold"), bg=SURFACE,
              fg=MUTED).pack(anchor="w", padx=14)
        self._student_var = StringVar()
        self._student_cb  = ttk.Combobox(left, textvariable=self._student_var,
                                          state="readonly", font=("Segoe UI",10),
                                          width=36)
        self._student_cb.pack(padx=14, pady=(4,4), fill=X)

        Label(left, text="Or enter ID manually:",
              font=("Segoe UI",9), bg=SURFACE, fg=MUTED
              ).pack(anchor="w", padx=14)
        self._manual_id = StringVar()
        ttk.Entry(left, textvariable=self._manual_id,
                  font=("Segoe UI",10), width=36
                  ).pack(padx=14, pady=(4,10), fill=X)

        Button(left, text="🎯  Generate QR Code",
               font=("Segoe UI",12,"bold"),
               bg=ACCENT, fg="white", cursor="hand2", bd=0,
               pady=9, command=self._generate
               ).pack(fill=X, padx=14, pady=(0,8))

        # QR preview
        self._qr_canvas = Canvas(left, bg="#000000", width=260, height=260,
                                  highlightthickness=2,
                                  highlightbackground=ACCENT)
        self._qr_canvas.pack(pady=6)
        self._qr_canvas.create_text(130,130, text="QR appears here",
                                     fill=MUTED, font=("Segoe UI",11))

        self._qr_info = Label(left, text="", font=("Segoe UI",9),
                               bg=SURFACE, fg="#06b6d4",
                               wraplength=440, justify=CENTER)
        self._qr_info.pack(pady=2)

        Button(left, text="💾  Save QR as PNG",
               font=("Segoe UI",10,"bold"),
               bg="#0891b2", fg="white", cursor="hand2", bd=0,
               pady=7, command=self._save_qr
               ).pack(fill=X, padx=14, pady=4)

        # ── Right: scanner + log ──────────────────────────────
        right = LabelFrame(main, text="  📷 QR Scanner  ",
                            font=("Segoe UI",12,"bold"), fg=SUCCESS,
                            bg=SURFACE, bd=2)
        right.place(x=496, y=0, width=680, height=680)

        # Current lecture
        lec = get_current_lecture_label()
        self._lec_var = StringVar(
            value=f"📚 Current: {lec}" if lec else "📚 No lecture scheduled")
        Label(right, textvariable=self._lec_var,
              font=("Segoe UI",11,"bold"), bg=SURFACE,
              fg="#fbbf24", pady=6).pack(fill=X)

        # ON / OFF toggle
        tf = Frame(right, bg=SURFACE); tf.pack(fill=X, padx=14, pady=4)
        Label(tf, text="Scanner:", font=("Segoe UI",11,"bold"),
              bg=SURFACE, fg=TEXT).pack(side=LEFT)
        self._scan_status = Label(tf, text="⏸  OFF",
                                   font=("Segoe UI",11,"bold"),
                                   bg=SURFACE, fg=DANGER)
        self._scan_status.pack(side=LEFT, padx=10)
        self._toggle_btn = Button(tf, text="▶  START SCANNING",
                                   font=("Segoe UI",11,"bold"),
                                   bg=SUCCESS, fg="white",
                                   cursor="hand2", bd=0,
                                   padx=16, pady=6,
                                   command=self._toggle_scan)
        self._toggle_btn.pack(side=RIGHT, padx=4)

        if not CV_OK or not QR_OK:
            warn = ("⚠  Install missing:  " +
                    ("qrcode[pil]  " if not QR_OK else "") +
                    ("opencv-contrib-python" if not CV_OK else ""))
            Label(right, text=warn, font=("Segoe UI",9),
                  bg=SURFACE, fg=WARNING).pack()

        # Scanned log
        Label(right, text="Scanned This Session:",
              font=("Segoe UI",10,"bold"), bg=SURFACE,
              fg=MUTED).pack(anchor="w", padx=14, pady=(8,2))

        lf = Frame(right, bg=SURFACE); lf.pack(fill=BOTH, expand=True, padx=8, pady=(0,4))
        sx = ttk.Scrollbar(lf, orient=HORIZONTAL)
        sy = ttk.Scrollbar(lf, orient=VERTICAL)
        cols = ("time","id","name","status")
        self._log = ttk.Treeview(lf, columns=cols, show="headings",
                                  height=14, xscrollcommand=sx.set,
                                  yscrollcommand=sy.set)
        sx.pack(side=BOTTOM, fill=X); sy.pack(side=RIGHT, fill=Y)
        sx.config(command=self._log.xview)
        sy.config(command=self._log.yview)
        for col, hdr, w in zip(cols,["Time","ID","Name","Status"],
                                [80,80,200,110]):
            self._log.heading(col, text=hdr)
            self._log.column(col, width=w, anchor=CENTER)
        self._log.pack(fill=BOTH, expand=True)

        style = ttk.Style(); style.theme_use("clam")
        style.configure("Treeview", background=SURFACE, foreground=TEXT,
                        fieldbackground=SURFACE, rowheight=24,
                        font=("Segoe UI",9))
        style.configure("Treeview.Heading",
                        background=ACCENT, foreground="white",
                        font=("Segoe UI",9,"bold"))

        self._stats_lbl = Label(right,
                                 text="New: 0  |  Already marked: 0",
                                 font=("Segoe UI",9), bg=SURFACE, fg=MUTED)
        self._stats_lbl.pack(pady=2)

    @staticmethod
    def _dim(h):
        hx = h.lstrip("#")
        r,g,b = (max(0,int(hx[i:i+2],16)-30) for i in (0,2,4))
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Load students ─────────────────────────────────────────
    def _load_students(self):
        rows = safe_query("SELECT student_id,name FROM students ORDER BY name",
                           fetchall=True) or []
        self._student_map = {f"{r[1]} ({r[0]})": r[0] for r in rows}
        self._student_cb.configure(values=list(self._student_map.keys()))

    # ── QR generation ─────────────────────────────────────────
    def _pregenerate_demos(self):
        """Pre-generate QR PNGs for the 4 demo students."""
        for s in DEMO_STUDENTS:
            path = os.path.join(QR_DIR, f"qr_{s['id']}_{s['name']}.png")
            if not os.path.exists(path):
                self._make_qr(s["id"], save_path=path)

    def _make_qr(self, sid: str, save_path: str = None) -> "Image":
        if not QR_OK: return None
        data = f"SMARTATTEND::{sid}"
        qr   = qrcode.QRCode(version=1, box_size=9, border=4)
        qr.add_data(data); qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        if save_path:
            img.save(save_path)
        return img

    def _gen_for(self, student: dict):
        """Generate QR for a demo student and show it."""
        if not QR_OK:
            messagebox.showerror("Missing","Install: pip install qrcode[pil]",
                                  parent=self.root); return
        img  = self._make_qr(student["id"])
        img  = img.resize((250,250), Image.LANCZOS)
        self._generated_img  = img
        self._generated_sid  = student["id"]
        tk_img = ImageTk.PhotoImage(img)
        self._qr_img_ref = tk_img
        self._qr_canvas.delete("all")
        self._qr_canvas.create_image(130,130, image=tk_img)
        self._qr_info.config(
            text=f"✅  {student['name']}  (ID: {student['id']})\n"
                 f"Data: SMARTATTEND::{student['id']}")
        # Also save to QR_DIR
        path = os.path.join(QR_DIR, f"qr_{student['id']}_{student['name']}.png")
        img.save(path)

    def _generate(self):
        if not QR_OK:
            messagebox.showerror("Missing","pip install qrcode[pil]",
                                  parent=self.root); return
        sid = self._manual_id.get().strip()
        if not sid and self._student_var.get():
            sid = self._student_map.get(self._student_var.get(),"")
        if not sid:
            messagebox.showerror("No Student",
                "Select a student or enter an ID.",parent=self.root); return
        row = safe_query("SELECT name FROM students WHERE student_id=%s",
                          (sid,), fetchone=True)
        name = row[0] if row else sid
        img  = self._make_qr(sid)
        img_r = img.resize((250,250), Image.LANCZOS)
        self._generated_img = img_r; self._generated_sid = sid
        tk_img = ImageTk.PhotoImage(img_r)
        self._qr_img_ref = tk_img
        self._qr_canvas.delete("all")
        self._qr_canvas.create_image(130,130, image=tk_img)
        self._qr_info.config(
            text=f"✅  {name}  (ID: {sid})\nData: SMARTATTEND::{sid}")
        path = os.path.join(QR_DIR, f"qr_{sid}.png")
        img.save(path)

    def _save_qr(self):
        if not self._generated_img:
            messagebox.showwarning("No QR","Generate a QR first.",
                                    parent=self.root); return
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            title="Save QR", defaultextension=".png",
            filetypes=[("PNG","*.png"),("All","*.*")])
        if path:
            self._generated_img.save(path)
            messagebox.showinfo("Saved",f"QR saved:\n{path}",parent=self.root)

    # ── Scanner ───────────────────────────────────────────────
    def _toggle_scan(self):
        if self._scanning: self._stop_scan()
        else:              self._start_scan()

    def _start_scan(self):
        if not CV_OK:
            messagebox.showerror("OpenCV Missing",
                "pip install opencv-contrib-python",parent=self.root); return
        self._scanning = True
        self._toggle_btn.config(text="⏹  STOP SCANNING", bg=DANGER)
        self._scan_status.config(text="🔴 SCANNING", fg=SUCCESS)
        self._scan_thread = threading.Thread(target=self._scan_loop, daemon=True)
        self._scan_thread.start()

    def _stop_scan(self):
        self._scanning = False
        if self._cap and self._cap.isOpened(): self._cap.release()
        self._cap = None
        try: cv2.destroyAllWindows()
        except: pass
        self._toggle_btn.config(text="▶  START SCANNING", bg=SUCCESS)
        self._scan_status.config(text="⏸  OFF", fg=DANGER)

    def _scan_loop(self):
        detector = cv2.QRCodeDetector()
        self._cap = cv2.VideoCapture(0)
        if not self._cap.isOpened():
            self.root.after(0, messagebox.showerror, "Camera Error",
                            "Cannot open camera.")
            self.root.after(0, self._stop_scan); return
        while self._scanning:
            ret, frame = self._cap.read()
            if not ret: break
            data, _, _ = detector.detectAndDecode(frame)
            if data and data.startswith("SMARTATTEND::"):
                sid = data.split("::")[1]
                self.root.after(0, self._process_scan, sid)
            cv2.putText(frame,"SmartAttend QR Scanner | ESC to close",
                        (10,frame.shape[0]-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,255,0),2)
            cv2.imshow("SmartAttend – QR Scanner", frame)
            if cv2.waitKey(1) == 27: break
        if self._cap: self._cap.release()
        cv2.destroyAllWindows()
        self.root.after(0, self._stop_scan)

    def _process_scan(self, sid: str):
        now    = datetime.now()
        cs     = get_current_subject_local()
        subj   = cs["subject_name"] if cs else "General"
        teacher= cs["teacher"]      if cs else ""
        lec    = get_current_lecture_label()

        if sid in self._scanned_ids:
            self._scanned_dup += 1
            self._log.insert("",0,values=(
                now.strftime("%H:%M:%S"),sid,"","⟳ Already marked"))
        else:
            self._scanned_ids.add(sid); self._scanned_new += 1
            row = safe_query(
                "SELECT name,roll_no,department FROM students WHERE student_id=%s",
                (sid,), fetchone=True)
            name = row[0] if row else sid
            roll = row[1] if row else ""
            dept = row[2] if row else ""

            # DB
            sub_row = safe_query(
                "SELECT id FROM subjects WHERE subject_name=%s LIMIT 1",
                (subj,), fetchone=True)
            sub_id = sub_row[0] if sub_row else 1
            safe_query(
                """INSERT IGNORE INTO attendance
                   (student_id,student_name,roll_no,department,
                    subject_id,subject_name,date,time_in,status,marked_by)
                   VALUES(%s,%s,%s,%s,%s,%s,%s,%s,'Present','qr_scan')""",
                (sid,name,roll,dept,sub_id,subj,
                 now.date(),now.time()), commit=True)

            # CSV
            try:
                with open(ATTENDANCE_CSV,"a",newline="") as f:
                    csv.writer(f).writerow([
                        sid,roll,name,dept,
                        now.strftime("%H:%M:%S"),now.strftime("%d-%m-%Y"),
                        "Present",lec,teacher,"N/A"])
            except Exception as e:
                print(f"[QR CSV] {e}")

            self._log.insert("",0,values=(
                now.strftime("%H:%M:%S"),sid,name,"✅ Marked"))

        self._stats_lbl.config(
            text=f"New: {self._scanned_new}  |  Already marked: {self._scanned_dup}")

    def _on_close(self):
        self._scanning = False
        if self._cap and self._cap.isOpened(): self._cap.release()
        try: cv2.destroyAllWindows()
        except: pass
        self.root.destroy()
