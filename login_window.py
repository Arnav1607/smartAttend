"""
login_window.py – SmartAttend v2.0
Split-screen login: animated hero panel + dark form card.
Connects to: dashboard.py (admin), student_portal.py (student)
"""

from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
import math, random, threading

from config import APP_NAME, COLLEGE, safe_query, check_db

# ── Colour tokens ────────────────────────────────────────────
BG0    = "#05080f";  BG1  = "#080d1a";  BG2  = "#0c1221"
BG3    = "#111827";  BG4  = "#1a2236";  BG5  = "#212d42"
INDIGO = "#6366f1";  INDIGO2 = "#818cf8"; INDIGO3 = "#a5b4fc"
TEAL   = "#14b8a6";  EMERALD = "#10b981"; AMBER   = "#f59e0b"
ROSE   = "#f43f5e";  TEXT1 = "#f1f5f9";  TEXT2 = "#cbd5e1"
TEXT3  = "#94a3b8";  TEXT4 = "#64748b";  BORDER = "#334155"


# ── Animated particle canvas ──────────────────────────────────
class ParticleCanvas(Canvas):
    N = 55; CONNECT = 130; SPEED = 0.35

    def __init__(self, parent, **kw):
        super().__init__(parent, highlightthickness=0, **kw)
        self._particles = []; self._running = False
        self.bind("<Configure>", lambda _: self._spawn())

    def start(self):
        self._running = True; self._spawn(); self._animate()

    def stop(self):
        self._running = False

    def _spawn(self):
        w = self.winfo_width() or 800; h = self.winfo_height() or 600
        self._particles = [
            {"x": random.uniform(0,w), "y": random.uniform(0,h),
             "vx": random.uniform(-self.SPEED, self.SPEED),
             "vy": random.uniform(-self.SPEED, self.SPEED),
             "r":  random.uniform(1.2, 2.8)}
            for _ in range(self.N)]

    def _animate(self):
        if not self._running: return
        w = self.winfo_width(); h = self.winfo_height()
        self.delete("all")
        pts = self._particles
        for p in pts:
            p["x"] += p["vx"]; p["y"] += p["vy"]
            if p["x"] < 0 or p["x"] > w: p["vx"] *= -1
            if p["y"] < 0 or p["y"] > h: p["vy"] *= -1
        for i in range(len(pts)):
            for j in range(i+1, len(pts)):
                d = math.hypot(pts[i]["x"]-pts[j]["x"], pts[i]["y"]-pts[j]["y"])
                if d < self.CONNECT:
                    a = int((1 - d/self.CONNECT) * 38)
                    col = f"#{a:02x}{a:02x}{min(a+60,255):02x}"
                    self.create_line(pts[i]["x"], pts[i]["y"],
                                     pts[j]["x"], pts[j]["y"],
                                     fill=col, width=0.8)
        for p in pts:
            x,y,r = p["x"],p["y"],p["r"]
            self.create_oval(x-r,y-r,x+r,y+r, fill=INDIGO, outline="")
        self.after(33, self._animate)


# ── Login window ─────────────────────────────────────────────
class LoginWindow:

    STATS = [("90.4%","Recognition Accuracy"),
             ("2.1s", "Avg. Check-in Time"),
             ("100+","Students Tracked")]

    def __init__(self, root):
        self.root = root
        self.root.geometry("1100x680+200+80")
        self.root.title(f"{APP_NAME} – Login")
        self.root.resizable(False, False)
        self.root.configure(bg=BG0)

        self._user   = StringVar()
        self._pass   = StringVar()
        self._role   = StringVar(value="admin")
        self._show_p = False

        self._build()
        self._tick()

    def _build(self):
        # Left hero panel
        left = Frame(self.root, bg=BG0, width=560)
        left.place(x=0, y=0, width=560, height=680)

        self._pc = ParticleCanvas(left, bg=BG0, width=560, height=680)
        self._pc.place(x=0, y=0, width=560, height=680)
        self._pc.start()

        # Brand
        brand = Frame(left, bg=BG0)
        brand.place(x=52, y=52)
        ic = Canvas(brand, width=48, height=48, bg=BG0, highlightthickness=0)
        ic.pack(side=LEFT, padx=(0,12))
        ic.create_rectangle(0,0,48,48, fill=INDIGO, outline="")
        ic.create_text(24,24, text="🎓", font=("Segoe UI Emoji",22), fill="white")
        tf = Frame(brand, bg=BG0)
        tf.pack(side=LEFT)
        Label(tf, text=APP_NAME, font=("Segoe UI",17,"bold"),
              bg=BG0, fg=TEXT1).pack(anchor="w")
        Label(tf, text="v2.0 · Intelligence-Driven Attendance",
              font=("Segoe UI",9), bg=BG0, fg=TEXT4).pack(anchor="w")

        # Hero
        hero = Frame(left, bg=BG0)
        hero.place(x=52, y=160)
        hc = Canvas(hero, bg=BG0, highlightthickness=0, width=456, height=120)
        hc.pack()
        hc.create_text(0,0,  anchor="nw", text="Attend to what",
                       font=("Segoe UI",44,"bold"), fill=TEXT1)
        hc.create_text(0,58, anchor="nw", text="truly matters.",
                       font=("Segoe UI",44,"bold"), fill=INDIGO2)
        Label(hero,
              text="AI-powered attendance with facial recognition,\n"
                   "real-time analytics & predictive insights.",
              font=("Segoe UI",12), bg=BG0, fg=TEXT3,
              justify=LEFT).pack(anchor="w", pady=(18,0))

        # Stats
        sf = Frame(left, bg=BG0)
        sf.place(x=52, y=420)
        for num, lbl in self.STATS:
            card = Frame(sf, bg=BG4, highlightbackground=BORDER, highlightthickness=1)
            card.pack(side=LEFT, padx=(0,12), ipadx=16, ipady=10)
            Label(card, text=num, font=("Segoe UI",20,"bold"),
                  bg=BG4, fg=TEXT1).pack()
            Label(card, text=lbl, font=("Segoe UI",9),
                  bg=BG4, fg=TEXT3).pack()

        if not check_db():
            warn = Frame(left, bg="#7f1d1d", highlightbackground="#dc2626",
                          highlightthickness=1)
            warn.place(x=0, y=636, width=560, height=44)
            Label(warn,
                  text="⚠  MySQL not running – run: net start mysql  (as Admin)",
                  font=("Segoe UI",9,"bold"),
                  bg="#7f1d1d", fg="#fca5a5").pack(pady=11)

        self._clk = Label(left, text="", font=("Consolas",10),
                           bg=BG0, fg=TEXT4)
        self._clk.place(x=52, y=640)

        # Divider
        Frame(self.root, bg=BORDER, width=1).place(x=560, y=0, width=1, height=680)

        # Right form panel
        right = Frame(self.root, bg=BG2)
        right.place(x=561, y=0, width=539, height=680)
        card  = Frame(right, bg=BG2)
        card.place(relx=0.5, rely=0.5, anchor=CENTER, width=380)

        Label(card, text="Welcome back", font=("Segoe UI",26,"bold"),
              bg=BG2, fg=TEXT1).pack(anchor="w")
        Label(card, text="Sign in to your SmartAttend account",
              font=("Segoe UI",11), bg=BG2, fg=TEXT3).pack(anchor="w", pady=(4,24))

        # Role tabs
        tabs_bg = Frame(card, bg=BG3, highlightbackground=BORDER,
                         highlightthickness=1)
        tabs_bg.pack(fill=X, pady=(0,22))
        self._tab_btns = {}
        for val, txt in [("admin","🛡  Admin"),("student","👨‍🎓  Student")]:
            btn = Button(tabs_bg, text=txt, font=("Segoe UI",10,"bold"),
                          cursor="hand2", bd=0, padx=0, pady=8, relief=FLAT,
                          command=lambda v=val: self._set_role(v))
            btn.pack(side=LEFT, expand=True, fill=X, padx=4, pady=4)
            self._tab_btns[val] = btn

        self._user_lbl = Label(card, text="USERNAME / ADMIN ID",
                                font=("Segoe UI",9,"bold"),
                                bg=BG2, fg=TEXT4, anchor="w")
        self._user_lbl.pack(fill=X, pady=(0,6))
        self._set_role("admin")

        user_f = Frame(card, bg=BG3, highlightbackground=BORDER,
                        highlightthickness=1)
        user_f.pack(fill=X, pady=(0,16))
        Label(user_f, text="👤", font=("Segoe UI Emoji",13),
              bg=BG3).pack(side=LEFT, padx=(12,6), pady=10)
        self._user_entry = Entry(user_f, textvariable=self._user,
                                  font=("Segoe UI",13), bg=BG3, fg=TEXT1,
                                  insertbackground=TEXT1, bd=0, relief=FLAT)
        self._user_entry.pack(side=LEFT, fill=X, expand=True, pady=12, padx=(0,12))
        self._user_entry.bind("<FocusIn>",
            lambda _: user_f.config(highlightbackground=INDIGO))
        self._user_entry.bind("<FocusOut>",
            lambda _: user_f.config(highlightbackground=BORDER))

        Label(card, text="PASSWORD", font=("Segoe UI",9,"bold"),
              bg=BG2, fg=TEXT4, anchor="w").pack(fill=X, pady=(0,6))
        pass_f = Frame(card, bg=BG3, highlightbackground=BORDER,
                        highlightthickness=1)
        pass_f.pack(fill=X, pady=(0,8))
        Label(pass_f, text="🔒", font=("Segoe UI Emoji",13),
              bg=BG3).pack(side=LEFT, padx=(12,6), pady=10)
        self._pass_entry = Entry(pass_f, textvariable=self._pass,
                                  font=("Segoe UI",13), bg=BG3, fg=TEXT1,
                                  insertbackground=TEXT1, bd=0, relief=FLAT, show="●")
        self._pass_entry.pack(side=LEFT, fill=X, expand=True, pady=12, padx=(0,6))
        Button(pass_f, text="👁", font=("Segoe UI Emoji",12),
               bg=BG3, fg=TEXT4, bd=0, relief=FLAT, cursor="hand2",
               command=self._toggle_pass).pack(side=LEFT, padx=(0,10))
        self._pass_entry.bind("<Return>", lambda _: self._login())
        self._pass_entry.bind("<FocusIn>",
            lambda _: pass_f.config(highlightbackground=INDIGO))
        self._pass_entry.bind("<FocusOut>",
            lambda _: pass_f.config(highlightbackground=BORDER))

        Label(card, text="Default: admin / admin123",
              font=("Segoe UI",9), bg=BG2, fg=TEXT4).pack(anchor="e", pady=(0,20))

        self._login_btn = Button(card, text="Sign In  →",
                                  font=("Segoe UI",13,"bold"),
                                  bg=INDIGO, fg="white",
                                  activebackground="#4f46e5",
                                  cursor="hand2", bd=0, pady=12,
                                  command=self._login)
        self._login_btn.pack(fill=X, pady=(0,20))
        self._login_btn.bind("<Enter>", lambda _: self._login_btn.config(bg="#4f46e5"))
        self._login_btn.bind("<Leave>", lambda _: self._login_btn.config(bg=INDIGO))

        div_f = Frame(card, bg=BG2)
        div_f.pack(fill=X, pady=(0,16))
        Frame(div_f, bg=BORDER, height=1).pack(side=LEFT, fill=X, expand=True)
        Label(div_f, text="  or  ", font=("Segoe UI",10),
              bg=BG2, fg=TEXT4).pack(side=LEFT)
        Frame(div_f, bg=BORDER, height=1).pack(side=LEFT, fill=X, expand=True)

        face_btn = Button(card, text="📷  Login with Face Recognition",
                           font=("Segoe UI",11,"bold"),
                           bg=BG3, fg=TEXT2, activebackground=BG4,
                           cursor="hand2", bd=0, pady=10,
                           highlightbackground=BORDER, highlightthickness=1,
                           command=self._face_login)
        face_btn.pack(fill=X, pady=(0,24))
        face_btn.bind("<Enter>", lambda _: face_btn.config(bg=BG4))
        face_btn.bind("<Leave>", lambda _: face_btn.config(bg=BG3))

        Label(card, text=f"© 2025 {APP_NAME}  ·  AI-Powered Attendance",
              font=("Segoe UI",9), bg=BG2, fg=TEXT4).pack()

    def _set_role(self, role):
        self._role.set(role)
        for v, btn in self._tab_btns.items():
            btn.config(bg=INDIGO if v==role else BG3,
                        fg="white"  if v==role else TEXT3)
        self._user_lbl.config(
            text="STUDENT ID" if role=="student" else "USERNAME / ADMIN ID")

    def _toggle_pass(self):
        self._show_p = not self._show_p
        self._pass_entry.config(show="" if self._show_p else "●")

    def _login(self):
        u = self._user.get().strip()
        p = self._pass.get().strip()
        if not u or not p:
            messagebox.showerror("Error","All fields are required.",parent=self.root); return

        self._login_btn.config(text="Signing in…", state=DISABLED, bg="#374151")
        self.root.update_idletasks()

        def _do():
            if self._role.get() == "admin":
                ok = (u == "admin" and p == "admin123")
                if not ok:
                    row = safe_query(
                        "SELECT password FROM admin_users WHERE username=%s",
                        (u,), fetchone=True)
                    ok  = bool(row and row[0] == p)
                if ok:
                    self.root.after(0, self._open_dashboard)
                else:
                    self.root.after(0, self._login_fail, "Invalid admin credentials.")
            else:
                row = safe_query(
                    "SELECT * FROM students WHERE student_id=%s",
                    (u,), fetchone=True)
                if row:
                    self.root.after(0, self._open_student_portal, row)
                else:
                    self.root.after(0, self._login_fail, "Student ID not found.")

        threading.Thread(target=_do, daemon=True).start()

    def _login_fail(self, msg):
        self._login_btn.config(text="Sign In  →", state=NORMAL, bg=INDIGO)
        messagebox.showerror("Login Failed", msg, parent=self.root)

    def _face_login(self):
        messagebox.showinfo("Face Login",
            "Enter your Student ID above, then this will open the camera.\n"
            "(Full face-login works after training the model.)",
            parent=self.root)

    def _open_dashboard(self):
        self._pc.stop()
        self.root.destroy()
        from dashboard import Dashboard
        r = Tk()
        Dashboard(r)
        r.mainloop()

    def _open_student_portal(self, student_row):
        self._pc.stop()
        self.root.destroy()
        from student_portal import StudentPortal
        r = Tk()
        StudentPortal(r, student_row)
        r.mainloop()

    def _tick(self):
        try:
            if self.root.winfo_exists():
                self._clk.config(
                    text=datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
                self.root.after(1000, self._tick)
        except Exception:
            pass


if __name__ == "__main__":
    root = Tk()
    LoginWindow(root)
    root.mainloop()
