"""
setup_check.py – SmartAttend v2.0
Full diagnostic. Run FIRST to fix all issues before main.py
Usage:  python setup_check.py
"""

import sys, os

print("=" * 65)
print("  SmartAttend v2.0 – Full Setup Checker")
print("=" * 65)

PASS = "  ✅"; FAIL = "  ❌"; WARN = "  ⚠️ "
issues = []

# ── 1. Python version ────────────────────────────────────────
v = sys.version_info
print(f"\n[1] Python {v.major}.{v.minor}.{v.micro}")
if v.major == 3 and v.minor >= 9:
    print(f"{PASS} Python 3.9+ OK")
else:
    print(f"{FAIL} Python 3.9+ required")
    issues.append("Upgrade Python")

# ── 2. cv2 / face module (most common issue) ─────────────────
print("\n[2] OpenCV / cv2.face check (CRITICAL):")
try:
    import cv2
    print(f"{PASS} cv2 version {cv2.__version__} installed")
    try:
        _t = cv2.face.LBPHFaceRecognizer_create
        print(f"{PASS} cv2.face  ✔  (opencv-contrib-python detected)")
    except AttributeError:
        print(f"{FAIL} cv2.face NOT available!")
        print()
        print("  You have 'opencv-python' but need 'opencv-contrib-python'.")
        print("  Fix (run in CMD/terminal):")
        print("    pip uninstall opencv-python -y")
        print("    pip install opencv-contrib-python")
        issues.append("Replace opencv-python with opencv-contrib-python")
except ImportError:
    print(f"{FAIL} cv2 not installed")
    print("  Fix: pip install opencv-contrib-python")
    issues.append("Install opencv-contrib-python")

# ── 3. Other packages ─────────────────────────────────────────
print("\n[3] Other packages:")
other_packages = {
    "mysql.connector": "mysql-connector-python",
    "PIL":             "Pillow",
    "matplotlib":      "matplotlib",
    "numpy":           "numpy",
    "fpdf":            "fpdf2",
    "sklearn":         "scikit-learn",
    "pyttsx3":         "pyttsx3",
    "qrcode":          "qrcode[pil]",
    "mediapipe":       "mediapipe",
    "pywhatkit":       "pywhatkit",
}
missing_other = []
for module, pip_name in other_packages.items():
    try:
        __import__(module)
        print(f"{PASS} {pip_name}")
    except ImportError:
        print(f"{WARN} {pip_name}  (optional – needed for some features)")
        missing_other.append(pip_name)

if missing_other:
    print(f"\n  To install all optional packages:")
    print(f"  pip install {' '.join(missing_other)}")

# ── 4. MySQL ──────────────────────────────────────────────────
print("\n[4] MySQL database:")
try:
    import mysql.connector
    # Read password from config
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from config import DB_CONFIG
        pw   = DB_CONFIG.get("password","root")
        port = DB_CONFIG.get("port", 3306)
    except Exception:
        pw   = "root"
        port = 3306

    conn = mysql.connector.connect(
        host="127.0.0.1", user="root", password=pw,
        port=port, connection_timeout=4)
    print(f"{PASS} MySQL running  (port {port})")

    cur = conn.cursor()
    cur.execute("SHOW DATABASES LIKE 'smartattend'")
    if cur.fetchone():
        print(f"{PASS} Database 'smartattend' exists")
        # Check tables
        conn2 = mysql.connector.connect(
            host="127.0.0.1", user="root", password=pw,
            port=port, database="smartattend")
        cur2  = conn2.cursor()
        for tbl in ("students","attendance","subjects","admin_users"):
            cur2.execute(f"SHOW TABLES LIKE '{tbl}'")
            if cur2.fetchone():
                cur2.execute(f"SELECT COUNT(*) FROM {tbl}")
                n = cur2.fetchone()[0]
                print(f"{PASS} Table '{tbl}'  ({n} rows)")
            else:
                print(f"{FAIL} Table '{tbl}' missing  →  run database_setup.sql")
                issues.append(f"Run database_setup.sql (missing table {tbl})")
        conn2.close()
    else:
        print(f"{FAIL} Database 'smartattend' NOT found")
        print(f"  Fix:  mysql -u root -p < database_setup.sql")
        issues.append("Run: mysql -u root -p < database_setup.sql")
    conn.close()

except mysql.connector.Error as e:
    print(f"{FAIL} MySQL error: {e}")
    if "Access denied" in str(e):
        print(f"\n  Wrong password!  Edit config.py → DB_CONFIG['password']")
        issues.append("Fix MySQL password in config.py")
    else:
        print("""
  MySQL not running. Fix:
  ─────────────────────────────────────────────────────
  Windows (CMD as Admin):    net start mysql
  XAMPP:                     XAMPP Control Panel → Start MySQL
  Wrong port?                Edit config.py → DB_CONFIG['port'] = 3307
  ─────────────────────────────────────────────────────""")
        issues.append("Start MySQL service")
except Exception as e:
    print(f"{FAIL} {e}")

# ── 5. Required files ─────────────────────────────────────────
print("\n[5] Required files:")
base = os.path.dirname(os.path.abspath(__file__))
for fname, hint in [
    ("haarcascade_frontalface_default.xml",
     "Find in C:\\Python3x\\Lib\\site-packages\\cv2\\data\\ or copy from old project"),
    ("classifier.xml",
     "Generated after: Students → Take Photo → Train AI Model"),
]:
    p = os.path.join(base, fname)
    if os.path.exists(p):
        print(f"{PASS} {fname}")
    else:
        print(f"{WARN} {fname}  ({hint})")
        if fname == "haarcascade_frontalface_default.xml":
            # Try to auto-copy from cv2 data
            try:
                import cv2
                src = os.path.join(cv2.data.haarcascades, fname)
                if os.path.exists(src):
                    import shutil
                    shutil.copy2(src, os.path.join(base, fname))
                    print(f"  ✅ Auto-copied from: {src}")
                else:
                    issues.append(f"Copy {fname} into project folder")
            except Exception:
                issues.append(f"Copy {fname} into project folder")

# ── 6. data/ folder ───────────────────────────────────────────
data_dir = os.path.join(base, "data")
imgs = ([f for f in os.listdir(data_dir)
         if f.lower().endswith((".jpg",".jpeg",".png"))]
        if os.path.exists(data_dir) else [])
print(f"\n[6] data/ folder: {len(imgs)} face images")
print(f"{PASS if imgs else WARN} {'Ready for training' if imgs else 'No face images yet – take photos first'}")

# ── 7. attendance.csv ─────────────────────────────────────────
csv_path = os.path.join(base, "attendance.csv")
print(f"\n[7] attendance.csv:")
if os.path.exists(csv_path):
    with open(csv_path) as f:
        n = sum(1 for _ in f)
    print(f"{PASS} attendance.csv exists  ({n} rows)")
else:
    print(f"{WARN} attendance.csv not found  (will be created on first recognition)")

# ── Summary ───────────────────────────────────────────────────
print("\n" + "=" * 65)
if issues:
    print("  ACTION NEEDED:")
    for i, issue in enumerate(issues, 1):
        print(f"  {i}. {issue}")
    print()
    print("  After fixing, re-run:  python setup_check.py")
else:
    print("  ✅ All checks passed!  Run:  python main.py")
print("=" * 65)
