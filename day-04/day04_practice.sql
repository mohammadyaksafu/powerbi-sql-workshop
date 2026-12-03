/* =====================================================================
   Day 04 · Joins, subqueries and views — practice script
   Power BI with SQL workshop · Leading University
   Tool: SQL Server Express + SSMS (T-SQL)

   HOW TO USE
   1. Open this file in SSMS.
   2. Select PART A (setup) and press F5. You should see
      "(12 rows affected)" (Students) and "(5 rows affected)" (Departments).
   3. Then select ONE query at a time and press F5 to run only it.
   4. Try every exercise yourself before you scroll to the solution.

   CONTENTS
      PART A · Setup (Students + new Departments table)
      PART B · Joins: INNER / LEFT / RIGHT / FULL / CROSS   (topics 01–04)
      PART C · Join + aggregate, and pitfalls               (topics 05–06)
      PART D · Subqueries: scalar / IN / EXISTS / derived    (topics 07–10)
      PART E · Views and putting it together                 (topics 11–12)
      PART F · Challenge
      PART G · Final-quiz queries
      PART H · Homework answers (try first!)
   ===================================================================== */


/* =====================================================================
   PART A · SETUP  (safe to re-run)
   ===================================================================== */
IF DB_ID('LU_Workshop') IS NULL
    CREATE DATABASE LU_Workshop;
GO
USE LU_Workshop;
GO

DROP VIEW IF EXISTS dbo.vStudentDept;
DROP VIEW IF EXISTS dbo.vBldgA;
DROP VIEW IF EXISTS dbo.vDeptSummary;
GO
DROP TABLE IF EXISTS dbo.Students;
DROP TABLE IF EXISTS dbo.Departments;
GO

-- The "one" side: one row per department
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
(N'ARCH', N'Architecture',            N'D');   -- has NO students (for LEFT JOIN demos)

-- The "many" side: same 12 students as Day 02/03.
-- department is a FOREIGN KEY pointing at Departments.dept_code
CREATE TABLE dbo.Students (
    student_id      INT            NOT NULL PRIMARY KEY,
    name            NVARCHAR(50)   NOT NULL,
    department      NVARCHAR(10)   NOT NULL
        REFERENCES dbo.Departments(dept_code),   -- FK -> PK
    city            NVARCHAR(30)   NOT NULL,
    cgpa            DECIMAL(3,2)   NULL,
    credits         INT            NOT NULL,
    admission_date  DATE           NOT NULL,
    email           NVARCHAR(100)  NULL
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


/* =====================================================================
   PART B · JOINS   (topics 01–04)
   ===================================================================== */

-- 01/02 · INNER JOIN — only matching rows (Architecture excluded -> 12 rows)
SELECT s.name, s.department, d.dept_name, d.building
FROM dbo.Students s
INNER JOIN dbo.Departments d ON s.department = d.dept_code;

-- 03 · LEFT JOIN — keep every LEFT (department) row -> 13 rows, ARCH has NULL student
SELECT d.dept_name, s.name
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
ORDER BY d.dept_name;

-- 04 · RIGHT JOIN (same result as Departments LEFT JOIN Students)
SELECT d.dept_name, s.name
FROM dbo.Students s
RIGHT JOIN dbo.Departments d ON s.department = d.dept_code;

-- 04 · FULL JOIN — everything from both sides
SELECT d.dept_name, s.name
FROM dbo.Departments d
FULL JOIN dbo.Students s ON s.department = d.dept_code;

-- 04 · CROSS JOIN — every pair (12 x 5 = 60). Usually a mistake!
SELECT COUNT(*) AS pairs FROM dbo.Students CROSS JOIN dbo.Departments;   -- 60

-- 01 · E2 / 02 · E1 — name + building
SELECT s.name, d.building
FROM dbo.Students s JOIN dbo.Departments d ON s.department = d.dept_code;
-- 02 · E2 — only Building A (8 rows)
SELECT s.name
FROM dbo.Students s JOIN dbo.Departments d ON s.department = d.dept_code
WHERE d.building = 'A';
-- 03 · E2 — departments with no students (ARCH)
SELECT d.dept_name
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
WHERE s.student_id IS NULL;


/* =====================================================================
   PART C · JOIN + AGGREGATE, AND PITFALLS   (topics 05–06)
   ===================================================================== */

-- 05 · Count & average per department (LEFT JOIN keeps ARCH as 0)
SELECT d.dept_name,
       COUNT(s.student_id)   AS students,   -- COUNT(col) ignores the NULL row
       ROUND(AVG(s.cgpa), 2) AS avg_cgpa
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.dept_name;
-- SWE 4 3.58 · CSE 4 3.43 · EEE 2 3.50 · BBA 2 2.90 · Architecture 0 NULL

-- 05 · E1 — students per building (A 8, B 2, C 2, D 0)
SELECT d.building, COUNT(s.student_id) AS n
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.building;

-- 06 · PITFALL — a right-table filter in WHERE turns LEFT into INNER.
-- Keep the filter in the ON to preserve the LEFT JOIN:
SELECT d.dept_name, s.name
FROM dbo.Departments d
LEFT JOIN dbo.Students s
       ON s.department = d.dept_code
      AND s.cgpa > 3;        -- filter here, not in WHERE

-- 06 · E2 — the missing-ON cross join (60 rows)
SELECT COUNT(*) FROM dbo.Students, dbo.Departments;   -- 60


/* =====================================================================
   PART D · SUBQUERIES   (topics 07–10)
   ===================================================================== */

-- 07 · Scalar subquery — above the overall average CGPA (6 rows)
SELECT name, cgpa
FROM dbo.Students
WHERE cgpa > (SELECT AVG(cgpa) FROM dbo.Students);   -- avg ~ 3.39
-- Rahim, Nusrat, Karim, Farhana, Sumaiya, Mim

-- 07 · E1 — top CGPA (Sumaiya)
SELECT name, cgpa FROM dbo.Students
WHERE cgpa = (SELECT MAX(cgpa) FROM dbo.Students);
-- 07 · E2 — below average credits
SELECT name, credits FROM dbo.Students
WHERE credits < (SELECT AVG(credits) FROM dbo.Students);

-- 08 · IN subquery — students in Building-A departments (8 rows)
SELECT name, department
FROM dbo.Students
WHERE department IN (SELECT dept_code FROM dbo.Departments WHERE building = 'A');

-- 08 · E1 — students in Building B (EEE: 2)
SELECT name FROM dbo.Students
WHERE department IN (SELECT dept_code FROM dbo.Departments WHERE building = 'B');
-- 08 · E2 — departments that have students (not ARCH)
SELECT dept_name FROM dbo.Departments
WHERE dept_code IN (SELECT department FROM dbo.Students);

-- 09 · EXISTS (correlated) — departments that have at least one student (4)
SELECT d.dept_name
FROM dbo.Departments d
WHERE EXISTS (SELECT 1 FROM dbo.Students s WHERE s.department = d.dept_code);

-- 09 · E1 — NOT EXISTS: departments with no students (ARCH)
SELECT d.dept_name
FROM dbo.Departments d
WHERE NOT EXISTS (SELECT 1 FROM dbo.Students s WHERE s.department = d.dept_code);
-- 09 · E2 — departments with a student whose cgpa >= 3.9 (SWE, CSE)
SELECT d.dept_name
FROM dbo.Departments d
WHERE EXISTS (SELECT 1 FROM dbo.Students s
              WHERE s.department = d.dept_code AND s.cgpa >= 3.9);

-- 10 · Derived table — departments with more than 2 students (SWE, CSE)
SELECT department, student_count
FROM (
    SELECT department, COUNT(*) AS student_count
    FROM dbo.Students
    GROUP BY department
) AS t
WHERE student_count > 2;

-- 10 · E1 — per-department averages above 3.4
SELECT * FROM (
    SELECT department, AVG(cgpa) AS a
    FROM dbo.Students GROUP BY department
) t WHERE a > 3.4;     -- SWE, EEE, CSE
-- 10 · E2 — how many departments have > 2 students (2)
SELECT COUNT(*) FROM (
    SELECT department FROM dbo.Students
    GROUP BY department HAVING COUNT(*) > 2
) t;


/* =====================================================================
   PART E · VIEWS & PUTTING IT TOGETHER   (topics 11–12)
   ===================================================================== */

-- 11 · A view = a saved SELECT you query like a table
CREATE VIEW dbo.vStudentDept AS
SELECT s.student_id, s.name, s.cgpa, d.dept_name, d.building
FROM dbo.Students s
JOIN dbo.Departments d ON s.department = d.dept_code;
GO

-- use it:
SELECT name, dept_name FROM dbo.vStudentDept WHERE building = 'A';

-- 11 · E1/E2 — a Building-A view, best CGPA first
CREATE VIEW dbo.vBldgA AS
SELECT s.name, s.cgpa, d.dept_name
FROM dbo.Students s
JOIN dbo.Departments d ON s.department = d.dept_code
WHERE d.building = 'A';
GO
SELECT name, cgpa FROM dbo.vBldgA ORDER BY cgpa DESC;

-- 12 · Everything from the SQL phase in one query
SELECT d.dept_name, d.building,
       COUNT(s.student_id)   AS students,
       ROUND(AVG(s.cgpa), 2) AS avg_cgpa
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.dept_name, d.building
HAVING COUNT(s.student_id) > 0
ORDER BY avg_cgpa DESC;
-- SWE A 4 3.58 · EEE B 2 3.50 · CSE A 4 3.43 · BBA C 2 2.90  (ARCH dropped)

-- 12 · E1 — per building: count + avg, best first
SELECT d.building, COUNT(s.student_id) AS n, ROUND(AVG(s.cgpa), 2) AS a
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.building
ORDER BY a DESC;
-- 12 · E2 — only buildings averaging above 3.4
SELECT d.building, ROUND(AVG(s.cgpa), 2) AS a
FROM dbo.Departments d
JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.building
HAVING AVG(s.cgpa) > 3.4;


/* =====================================================================
   PART F · CHALLENGE
   ===================================================================== */

-- C1 · each student + department name & building
SELECT s.name, d.dept_name, d.building
FROM dbo.Students s JOIN dbo.Departments d ON s.department = d.dept_code;
-- C2 · departments with no students (ARCH)
SELECT d.dept_name
FROM dbo.Departments d LEFT JOIN dbo.Students s ON s.department = d.dept_code
WHERE s.student_id IS NULL;
-- C3 · students above the overall average cgpa (6)
SELECT name, cgpa FROM dbo.Students
WHERE cgpa > (SELECT AVG(cgpa) FROM dbo.Students);
-- C4 · student count per building (A 8, B 2, C 2, D 0)
SELECT d.building, COUNT(s.student_id) AS n
FROM dbo.Departments d LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.building;
-- C5 · departments with a student whose cgpa >= 3.9 (SWE, CSE)
SELECT d.dept_name FROM dbo.Departments d
WHERE EXISTS (SELECT 1 FROM dbo.Students s
              WHERE s.department = d.dept_code AND s.cgpa >= 3.9);
-- C6 · a view of Building-A students  (dbo.vBldgA created above in PART E)


/* =====================================================================
   PART G · FINAL-QUIZ QUERIES
   ===================================================================== */

-- Q2 · the join that keeps Architecture
SELECT d.dept_name, s.name
FROM dbo.Departments d LEFT JOIN dbo.Students s ON s.department = d.dept_code;


/* =====================================================================
   PART H · HOMEWORK ANSWERS   (try each one yourself first!)
   ===================================================================== */

-- H1 · every student with department name + building
SELECT s.name, d.dept_name, d.building
FROM dbo.Students s
JOIN dbo.Departments d ON s.department = d.dept_code;

-- H2 · all 5 departments with student count, including 0s
SELECT d.dept_name, COUNT(s.student_id) AS students
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.dept_name
ORDER BY students DESC;

-- H3 · students above THEIR OWN department's average (correlated subquery)
--      -> Rahim, Nusrat, Karim, Sumaiya, Mim, Tania (6)
SELECT s.name, s.department, s.cgpa
FROM dbo.Students s
WHERE s.cgpa > (SELECT AVG(s2.cgpa)
                FROM dbo.Students s2
                WHERE s2.department = s.department);

-- H4 · names of students in Building-A departments, via a subquery (8)
SELECT name
FROM dbo.Students
WHERE department IN (SELECT dept_code FROM dbo.Departments WHERE building = 'A');

-- H5 · a reusable summary view, then read from it
CREATE VIEW dbo.vDeptSummary AS
SELECT d.dept_name,
       COUNT(s.student_id)   AS students,
       ROUND(AVG(s.cgpa), 2) AS avg_cgpa
FROM dbo.Departments d
LEFT JOIN dbo.Students s ON s.department = d.dept_code
GROUP BY d.dept_name;
GO
SELECT * FROM dbo.vDeptSummary ORDER BY students DESC;
GO
