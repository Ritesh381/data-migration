import uvicorn
import psycopg2
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI()

# 1. Define the Data Structure (Matches Google Sheet Row)
class Student(BaseModel):
    name: str
    email: str
    course: str
    dept: str
    phone: str

# 2. Database Helper
def get_db_connection():
    try:
        return psycopg2.connect(DATABASE_URL)
    except Exception as e:
        print(f"❌ DB Connection Failed: {e}")
        return None

# 3. The Endpoint (Google Sheets sends data here)
@app.post("/register")
def register_student(student: Student):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database Offline")
    
    cursor = conn.cursor()
    try:
        print(f"📥 Received: {student.name} ({student.email})")

        # Upsert Department
        cursor.execute(
            "INSERT INTO departments (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
            (student.dept,)
        )
        
        # B. Upsert Student
        cursor.execute(
            """
            INSERT INTO students (full_name, email, phone) 
            VALUES (%s, %s, %s) 
            ON CONFLICT (email) DO UPDATE SET full_name = EXCLUDED.full_name
            """,
            (student.name, student.email, student.phone)
        )
        
        # C. (Optional) Insert Course & Enrollment Logic here if needed...

        conn.commit()
        print("✅ Successfully Saved to DB")
        return {"status": "success", "message": "Student Registered"}

    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    # Run server on port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)