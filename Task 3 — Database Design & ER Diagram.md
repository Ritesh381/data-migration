# Task 3: Database Design & ER Diagram

- Designed a normalized **3NF (Third Normal Form)** database schema to reduce redundancy
- Created 4 relational tables: `Students`, `Departments`, `Courses`, and `Enrollments`
- Defined Primary Keys (PK) and Foreign Keys (FK) to enforce referential integrity
- Added **UNIQUE constraints** on Emails and Department names to prevent duplicates
- Implemented **Indexes** on frequently queried columns (`email`, `student_id`) for performance optimization

**Schema Design:**
- **One-to-Many (1:N):** One Department has many Courses.
- **Many-to-Many (N:M):** Students can enroll in multiple Courses (handled via `Enrollments` junction table).

**Files:**
- `schema.sql`: Contains the DDL commands to create tables and indexes.

## ER Diagram : 
![alt text](./md-images/er_diagram.png)