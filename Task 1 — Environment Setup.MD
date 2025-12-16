# Task 1: Environment Setup

- Created NeonDB (PostgreSQL) free-tier cluster
- Stored DB credentials in `.env`
- Set up Python virtual environment
- Installed `psycopg2` and `python-dotenv`
- Initialized GitHub repository

Tested database connectivity using a Python script (`test_db.py`) that:
- Reads `DATABASE_URL` from environment variables
- Connects to NeonDB
- Runs `SELECT version()`

Connection was successful and PostgreSQL version was returned.

## Screenshot : 
![alt text](./md-images/image.png)