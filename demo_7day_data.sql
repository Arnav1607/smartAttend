-- ============================================================
--  SmartAttend – 7-Day Realistic Demo Data
--  Generates attendance for last 7 days so dashboard graphs
--  look populated and meaningful.
--
--  Run:   mysql -u root -p < demo_7day_data.sql
-- ============================================================

USE smartattend;

-- ── Clean out old demo rows to avoid duplicates ─────────────
DELETE FROM attendance WHERE marked_by IN ('demo','demo_7day');

-- ════════════════════════════════════════════════════════════
--  HELPER: we insert for each of the last 7 days
--  Subjects (IOT branch): OS, DBMS, CT, MDM, DT, OE, BMD
--  Subject IDs assumed from database_setup.sql inserts
--  (re-insert subjects to ensure correct IDs)
-- ════════════════════════════════════════════════════════════

-- Ensure subjects exist (IOT timetable subjects)
INSERT IGNORE INTO subjects
  (subject_code,subject_name,department,semester,teacher,day_of_week,start_time,end_time,classroom)
VALUES
  ('OS',  'OS',    'IOT','SEM 5','Dr. Sharma',  'Monday',    '09:30:00','10:30:00','412'),
  ('DBMS','DBMS',  'IOT','SEM 5','Prof. Mehta', 'Monday',    '10:30:00','11:30:00','412'),
  ('CT',  'CT',    'IOT','SEM 5','Prof. Joshi', 'Monday',    '11:30:00','12:30:00','412'),
  ('OE',  'OE',    'IOT','SEM 5','Dr. Rao',     'Monday',    '13:00:00','14:00:00','412'),
  ('MDM', 'MDM',   'IOT','SEM 5','Dr. Kulkarni','Wednesday', '10:30:00','11:30:00','412'),
  ('DT',  'DT',    'IOT','SEM 5','Dr. Patil',   'Wednesday', '09:30:00','10:30:00','412'),
  ('BMD', 'BMD',   'IOT','SEM 5','Prof. Nair',  'Tuesday',   '10:30:00','11:30:00','412');

-- Ensure demo IOT students exist
INSERT IGNORE INTO students
  (student_id,name,roll_no,department,course,year,semester,
   division,gender,dob,email,phone,address,teacher,
   parent_phone,parent_email,photo_status)
VALUES
  ('IT001','Arnav Kadam',   '01','IOT','BE','2024-25','SEM 5','A','Male',  '15/08/2003','arnav@student.edu',   '9823001001','Pune','Dr. Sharma','9823001000','parent.arnav@gmail.com',  'No'),
  ('IT002','Kaushal Patil', '02','IOT','BE','2024-25','SEM 5','A','Male',  '22/03/2003','kaushal@student.edu', '9823001002','Pune','Dr. Sharma','9823001003','parent.kaushal@gmail.com','No'),
  ('IT003','Raj Sharma',    '03','IOT','BE','2024-25','SEM 5','A','Male',  '10/11/2002','raj@student.edu',     '9823001004','Pune','Dr. Sharma','9823001005','parent.raj@gmail.com',    'No'),
  ('IT004','Kshitij More',  '04','IOT','BE','2024-25','SEM 5','A','Male',  '05/07/2003','kshitij@student.edu', '9823001006','Pune','Dr. Sharma','9823001007','parent.kshitij@gmail.com','No'),
  ('IT005','Priya Deshmukh','05','IOT','BE','2024-25','SEM 5','A','Female','28/02/2003','priya@student.edu',   '9823001008','Pune','Dr. Sharma','9823001009','parent.priya@gmail.com',  'No'),
  ('IT006','Sneha Kulkarni','06','IOT','BE','2024-25','SEM 5','A','Female','14/09/2002','sneha@student.edu',   '9823001010','Pune','Dr. Sharma','9823001011','parent.sneha@gmail.com',  'No'),
  ('IT007','Vikram Shinde', '07','IOT','BE','2024-25','SEM 5','A','Male',  '31/01/2003','vikram@student.edu',  '9823001012','Pune','Dr. Sharma','9823001013','parent.vikram@gmail.com', 'No'),
  ('IT008','Ananya Joshi',  '08','IOT','BE','2024-25','SEM 5','A','Female','18/06/2003','ananya@student.edu',  '9823001014','Pune','Dr. Sharma','9823001015','parent.ananya@gmail.com', 'No'),
  ('IT009','Rohan Gaikwad', '09','IOT','BE','2024-25','SEM 5','A','Male',  '25/04/2002','rohan@student.edu',   '9823001016','Pune','Dr. Sharma','9823001017','parent.rohan@gmail.com',  'No'),
  ('IT010','Ishita Wagh',   '10','IOT','BE','2024-25','SEM 5','A','Female','07/12/2003','ishita@student.edu',  '9823001018','Pune','Dr. Sharma','9823001019','parent.ishita@gmail.com', 'No');

-- ════════════════════════════════════════════════════════════
--  7-DAY ATTENDANCE (Day-6 to Day-0 = today)
--  Pattern designed so bar chart looks realistic:
--    Day-6: 70%  Day-5: 80%  Day-4: 65%  Day-3: 90%
--    Day-2: 75%  Day-1: 85%  Day-0 (today): 80%
-- ════════════════════════════════════════════════════════════

-- ── DAY -6  (low day, 70%) ────────────────────────────────
-- OS lecture: IT001-IT007 present, IT008-IT010 absent
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',1,'OS',   CURDATE()-6,'09:32:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',1,'OS',   CURDATE()-6,'09:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',1,'OS',   CURDATE()-6,'09:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',1,'OS',   CURDATE()-6,'09:33:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',1,'OS',   CURDATE()-6,'09:30:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',1,'OS',   CURDATE()-6,'09:45:00','Late',   'demo_7day'),
('IT007','Vikram Shinde', '07','IOT',1,'OS',   CURDATE()-6,'09:31:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',1,'OS',   CURDATE()-6,'00:00:00','Absent', 'demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',1,'OS',   CURDATE()-6,'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',1,'OS',   CURDATE()-6,'00:00:00','Absent', 'demo_7day');
-- DBMS lecture
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',2,'DBMS', CURDATE()-6,'10:31:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',2,'DBMS', CURDATE()-6,'10:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',2,'DBMS', CURDATE()-6,'10:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',2,'DBMS', CURDATE()-6,'00:00:00','Absent', 'demo_7day'),
('IT005','Priya Deshmukh','05','IOT',2,'DBMS', CURDATE()-6,'10:32:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',2,'DBMS', CURDATE()-6,'00:00:00','Absent', 'demo_7day'),
('IT007','Vikram Shinde', '07','IOT',2,'DBMS', CURDATE()-6,'10:31:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',2,'DBMS', CURDATE()-6,'00:00:00','Absent', 'demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',2,'DBMS', CURDATE()-6,'10:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',2,'DBMS', CURDATE()-6,'10:30:00','Present','demo_7day');

-- ── DAY -5  (good day, 80%) ───────────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',3,'CT',   CURDATE()-5,'11:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',3,'CT',   CURDATE()-5,'11:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',3,'CT',   CURDATE()-5,'11:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',3,'CT',   CURDATE()-5,'11:31:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',3,'CT',   CURDATE()-5,'11:45:00','Late',   'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',3,'CT',   CURDATE()-5,'11:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',3,'CT',   CURDATE()-5,'11:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',3,'CT',   CURDATE()-5,'11:32:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',3,'CT',   CURDATE()-5,'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',3,'CT',   CURDATE()-5,'00:00:00','Absent', 'demo_7day');
-- OE
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',4,'OE',   CURDATE()-5,'13:00:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',4,'OE',   CURDATE()-5,'13:01:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',4,'OE',   CURDATE()-5,'13:00:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',4,'OE',   CURDATE()-5,'13:00:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',4,'OE',   CURDATE()-5,'00:00:00','Absent', 'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',4,'OE',   CURDATE()-5,'13:02:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',4,'OE',   CURDATE()-5,'00:00:00','Absent', 'demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',4,'OE',   CURDATE()-5,'13:00:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',4,'OE',   CURDATE()-5,'13:00:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',4,'OE',   CURDATE()-5,'13:15:00','Late',   'demo_7day');

-- ── DAY -4  (low day, 65%) ───────────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',5,'MDM',  CURDATE()-4,'10:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',5,'MDM',  CURDATE()-4,'10:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',5,'MDM',  CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT004','Kshitij More',  '04','IOT',5,'MDM',  CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT005','Priya Deshmukh','05','IOT',5,'MDM',  CURDATE()-4,'10:30:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',5,'MDM',  CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT007','Vikram Shinde', '07','IOT',5,'MDM',  CURDATE()-4,'10:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',5,'MDM',  CURDATE()-4,'10:45:00','Late',   'demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',5,'MDM',  CURDATE()-4,'10:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',5,'MDM',  CURDATE()-4,'00:00:00','Absent', 'demo_7day');
-- DT
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',6,'DT',   CURDATE()-4,'09:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',6,'DT',   CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT003','Raj Sharma',    '03','IOT',6,'DT',   CURDATE()-4,'09:31:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',6,'DT',   CURDATE()-4,'09:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',6,'DT',   CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',6,'DT',   CURDATE()-4,'09:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',6,'DT',   CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',6,'DT',   CURDATE()-4,'09:32:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',6,'DT',   CURDATE()-4,'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',6,'DT',   CURDATE()-4,'09:30:00','Present','demo_7day');

-- ── DAY -3  (excellent day, 90%) ─────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',7,'BMD',  CURDATE()-3,'09:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',7,'BMD',  CURDATE()-3,'09:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',7,'BMD',  CURDATE()-3,'09:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',7,'BMD',  CURDATE()-3,'09:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',7,'BMD',  CURDATE()-3,'09:32:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',7,'BMD',  CURDATE()-3,'09:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',7,'BMD',  CURDATE()-3,'09:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',7,'BMD',  CURDATE()-3,'09:33:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',7,'BMD',  CURDATE()-3,'09:31:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',7,'BMD',  CURDATE()-3,'00:00:00','Absent', 'demo_7day');
-- CT also on day -3
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',3,'CT',   CURDATE()-3,'11:31:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',3,'CT',   CURDATE()-3,'00:00:00','Absent', 'demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',3,'CT',   CURDATE()-3,'11:32:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',3,'CT',   CURDATE()-3,'11:30:00','Present','demo_7day');

-- ── DAY -2  (75% exactly) ────────────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',1,'OS',   CURDATE()-2,'09:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',1,'OS',   CURDATE()-2,'09:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',1,'OS',   CURDATE()-2,'09:32:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',1,'OS',   CURDATE()-2,'09:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',1,'OS',   CURDATE()-2,'09:40:00','Late',   'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',1,'OS',   CURDATE()-2,'09:31:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',1,'OS',   CURDATE()-2,'09:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',1,'OS',   CURDATE()-2,'00:00:00','Absent', 'demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',1,'OS',   CURDATE()-2,'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',1,'OS',   CURDATE()-2,'00:00:00','Absent', 'demo_7day');
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',2,'DBMS', CURDATE()-2,'10:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',2,'DBMS', CURDATE()-2,'00:00:00','Absent', 'demo_7day'),
('IT007','Vikram Shinde', '07','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',2,'DBMS', CURDATE()-2,'00:00:00','Absent', 'demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',2,'DBMS', CURDATE()-2,'10:32:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',2,'DBMS', CURDATE()-2,'10:30:00','Present','demo_7day');

-- ── DAY -1  (good day, 85%) ──────────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',4,'OE',   CURDATE()-1,'13:01:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',4,'OE',   CURDATE()-1,'13:30:00','Late',   'demo_7day'),
('IT007','Vikram Shinde', '07','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',4,'OE',   CURDATE()-1,'13:02:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',4,'OE',   CURDATE()-1,'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',4,'OE',   CURDATE()-1,'13:00:00','Present','demo_7day');
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',5,'MDM',  CURDATE()-1,'10:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',5,'MDM',  CURDATE()-1,'00:00:00','Absent', 'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',5,'MDM',  CURDATE()-1,'10:32:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',5,'MDM',  CURDATE()-1,'10:30:00','Present','demo_7day');

-- ── TODAY (Day 0, 80%) ────────────────────────────────────
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',1,'OS',   CURDATE(),'09:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',1,'OS',   CURDATE(),'09:31:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',1,'OS',   CURDATE(),'09:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',1,'OS',   CURDATE(),'09:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',1,'OS',   CURDATE(),'09:40:00','Late',   'demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',1,'OS',   CURDATE(),'09:31:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',1,'OS',   CURDATE(),'09:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',1,'OS',   CURDATE(),'09:33:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',1,'OS',   CURDATE(),'00:00:00','Absent', 'demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',1,'OS',   CURDATE(),'00:00:00','Absent', 'demo_7day');
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',2,'DBMS', CURDATE(),'00:00:00','Absent', 'demo_7day'),
('IT005','Priya Deshmukh','05','IOT',2,'DBMS', CURDATE(),'10:31:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',2,'DBMS', CURDATE(),'10:32:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',2,'DBMS', CURDATE(),'10:30:00','Present','demo_7day');
-- CT today
INSERT IGNORE INTO attendance(student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Arnav Kadam',   '01','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT002','Kaushal Patil', '02','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT003','Raj Sharma',    '03','IOT',3,'CT',   CURDATE(),'11:31:00','Present','demo_7day'),
('IT004','Kshitij More',  '04','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT005','Priya Deshmukh','05','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT006','Sneha Kulkarni','06','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT007','Vikram Shinde', '07','IOT',3,'CT',   CURDATE(),'00:00:00','Absent', 'demo_7day'),
('IT008','Ananya Joshi',  '08','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT009','Rohan Gaikwad', '09','IOT',3,'CT',   CURDATE(),'11:30:00','Present','demo_7day'),
('IT010','Ishita Wagh',   '10','IOT',3,'CT',   CURDATE(),'11:45:00','Late',   'demo_7day');

-- ── Demo alert for IT003 (Raj) who has low attendance ─────
INSERT IGNORE INTO alert_log(student_id,alert_type,message,status)
VALUES('IT003','portal',
 '⚠️ Your attendance in DT is below 75%. Please attend classes regularly to avoid academic consequences.',
 'unread');

-- ── Verify ───────────────────────────────────────────────────
SELECT 'Demo data loaded!' AS Status;
SELECT COUNT(*) AS total_attendance_records FROM attendance WHERE marked_by='demo_7day';
SELECT
  DATE_FORMAT(date,'%Y-%m-%d') AS day,
  COUNT(DISTINCT student_id) AS students,
  SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END) AS present,
  COUNT(*) AS total,
  ROUND(SUM(CASE WHEN status IN ('Present','Late') THEN 1 ELSE 0 END)/COUNT(*)*100,1) AS pct
FROM attendance
WHERE marked_by='demo_7day'
GROUP BY date
ORDER BY date;
