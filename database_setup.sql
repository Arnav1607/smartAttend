-- ============================================================
--  SmartAttend v2.0 – Database Setup Script
--  Run once:  mysql -u root -p < database_setup.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS smartattend;
USE smartattend;

-- ── Admin users ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS admin_users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(100) NOT NULL,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    email         VARCHAR(100) NOT NULL UNIQUE,
    phone         VARCHAR(15),
    password      VARCHAR(255) NOT NULL,
    security_key  VARCHAR(50)  NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Students ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS students (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    student_id   VARCHAR(20)  NOT NULL UNIQUE,
    name         VARCHAR(100) NOT NULL,
    roll_no      VARCHAR(20),
    department   VARCHAR(50),
    course       VARCHAR(50),
    year         VARCHAR(20),
    semester     VARCHAR(20),
    division     VARCHAR(5),
    gender       VARCHAR(10),
    dob          VARCHAR(20),
    email        VARCHAR(100),
    phone        VARCHAR(15),
    address      TEXT,
    teacher      VARCHAR(100),
    parent_phone VARCHAR(15),
    parent_email VARCHAR(100),
    photo_status VARCHAR(5) DEFAULT 'No',
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Subjects / Timetable ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS subjects (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    subject_code  VARCHAR(20)  NOT NULL,
    subject_name  VARCHAR(100) NOT NULL,
    department    VARCHAR(50),
    semester      VARCHAR(20),
    teacher       VARCHAR(100),
    day_of_week   VARCHAR(15),   -- Monday, Tuesday, …
    start_time    TIME,
    end_time      TIME,
    classroom     VARCHAR(30),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ── Attendance ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS attendance (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    student_id    VARCHAR(20)  NOT NULL,
    student_name  VARCHAR(100),
    roll_no       VARCHAR(20),
    department    VARCHAR(50),
    subject_id    INT,
    subject_name  VARCHAR(100),
    date          DATE         NOT NULL,
    time_in       TIME,
    status        ENUM('Present','Absent','Late') DEFAULT 'Present',
    marked_by     VARCHAR(20)  DEFAULT 'face_recognition',
    camera_id     VARCHAR(50),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY no_dup (student_id, subject_id, date)
);

-- ── Alert log ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alert_log (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    student_id  VARCHAR(20),
    alert_type  ENUM('whatsapp','email') DEFAULT 'email',
    message     TEXT,
    sent_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status      VARCHAR(20) DEFAULT 'sent'
);

-- ── Default admin ────────────────────────────────────────────
INSERT IGNORE INTO admin_users
    (full_name, username, email, phone, password, security_key)
VALUES
    ('Administrator', 'admin', 'admin@smartattend.com',
     '0000000000', 'admin123', 'SA2025');

-- ── Sample subjects ──────────────────────────────────────────
INSERT IGNORE INTO subjects
    (subject_code, subject_name, department, semester,
     teacher, day_of_week, start_time, end_time, classroom)
VALUES
    ('CS301', 'Data Structures',       'COMPUTER', 'SEM 5', 'Prof. Sharma',   'Monday',    '09:00:00', '10:00:00', 'Room-101'),
    ('CS302', 'Database Management',   'COMPUTER', 'SEM 5', 'Prof. Verma',    'Monday',    '10:00:00', '11:00:00', 'Room-102'),
    ('CS303', 'Machine Learning',      'COMPUTER', 'SEM 5', 'Prof. Kulkarni', 'Tuesday',   '11:00:00', '12:00:00', 'Room-101'),
    ('CS304', 'Computer Networks',     'COMPUTER', 'SEM 5', 'Prof. Patil',    'Wednesday', '09:00:00', '10:00:00', 'Room-103'),
    ('AI301', 'Deep Learning',         'AIML',     'SEM 5', 'Prof. Mehta',    'Thursday',  '10:00:00', '11:00:00', 'Room-201');
