"""
config.py – SmartAttend v2.0
Central configuration, DB connection pool, and shared constants.
All other modules import from here – single source of truth.
"""

import os

# ══════════════════════════════════════════════════════════════
#  PATHS
# ══════════════════════════════════════════════════════════════
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
DATA_DIR       = os.path.join(BASE_DIR, "data")
REPORTS_DIR    = os.path.join(BASE_DIR, "reports")
ASSETS_DIR     = os.path.join(BASE_DIR, "assets")
CASCADE_PATH   = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
CLASSIFIER     = os.path.join(BASE_DIR, "classifier.xml")
ATTENDANCE_CSV = os.path.join(BASE_DIR, "attendance.csv")

for _d in (DATA_DIR, REPORTS_DIR, ASSETS_DIR):
    os.makedirs(_d, exist_ok=True)

# ══════════════════════════════════════════════════════════════
#  APP META
# ══════════════════════════════════════════════════════════════
APP_NAME = "SmartAttend"
COLLEGE  = "SMT. Indira Gandhi College of Engineering"
DEPT     = "Department of IOT and Cyber Security"

# ══════════════════════════════════════════════════════════════
#  DATABASE
#  ⚠  Change password to match YOUR MySQL installation
# ══════════════════════════════════════════════════════════════
DB_CONFIG = dict(
    host     = "127.0.0.1",
    user     = "root",
    password = "root",      # ← change this
    database = "smartattend",
    port     = 3306,        # ← change to 3307 if using XAMPP
)

# ══════════════════════════════════════════════════════════════
#  EMAIL / WHATSAPP ALERTS  (optional)
# ══════════════════════════════════════════════════════════════
EMAIL_CONFIG = dict(
    smtp_host = "smtp.gmail.com",
    smtp_port = 587,
    sender    = "your_email@gmail.com",
    password  = "your_app_password",
)

# ══════════════════════════════════════════════════════════════
#  THRESHOLDS
# ══════════════════════════════════════════════════════════════
ATTENDANCE_THRESHOLD = 75    # % below which alerts fire
LBPH_CONFIDENCE      = 77    # min confidence % to accept a face match
LATE_GRACE_MINS      = 5     # minutes after start before marking Late

# ══════════════════════════════════════════════════════════════
#  THEME COLOURS  (shared across all windows)
# ══════════════════════════════════════════════════════════════
THEME = dict(
    bg_dark    = "#0a0e1a",
    bg_mid     = "#111827",
    bg_card    = "#1f2937",
    accent     = "#6366f1",
    accent2    = "#06b6d4",
    success    = "#10b981",
    warning    = "#f59e0b",
    danger     = "#ef4444",
    text_main  = "#f1f5f9",
    text_muted = "#94a3b8",
)

# ══════════════════════════════════════════════════════════════
#  DATABASE HELPERS
# ══════════════════════════════════════════════════════════════
DB_AVAILABLE = False


def check_db() -> bool:
    """Probe MySQL; update DB_AVAILABLE. Returns True if reachable."""
    global DB_AVAILABLE
    try:
        import mysql.connector
        conn = mysql.connector.connect(
            host              = DB_CONFIG["host"],
            user              = DB_CONFIG["user"],
            password          = DB_CONFIG["password"],
            port              = DB_CONFIG["port"],
            connection_timeout= 3,
        )
        conn.close()
        DB_AVAILABLE = True
        return True
    except Exception:
        DB_AVAILABLE = False
        return False


def get_connection():
    """Return a fresh MySQL connection (raises on failure)."""
    import mysql.connector
    return mysql.connector.connect(**DB_CONFIG)


def safe_query(sql: str, params=(), *,
               fetchone: bool = False,
               fetchall: bool = False,
               commit: bool = False):
    """
    Execute SQL safely; returns None silently if DB is unavailable.

    Examples:
        rows = safe_query("SELECT ...", fetchall=True)
        row  = safe_query("SELECT ...", fetchone=True)
        n    = safe_query("INSERT ...", commit=True)   # returns rowcount
    """
    conn = cur = None
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.rowcount
        if fetchone:
            return cur.fetchone()
        if fetchall:
            return cur.fetchall()
        return None
    except Exception as e:
        print(f"[DB] {e}")
        return None
    finally:
        try:
            if cur:  cur.close()
            if conn: conn.close()
        except Exception:
            pass


# Probe at import time
check_db()
