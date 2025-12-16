-- =============================================
-- 1. AGGREGATION REPORT (AVG, COUNT, SUM)
-- =============================================
-- Calculates total students, total credits offered, and average grade per department
SELECT 
    d.name AS department,
    COUNT(s.student_id) AS total_students,
    SUM(c.credits) AS total_credits_offered,
    ROUND(AVG(e.grade), 2) AS avg_dept_grade
FROM departments d
JOIN courses c ON d.department_id = c.department_id
JOIN enrollments e ON c.course_id = e.course_id
JOIN students s ON e.student_id = s.student_id
GROUP BY d.name
ORDER BY total_students DESC;

-- =============================================
-- 2. COMPLEX JOIN (Student Transcripts)
-- =============================================
-- Reconstructs full student details from 4 normalized tables
SELECT 
    s.full_name, 
    s.email, 
    c.name AS course, 
    e.grade,
    d.name AS dept
FROM students s
INNER JOIN enrollments e ON s.student_id = e.student_id
INNER JOIN courses c ON e.course_id = c.course_id
INNER JOIN departments d ON c.department_id = d.department_id
ORDER BY s.full_name 
LIMIT 10;

-- =============================================
-- 3. DATA QUALITY CHECK (Invalid Entries)
-- =============================================
-- Detects students with missing or empty phone numbers
SELECT student_id, full_name, email, phone 
FROM students 
WHERE phone IS NULL OR phone = '';

-- =============================================
-- 4. OPTIMIZATION METRICS
-- =============================================
-- Analyze performance of Index Scan vs Sequential Scan
EXPLAIN ANALYZE SELECT * FROM students WHERE email = 'chicken.man@gmail.com';