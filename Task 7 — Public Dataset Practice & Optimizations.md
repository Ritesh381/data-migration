# Task 7: Public Dataset Practice & Optimizations

- **Dataset used:** Titanic Dataset (891 rows)
- **Script:** `task7_titanic.py`

### 🛠 ETL Pipeline
I implemented a full ETL workflow to handle both raw and normalized data structures:
1.  **Ingestion:** Loaded raw CSV data into a staging table (`titanic_raw`).
2.  **Normalization (3NF):** Split the flat dataset into two relational tables:
    - `titanic_passengers`: Unique passenger entities (Name, Age, Sex).
    - `titanic_tickets`: Transactional data (Ticket Code, Fare, Class).
3.  **Cleaning:** Handled missing values for Age (imputation) and Cabin (default values).

### ⚡ Optimization Benchmark
I compared query performance for a high-frequency filter (`WHERE Sex='female' AND Pclass=1`).

| Metric | Before Optimization | After Optimization |
| :--- | :--- | :--- |
| **Strategy** | `Seq Scan` (Full Table Scan) | `Index Scan` (B-Tree) |
| **Avg Execution Time** | 0.537670 sec | 0.313839 sec |
| **Improvement** | — | **41.63% Faster** |

**Technical Details:**
- Created a **Composite Index** `idx_titanic_sex_class` on columns `(Sex, Pclass)`.
- Verified execution plans using `EXPLAIN ANALYZE` to confirm the database switched from scanning all 891 rows to using the index lookup.

## Screenshot :
![alt text](./md-images/t7ss1.png)