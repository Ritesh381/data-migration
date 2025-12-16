import pandas as pd
import gspread
import psycopg2
import os
import logging
from dotenv import load_dotenv
from oauth2client.service_account import ServiceAccountCredentials
from psycopg2.extras import execute_values
from datetime import datetime

# --- LOGGING SETUP ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("log.txt"),
        logging.StreamHandler()
    ]
)

# Configuration
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
CREDS_FILE = "service_account.json"
SHEET_NAME = "Registration_data"

def get_db_connection():
    if not DATABASE_URL:
        logging.error("DATABASE_URL not found in .env file")
        raise ValueError("DATABASE_URL not found")
    return psycopg2.connect(DATABASE_URL)

def extract_data():
    logging.info("📥 EXTRACTING: Connecting to Google Sheets...")
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open(SHEET_NAME).sheet1
    
        # Get all values (robust method)
        raw_data = sheet.get_all_values()
        headers = raw_data[0]
        rows = raw_data[1:]
        
        df = pd.DataFrame(rows, columns=headers)
        
        # Normalizing headers 
        df.columns = df.columns.str.lower().str.replace(' ', '_').str.strip()
        logging.info(f"✅ Extracted {len(df)} rows from '{SHEET_NAME}'.")
        return df
    except Exception as e:
        logging.error(f"❌ Error extracting data: {e}")
        return None

def transform_data(df):
    logging.info("🔄 TRANSFORMING: Cleaning data...")
    
    # Clean Email (Key Identifier)
    df['email'] = df['email'].str.strip().str.lower()
    
    # Handle Duplicates: Drop if Name + Email + Course are identical
    initial_count = len(df)
    df = df.drop_duplicates(subset=['email', 'course_interested']).copy()
    if len(df) < initial_count:
        logging.warning(f"Removed {initial_count - len(df)} duplicate rows.")

    # Clean Departments: Fix 'TBD' or empty values
    df['department'] = df['department'].replace({'TBD': 'General', '': 'Unknown', 'N/A': 'Unknown'})
    
    # Clean Names: Title Case
    df['name'] = df['name'].str.title()
    
    # Handle Timestamps: Use current time if missing
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce').fillna(datetime.now())
    
    return df

def load_data(df):
    logging.info("🚀 LOADING: Inserting into Database...")
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # LOAD DEPARTMENTS
        unique_depts = df[['department']].drop_duplicates().dropna().values.tolist()
        query_dept = "INSERT INTO departments (name) VALUES %s ON CONFLICT (name) DO NOTHING"
        execute_values(cursor, query_dept, unique_depts)
        logging.info("   - Departments updated.")
        
        # LOAD COURSES
        cursor.execute("SELECT name, department_id FROM departments")
        dept_map = dict(cursor.fetchall())
        
        course_data = []
        for _, row in df.iterrows():
            dept_id = dept_map.get(row['department'])
            if dept_id:
                course_data.append((row['course_interested'], dept_id))
        
        course_data = list(set(course_data)) 
        query_course = "INSERT INTO courses (name, department_id) VALUES %s ON CONFLICT (name) DO NOTHING"
        execute_values(cursor, query_course, course_data)
        logging.info("   - Courses updated.")

        # LOAD STUDENTS
        student_data = df[['name', 'email', 'phone']].drop_duplicates(subset=['email']).values.tolist()
        query_student = """
            INSERT INTO students (full_name, email, phone) VALUES %s 
            ON CONFLICT (email) DO UPDATE 
            SET full_name = EXCLUDED.full_name, phone = EXCLUDED.phone
        """
        execute_values(cursor, query_student, student_data)
        logging.info("   - Students updated.")

        # LOAD ENROLLMENTS
        cursor.execute("SELECT email, student_id FROM students")
        student_map = dict(cursor.fetchall())
        
        cursor.execute("SELECT name, course_id FROM courses")
        course_map = dict(cursor.fetchall())
        
        enrollment_data = []
        for _, row in df.iterrows():
            s_id = student_map.get(row['email'])
            c_id = course_map.get(row['course_interested'])
            ts = row['timestamp']
            
            if s_id and c_id:
                enrollment_data.append((s_id, c_id, ts))
        
        query_enroll = """
            INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES %s 
            ON CONFLICT (student_id, course_id) DO NOTHING
        """
        execute_values(cursor, query_enroll, enrollment_data)
        logging.info("   - Enrollments updated.")

        conn.commit()
        logging.info("✅ SUCCESS: ETL Pipeline finished. Data is live in NeonDB.")
        
    except Exception as e:
        logging.error(f"❌ DATABASE ERROR: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    data = extract_data()
    if data is not None:
        clean_data = transform_data(data)
        load_data(clean_data)