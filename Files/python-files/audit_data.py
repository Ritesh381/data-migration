import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from tabulate import tabulate
import os

# --- CONFIGURATION ---
SCOPE = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
CREDS_FILE = "service_account.json" 
SHEET_NAME = "Registration_data"

def clean_headers(df):
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace(r'[^\w]', '', regex=True)
    return df

def load_data():
    try:
        print("🔌 Attempting to connect to Google Sheets...")
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open(SHEET_NAME).sheet1
        data = sheet.get_all_records()
        df = pd.DataFrame(data)
        print("✅ Data fetched from Google Sheets.")
        return df
        
    except Exception as e:
        print(f"⚠️ Google Sheets API Failed: {e}")

def audit_data(df):
    if df is None or df.empty:
        print("❌ No data to audit.")
        return

    # Standardize Headers first
    df = clean_headers(df)
    
    print("\n📊 --- DATA AUDIT REPORT --- 📊\n")
    print(f"Rows: {len(df)} | Columns: {list(df.columns)}")

    # 1. Identify Key Columns (Dynamic Search)
    # We look for columns that *contain* keywords like 'email' or 'course'
    email_col = next((col for col in df.columns if 'email' in col), None)
    course_col = next((col for col in df.columns if 'course' in col), None)
    name_col = next((col for col in df.columns if 'name' in col or 'student' in col), None)

    print(f"\nColumn Mapping:")
    print(f"   - Email Column Found: {email_col}")
    print(f"   - Course Column Found: {course_col}")

    # 2. Check Duplicates
    if email_col and course_col:
        # Create normalized columns for comparison only
        df['temp_email'] = df[email_col].astype(str).str.strip().str.lower()
        df['temp_course'] = df[course_col].astype(str).str.strip().str.lower()
        
        dupes = df[df.duplicated(subset=['temp_email', 'temp_course'], keep=False)]
        
        print(f"\nDuplicate Entries Found: {len(dupes)}")
        if not dupes.empty:
            # Show the original messy data
            cols_to_show = [c for c in [name_col, email_col, course_col] if c]
            print(tabulate(dupes[cols_to_show], headers='keys', tablefmt='simple'))
    else:
        print("\n Skipping duplicate check: Could not identify Email or Course columns.")

    # 3. Missing Values
    print("\nMissing Values:")
    # Convert empty strings to NaN for accurate counting
    missing = df.replace(['', ' ', 'N/A', 'n/a'], pd.NA).isna().sum()
    print(missing[missing > 0] if missing.sum() > 0 else "   None found!")

    # 4. Inconsistent Departments
    dept_col = next((col for col in df.columns if 'dept' in col or 'department' in col), None)
    if dept_col:
        print(f"\nUnique Departments in '{dept_col}':")
        unique_depts = df[dept_col].unique()
        print(unique_depts)

if __name__ == "__main__":
    df = load_data()
    audit_data(df)