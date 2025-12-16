-- 1. Departments Table
CREATE TABLE departments (
    department_id SERIAL PRIMARY KEY,
    name VARCHAR(150) UNIQUE NOT NULL
);

-- 2. Courses Table
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    name VARCHAR(200) UNIQUE NOT NULL,
    department_id INT REFERENCES departments(department_id) ON DELETE SET NULL
);

-- 3. Students Table
CREATE TABLE students (
    student_id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Enrollments Table (Junction Table)
-- Links Student <-> Course and stores the 'timestamp'
CREATE TABLE enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT REFERENCES students(student_id) ON DELETE CASCADE,
    course_id INT REFERENCES courses(course_id) ON DELETE CASCADE,
    enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_enrollment UNIQUE (student_id, course_id)
);

-- Indexes for Performance
CREATE INDEX idx_students_email ON students(email);
CREATE INDEX idx_courses_dept ON courses(department_id);
CREATE INDEX idx_enrollments_student ON enrollments(student_id);