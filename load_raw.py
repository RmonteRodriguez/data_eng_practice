"""Load raw CSVs into SQLite (standing in for Snowflake) as the 'raw' schema."""
import sqlite3
import csv

DB = "/home/claude/data_eng_practice/warehouse.db"
RAW_DIR = "/home/claude/data_eng_practice/raw_data"

conn = sqlite3.connect(DB)
cur = conn.cursor()

tables = {
    "raw_advisors": ("advisors.csv", ["advisor_id","advisor_name","region","hire_date"]),
    "raw_clients": ("clients.csv", ["client_id","client_name","advisor_id","state","signup_date","email"]),
    "raw_accounts": ("accounts.csv", ["account_id","client_id","account_type","open_date","status","balance"]),
    "raw_transactions": ("transactions.csv", ["transaction_id","account_id","txn_date","txn_type","amount"]),
}

for table, (fname, cols) in tables.items():
    cur.execute(f"DROP TABLE IF EXISTS {table}")
    col_defs = ", ".join(f"{c} TEXT" for c in cols)
    cur.execute(f"CREATE TABLE {table} ({col_defs})")
    with open(f"{RAW_DIR}/{fname}") as f:
        reader = csv.reader(f)
        next(reader)  # header
        placeholders = ", ".join("?" for _ in cols)
        cur.executemany(f"INSERT INTO {table} VALUES ({placeholders})", reader)

conn.commit()
for table in tables:
    n = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table}: {n} rows loaded")
conn.close()
