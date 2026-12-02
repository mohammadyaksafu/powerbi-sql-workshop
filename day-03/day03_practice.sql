/* =====================================================================
   Day 03 · Aggregation and functions — practice script
   Power BI with SQL workshop · Leading University
   Tool: SQL Server Express + SSMS (T-SQL)

   HOW TO USE
   1. Open this file in SSMS.
   2. Select PART A (setup) and press F5. You should see
      "(12 rows affected)" and "(13 rows affected)".
      (This is the SAME data as Day 02 — if you still have it, you can
       skip PART A and jump to the examples.)
   3. Then select ONE query at a time and press F5 to run only it.
   4. Try every exercise yourself before you scroll to the solution.

   CONTENTS
      PART A · Setup (Students + Products)
      PART B · Aggregate functions & COUNT variants  (topics 01–02)
      PART C · GROUP BY & HAVING                      (topics 03–06)
      PART D · Scalar functions: text/date/math/NULL  (topics 07–10)
      PART E · CASE and putting it together           (topics 11–12)
      PART F · Challenge on Products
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

DROP TABLE IF EXISTS dbo.Students;
DROP TABLE IF EXISTS dbo.Products;
GO

CREATE TABLE dbo.Students (
    student_id      INT            NOT NULL PRIMARY KEY,  -- unique ID card
    name            NVARCHAR(50)   NOT NULL,              -- text, up to 50 chars
    department      NVARCHAR(10)   NOT NULL,              -- SWE, CSE, EEE, BBA
    city            NVARCHAR(30)   NOT NULL,
    cgpa            DECIMAL(3,2)   NULL,                  -- 3 digits, 2 after the point; NULL = not yet
    credits         INT            NOT NULL,              -- credits completed (144 to graduate)
    admission_date  DATE           NOT NULL,              -- 'YYYY-MM-DD'
    email           NVARCHAR(100)  NULL                   -- NULL = not given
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

CREATE TABLE dbo.Products (
    id            INT            NOT NULL PRIMARY KEY,
    product_name  NVARCHAR(50)   NOT NULL,
    category      NVARCHAR(30)   NOT NULL,
    list_price    DECIMAL(10,2)  NOT NULL
);

INSERT INTO dbo.Products (id, product_name, category, list_price) VALUES
(1,  N'Laptop',          N'Electronics', 65000),
(2,  N'Smartphone',      N'Electronics', 28000),
(3,  N'Headphones',      N'Electronics',  3500),
(4,  N'Smart Watch',     N'Electronics',  9000),
(5,  N'Office Chair',    N'Furniture',   12000),
(6,  N'Study Table',     N'Furniture',   15000),
(7,  N'Bookshelf',       N'Furniture',    8000),
(8,  N'T-Shirt',         N'Clothing',      600),
(9,  N'Jeans',           N'Clothing',     1800),
(10, N'Jacket',          N'Clothing',     4500),
(11, N'Rice (25kg)',     N'Groceries',    1900),
(12, N'Tea Pack',        N'Groceries',     450),
(13, N'Cooking Oil (5L)',N'Groceries',     950);
GO


/* =====================================================================
   PART B · AGGREGATE FUNCTIONS & COUNT VARIANTS   (topics 01–02)
   ===================================================================== */

-- 01 · The five aggregates in one row.  Aggregates IGNORE NULL.
SELECT COUNT(*)              AS students,     -- 12
       ROUND(AVG(cgpa), 2)   AS avg_cgpa,     -- 3.39 (divides by 11, not 12)
       MIN(cgpa)             AS lowest,       -- 2.60
       MAX(cgpa)             AS highest,      -- 3.98
       SUM(credits)          AS total_cr      -- 1049
FROM dbo.Students;

-- MIN / MAX also work on text and dates
SELECT MIN(name) AS first_name,   -- Arif
       MAX(name) AS last_name     -- Tania
FROM dbo.Students;

-- 02 · Three COUNTs, three answers
SELECT COUNT(*)                        AS all_rows,    -- 12
       COUNT(email)                    AS with_email,  -- 9  (3 NULLs skipped)
       COUNT(cgpa)                     AS with_cgpa,   -- 11 (Riya skipped)
       COUNT(DISTINCT city)            AS cities,      -- 5
       COUNT(DISTINCT department)      AS departments  -- 4
FROM dbo.Students;

-- 01 · E1 — students and total credits
SELECT COUNT(*) AS students, SUM(credits) AS total FROM dbo.Students;   -- 12, 1049
-- 01 · E2 — best and worst CGPA
SELECT MAX(cgpa) AS best, MIN(cgpa) AS worst FROM dbo.Students;         -- 3.98, 2.60
-- 02 · E1 — students who gave an email
SELECT COUNT(email) AS with_email FROM dbo.Students;                    -- 9
-- 02 · E2 — distinct cities
SELECT COUNT(DISTINCT city) AS cities FROM dbo.Students;                -- 5


/* =====================================================================
   PART C · GROUP BY & HAVING   (topics 03–06)
   ===================================================================== */

-- 03 · One summary row per department
SELECT department,
       COUNT(*)            AS students,
       ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM dbo.Students
GROUP BY department;
-- SWE 4 3.58 · CSE 4 3.43 · EEE 2 3.50 · BBA 2 2.90

-- 04 · Group by TWO columns -> one row per combination
SELECT city, department, COUNT(*) AS n
FROM dbo.Students
GROUP BY city, department;

-- 04 · The GOLDEN RULE (this one ERRORS on purpose — name is bare):
-- SELECT department, name, COUNT(*) FROM dbo.Students GROUP BY department;   -- ✗

-- 05 · HAVING filters groups (WHERE cannot see AVG)
SELECT department, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM dbo.Students
GROUP BY department
HAVING AVG(cgpa) >= 3.5;        -- SWE 3.58, EEE 3.50

-- 06 · WHERE (rows) + HAVING (groups) together
SELECT department, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM dbo.Students
WHERE cgpa IS NOT NULL          -- drop rows first
GROUP BY department
HAVING AVG(cgpa) >= 3.5;        -- then keep groups

-- 03 · E1 — students per city, busiest first
SELECT city, COUNT(*) AS n FROM dbo.Students GROUP BY city ORDER BY n DESC;
-- 03 · E2 — average CGPA per department
SELECT department, ROUND(AVG(cgpa), 2) AS avg_cgpa FROM dbo.Students GROUP BY department;
-- 04 · E1 — students per city per department
SELECT city, department, COUNT(*) AS n FROM dbo.Students GROUP BY city, department;
-- 04 · E2 — lo/hi CGPA within each department
SELECT department, MIN(cgpa) AS lo, MAX(cgpa) AS hi FROM dbo.Students GROUP BY department;
-- 05 · E1 — departments with more than 2 students
SELECT department, COUNT(*) AS n FROM dbo.Students GROUP BY department HAVING COUNT(*) > 2;   -- SWE, CSE
-- 05 · E2 — cities with at least 2 students
SELECT city, COUNT(*) AS n FROM dbo.Students GROUP BY city HAVING COUNT(*) >= 2;              -- Sylhet, Dhaka, Chattogram


/* =====================================================================
   PART D · SCALAR FUNCTIONS: text / date / math / NULL   (topics 07–10)
   ===================================================================== */

-- 07 · Text
SELECT UPPER('Sylhet')                 AS caps,       -- SYLHET
       LOWER('Sylhet')                 AS low,        -- sylhet
       LEN('Sylhet')                   AS length,     -- 6
       LEFT('Sylhet', 3)               AS first3,     -- Syl
       RIGHT('Sylhet', 3)              AS last3,      -- het
       SUBSTRING('Sylhet', 1, 3)       AS sub,        -- Syl
       REPLACE('SWE', 'E', 'X')        AS swapped,    -- SWX
       TRIM('   hi   ')                AS trimmed;    -- hi

-- Email domain: everything after the '@'
SELECT email,
       SUBSTRING(email, CHARINDEX('@', email) + 1, 100) AS domain   -- lu.ac.bd
FROM dbo.Students
WHERE email IS NOT NULL;

-- 08 · Date  (GETDATE() = your machine's current date/time)
SELECT admission_date,
       YEAR(admission_date)                          AS yr,       -- 2022 …
       MONTH(admission_date)                         AS mon,
       DATENAME(MONTH,  admission_date)              AS mon_name, -- 'January'
       DATENAME(WEEKDAY,admission_date)              AS weekday,  -- 'Monday'
       DATEDIFF(YEAR, admission_date, GETDATE())     AS yrs_here,
       DATEADD(DAY, 30, admission_date)              AS plus_30,
       EOMONTH(admission_date)                       AS month_end,
       FORMAT(admission_date, 'dd MMM yyyy')         AS pretty     -- '10 Jan 2022'
FROM dbo.Students;

-- 09 · Math & rounding
SELECT ROUND(3.38909, 2) AS r2,     -- 3.39
       ROUND(3.38909, 0) AS r0,     -- 3.00
       CEILING(3.1)      AS up,     -- 4
       FLOOR(3.9)        AS down,   -- 3
       ABS(-5)           AS absv,   -- 5
       7 % 2             AS remain; -- 1

-- 10 · NULL handling
SELECT name,
       ISNULL(email, 'no email')     AS mail,       -- fallback for NULL
       COALESCE(cgpa, 0)             AS cgpa_or_0,  -- Riya -> 0
       NULLIF(credits, 0)            AS cr_or_null  -- Riya's 0 -> NULL
FROM dbo.Students;

-- 07 · E1 — name in caps + length
SELECT UPPER(name) AS caps, LEN(name) AS letters FROM dbo.Students;
-- 07 · E2 — label "RAHIM (SWE)"
SELECT CONCAT(UPPER(name), ' (', department, ')') AS label FROM dbo.Students;
-- 08 · E1 — admission year per student
SELECT name, YEAR(admission_date) AS yr FROM dbo.Students;
-- 08 · E2 — students admitted each year
SELECT YEAR(admission_date) AS yr, COUNT(*) AS n FROM dbo.Students GROUP BY YEAR(admission_date);
-- 09 · E1 — avg CGPA per department, 1 decimal
SELECT department, ROUND(AVG(cgpa), 1) AS a FROM dbo.Students GROUP BY department;
-- 09 · E2 — CGPA as a percentage of 4.0
SELECT name, ROUND(cgpa / 4.0 * 100, 0) AS pct FROM dbo.Students;
-- 10 · E1 — email or 'no email'
SELECT name, ISNULL(email, 'no email') AS mail FROM dbo.Students;
-- 10 · E2 — cgpa, 0 where missing
SELECT name, COALESCE(cgpa, 0) AS cgpa FROM dbo.Students;   -- Riya -> 0


/* =====================================================================
   PART E · CASE AND PUTTING IT TOGETHER   (topics 11–12)
   ===================================================================== */

-- 11 · CASE = if/then; first TRUE wins
SELECT name, cgpa,
       CASE
           WHEN cgpa >= 3.75 THEN 'Excellent'
           WHEN cgpa >= 3.00 THEN 'Good'
           WHEN cgpa IS NULL THEN 'No result'
           ELSE 'Needs work'
       END AS band
FROM dbo.Students;

-- 12 · Everything from today in one query
SELECT department,
       COUNT(*)                                         AS students,
       ROUND(AVG(cgpa), 2)                              AS avg_cgpa,
       SUM(CASE WHEN cgpa >= 3.5 THEN 1 ELSE 0 END)     AS high_achievers
FROM dbo.Students
WHERE cgpa IS NOT NULL
GROUP BY department
ORDER BY avg_cgpa DESC;
-- SWE 3 3.58 2 · EEE 2 3.50 1 · CSE 4 3.43 1 · BBA 2 2.90 0

-- 11 · E1 — Senior / Junior tag
SELECT name,
       CASE WHEN credits >= 120 THEN 'Senior' ELSE 'Junior' END AS yr
FROM dbo.Students;
-- 11 · E2 — count Seniors vs Juniors
SELECT CASE WHEN credits >= 120 THEN 'Senior' ELSE 'Junior' END AS yr,
       COUNT(*) AS n
FROM dbo.Students
GROUP BY CASE WHEN credits >= 120 THEN 'Senior' ELSE 'Junior' END;
-- 12 · E1 — per city: students + seniors
SELECT city, COUNT(*) AS n,
       SUM(CASE WHEN credits >= 120 THEN 1 ELSE 0 END) AS seniors
FROM dbo.Students
GROUP BY city;
-- 12 · E2 — cities averaging above 3.4, best first
SELECT city, ROUND(AVG(cgpa), 2) AS a
FROM dbo.Students
GROUP BY city
HAVING AVG(cgpa) > 3.4
ORDER BY a DESC;


/* =====================================================================
   PART F · CHALLENGE on Products
   ===================================================================== */

-- C1 · products per category         (Electronics 4, others 3)
SELECT category, COUNT(*) AS n FROM dbo.Products GROUP BY category;
-- C2 · average price per category, rounded
SELECT category, ROUND(AVG(list_price), 0) AS avg_price FROM dbo.Products GROUP BY category;
-- C3 · most expensive product per category
SELECT category, MAX(list_price) AS top_price FROM dbo.Products GROUP BY category;
-- C4 · categories whose total value tops 30,000   (Electronics, Furniture)
SELECT category, SUM(list_price) AS total
FROM dbo.Products GROUP BY category HAVING SUM(list_price) > 30000;
-- C5 · price band per product
SELECT product_name, list_price,
       CASE WHEN list_price < 2000  THEN 'Cheap'
            WHEN list_price > 20000 THEN 'Premium'
            ELSE 'Mid' END AS band
FROM dbo.Products;
-- C6 · name in caps + length
SELECT UPPER(product_name) AS caps, LEN(product_name) AS letters FROM dbo.Products;


/* =====================================================================
   PART G · FINAL-QUIZ QUERIES
   ===================================================================== */

-- Q3 · avg CGPA per department, only where avg >= 3.5
SELECT department, ROUND(AVG(cgpa), 2) AS a
FROM dbo.Students GROUP BY department HAVING AVG(cgpa) >= 3.5;   -- SWE, EEE


/* =====================================================================
   PART H · HOMEWORK ANSWERS   (try each one yourself first!)
   ===================================================================== */

-- H1 · students + avg CGPA per city, 2 dp, busiest city first
SELECT city, COUNT(*) AS students, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM dbo.Students
GROUP BY city
ORDER BY students DESC;

-- H2 · departments whose average CGPA is below 3.4   (CSE, BBA)
SELECT department, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM dbo.Students
GROUP BY department
HAVING AVG(cgpa) < 3.4;

-- H3 · students admitted each year
SELECT YEAR(admission_date) AS yr, COUNT(*) AS n
FROM dbo.Students
GROUP BY YEAR(admission_date)
ORDER BY yr;

-- H4 · name in caps, email-or-'no email', CGPA band
SELECT UPPER(name) AS name,
       ISNULL(email, 'no email') AS email,
       CASE WHEN cgpa >= 3.75 THEN 'Excellent'
            WHEN cgpa >= 3.00 THEN 'Good'
            WHEN cgpa IS NULL THEN 'No result'
            ELSE 'Needs work' END AS band
FROM dbo.Students;

-- H5 · Products: count, total value, avg price per category, only total > 5,000
SELECT category,
       COUNT(*)                  AS products,
       SUM(list_price)           AS total_value,
       ROUND(AVG(list_price), 0) AS avg_price
FROM dbo.Products
GROUP BY category
HAVING SUM(list_price) > 5000
ORDER BY total_value DESC;
-- Electronics, Furniture, Clothing  (Groceries total = 3,300, dropped)
GO
