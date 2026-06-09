"""
train_window.py – SmartAttend v2.0
Train the LBPH face-recognition model from photos in data/.
Called from: dashboard.py → _open_train()
"""

from tkinter import *
from tkinter import ttk, messagebox
import os, threading
import numpy as np
from PIL import Image

from config import DATA_DIR, CLASSIFIER, THEME, APP_NAME


class TrainWindow:
    def __init__(self, root):
        self.root = root
        self.root.geometry("900x600+300+120")
        self.root.title(f"{APP_NAME} – AI Training")
        self.root.configure(bg=THEME["bg_dark"])
        self._build_ui()

    def _build_ui(self):
        T = THEME

        bar = Frame(self.root, bg=T["accent"], height=52)
        bar.pack(fill=X)
        bar.pack_propagate(False)
        Label(bar, text="🤖  AI Face Recognition – Training Module",
              font=("Segoe UI", 18, "bold"),
              bg=T["accent"], fg="white").pack(side=LEFT, padx=18, pady=12)
        Button(bar, text="✕ Close", font=("Segoe UI",10,"bold"),
               bg=T["danger"], fg="white", cursor="hand2", bd=0,
               padx=10, command=self.root.destroy).pack(side=RIGHT, padx=12, pady=12)

        content = Frame(self.root, bg=T["bg_dark"])
        content.pack(fill=BOTH, expand=True, padx=30, pady=20)

        # Info card
        info = Frame(content, bg=T["bg_mid"])
        info.pack(fill=X, pady=(0,16))
        Label(info, text="ℹ️  How Training Works",
              font=("Segoe UI",13,"bold"),
              bg=T["bg_mid"], fg=T["accent2"]).pack(anchor="w", padx=16, pady=(14,4))
        for line in [
            "• Reads face images from the  data/  folder",
            "• Trains an LBPH face-recognition model",
            "• Saves the model to  classifier.xml",
            "• Recommended: 50 images per student for best accuracy",
        ]:
            Label(info, text=line, font=("Segoe UI",10),
                  bg=T["bg_mid"], fg=T["text_muted"]).pack(anchor="w", padx=24, pady=2)
        Label(info, text="", bg=T["bg_mid"]).pack(pady=4)

        # Stats
        stats = Frame(content, bg=T["bg_dark"])
        stats.pack(fill=X, pady=(0,16))
        self._total_lbl = Label(stats, text="📁  Images in data/ : —",
                                font=("Segoe UI",12,"bold"),
                                bg=T["bg_dark"], fg=T["text_muted"])
        self._total_lbl.pack(side=LEFT, padx=12)
        self._faces_lbl = Label(stats, text="👥  Unique Students : —",
                                font=("Segoe UI",12,"bold"),
                                bg=T["bg_dark"], fg=T["text_muted"])
        self._faces_lbl.pack(side=LEFT, padx=12)

        self._status_lbl = Label(content, text="● Ready to train",
                                  font=("Segoe UI",12,"bold"),
                                  bg=T["bg_dark"], fg=T["warning"])
        self._status_lbl.pack(pady=6)

        self._progress = ttk.Progressbar(content, mode="indeterminate", length=600)
        self._progress.pack(pady=6)

        btn_row = Frame(content, bg=T["bg_dark"])
        btn_row.pack(pady=16)
        Button(btn_row, text="🔍  Scan Dataset",
               command=self._scan,
               font=("Segoe UI",12,"bold"),
               bg=T["accent"], fg="white", cursor="hand2",
               bd=0, padx=20, pady=10).pack(side=LEFT, padx=10)
        Button(btn_row, text="🧠  Start Training",
               command=self._train,
               font=("Segoe UI",12,"bold"),
               bg=T["success"], fg="white", cursor="hand2",
               bd=0, padx=20, pady=10).pack(side=LEFT, padx=10)

        self._scan()

    def _scan(self):
        if not os.path.exists(DATA_DIR):
            self._status_lbl.config(text="⚠️ data/ folder not found", fg=THEME["danger"])
            return
        images = [f for f in os.listdir(DATA_DIR)
                  if f.lower().endswith((".jpg",".jpeg",".png"))]
        ids    = {f.split(".")[1] for f in images if len(f.split(".")) >= 3}
        self._total_lbl.config(text=f"📁  Images in data/ : {len(images)}",
                                fg=THEME["text_main"])
        self._faces_lbl.config(text=f"👥  Unique Students : {len(ids)}",
                                fg=THEME["text_main"])
        self._status_lbl.config(
            text=f"✅ Dataset ready – {len(images)} images, {len(ids)} students",
            fg=THEME["success"])

    def _train(self):
        threading.Thread(target=self._do_train, daemon=True).start()

    def _do_train(self):
        self.root.after(0, self._status_lbl.config,
                        {"text": "⏳ Training…", "fg": THEME["warning"]})
        self.root.after(0, self._progress.start, 12)
        try:
            import cv2
            if not os.path.exists(DATA_DIR):
                raise FileNotFoundError("data/ folder not found")
            paths = [os.path.join(DATA_DIR, f)
                     for f in os.listdir(DATA_DIR)
                     if f.lower().endswith((".jpg",".jpeg",".png"))]
            if not paths:
                raise ValueError("No images found in data/")

            faces, ids = [], []
            for p in paths:
                try:
                    img = Image.open(p).convert("L")
                    arr = np.array(img, "uint8")
                    sid_str = os.path.basename(p).split(".")[1]
                    # Try to map to DB row id for numeric label
                    from config import safe_query as sq
                    row = sq("SELECT id FROM students WHERE student_id=%s",
                             (sid_str,), fetchone=True)
                    numeric_id = row[0] if row else hash(sid_str) % 100000
                    faces.append(arr)
                    ids.append(numeric_id)
                except Exception:
                    continue

            if not faces:
                raise ValueError("No valid face images loaded")

            clf = cv2.face.LBPHFaceRecognizer_create()
            clf.train(faces, np.array(ids))
            clf.write(CLASSIFIER)

            msg = (f"✅ Training complete!\n"
                   f"{len(faces)} images processed.\n"
                   f"Model saved: classifier.xml")
            self.root.after(0, self._progress.stop)
            self.root.after(0, self._status_lbl.config,
                            {"text": "✅ Training complete!", "fg": THEME["success"]})
            self.root.after(0, messagebox.showinfo, "Done", msg)
        except Exception as e:
            self.root.after(0, self._progress.stop)
            self.root.after(0, self._status_lbl.config,
                            {"text": f"❌ {e}", "fg": THEME["danger"]})
            self.root.after(0, messagebox.showerror, "Training Failed", str(e))
