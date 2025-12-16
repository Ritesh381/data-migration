# Task 2: Data Audit & Assessment

- Connected to Google Sheets API using gspread and oauth2client
- Implemented a robust Python audit script (audit_data.py) to handle raw data
- Normalized messy column headers (converted to snake_case) to prevent API crashes
- Identified data quality issues including duplicates, inconsistencies, and missing values
- Mapped source "flat file" structure to a target 3NF PostgreSQL schema

## Audit Findings:

- **Duplicates**: Identified duplicate enrollments (Same Name + Email + Course)
- **Inconsistencies**: Found vague department names (e.g., 'TBD') requiring normalization
- **Missing Data**: Detected missing values in the phone column
- **Schema Strategy**: Decided to split the single sheet into 4 normalized tables: Students, Departments, Courses, and Enrollments

## Column Mapping Strategy:
```
name → students.full_name
email → students.email (Unique Key)
department → departments.name (Lookup Table)
course_interested → courses.name (Linked to Department)
timestamp → enrollments.enrollment_date
```
## Dataset used: 
![alt text](./md-images/image-1.png)

## Output : 
![alt text](./md-images/image-2.png)