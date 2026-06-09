"""
cctv_window.py – SmartAttend v2.0
Multi-camera 2×2 CCTV monitor.
Uses: cctv_engine (CameraStream, RecognitionEngine)
      timetable (get_current_subject, get_all_subjects)
Called from: dashboard.py → _open_cctv()
"""

from tkinter import *
from tkinter import ttk, messagebox
from PIL     import Image, ImageTk
from datetime import datetime
import threading, os

from config      import THEME, safe_query
from timetable   import get_current_subject, get_all_subjects
from cctv_engine import CameraStream, RecognitionEngine


class CCTVWindow:

    GRID_W, GRID_H = 430, 320
    MAX_CAMS       = 4

    def __init__(self, root, current_subject=None):
        self.root = root
        self.root.geometry("1530x860+0+0")
        self.root.title("📡 SmartAttend – CCTV Monitor")
        self.root.configure(bg="#0a0e1a")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.cameras      = {}
        self.engine       = None
        self._running     = False
        self._canvases    = {}
        self._cells       = {}

        self._current_subject = current_subject
        self._subject_id      = current_subject.get("id", 1)       if current_subject else None
        self._subject_name    = current_subject.get("subject_name","") if current_subject else ""

        self._build_ui()
        self._auto_detect_subject()
        self._ui_refresh_loop()

    # ── UI ────────────────────────────────────────────────────
    def _build_ui(self):
        topbar = Frame(self.root, bg="#111827", height=58)
        topbar.pack(fill=X)
        topbar.pack_propagate(False)
        Label(topbar, text="📡  CCTV CLASSROOM MONITOR",
              font=("Segoe UI",20,"bold"),
              bg="#111827", fg="#06b6d4").pack(side=LEFT, padx=18, pady=12)
        self._clock = Label(topbar, text="",
                            font=("Courier New",13,"bold"),
                            bg="#111827", fg="#fbbf24")
        self._clock.pack(side=RIGHT, padx=18)
        self._tick()

        self._subj_bar = Frame(self.root, bg="#065f46", height=38)
        self._subj_bar.pack(fill=X)
        self._subj_bar.pack_propagate(False)
        self._subj_lbl = Label(self._subj_bar, text="No lecture detected",
                               font=("Segoe UI",11,"bold"),
                               bg="#065f46", fg="white")
        self._subj_lbl.pack(side=LEFT, padx=15, pady=8)

        main = Frame(self.root, bg="#0a0e1a")
        main.pack(fill=BOTH, expand=True)

        left = Frame(main, bg="#0a0e1a")
        left.pack(side=LEFT, fill=BOTH, expand=True, padx=(12,6), pady=10)
        self._build_grid(left)

        # Scrollable right panel
        right_outer = Frame(main, bg="#111827", width=415)
        right_outer.pack(side=RIGHT, fill=Y, padx=(6,12), pady=10)
        right_outer.pack_propagate(False)

        from tkinter import ttk as _ttk
        right_vsc = _ttk.Scrollbar(right_outer, orient=VERTICAL)
        right_vsc.pack(side=RIGHT, fill=Y)
        right_canvas = Canvas(right_outer, bg="#111827",
                              yscrollcommand=right_vsc.set,
                              highlightthickness=0)
        right_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        right_vsc.config(command=right_canvas.yview)

        right = Frame(right_canvas, bg="#111827", width=400)
        right_win = right_canvas.create_window((0,0), window=right, anchor="nw")
        right.bind("<Configure>", lambda e:
            right_canvas.configure(scrollregion=right_canvas.bbox("all")))
        right_canvas.bind("<Configure>", lambda e:
            right_canvas.itemconfig(right_win, width=e.width))
        right_canvas.bind_all("<MouseWheel>", lambda e:
            right_canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._build_controls(right)

    def _build_grid(self, parent):
        grid = Frame(parent, bg="#0a0e1a")
        grid.pack(fill=BOTH, expand=True)
        for i, ((r,c), lbl) in enumerate(zip(
                [(0,0),(0,1),(1,0),(1,1)],
                ["Cam-1","Cam-2","Cam-3","Cam-4"])):
            cell = Frame(grid, bg="#111827", bd=2, relief=SUNKEN)
            cell.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")
            grid.rowconfigure(r, weight=1)
            grid.columnconfigure(c, weight=1)
            canvas = Canvas(cell, bg="#000000",
                            width=self.GRID_W, height=self.GRID_H)
            canvas.pack(fill=BOTH, expand=True)
            canvas.create_text(self.GRID_W//2, self.GRID_H//2,
                               text=f"📷  {lbl}\nNot connected",
                               font=("Segoe UI",12,"bold"), fill="#374151",
                               justify=CENTER, tag="placeholder")
            self._canvases[lbl] = [canvas, None]
            self._cells[lbl]    = cell

    def _build_controls(self, parent):
        # Add camera
        add_lf = LabelFrame(parent, text=" ➕ Connect Camera ",
                            font=("Segoe UI",11,"bold"), fg="#6366f1",
                            bg="#111827", bd=2)
        add_lf.pack(fill=X, padx=10, pady=(15,8))

        Label(add_lf, text="Slot:", font=("Segoe UI",10,"bold"),
              bg="#111827", fg="#94a3b8").grid(row=0, column=0, padx=8, pady=8, sticky=W)
        self._slot_var = StringVar(value="Cam-1")
        ttk.Combobox(add_lf, textvariable=self._slot_var,
                     values=["Cam-1","Cam-2","Cam-3","Cam-4"],
                     state="readonly", width=10,
                     font=("Segoe UI",10)).grid(row=0, column=1, pady=8)

        Label(add_lf, text="Source (URL/0/1):", font=("Segoe UI",10,"bold"),
              bg="#111827", fg="#94a3b8").grid(row=1, column=0, padx=8, pady=4, sticky=W)
        self._url_var = StringVar(value="0")
        ttk.Entry(add_lf, textvariable=self._url_var, width=24,
                  font=("Segoe UI",9)).grid(row=1, column=1, columnspan=2,
                                             pady=4, padx=4, sticky=W)
        Label(add_lf,
              text="0 = built-in webcam\n1 = 2nd USB cam\nrtsp://user:pass@IP:554/stream",
              font=("Segoe UI",8), bg="#111827", fg="#4b5563", justify=LEFT
              ).grid(row=2, column=0, columnspan=3, padx=8, pady=(0,4), sticky=W)

        btn_row = Frame(add_lf, bg="#111827")
        btn_row.grid(row=3, column=0, columnspan=3, pady=8)
        Button(btn_row, text="🔌 Connect", font=("Segoe UI",10,"bold"),
               bg="#6366f1", fg="white", cursor="hand2", bd=0,
               padx=12, pady=5, command=self._connect_cam).pack(side=LEFT, padx=5)
        Button(btn_row, text="✕ Disconnect", font=("Segoe UI",10,"bold"),
               bg="#ef4444", fg="white", cursor="hand2", bd=0,
               padx=12, pady=5, command=self._disconnect_cam).pack(side=LEFT, padx=5)

        # Subject
        subj_lf = LabelFrame(parent, text=" 📚 Subject ",
                             font=("Segoe UI",11,"bold"), fg="#06b6d4",
                             bg="#111827", bd=2)
        subj_lf.pack(fill=X, padx=10, pady=8)

        subjects    = get_all_subjects() or []
        subj_names  = [f"{r[1]} – {r[2]}" for r in subjects]
        self._subj_ids_list = [r[0] for r in subjects]
        self._subj_combo_var = StringVar(
            value=self._subject_name or (subj_names[0] if subj_names else ""))
        ttk.Combobox(subj_lf, textvariable=self._subj_combo_var,
                     values=subj_names, state="readonly",
                     font=("Segoe UI",10), width=30).pack(padx=10, pady=8, fill=X)

        self._use_liveness = BooleanVar(value=True)
        Checkbutton(subj_lf, text="🛡 Anti-Spoofing (Blink Detection)",
                    variable=self._use_liveness,
                    font=("Segoe UI",10,"bold"),
                    bg="#111827", fg="#10b981",
                    activebackground="#111827",
                    selectcolor="#1f2937").pack(anchor="w", padx=10, pady=(0,8))

        # Controls
        ctrl_lf = LabelFrame(parent, text=" 🎮 Recognition ",
                             font=("Segoe UI",11,"bold"), fg="#10b981",
                             bg="#111827", bd=2)
        ctrl_lf.pack(fill=X, padx=10, pady=8)
        self._btn_start = Button(ctrl_lf, text="▶  Start Recognition",
                                 font=("Segoe UI",12,"bold"),
                                 bg="#10b981", fg="white", cursor="hand2",
                                 bd=0, pady=8, command=self._start_recognition)
        self._btn_start.pack(fill=X, padx=10, pady=(10,4))
        self._btn_stop = Button(ctrl_lf, text="⏹  Stop Recognition",
                                font=("Segoe UI",12,"bold"),
                                bg="#ef4444", fg="white", cursor="hand2",
                                bd=0, pady=8, state=DISABLED,
                                command=self._stop_recognition)
        self._btn_stop.pack(fill=X, padx=10, pady=(4,10))

        # Stats
        stats_lf = LabelFrame(parent, text=" 📊 Session Stats ",
                              font=("Segoe UI",11,"bold"), fg="#f59e0b",
                              bg="#111827", bd=2)
        stats_lf.pack(fill=X, padx=10, pady=8)
        self._stat_rec  = Label(stats_lf, text="✅  Recognised : 0",
                                font=("Segoe UI",12,"bold"),
                                bg="#111827", fg="#10b981")
        self._stat_rec.pack(anchor="w", padx=15, pady=5)
        self._stat_unk  = Label(stats_lf, text="❓  Unknown    : 0",
                                font=("Segoe UI",12,"bold"),
                                bg="#111827", fg="#ef4444")
        self._stat_unk.pack(anchor="w", padx=15, pady=3)
        self._stat_cams = Label(stats_lf, text="📹  Cameras    : 0 active",
                                font=("Segoe UI",12,"bold"),
                                bg="#111827", fg="#06b6d4")
        self._stat_cams.pack(anchor="w", padx=15, pady=(3,10))

        # Live log
        log_lf = LabelFrame(parent, text=" 📋 Live Log ",
                            font=("Segoe UI",11,"bold"), fg="#a78bfa",
                            bg="#111827", bd=2)
        log_lf.pack(fill=BOTH, expand=True, padx=10, pady=8)
        cols = ("time","name","status")
        self._log_table = ttk.Treeview(log_lf, columns=cols,
                                        show="headings", height=10)
        for col, hdr, w in zip(cols, ["Time","Name","Status"], [60,140,80]):
            self._log_table.heading(col, text=hdr)
            self._log_table.column(col, width=w, anchor=CENTER)
        self._log_table.pack(fill=BOTH, expand=True, padx=5, pady=5)

    # ── Camera management ─────────────────────────────────────
    def _connect_cam(self):
        slot = self._slot_var.get()
        url  = self._url_var.get().strip()
        if not url:
            messagebox.showerror("Error","Enter a source URL or index.",parent=self.root); return
        if slot in self.cameras:
            messagebox.showwarning("Busy",f"{slot} already connected.",parent=self.root); return
        if len(self.cameras) >= self.MAX_CAMS:
            messagebox.showwarning("Limit","Maximum 4 cameras.",parent=self.root); return
        cam = CameraStream(url, slot)
        if not cam.start():
            messagebox.showerror("Failed",
                f"Could not open: {url}\n\n"
                "• USB cam: try 0, 1, 2\n"
                "• IP cam: test RTSP in VLC first\n"
                "• Phone: use IP Webcam app", parent=self.root)
            return
        self.cameras[slot] = cam
        self._cells[slot].config(bg="#065f46")
        self._stat_cams.config(text=f"📹  Cameras : {len(self.cameras)} active")
        messagebox.showinfo("Connected",f"✅ {slot} connected! Source: {url}",parent=self.root)

    def _disconnect_cam(self):
        slot = self._slot_var.get()
        if slot not in self.cameras: return
        if self._running:
            messagebox.showwarning("Running","Stop recognition first.",parent=self.root); return
        self.cameras[slot].stop()
        del self.cameras[slot]
        self._cells[slot].config(bg="#111827")
        c, _ = self._canvases[slot]
        c.delete("all")
        c.create_text(self.GRID_W//2, self.GRID_H//2,
                      text=f"📷  {slot}\nNot connected",
                      font=("Segoe UI",12,"bold"), fill="#374151",
                      justify=CENTER, tag="placeholder")
        self._canvases[slot][1] = None
        self._stat_cams.config(text=f"📹  Cameras : {len(self.cameras)} active")

    # ── Recognition ───────────────────────────────────────────
    def _start_recognition(self):
        if not self.cameras:
            messagebox.showerror("No Camera","Connect at least one camera first.",parent=self.root); return
        val = self._subj_combo_var.get()
        try:
            all_subj = safe_query("SELECT id,subject_code,subject_name FROM subjects",
                                  fetchall=True) or []
            names    = [f"{r[1]} – {r[2]}" for r in all_subj]
            idx      = names.index(val)
            sid      = all_subj[idx][0]
            sname    = all_subj[idx][2]
        except Exception:
            sid, sname = 1, val

        try:
            self.engine = RecognitionEngine(
                cameras       = self.cameras,
                subject_id    = sid,
                subject_name  = sname,
                on_recognised = self._on_recognised,
                use_liveness  = self._use_liveness.get(),
            )
            self.engine.start()
        except RuntimeError as e:
            messagebox.showerror("Error",str(e),parent=self.root); return

        self._running = True
        self._btn_start.config(state=DISABLED)
        self._btn_stop.config(state=NORMAL)
        self._subj_lbl.config(text=f"🔴 RECOGNITION ACTIVE  |  {sname}")

    def _stop_recognition(self):
        if self.engine:
            self.engine.stop()
            self.engine = None
        self._running = False
        self._btn_start.config(state=NORMAL)
        self._btn_stop.config(state=DISABLED)
        self._subj_lbl.config(text="⏹ Recognition stopped")

    def _on_recognised(self, info: dict):
        now = datetime.now().strftime("%H:%M:%S")
        self.root.after(0, self._append_log, now, info["name"], info["status"])

    def _append_log(self, t, name, status):
        self._log_table.insert("", 0, values=(t, name, status))

    # ── UI refresh loop ───────────────────────────────────────
    def _ui_refresh_loop(self):
        if self._running and self.engine:
            for label in list(self.cameras.keys()):
                frame = self.engine.get_frame(label)
                if frame is not None:
                    self._display_frame(label, frame)
            stats = self.engine.get_stats()
            self._stat_rec.config(text=f"✅  Recognised : {stats['recognised']}")
            self._stat_unk.config(text=f"❓  Unknown    : {stats['unknown']}")
        self.root.after(40, self._ui_refresh_loop)

    def _display_frame(self, label, frame):
        try:
            import cv2
            rgb  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w = rgb.shape[:2]
            scale = min(self.GRID_W/w, self.GRID_H/h)
            nw, nh = int(w*scale), int(h*scale)
            rgb  = cv2.resize(rgb, (nw, nh))
            img  = Image.fromarray(rgb)
            ph   = ImageTk.PhotoImage(img)
            c, _ = self._canvases[label]
            c.config(width=nw, height=nh)
            c.delete("all")
            c.create_image(0, 0, anchor="nw", image=ph)
            self._canvases[label][1] = ph
        except Exception:
            pass

    # ── Helpers ───────────────────────────────────────────────
    def _auto_detect_subject(self):
        cs = get_current_subject()
        if cs:
            self._current_subject = cs
            self._subject_id      = cs.get("id", 1)
            self._subject_name    = cs.get("subject_name","")
            self._subj_lbl.config(
                text=f"📚 Auto-detected: {cs.get('subject_name','')}  |  "
                     f"{cs.get('teacher','')}  |  {cs.get('classroom','')}")

    def _tick(self):
        self._clock.config(text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.root.after(1000, self._tick)

    def on_close(self):
        self._stop_recognition()
        for cam in self.cameras.values():
            cam.stop()
        self.root.destroy()