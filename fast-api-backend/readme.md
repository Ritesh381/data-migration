# ⚡ FastAPI Backend for Google Sheets Automation

## 📖 Overview
This microservice acts as a secure middleware between **Google Sheets (Frontend)** and **NeonDB (PostgreSQL)**.

It was engineered specifically for **Task 6 (App Script Automation)** to overcome the limitations of Google Apps Script's JDBC service, which struggles with SSL handshake requirements and dynamic IP allow-listing on cloud databases like Neon.

### 🏗 Architecture
**Google Sheets (Client)** ➝ **REST API (FastAPI/Vercel)** ➝ **NeonDB (PostgreSQL)**

## 🚀 Features
- **Secure Connection:** Manages PostgreSQL connections using `psycopg2` with SSL mode enabled (`sslmode=require`).
- **Data Validation:** Uses `Pydantic` models to enforce strict schema validation before data reaches the database.
- **Idempotency:** Implements `ON CONFLICT` logic to perform "Upserts" (Insert or Update), preventing duplicate records.
- **CORS Enabled:** Configured to accept requests specifically from Google's script execution domains.

---

## 🛠️ Tech Stack
- **Framework:** FastAPI (Python)
- **Database Driver:** `psycopg2-binary`
- **Validation:** Pydantic
- **Server:** Uvicorn (ASGI)
- **Deployment:** Vercel (Serverless Function)

