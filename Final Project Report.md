# 🚀 Data Engineering Migration Project: Summary & Retrospective

## 1. Project Overview
**Objective:** Architect and deploy a robust data migration pipeline to move unstructured registration data from Google Sheets into a normalized PostgreSQL database (NeonDB), featuring automated ingestion and real-time synchronization.

**Tech Stack:**
* **Database:** NeonDB (PostgreSQL)
* **ETL:** Python, Pandas, gspread, psycopg2
* **Automation:** Google Apps Script, FastAPI (Vercel Deployment)
* **Infrastructure:** GitHub, Vercel

---

## 2. Architecture & Database Design
To address the redundancy in the raw flat-file data, I designed a **3NF (Third Normal Form)** schema.

* **Normalization:** Split data into 4 logical entities: `Students`, `Departments`, `Courses`, and `Enrollments`.
* **Integrity:** Enforced Foreign Keys (FK) and Unique Constraints to prevent duplicate student registrations.

**Entity Relationship Diagram (ERD):**
![ER Diagram](./md-images/er_diagram.png)

---

## 3. The ETL Pipeline (Task 4)
I developed a Python-based extraction pipeline to clean and migrate existing legacy data.

* **Extraction:** Fetched raw rows via Google Sheets API.
* **Transformation:** * Deduplicated records based on composite keys (Email + Course).
    * Normalized inconsistent department names (e.g., mapped "TBD" → "General").
    * Standardized timestamp formats.
* **Loading:** Used batch insertion (`execute_values`) for high-performance writing to NeonDB.

**Pipeline Output:**
![ETL Output](./md-images/image-5.png)

---

## 4. SQL Analysis & Optimization (Task 5 & 7)
Post-migration, I validated the data using complex SQL queries and optimized performance.

* **Reporting:** Created Views (`course_performance_view`) and complex JOIN queries to reconstruct student transcripts.
* **Optimization:** Analyzed query costs using `EXPLAIN ANALYZE`.
    * **Before Index:** Sequential Scan (Full table search).
    * **After Index:** B-Tree Index Scan.
    * **Result:** Achieved **~41% performance improvement** on filtered queries (Benchmarked on Titanic dataset).

**Optimization Benchmark:**
![Optimization Metrics](./md-images/t7ss1.png)

---

## 5. Automation & Real-Time Sync (Task 6)
**The Goal:** Automatically sync new Google Sheet rows to NeonDB without manual intervention.

### 🚧 The Challenge: JDBC Instability
Initially, I attempted a direct connection using Google Apps Script's JDBC service.
* **Problem:** The connection failed repeatedly due to SSL handshake errors and NeonDB's firewall blocking Google's dynamic IPs.
* **Impact:** Unreliable synchronization and security risks from whitelisting `0.0.0.0/0`.

### 💡 The Solution: Hybrid Microservices
I pivoted to a decoupled architecture by building a lightweight **FastAPI Backend**.
1.  **Frontend (Google Sheets):** Validates data client-side (Email/Phone regex).
2.  **Middleware (FastAPI on Vercel):** Receives JSON payloads, manages secure DB connections, and executes Upserts.
3.  **Database (NeonDB):** Stores the sanitized data.

**Outcome:**
* ✅ **Reliability:** 100% success rate on syncs.
* ✅ **User Feedback:** Rows turn **Green** on success, **Red** on error.
* ✅ **Alerts:** Automated email notifications sent to Admin upon validation failure.

**Automation Workflow:**
![App Script Menu](./md-images/t6ss1.png)

---

## 6. Project Outcomes
* **Data Integrity:** Transformed 100% of messy raw data into a clean, relational structure.
* **Efficiency:** Reduced query time by ~40% through indexing strategies.
* **Automation:** Eliminated manual data entry with a real-time, event-driven sync pipeline.
* **Scalability:** The Vercel-backed architecture allows the system to scale independently of Google Sheets limitations.