/* =====================================================================
   Day 04 · DATASET BUILDER
   Power BI with SQL workshop · Leading University
   Tool: SQL Server Express + SSMS (T-SQL)

   WHAT THIS IS
   A single, self-contained script that builds the two-table dataset used
   in Day 04 (Joins, subqueries and views). Run this ONCE before the class
   so everyone starts from the exact same data.

   HOW TO USE
   1. Open this file in SSMS.
   2. Press F5 to run the whole script (it is safe to re-run — it drops
      and rebuilds everything each time).
   3. You should see "(5 rows affected)" for Departments and
      "(12 rows affected)" for Students.
   4. Now open day04_practice.sql and work through the exercises.

   THE DATA MODEL  (one-to-many)
      Departments (the "one" side) 1 ───< Students (the "many" side)
      Students.department  is a FOREIGN KEY -> Departments.dept_code
      ARCH has NO students on purpose, so LEFT/FULL JOIN demos have
      something to show.
   ===================================================================== */


/* ---------------------------------------------------------------------
   1 · Database
   --------------------------------------------------------------------- */
IF DB_ID('LU_Workshop') IS NULL
    CREATE DATABASE LU_Workshop;
GO
USE LU_Workshop;
GO


/* ---------------------------------------------------------------------
   2 · Clean slate (drop views first, then the child, then the parent)
   --------------------------------------------------------------------- */
DROP VIEW  IF EXISTS dbo.vStudentDept;
DROP VIEW  IF EXISTS dbo.vBldgA;
DROP VIEW  IF EXISTS dbo.vDeptSummary;
GO
DROP TABLE IF EXISTS dbo.Students;      -- child first (has the FK)
DROP TABLE IF EXISTS dbo.Departments;   -- parent second
GO


/* ---------------------------------------------------------------------
   3 · Departments  — the "one" side (one row per department)
   --------------------------------------------------------------------- */
CREATE TABLE dbo.Departments (
    dept_code   NVARCHAR(10)  NOT NULL PRIMARY KEY,   -- SWE, CSE, ...
    dept_name   NVARCHAR(60)  NOT NULL,
    building    NVARCHAR(5)   NOT NULL
);

INSERT INTO dbo.Departments (dept_code, dept_name, building) VALUES
(N'SWE',  N'Software Engineering',    N'A'),
(N'CSE',  N'Computer Science',        N'A'),
(N'EEE',  N'Electrical Engineering',  N'B'),
(N'BBA',  N'Business Administration', N'C'),
(N'ARCH', N'Architecture',            N'D');   -- NO students (for LEFT/FULL JOIN demos)
GO


/* ---------------------------------------------------------------------
   4 · Students  — the "many" side (same 12 students as Day 02/03)
       department REFERENCES Departments(dept_code)  -> FOREIGN KEY
   --------------------------------------------------------------------- */
CREATE TABLE dbo.Students (
    student_id      INT            NOT NULL PRIMARY KEY,
    name            NVARCHAR(50)   NOT NULL,
    department      NVARCHAR(10)   NOT NULL
        REFERENCES dbo.Departments(dept_code),   -- FK -> PK
    city            NVARCHAR(30)   NOT NULL,
    cgpa            DECIMAL(3,2)   NULL,          -- Riya has no CGPA yet (NULL)
    credits         INT            NOT NULL,
    admission_date  DATE           NOT NULL,
    email           NVARCHAR(100)  NULL           -- some students have no email
);

INSERT INTO dbo.Students (student_id, name, department, city, cgpa, credits, admission_date, email) VALUES
(101, N'Rahim',   N'SWE', N'Sylhet',     3.75, 120, '2022-01-10', N'rahim@lu.ac.bd'),
(102, N'Karim',   N'CSE', N'Dhaka',      3.60,  96, '2022-05-15', N'karim@lu.ac.bd'),
(103, N'Nusrat',  N'SWE', N'Sylhet',     3.90, 132, '2021-09-01', N'nusrat@lu.ac.bd'),
(104, N'Tania',   N'BBA', N'Chattogram', 3.20,  84, '2023-01-12', NULL),
(105, N'Sakib',   N'CSE', N'Sylhet',     2.85,  60, '2023-05-20', N'sakib@lu.ac.bd'),
(106, N'Farhana', N'EEE', N'Dhaka',      3.45, 110, '2022-01-10', NULL),
(107, N'Nabil',   N'SWE', N'Khulna',     3.10,  72, '2023-09-05', N'nabil@lu.ac.bd'),
(108, N'Sumaiya', N'CSE', N'Sylhet',     3.98, 140, '2021-01-15', N'sumaiya@lu.ac.bd'),
(109, N'Arif',    N'BBA', N'Rajshahi',   2.60,  45, '2024-01-08', NULL),
(110, N'Mim',     N'EEE', N'Sylhet',     3.55, 100, '2022-09-01', N'mim@lu.ac.bd'),
(111, N'Shafin',  N'CSE', N'Chattogram', 3.30,  90, '2022-09-01', N'shafin@lu.ac.bd'),
(112, N'Riya',    N'SWE', N'Dhaka',      NULL,   0, '2024-09-02', N'riya@lu.ac.bd');
GO


/* ---------------------------------------------------------------------
   5 · Quick check — confirm the dataset loaded correctly
   --------------------------------------------------------------------- */
SELECT 'Departments' AS table_name, COUNT(*) AS rows_loaded FROM dbo.Departments   -- expect 5
UNION ALL
SELECT 'Students',                  COUNT(*)                FROM dbo.Students;      -- expect 12
GO

-- Peek at the data the way Day 04 will join it:
SELECT s.student_id, s.name, s.department, d.dept_name, d.building, s.cgpa
FROM dbo.Students s
JOIN dbo.Departments d ON s.department = d.dept_code
ORDER BY d.building, s.name;
GO
