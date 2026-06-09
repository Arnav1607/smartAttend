"""
import_sql_to_csv.py – SmartAttend v2.0
Imports attendance data from SQL files into attendance.csv
"""

import os
import re
import csv
from datetime import datetime

# Configuration
REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
ATTENDANCE_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.csv")


def parse_sql_values(sql_file):
    """Extract VALUES from SQL INSERT statements"""
    records = []
    
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"❌ Error reading {sql_file}: {e}")
        return records
    
    # Find all VALUES (...), (...), ... patterns
    values_pattern = r"VALUES\s*(.*?)(?:;|$)"
    matches = re.findall(values_pattern, content, re.IGNORECASE | re.DOTALL)
    
    for match in matches:
        # Split by ), ( to get individual records
        record_strings = re.findall(r"\((.*?)\)(?=,\s*\(|\s*;|$)", match, re.DOTALL)
        
        for record_str in record_strings:
            # Parse the values - handle quoted strings
            values = []
            in_quotes = False
            current_val = ""
            
            for char in record_str:
                if char == "'" and (not current_val or current_val[-1] != "\\"):
                    in_quotes = not in_quotes
                    current_val += char
                elif char == "," and not in_quotes:
                    values.append(current_val.strip())
                    current_val = ""
                else:
                    current_val += char
            
            if current_val:
                values.append(current_val.strip())
            
            # Remove quotes from values
            values = [v.strip("'\"") for v in values]
            
            if len(values) >= 9:  # Ensure we have all columns
                try:
                    student_id = values[0]
                    student_name = values[1]
                    roll_no = values[2]
                    department = values[3]
                    subject_name = values[4]
                    raw_date = values[5]
                    try:
                        date_obj = datetime.strptime(raw_date, "%d-%m-%Y")
                        date_str = date_obj.strftime("%d-%m-%y")   # convert to 2-digit year
                    except:
                        date_str = raw_date
                    time_in = values[6]
                    status = values[7]
                    
                    records.append({
                        'student_id': student_id,
                        'roll_no': roll_no,
                        'student_name': student_name,
                        'department': department,
                        'time_in': time_in,
                        'date': date_str,
                        'status': status,
                        'subject': subject_name,
                    })
                except Exception as e:
                    print(f"⚠️  Skipping malformed record in {sql_file}: {e}")
                    continue
    
    return records


def deduplicate_records(records):
    """Remove duplicate records by (student_id, date, time_in)"""
    seen = set()
    unique_records = []
    
    for record in records:
        key = (record['student_id'], record['date'], record['time_in'])
        if key not in seen:
            seen.add(key)
            unique_records.append(record)
    
    return unique_records


def import_sql_files_to_csv():
    """Main function to import all SQL files to CSV"""
    
    all_records = []
    
    # Find all .sql files in reports directory
    sql_files = [f for f in os.listdir(REPORTS_DIR) if f.endswith('.sql')]
    
    if not sql_files:
        print("❌ No SQL files found in reports directory!")
        return
    
    print(f"\n📋 Found {len(sql_files)} SQL file(s):")
    for sql_file in sql_files:
        print(f"   • {sql_file}")
    
    # Parse each SQL file
    for sql_file in sql_files:
        sql_path = os.path.join(REPORTS_DIR, sql_file)
        print(f"\n📖 Parsing {sql_file}...")
        records = parse_sql_values(sql_path)
        all_records.extend(records)
        print(f"   ✓ Extracted {len(records)} records")
    
    if not all_records:
        print("\n❌ No records found in SQL files!")
        return
    
    print(f"\n📊 Total records before deduplication: {len(all_records)}")
    
    # Deduplicate
    all_records = deduplicate_records(all_records)
    print(f"📊 Total records after deduplication: {len(all_records)}")
    
    # Read existing CSV to avoid duplicates
    existing_keys = set()
    if os.path.exists(ATTENDANCE_CSV):
        try:
            with open(ATTENDANCE_CSV, 'r', encoding='utf-8', errors='replace') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    key = (row.get('student_id', ''), row.get('date', ''), row.get('time_in', ''))
                    if key[0]:  # Only if student_id exists
                        existing_keys.add(key)
            print(f"✓ Found {len(existing_keys)} existing records in CSV")
        except Exception as e:
            print(f"⚠️  Could not read existing CSV: {e}")
    
    # Filter out duplicates
    new_records = []
    for record in all_records:
        key = (record['student_id'], record['date'], record['time_in'])
        if key not in existing_keys:
            new_records.append(record)
    
    print(f"📝 New records to add: {len(new_records)}")
    
    if not new_records:
        print("\n✅ All records already exist in CSV!")
        return
    
    # Append to CSV
    try:
        file_exists = os.path.exists(ATTENDANCE_CSV) and os.path.getsize(ATTENDANCE_CSV) > 0
        
        with open(ATTENDANCE_CSV, 'a', newline='', encoding='utf-8') as f:
            fieldnames = ['student_id', 'roll_no', 'student_name', 'department', 'time_in', 'date', 'status', 'subject']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            # Write header if file is empty
            if not file_exists:
                writer.writeheader()
            
            for record in new_records:
                writer.writerow(record)
        
        print(f"\n✅ Successfully added {len(new_records)} records to attendance.csv!")
        print(f"📁 Updated file: {ATTENDANCE_CSV}")
        
    except Exception as e:
        print(f"\n❌ Error writing to CSV: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("  SmartAttend – SQL to CSV Import Tool")
    print("=" * 60)
    import_sql_files_to_csv()
    print("\n" + "=" * 60)
