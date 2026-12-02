-- =============================================================================
-- HR Workforce Analytics Domain Schema (SQLite & MySQL)
-- Course: 2MCA-B PYTHON Programming (MCA411-2) - Regular Lab Exercise-10 (Q9)
-- Student: Devansh Gupta (Register No: 2647218)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. MySQL 8.0 Database & Table Definition
-- -----------------------------------------------------------------------------
CREATE DATABASE IF NOT EXISTS hr_workforce_db;
USE hr_workforce_db;

CREATE TABLE IF NOT EXISTS employees (
    Emp_ID INT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Age INT NOT NULL,
    Department VARCHAR(50) NOT NULL,
    Role VARCHAR(100) NOT NULL,
    Experience_Years INT NOT NULL,
    Joining_Date VARCHAR(20) NOT NULL,
    Monthly_Salary DOUBLE NOT NULL,
    Annual_Salary DOUBLE NOT NULL,
    Appraisal_Rating DOUBLE NOT NULL,
    Attendance_Pct DOUBLE NOT NULL,
    Performance_Score DOUBLE NOT NULL,
    Overtime VARCHAR(10) NOT NULL,
    Attrition VARCHAR(10) NOT NULL
);

-- -----------------------------------------------------------------------------
-- 2. SQLite 3 Table Definition (stored in hr_workforce.db)
-- -----------------------------------------------------------------------------
-- CREATE TABLE IF NOT EXISTS employees (
--     Emp_ID INTEGER PRIMARY KEY,
--     Name TEXT NOT NULL,
--     Age INTEGER NOT NULL,
--     Department TEXT NOT NULL,
--     Role TEXT NOT NULL,
--     Experience_Years INTEGER NOT NULL,
--     Joining_Date TEXT NOT NULL,
--     Monthly_Salary REAL NOT NULL,
--     Annual_Salary REAL NOT NULL,
--     Appraisal_Rating REAL NOT NULL,
--     Attendance_Pct REAL NOT NULL,
--     Performance_Score REAL NOT NULL,
--     Overtime TEXT NOT NULL,
--     Attrition TEXT NOT NULL
-- );

-- -----------------------------------------------------------------------------
-- 3. Sample Record (for quick verification)
-- -----------------------------------------------------------------------------
-- INSERT INTO employees (
--     Emp_ID, Name, Age, Department, Role, Experience_Years, Joining_Date,
--     Monthly_Salary, Annual_Salary, Appraisal_Rating, Attendance_Pct,
--     Performance_Score, Overtime, Attrition
-- ) VALUES (
--     101, 'Vikram Iyer', 34, 'Engineering', 'DevOps Engineer', 8, '2025-03-10',
--     96700.0, 1160400.0, 3.6, 99.9, 83.16, 'Yes', 'No'
-- );
