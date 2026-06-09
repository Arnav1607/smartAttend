-- ============================================================
--  SmartAttend – Demo Data
--  Populates BOTH databases with realistic data.
--
--  Run in CMD (from project folder):
--    mysql -u root -p --port=3307 < demo_data.sql
--
--  Or in MySQL Workbench:
--    File → Open SQL Script → select this file → Ctrl+Shift+Enter
-- ============================================================


-- ============================================================
--  PART 1 – smartattend  (new dashboard database)
-- ============================================================
USE smartattend;

-- ── Extra admin users ─────────────────────────────────────────
INSERT IGNORE INTO admin_users
    (full_name, username, email, phone, password, security_key)
VALUES
    ('Dr. Rajesh Sharma',  'rajesh',  'rajesh@college.edu',  '9876543210', 'pass123', 'SA2025'),
    ('Prof. Priya Verma',  'priya',   'priya@college.edu',   '9876543211', 'pass123', 'SA2025'),
    ('Prof. Amit Kulkarni','amit',    'amit@college.edu',    '9876543212', 'pass123', 'SA2025');

-- ── Full timetable ────────────────────────────────────────────
INSERT IGNORE INTO subjects
    (subject_code, subject_name, department, semester,
     teacher, day_of_week, start_time, end_time, classroom)
VALUES
-- COMPUTER SEM 5
    ('CS301', 'Data Structures',          'COMPUTER', 'SEM 5', 'Prof. Sharma',   'Monday',    '09:00:00', '10:00:00', 'Room-101'),
    ('CS302', 'Database Management',      'COMPUTER', 'SEM 5', 'Prof. Verma',    'Monday',    '10:00:00', '11:00:00', 'Room-102'),
    ('CS303', 'Machine Learning',         'COMPUTER', 'SEM 5', 'Prof. Kulkarni', 'Tuesday',   '09:00:00', '10:00:00', 'Room-101'),
    ('CS304', 'Computer Networks',        'COMPUTER', 'SEM 5', 'Prof. Patil',    'Wednesday', '09:00:00', '10:00:00', 'Room-103'),
    ('CS305', 'Operating Systems',        'COMPUTER', 'SEM 5', 'Prof. Mehta',    'Thursday',  '09:00:00', '10:00:00', 'Room-101'),
    ('CS306', 'Software Engineering',     'COMPUTER', 'SEM 5', 'Prof. Sharma',   'Friday',    '09:00:00', '10:00:00', 'Room-102'),
-- AIML SEM 5
    ('AI301', 'Deep Learning',            'AIML',     'SEM 5', 'Prof. Mehta',    'Monday',    '11:00:00', '12:00:00', 'Room-201'),
    ('AI302', 'Natural Language Proc.',   'AIML',     'SEM 5', 'Prof. Kulkarni', 'Tuesday',   '11:00:00', '12:00:00', 'Room-201'),
    ('AI303', 'Computer Vision',          'AIML',     'SEM 5', 'Prof. Verma',    'Wednesday', '11:00:00', '12:00:00', 'Room-202'),
    ('AI304', 'Reinforcement Learning',   'AIML',     'SEM 5', 'Prof. Patil',    'Thursday',  '11:00:00', '12:00:00', 'Room-201'),
-- AIDS SEM 3
    ('DS201', 'Statistics & Probability', 'AIDS',     'SEM 3', 'Prof. Joshi',    'Monday',    '14:00:00', '15:00:00', 'Room-301'),
    ('DS202', 'Data Wrangling',           'AIDS',     'SEM 3', 'Prof. Nair',     'Wednesday', '14:00:00', '15:00:00', 'Room-301'),
-- IOT SEM 3
    ('IT201', 'Embedded Systems',         'IOT',      'SEM 3', 'Prof. Desai',    'Tuesday',   '14:00:00', '15:00:00', 'Room-401'),
    ('IT202', 'Sensor Networks',          'IOT',      'SEM 3', 'Prof. Shah',     'Thursday',  '14:00:00', '15:00:00', 'Room-401'),
    ('IT203', 'IoT Protocols',             'IOT',      'SEM 3', 'Prof. Desai',    'Friday',    '14:00:00', '15:00:00', 'Room-401'),
    ('IT204', 'Cloud Computing',           'IOT',      'SEM 3', 'Prof. Shah',     'Monday',    '15:00:00', '16:00:00', 'Room-402'),
    ('IT205', 'Microcontrollers',          'IOT',      'SEM 3', 'Prof. Desai',    'Wednesday', '15:00:00', '16:00:00', 'Room-402');

-- ── 25 Students ───────────────────────────────────────────────
INSERT IGNORE INTO students
    (student_id, name, roll_no, department, course, year, semester,
     division, gender, dob, email, phone, address, teacher,
     parent_phone, parent_email, photo_status)
VALUES
-- COMPUTER SEM 5 Div A (10 students)
('CS001','Arnav Kadam',      '01','COMPUTER','BE','2024-25','SEM 5','A','Male',  '15/08/2003','arnav.kadam@student.edu',   '9823456701','Pune, Maharashtra',  'Prof. Sharma',  '9823456700','parent.arnav@gmail.com',  'No'),
('CS002','Priya Deshmukh',   '02','COMPUTER','BE','2024-25','SEM 5','A','Female','22/03/2003','priya.deshmukh@student.edu', '9823456702','Nashik, Maharashtra', 'Prof. Sharma',  '9823456703','parent.priya@gmail.com',   'No'),
('CS003','Rahul Patil',      '03','COMPUTER','BE','2024-25','SEM 5','A','Male',  '10/11/2002','rahul.patil@student.edu',    '9823456704','Mumbai, Maharashtra', 'Prof. Sharma',  '9823456705','parent.rahul@gmail.com',   'No'),
('CS004','Sneha Kulkarni',   '04','COMPUTER','BE','2024-25','SEM 5','A','Female','05/07/2003','sneha.kulkarni@student.edu', '9823456706','Aurangabad, MH',      'Prof. Sharma',  '9823456707','parent.sneha@gmail.com',   'No'),
('CS005','Akash Sharma',     '05','COMPUTER','BE','2024-25','SEM 5','A','Male',  '28/02/2003','akash.sharma@student.edu',   '9823456708','Nagpur, Maharashtra', 'Prof. Sharma',  '9823456709','parent.akash@gmail.com',   'No'),
('CS006','Pooja Jadhav',     '06','COMPUTER','BE','2024-25','SEM 5','A','Female','14/09/2002','pooja.jadhav@student.edu',   '9823456710','Kolhapur, MH',        'Prof. Sharma',  '9823456711','parent.pooja@gmail.com',   'No'),
('CS007','Vikram Shinde',    '07','COMPUTER','BE','2024-25','SEM 5','A','Male',  '31/01/2003','vikram.shinde@student.edu',  '9823456712','Solapur, Maharashtra','Prof. Sharma',  '9823456713','parent.vikram@gmail.com',  'No'),
('CS008','Ananya Bhosale',   '08','COMPUTER','BE','2024-25','SEM 5','A','Female','18/06/2003','ananya.bhosale@student.edu', '9823456714','Satara, Maharashtra', 'Prof. Sharma',  '9823456715','parent.ananya@gmail.com',  'No'),
('CS009','Rohan Gaikwad',    '09','COMPUTER','BE','2024-25','SEM 5','A','Male',  '25/04/2002','rohan.gaikwad@student.edu',  '9823456716','Thane, Maharashtra',  'Prof. Sharma',  '9823456717','parent.rohan@gmail.com',   'No'),
('CS010','Ishita Wagh',      '10','COMPUTER','BE','2024-25','SEM 5','A','Female','07/12/2003','ishita.wagh@student.edu',    '9823456718','Jalgaon, Maharashtra','Prof. Sharma',  '9823456719','parent.ishita@gmail.com',  'No'),
-- COMPUTER SEM 5 Div B (5 students)
('CS011','Saurabh More',     '11','COMPUTER','BE','2024-25','SEM 5','B','Male',  '19/10/2002','saurabh.more@student.edu',   '9823456720','Pune, Maharashtra',  'Prof. Verma',   '9823456721','parent.saurabh@gmail.com', 'No'),
('CS012','Rutuja Pawar',     '12','COMPUTER','BE','2024-25','SEM 5','B','Female','02/05/2003','rutuja.pawar@student.edu',   '9823456722','Pune, Maharashtra',  'Prof. Verma',   '9823456723','parent.rutuja@gmail.com',  'No'),
('CS013','Nikhil Sawant',    '13','COMPUTER','BE','2024-25','SEM 5','B','Male',  '11/08/2002','nikhil.sawant@student.edu',  '9823456724','Mumbai, Maharashtra','Prof. Verma',   '9823456725','parent.nikhil@gmail.com',  'No'),
('CS014','Kavya Nair',       '14','COMPUTER','BE','2024-25','SEM 5','B','Female','30/03/2003','kavya.nair@student.edu',     '9823456726','Pune, Maharashtra',  'Prof. Verma',   '9823456727','parent.kavya@gmail.com',   'No'),
('CS015','Omkar Chavan',     '15','COMPUTER','BE','2024-25','SEM 5','B','Male',  '16/07/2002','omkar.chavan@student.edu',   '9823456728','Nanded, Maharashtra','Prof. Verma',   '9823456729','parent.omkar@gmail.com',   'No'),
-- AIML SEM 5 (5 students)
('AI001','Tanvi Joshi',      '01','AIML',    'BE','2024-25','SEM 5','A','Female','23/01/2003','tanvi.joshi@student.edu',    '9834567801','Pune, Maharashtra',  'Prof. Mehta',   '9834567800','parent.tanvi@gmail.com',   'No'),
('AI002','Harsh Mehta',      '02','AIML',    'BE','2024-25','SEM 5','A','Male',  '08/06/2002','harsh.mehta@student.edu',    '9834567802','Thane, Maharashtra', 'Prof. Mehta',   '9834567803','parent.harsh@gmail.com',   'No'),
('AI003','Shreya Tiwari',    '03','AIML',    'BE','2024-25','SEM 5','A','Female','17/11/2002','shreya.tiwari@student.edu',  '9834567804','Nagpur, Maharashtra','Prof. Mehta',   '9834567805','parent.shreya@gmail.com',  'No'),
('AI004','Yash Pandey',      '04','AIML',    'BE','2024-25','SEM 5','A','Male',  '29/09/2003','yash.pandey@student.edu',    '9834567806','Mumbai, Maharashtra','Prof. Mehta',   '9834567807','parent.yash@gmail.com',    'No'),
('AI005','Mia Rodrigues',    '05','AIML',    'BE','2024-25','SEM 5','A','Female','03/04/2003','mia.rodrigues@student.edu',  '9834567808','Goa',                 'Prof. Mehta',   '9834567809','parent.mia@gmail.com',     'No'),
-- AIDS SEM 3 (3 students)
('DS001','Aditya Nair',      '01','AIDS',    'SE','2024-25','SEM 3','A','Male',  '12/02/2004','aditya.nair@student.edu',    '9845678901','Pune, Maharashtra',  'Prof. Joshi',   '9845678900','parent.aditya@gmail.com',  'No'),
('DS002','Riya Pillai',      '02','AIDS',    'SE','2024-25','SEM 3','A','Female','27/08/2004','riya.pillai@student.edu',    '9845678902','Kochi, Kerala',       'Prof. Joshi',   '9845678903','parent.riya@gmail.com',    'No'),
('DS003','Kartik Iyer',      '03','AIDS',    'SE','2024-25','SEM 3','A','Male',  '05/05/2004','kartik.iyer@student.edu',    '9845678904','Chennai, TN',         'Prof. Joshi',   '9845678905','parent.kartik@gmail.com',  'No'),
-- IOT SEM 3 (2 students)
('IT001','Neha Desai',       '01','IOT',     'SE','2024-25','SEM 3','A','Female','20/10/2004','neha.desai@student.edu',     '9856789001','Surat, Gujarat',      'Prof. Desai',   '9856789000','parent.neha@gmail.com',    'No'),
('IT002','Karan Shah',       '02','IOT',     'SE','2024-25','SEM 3','A','Male',  '14/03/2004','karan.shah@student.edu',     '9856789002','Ahmedabad, Gujarat',  'Prof. Desai',   '9856789003','parent.karan@gmail.com',   'No'),
('IT003','Pooja Rathod',     '03','IOT',     'SE','2024-25','SEM 3','A','Female','08/07/2004','pooja.rathod@student.edu',   '9856789004','Vadodara, Gujarat',   'Prof. Desai',   '9856789005','parent.pooja.r@gmail.com', 'No'),
('IT004','Amit Trivedi',     '04','IOT',     'SE','2024-25','SEM 3','B','Male',  '22/11/2003','amit.trivedi@student.edu',   '9856789006','Rajkot, Gujarat',     'Prof. Shah',    '9856789007','parent.amit.t@gmail.com',  'No'),
('IT005','Sneha Patel',      '05','IOT',     'SE','2024-25','SEM 3','B','Female','05/01/2004','sneha.patel@student.edu',    '9856789008','Gandhinagar, Gujarat','Prof. Shah',    '9856789009','parent.sneha.p@gmail.com',  'No'),
('IT006','Rahul Vyas',       '06','IOT',     'SE','2024-25','SEM 3','B','Male',  '17/06/2004','rahul.vyas@student.edu',     '9856789010','Surat, Gujarat',      'Prof. Shah',    '9856789011','parent.rahul.v@gmail.com',  'No'),
('IT007','Priya Mehta',      '07','IOT',     'SE','2024-25','SEM 3','A','Female','30/04/2004','priya.mehta@student.edu',    '9856789012','Ahmedabad, Gujarat',  'Prof. Desai',   '9856789013','parent.priya.m@gmail.com',  'No'),
('IT008','Dhruv Shah',       '08','IOT',     'SE','2024-25','SEM 3','A','Male',  '11/09/2003','dhruv.shah@student.edu',     '9856789014','Surat, Gujarat',      'Prof. Desai',   '9856789015','parent.dhruv.s@gmail.com',  'No'),
('IT009','Kavita Joshi',     '09','IOT',     'SE','2024-25','SEM 3','B','Female','25/02/2004','kavita.joshi@student.edu',   '9856789016','Vadodara, Gujarat',   'Prof. Shah',    '9856789017','parent.kavita.j@gmail.com', 'No'),
('IT010','Vivek Pandya',     '10','IOT',     'SE','2024-25','SEM 3','B','Male',  '03/12/2003','vivek.pandya@student.edu',   '9856789018','Rajkot, Gujarat',     'Prof. Shah',    '9856789019','parent.vivek.p@gmail.com',  'No');


-- ── Attendance records – last 30 days ─────────────────────────
-- We generate records for CS001–CS015 in subject 1 (Data Structures)
-- varying Present / Absent / Late realistically.
-- Subject IDs assumed: DS=1, DBM=2, ML=3, CN=4, OS=5

-- Helper: We insert per student, per date. Dates are relative to today.
-- CS001 Arnav – good attendance (90%+)
INSERT IGNORE INTO attendance (student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:02:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:01:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:03:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:08:00','Late',   'demo'),
('CS001','Arnav Kadam','01','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 28 DAY,'10:01:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 21 DAY,'10:00:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 14 DAY,'10:02:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 7 DAY, '10:00:00','Present','demo'),
('CS001','Arnav Kadam','01','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 2 DAY, '10:00:00','Present','demo'),
-- CS002 Priya – good attendance
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:02:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:11:00','Late',   'demo'),
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 27 DAY,'09:00:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 20 DAY,'09:00:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 13 DAY,'09:00:00','Absent', 'demo'),
('CS002','Priya Deshmukh','02','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 6 DAY, '09:00:00','Present','demo'),
-- CS003 Rahul – low attendance (below 75% – triggers alert)
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'00:00:00','Absent', 'demo'),
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '00:00:00','Absent', 'demo'),
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
('CS003','Rahul Patil','03','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 28 DAY,'10:00:00','Present','demo'),
('CS003','Rahul Patil','03','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('CS003','Rahul Patil','03','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 14 DAY,'00:00:00','Absent', 'demo'),
-- CS004 Sneha
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Present','demo'),
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS005 Akash
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Absent', 'demo'),
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:15:00','Late',   'demo'),
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS006 Pooja
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Present','demo'),
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Absent', 'demo'),
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS007 Vikram – low attendance
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'00:00:00','Absent', 'demo'),
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '00:00:00','Absent', 'demo'),
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS008 Ananya
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Present','demo'),
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:05:00','Late',   'demo'),
-- CS009 Rohan
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Present','demo'),
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'00:00:00','Absent', 'demo'),
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS010 Ishita
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'09:00:00','Present','demo'),
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS011 Saurabh
('CS011','Saurabh More','11','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 28 DAY,'09:00:00','Present','demo'),
('CS011','Saurabh More','11','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('CS011','Saurabh More','11','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 14 DAY,'09:00:00','Present','demo'),
('CS011','Saurabh More','11','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 7 DAY, '09:00:00','Present','demo'),
('CS011','Saurabh More','11','COMPUTER',1,'Data Structures',CURDATE()-INTERVAL 2 DAY, '09:00:00','Present','demo'),
-- CS012 Rutuja
('CS012','Rutuja Pawar','12','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 28 DAY,'10:00:00','Present','demo'),
('CS012','Rutuja Pawar','12','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 21 DAY,'10:00:00','Present','demo'),
('CS012','Rutuja Pawar','12','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 14 DAY,'10:09:00','Late',   'demo'),
('CS012','Rutuja Pawar','12','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 7 DAY, '10:00:00','Present','demo'),
('CS012','Rutuja Pawar','12','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 2 DAY, '10:00:00','Present','demo'),
-- CS013 Nikhil – low attendance
('CS013','Nikhil Sawant','13','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 28 DAY,'00:00:00','Absent', 'demo'),
('CS013','Nikhil Sawant','13','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('CS013','Nikhil Sawant','13','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 14 DAY,'10:00:00','Present','demo'),
('CS013','Nikhil Sawant','13','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 7 DAY, '00:00:00','Absent', 'demo'),
('CS013','Nikhil Sawant','13','COMPUTER',2,'Database Management',CURDATE()-INTERVAL 2 DAY, '10:00:00','Present','demo'),
-- CS014 Kavya
('CS014','Kavya Nair','14','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 27 DAY,'09:00:00','Present','demo'),
('CS014','Kavya Nair','14','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 20 DAY,'09:00:00','Present','demo'),
('CS014','Kavya Nair','14','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 13 DAY,'09:00:00','Present','demo'),
('CS014','Kavya Nair','14','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 6 DAY, '09:00:00','Present','demo'),
-- CS015 Omkar
('CS015','Omkar Chavan','15','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 27 DAY,'09:00:00','Present','demo'),
('CS015','Omkar Chavan','15','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 20 DAY,'09:05:00','Late',   'demo'),
('CS015','Omkar Chavan','15','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 13 DAY,'09:00:00','Present','demo'),
('CS015','Omkar Chavan','15','COMPUTER',3,'Machine Learning',CURDATE()-INTERVAL 6 DAY, '00:00:00','Absent', 'demo'),
-- AIML students
('AI001','Tanvi Joshi','01','AIML',7,'Deep Learning',CURDATE()-INTERVAL 28 DAY,'11:00:00','Present','demo'),
('AI001','Tanvi Joshi','01','AIML',7,'Deep Learning',CURDATE()-INTERVAL 21 DAY,'11:00:00','Present','demo'),
('AI001','Tanvi Joshi','01','AIML',7,'Deep Learning',CURDATE()-INTERVAL 14 DAY,'11:00:00','Present','demo'),
('AI001','Tanvi Joshi','01','AIML',7,'Deep Learning',CURDATE()-INTERVAL 7 DAY, '11:00:00','Present','demo'),
('AI002','Harsh Mehta','02','AIML',7,'Deep Learning',CURDATE()-INTERVAL 28 DAY,'11:00:00','Present','demo'),
('AI002','Harsh Mehta','02','AIML',7,'Deep Learning',CURDATE()-INTERVAL 21 DAY,'00:00:00','Absent', 'demo'),
('AI002','Harsh Mehta','02','AIML',7,'Deep Learning',CURDATE()-INTERVAL 14 DAY,'11:00:00','Present','demo'),
('AI002','Harsh Mehta','02','AIML',7,'Deep Learning',CURDATE()-INTERVAL 7 DAY, '11:10:00','Late',   'demo'),
('AI003','Shreya Tiwari','03','AIML',8,'Natural Language Proc.',CURDATE()-INTERVAL 27 DAY,'11:00:00','Present','demo'),
('AI003','Shreya Tiwari','03','AIML',8,'Natural Language Proc.',CURDATE()-INTERVAL 20 DAY,'11:00:00','Present','demo'),
('AI003','Shreya Tiwari','03','AIML',8,'Natural Language Proc.',CURDATE()-INTERVAL 13 DAY,'11:00:00','Present','demo'),
('AI004','Yash Pandey','04','AIML',9,'Computer Vision',CURDATE()-INTERVAL 26 DAY,'11:00:00','Present','demo'),
('AI004','Yash Pandey','04','AIML',9,'Computer Vision',CURDATE()-INTERVAL 19 DAY,'00:00:00','Absent', 'demo'),
('AI004','Yash Pandey','04','AIML',9,'Computer Vision',CURDATE()-INTERVAL 12 DAY,'11:00:00','Present','demo'),
('AI005','Mia Rodrigues','05','AIML',7,'Deep Learning',CURDATE()-INTERVAL 28 DAY,'11:00:00','Present','demo'),
('AI005','Mia Rodrigues','05','AIML',7,'Deep Learning',CURDATE()-INTERVAL 14 DAY,'11:00:00','Present','demo'),
-- Today's attendance (for dashboard live view)
('CS001','Arnav Kadam','01','COMPUTER',1,'Data Structures',CURDATE(),'09:01:00','Present','demo'),
('CS002','Priya Deshmukh','02','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('CS003','Rahul Patil','03','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Absent', 'demo'),
('CS004','Sneha Kulkarni','04','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('CS005','Akash Sharma','05','COMPUTER',1,'Data Structures',CURDATE(),'09:12:00','Late',   'demo'),
('CS006','Pooja Jadhav','06','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('CS007','Vikram Shinde','07','COMPUTER',1,'Data Structures',CURDATE(),'00:00:00','Absent', 'demo'),
('CS008','Ananya Bhosale','08','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('CS009','Rohan Gaikwad','09','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('CS010','Ishita Wagh','10','COMPUTER',1,'Data Structures',CURDATE(),'09:00:00','Present','demo'),
('AI001','Tanvi Joshi','01','AIML',7,'Deep Learning',CURDATE(),'11:00:00','Present','demo'),
('AI002','Harsh Mehta','02','AIML',7,'Deep Learning',CURDATE(),'11:00:00','Present','demo'),
('AI003','Shreya Tiwari','03','AIML',8,'Natural Language Proc.',CURDATE(),'11:00:00','Present','demo');


-- ============================================================
--  PART 2 – attendance_management  (old project database)
--  Used by Student.py, Face_recognition.py, Attendance.py
-- ============================================================

CREATE DATABASE IF NOT EXISTS attendance_management;
USE attendance_management;

-- ── Student table (original schema) ──────────────────────────
CREATE TABLE IF NOT EXISTS student (
    `Dep`     VARCHAR(50),
    `Course`  VARCHAR(50),
    `Year`    VARCHAR(20),
    `Sem`     VARCHAR(20),
    `ID`      VARCHAR(20) NOT NULL PRIMARY KEY,
    `Name`    VARCHAR(100),
    `Div`     VARCHAR(5),
    `Roll_No` VARCHAR(20),
    `Gender`  VARCHAR(10),
    `DOB`     VARCHAR(20),
    `Email`   VARCHAR(100),
    `Phone`   VARCHAR(15),
    `Address` TEXT,
    `Teacher` VARCHAR(100),
    `Photo`   VARCHAR(5) DEFAULT 'No'
);

-- ── 25 students (same people, legacy schema) ──────────────────
INSERT IGNORE INTO student
    (`Dep`, `Course`, `Year`, `Sem`, `ID`, `Name`, `Div`, `Roll_No`, `Gender`,
     `DOB`, `Email`, `Phone`, `Address`, `Teacher`, `Photo`)
VALUES
('COMPUTER','BE','2024-25','SEM 5','CS001','Arnav Kadam',    'A','01','Male',  '15/08/2003','arnav.kadam@student.edu',   '9823456701','Pune, Maharashtra',  'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS002','Priya Deshmukh', 'A','02','Female','22/03/2003','priya.deshmukh@student.edu', '9823456702','Nashik, Maharashtra', 'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS003','Rahul Patil',    'A','03','Male',  '10/11/2002','rahul.patil@student.edu',    '9823456704','Mumbai, Maharashtra', 'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS004','Sneha Kulkarni', 'A','04','Female','05/07/2003','sneha.kulkarni@student.edu', '9823456706','Aurangabad, MH',      'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS005','Akash Sharma',   'A','05','Male',  '28/02/2003','akash.sharma@student.edu',   '9823456708','Nagpur, Maharashtra', 'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS006','Pooja Jadhav',   'A','06','Female','14/09/2002','pooja.jadhav@student.edu',   '9823456710','Kolhapur, MH',        'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS007','Vikram Shinde',  'A','07','Male',  '31/01/2003','vikram.shinde@student.edu',  '9823456712','Solapur, Maharashtra','Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS008','Ananya Bhosale', 'A','08','Female','18/06/2003','ananya.bhosale@student.edu', '9823456714','Satara, Maharashtra', 'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS009','Rohan Gaikwad',  'A','09','Male',  '25/04/2002','rohan.gaikwad@student.edu',  '9823456716','Thane, Maharashtra',  'Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS010','Ishita Wagh',    'A','10','Female','07/12/2003','ishita.wagh@student.edu',    '9823456718','Jalgaon, Maharashtra','Prof. Sharma',  'No'),
('COMPUTER','BE','2024-25','SEM 5','CS011','Saurabh More',   'B','11','Male',  '19/10/2002','saurabh.more@student.edu',   '9823456720','Pune, Maharashtra',  'Prof. Verma',   'No'),
('COMPUTER','BE','2024-25','SEM 5','CS012','Rutuja Pawar',   'B','12','Female','02/05/2003','rutuja.pawar@student.edu',   '9823456722','Pune, Maharashtra',  'Prof. Verma',   'No'),
('COMPUTER','BE','2024-25','SEM 5','CS013','Nikhil Sawant',  'B','13','Male',  '11/08/2002','nikhil.sawant@student.edu',  '9823456724','Mumbai, Maharashtra','Prof. Verma',   'No'),
('COMPUTER','BE','2024-25','SEM 5','CS014','Kavya Nair',     'B','14','Female','30/03/2003','kavya.nair@student.edu',     '9823456726','Pune, Maharashtra',  'Prof. Verma',   'No'),
('COMPUTER','BE','2024-25','SEM 5','CS015','Omkar Chavan',   'B','15','Male',  '16/07/2002','omkar.chavan@student.edu',   '9823456728','Nanded, Maharashtra','Prof. Verma',   'No'),
('AIML',    'BE','2024-25','SEM 5','AI001','Tanvi Joshi',    'A','01','Female','23/01/2003','tanvi.joshi@student.edu',    '9834567801','Pune, Maharashtra',  'Prof. Mehta',   'No'),
('AIML',    'BE','2024-25','SEM 5','AI002','Harsh Mehta',    'A','02','Male',  '08/06/2002','harsh.mehta@student.edu',    '9834567802','Thane, Maharashtra', 'Prof. Mehta',   'No'),
('AIML',    'BE','2024-25','SEM 5','AI003','Shreya Tiwari',  'A','03','Female','17/11/2002','shreya.tiwari@student.edu',  '9834567804','Nagpur, Maharashtra','Prof. Mehta',   'No'),
('AIML',    'BE','2024-25','SEM 5','AI004','Yash Pandey',    'A','04','Male',  '29/09/2003','yash.pandey@student.edu',    '9834567806','Mumbai, Maharashtra','Prof. Mehta',   'No'),
('AIML',    'BE','2024-25','SEM 5','AI005','Mia Rodrigues',  'A','05','Female','03/04/2003','mia.rodrigues@student.edu',  '9834567808','Goa',                 'Prof. Mehta',   'No'),
('AIDS',    'SE','2024-25','SEM 3','DS001','Aditya Nair',    'A','01','Male',  '12/02/2004','aditya.nair@student.edu',    '9845678901','Pune, Maharashtra',  'Prof. Joshi',   'No'),
('AIDS',    'SE','2024-25','SEM 3','DS002','Riya Pillai',    'A','02','Female','27/08/2004','riya.pillai@student.edu',    '9845678902','Kochi, Kerala',       'Prof. Joshi',   'No'),
('AIDS',    'SE','2024-25','SEM 3','DS003','Kartik Iyer',    'A','03','Male',  '05/05/2004','kartik.iyer@student.edu',    '9845678904','Chennai, TN',         'Prof. Joshi',   'No'),
('IOT',     'SE','2024-25','SEM 3','IT001','Neha Desai',     'A','01','Female','20/10/2004','neha.desai@student.edu',     '9856789001','Surat, Gujarat',      'Prof. Desai',   'No'),
('IOT',     'SE','2024-25','SEM 3','IT002','Karan Shah',     'A','02','Male',  '14/03/2004','karan.shah@student.edu',     '9856789002','Ahmedabad, Gujarat',  'Prof. Desai',   'No'),
('IOT','SE','2024-25','SEM 3','IT003','Pooja Rathod','A','03','Female','08/07/2004','pooja.rathod@student.edu','9856789004','Vadodara, Gujarat','Prof. Desai','No'),
('IOT','SE','2024-25','SEM 3','IT004','Amit Trivedi','B','04','Male','22/11/2003','amit.trivedi@student.edu','9856789006','Rajkot, Gujarat','Prof. Shah','No'),
('IOT','SE','2024-25','SEM 3','IT005','Sneha Patel','B','05','Female','05/01/2004','sneha.patel@student.edu','9856789008','Gandhinagar, Gujarat','Prof. Shah','No'),
('IOT','SE','2024-25','SEM 3','IT006','Rahul Vyas','B','06','Male','17/06/2004','rahul.vyas@student.edu','9856789010','Surat, Gujarat','Prof. Shah','No'),
('IOT','SE','2024-25','SEM 3','IT007','Priya Mehta','A','07','Female','30/04/2004','priya.mehta@student.edu','9856789012','Ahmedabad, Gujarat','Prof. Desai','No'),
('IOT','SE','2024-25','SEM 3','IT008','Dhruv Shah','A','08','Male','11/09/2003','dhruv.shah@student.edu','9856789014','Surat, Gujarat','Prof. Desai','No'),
('IOT','SE','2024-25','SEM 3','IT009','Kavita Joshi','B','09','Female','25/02/2004','kavita.joshi@student.edu','9856789016','Vadodara, Gujarat','Prof. Shah','No'),
('IOT','SE','2024-25','SEM 3','IT010','Vivek Pandya','B','10','Male','03/12/2003','vivek.pandya@student.edu','9856789018','Rajkot, Gujarat','Prof. Shah','No');


-- ── Admin users table (original project used this too) ────────
CREATE TABLE IF NOT EXISTS admin_users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(100) NOT NULL,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    email         VARCHAR(100) NOT NULL UNIQUE,
    phone         VARCHAR(15),
    password      VARCHAR(100) NOT NULL,
    security_key  VARCHAR(50)  NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO admin_users
    (full_name, username, email, phone, password, security_key)
VALUES
    ('Administrator', 'admin', 'admin@smartattend.com', '0000000000', 'admin123', 'SA2025'),
    ('Prof. Sharma',  'sharma','sharma@college.edu',    '9876543210', 'pass123',  'SA2025'),
    ('Prof. Verma',   'verma', 'verma@college.edu',     '9876543211', 'pass123',  'SA2025');


-- ── Done ─────────────────────────────────────────────────────

-- IOT attendance records
INSERT IGNORE INTO attendance (student_id,student_name,roll_no,department,subject_id,subject_name,date,time_in,status,marked_by) VALUES
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 28 DAY,'14:00:00','Present','demo'),
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 21 DAY,'14:00:00','Present','demo'),
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 14 DAY,'14:00:00','Present','demo'),
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 7 DAY, '14:00:00','Present','demo'),
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE(),'14:00:00','Present','demo'),
('IT002','Karan Shah','02','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 28 DAY,'14:00:00','Present','demo'),
('IT002','Karan Shah','02','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 21 DAY,'14:10:00','Late','demo'),
('IT002','Karan Shah','02','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 14 DAY,'14:00:00','Present','demo'),
('IT002','Karan Shah','02','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 7 DAY, '00:00:00','Absent','demo'),
('IT002','Karan Shah','02','IOT',13,'Embedded Systems',CURDATE(),'14:00:00','Present','demo'),
('IT003','Pooja Rathod','03','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 28 DAY,'14:00:00','Present','demo'),
('IT003','Pooja Rathod','03','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 21 DAY,'14:00:00','Present','demo'),
('IT003','Pooja Rathod','03','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 14 DAY,'14:00:00','Present','demo'),
('IT003','Pooja Rathod','03','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 7 DAY, '14:00:00','Present','demo'),
('IT004','Amit Trivedi','04','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 27 DAY,'14:00:00','Present','demo'),
('IT004','Amit Trivedi','04','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 20 DAY,'00:00:00','Absent','demo'),
('IT004','Amit Trivedi','04','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 13 DAY,'14:00:00','Present','demo'),
('IT004','Amit Trivedi','04','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 6 DAY, '14:00:00','Present','demo'),
('IT005','Sneha Patel','05','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 27 DAY,'14:00:00','Present','demo'),
('IT005','Sneha Patel','05','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 20 DAY,'14:00:00','Present','demo'),
('IT005','Sneha Patel','05','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 13 DAY,'14:00:00','Present','demo'),
('IT006','Rahul Vyas','06','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 27 DAY,'00:00:00','Absent','demo'),
('IT006','Rahul Vyas','06','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 20 DAY,'00:00:00','Absent','demo'),
('IT006','Rahul Vyas','06','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 13 DAY,'14:00:00','Present','demo'),
('IT007','Priya Mehta','07','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 28 DAY,'14:00:00','Present','demo'),
('IT007','Priya Mehta','07','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 21 DAY,'14:00:00','Present','demo'),
('IT007','Priya Mehta','07','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 14 DAY,'14:05:00','Late','demo'),
('IT008','Dhruv Shah','08','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 28 DAY,'14:00:00','Present','demo'),
('IT008','Dhruv Shah','08','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 21 DAY,'14:00:00','Present','demo'),
('IT008','Dhruv Shah','08','IOT',13,'Embedded Systems',CURDATE()-INTERVAL 14 DAY,'14:00:00','Present','demo'),
('IT009','Kavita Joshi','09','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 27 DAY,'14:00:00','Present','demo'),
('IT009','Kavita Joshi','09','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 20 DAY,'14:00:00','Present','demo'),
('IT010','Vivek Pandya','10','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 27 DAY,'14:00:00','Present','demo'),
('IT010','Vivek Pandya','10','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 20 DAY,'14:12:00','Late','demo'),
('IT010','Vivek Pandya','10','IOT',14,'Sensor Networks',CURDATE()-INTERVAL 13 DAY,'14:00:00','Present','demo'),
-- Today IOT
('IT001','Neha Desai','01','IOT',13,'Embedded Systems',CURDATE(),'14:00:00','Present','demo'),
('IT003','Pooja Rathod','03','IOT',13,'Embedded Systems',CURDATE(),'14:00:00','Present','demo'),
('IT005','Sneha Patel','05','IOT',14,'Sensor Networks',CURDATE(),'14:00:00','Present','demo'),
('IT007','Priya Mehta','07','IOT',13,'Embedded Systems',CURDATE(),'14:00:00','Present','demo'),
('IT008','Dhruv Shah','08','IOT',13,'Embedded Systems',CURDATE(),'14:05:00','Late','demo'),
('IT009','Kavita Joshi','09','IOT',14,'Sensor Networks',CURDATE(),'14:00:00','Present','demo');

SELECT 'Demo data loaded successfully!' AS Status;
SELECT COUNT(*) AS students_in_smartattend FROM smartattend.students;
SELECT COUNT(*) AS students_in_attendance_mgmt FROM attendance_management.student;
SELECT COUNT(*) AS attendance_records FROM smartattend.attendance;
