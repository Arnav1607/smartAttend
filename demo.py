
from excel_reports import merge_attendance


rows = merge_attendance("IOT")
print(len(rows))
print(set(r["subject"] for r in rows))
print(set(r["dept"] for r in rows))