-- =============================================
-- VIEW: Course Performance Summary
-- =============================================
-- Abstract complex aggregation for frontend dashboards
SELECT 
    c.name AS course_name, 
    d.name AS department,
    COUNT(e.student_id) AS enrolled_count,
    ROUND(AVG(e.grade), 2) as average_grade
FROM courses c
JOIN departments d ON c.department_id = d.department_id
LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.name, d.name;
