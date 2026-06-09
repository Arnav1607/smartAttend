"""
prediction.py – SmartAttend v2.0
Predict students likely to be absent using historical attendance data.
Uses scikit-learn RandomForest; falls back to heuristic if unavailable.
Called from: dashboard.py → _open_prediction()
"""

from datetime import datetime
from config   import safe_query

try:
    import numpy as np
    from sklearn.ensemble       import RandomForestClassifier
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("[PREDICT] Install: pip install scikit-learn numpy")


def _build_features(student_id: str, subject_id: int) -> list | None:
    rows = safe_query(
        "SELECT date, status FROM attendance "
        "WHERE student_id=%s AND subject_id=%s ORDER BY date DESC LIMIT 30",
        (student_id, subject_id), fetchall=True)
    if not rows or len(rows) < 5:
        return None

    total   = len(rows)
    present = sum(1 for r in rows if r[1] in ("Present","Late"))
    pct     = present / total

    today  = datetime.now()
    last_7 = sum(1 for r in rows
                 if (today.date() - r[0]).days <= 7 and r[1] == "Absent")
    return [today.weekday(), today.isocalendar()[1], last_7, pct]


def _heuristic_prob(pct, last7, day) -> float:
    p = 0.0
    if pct < 0.75: p += 0.30
    if pct < 0.60: p += 0.20
    if last7 >= 2: p += 0.20
    if last7 >= 4: p += 0.15
    if day in (0, 4): p += 0.05
    return min(p, 0.95)


def _reason(pct, last7, day) -> str:
    parts = []
    if pct < 0.75:      parts.append(f"Overall attendance {pct*100:.0f}%")
    if last7 >= 2:       parts.append(f"Absent {last7}× in last 7 lectures")
    if day in (0, 4):    parts.append("Monday/Friday pattern")
    return "; ".join(parts) or "Historical pattern"


def predict_absentees(subject_id: int) -> list[dict]:
    """
    Return students predicted to be absent today, sorted by probability.
    Each item: {student_id, name, probability, reason}
    """
    students     = safe_query("SELECT student_id,name FROM students",
                              fetchall=True) or []
    predictions  = []

    for sid, name in students:
        feats = _build_features(sid, subject_id)
        if feats is None:
            continue
        day_of_week, _, last_7, overall_pct = feats

        if ML_AVAILABLE:
            history = safe_query(
                "SELECT DAYOFWEEK(date), WEEK(date), status "
                "FROM attendance WHERE student_id=%s AND subject_id=%s ORDER BY date",
                (sid, subject_id), fetchall=True) or []
            if len(history) >= 8:
                X = [[r[0], r[1], 0, overall_pct] for r in history]
                y = [1 if r[2] == "Absent" else 0  for r in history]
                try:
                    clf = RandomForestClassifier(n_estimators=20, random_state=42)
                    clf.fit(X, y)
                    prob = clf.predict_proba([feats])[0][1]
                except Exception:
                    prob = _heuristic_prob(overall_pct, last_7, day_of_week)
            else:
                prob = _heuristic_prob(overall_pct, last_7, day_of_week)
        else:
            prob = _heuristic_prob(overall_pct, last_7, day_of_week)

        if prob > 0.45:
            predictions.append(dict(
                student_id  = sid,
                name        = name,
                probability = round(prob * 100, 1),
                reason      = _reason(overall_pct, last_7, day_of_week),
            ))

    predictions.sort(key=lambda x: x["probability"], reverse=True)
    return predictions
