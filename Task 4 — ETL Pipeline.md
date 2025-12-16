# Task 4: ETL / Data Migration Pipeline

- Developed a Python-based ETL pipeline (`etl_pipeline.py`) to migrate data from Google Sheets to NeonDB.
- Implemented **Extraction** logic using `gspread` to fetch raw rows.
- Applied **Transformation** rules using `pandas`:
  - **Deduplication:** Filtered out duplicate enrollments based on composite key (Email + Course).
  - **Normalization:** Standardized Department names (mapped 'TBD' to 'General') and Title Cased names.
  - **Type Casting:** Converted timestamp strings to PostgreSQL-compatible datetime objects.
- executed **Load** process using `psycopg2.extras.execute_values` for efficient batch insertion.
- Handled **Referential Integrity** by resolving Foreign Keys (Department IDs, Course IDs) dynamically during the load phase.

**Pipeline Workflow:**
1. Fetch Raw Data (Google Sheets API)
2. Clean & Normalize (Pandas)
3. Update Dimension Tables (Departments, Courses)
4. Update Fact Tables (Students, Enrollments)

## Output :
![alt text](./md-images/image-5.png)

## NeonDB page : 
![alt text](./md-images/image-3.png)
---
![alt text](./md-images/image-4.png)