import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    db_url = os.getenv("DATABASE_URL")

    try:
        # Attempt connection
        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        
        # Execute simple query
        cur.execute("SELECT version();")
        db_version = cur.fetchone()
        
        print("✅ Connected to /NeonDB successfully!")
        print(f"ℹ️  Database Version: {db_version[0]}")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    test_connection()