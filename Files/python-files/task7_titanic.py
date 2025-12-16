import pandas as pd
import psycopg2
import os
import time
from dotenv import load_dotenv
from psycopg2.extras import execute_values

load_dotenv()

# CONFIG
CSV_FILE = 'titanic.csv' # Ensure this file is in your folder
DB_URL = os.getenv("DATABASE_URL")

def get_db():
    return psycopg2.connect(DB_URL)

def run_sql(conn, sql):
    cur = conn.cursor()
    try:
        cur.execute(sql)
        conn.commit()
    except Exception as e:
        conn.rollback()
        print(f"SQL Error: {e}")
    finally:
        cur.close()

def setup_tables(conn):
    print("🛠  Creating Titanic Tables...")
    cur = conn.cursor()
    
    # 1. RAW MESSY TABLE
    cur.execute("DROP TABLE IF EXISTS titanic_raw;")
    cur.execute("""
        CREATE TABLE titanic_raw (
            PassengerId INT PRIMARY KEY,
            Survived INT,
            Pclass INT,
            Name TEXT,
            Sex TEXT,
            Age FLOAT,
            SibSp INT,
            Parch INT,
            Ticket TEXT,
            Fare FLOAT,
            Cabin TEXT,
            Embarked TEXT
        );
    """)

    # 2. NORMALIZED TABLES (3NF)
    cur.execute("DROP TABLE IF EXISTS titanic_tickets CASCADE;")
    cur.execute("DROP TABLE IF EXISTS titanic_passengers CASCADE;")
    
    # Passengers Table (Personal Info)
    cur.execute("""
        CREATE TABLE titanic_passengers (
            passenger_id INT PRIMARY KEY,
            full_name TEXT,
            sex TEXT,
            age FLOAT,
            survived BOOLEAN
        );
    """)
    
    # Tickets Table (Trip Info - Linked to Passenger)
    cur.execute("""
        CREATE TABLE titanic_tickets (
            ticket_id SERIAL PRIMARY KEY,
            passenger_id INT REFERENCES titanic_passengers(passenger_id),
            ticket_code TEXT,
            fare FLOAT,
            cabin TEXT,
            class_id INT
        );
    """)
    conn.commit()
    cur.close()

def etl_pipeline(conn):
    print("🚀 Running ETL Pipeline...")
    
    # EXTRACT
    df = pd.read_csv(CSV_FILE)
    
    # TRANSFORM & LOAD (RAW)
    print(f"   - Loading {len(df)} rows into 'titanic_raw'...")
    tuples = [tuple(x) for x in df.to_numpy()]
    query = """
        INSERT INTO titanic_raw (PassengerId, Survived, Pclass, Name, Sex, Age, SibSp, Parch, Ticket, Fare, Cabin, Embarked) 
        VALUES %s
    """
    cur = conn.cursor()
    execute_values(cur, query, tuples)
    conn.commit()

    # TRANSFORM & LOAD (NORMALIZED)
    print("   - Normalizing data into 'passengers' and 'tickets'...")
    
    # 1. Load Passengers
    passenger_data = df[['PassengerId', 'Name', 'Sex', 'Age', 'Survived']].copy()
    passenger_data['Survived'] = passenger_data['Survived'].astype(bool) # Convert 1/0 to Boolean
    passenger_data['Age'] = passenger_data['Age'].fillna(0) # Handle missing ages
    
    p_tuples = [tuple(x) for x in passenger_data.to_numpy()]
    execute_values(cur, "INSERT INTO titanic_passengers (passenger_id, full_name, sex, age, survived) VALUES %s", p_tuples)
    
    # 2. Load Tickets
    ticket_data = df[['PassengerId', 'Ticket', 'Fare', 'Cabin', 'Pclass']].copy()
    ticket_data['Cabin'] = ticket_data['Cabin'].fillna('Unknown') # Handle missing cabins
    
    t_tuples = [tuple(x) for x in ticket_data.to_numpy()]
    execute_values(cur, "INSERT INTO titanic_tickets (passenger_id, ticket_code, fare, cabin, class_id) VALUES %s", t_tuples)
    
    conn.commit()
    cur.close()
    print("✅ ETL Complete.")

def optimization_benchmark(conn):
    print("\n⚡ Running Optimization Benchmarks...")
    cur = conn.cursor()
    
    # QUERY: Find all female passengers in Class 1 (High Value)
    target_query = "SELECT * FROM titanic_raw WHERE Sex = 'female' AND Pclass = 1;"
    
    # 1. BEFORE OPTIMIZATION
    print("   [Test 1] Querying WITHOUT Index...")
    start_time = time.time()
    for _ in range(5): # Run 5 times to average
        cur.execute(target_query)
    end_time = time.time()
    avg_no_index = (end_time - start_time) / 5
    print(f"   -> Avg Time: {avg_no_index:.6f} sec")
    
    # Analyze Plan
    cur.execute("EXPLAIN ANALYZE " + target_query)
    plan = cur.fetchone()[0]
    print(f"   -> Strategy: {plan.split(' (')[0]}") # Should show Seq Scan

    # 2. APPLY OPTIMIZATION
    print("\n   🛠  Adding Index on (Sex, Pclass)...")
    cur.execute("CREATE INDEX idx_titanic_sex_class ON titanic_raw(Sex, Pclass);")
    conn.commit()
    
    # 3. AFTER OPTIMIZATION
    print("   [Test 2] Querying WITH Index...")
    start_time = time.time()
    for _ in range(5):
        cur.execute(target_query)
    end_time = time.time()
    avg_index = (end_time - start_time) / 5
    print(f"   -> Avg Time: {avg_index:.6f} sec")
    
    # Analyze Plan
    cur.execute("EXPLAIN ANALYZE " + target_query)
    plan = cur.fetchone()[0]
    print(f"   -> Strategy: {plan.split(' (')[0]}") # Should show Bitmap Heap Scan or Index Scan

    improvement = ((avg_no_index - avg_index) / avg_no_index) * 100
    print(f"\n✅ Optimization Result: {improvement:.2f}% faster.")
    cur.close()

if __name__ == "__main__":
    conn = get_db()
    setup_tables(conn)
    etl_pipeline(conn)
    optimization_benchmark(conn)
    conn.close()