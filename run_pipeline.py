"""
Mimics `dbt run` + `dbt test`:
 1. Runs staging models in dependency order
 2. Runs mart models in dependency order
 3. Runs schema tests and reports pass/fail per test
"""
import sqlite3
import re

DB = "/home/claude/data_eng_practice/warehouse.db"

STAGING_MODELS = [
    "sql/staging/stg_advisors.sql",
    "sql/staging/stg_clients.sql",
    "sql/staging/stg_accounts.sql",
    "sql/staging/stg_transactions.sql",
]
MART_MODELS = [
    "sql/marts/dim_clients.sql",
    "sql/marts/fact_transactions.sql",
    "sql/marts/mart_advisor_performance.sql",
]

def run_models(conn, paths, layer_name):
    print(f"\n=== Running {layer_name} models ===")
    for p in paths:
        full = f"/home/claude/data_eng_practice/{p}"
        with open(full) as f:
            sql = f.read()
        conn.executescript(sql)
        model_name = p.split("/")[-1].replace(".sql", "")
        n = conn.execute(f"SELECT COUNT(*) FROM {model_name}").fetchone()[0]
        print(f"  OK  {model_name:<30} ({n} rows)")

def run_tests(conn):
    print("\n=== Running schema tests ===")
    with open("/home/claude/data_eng_practice/tests/schema_tests.sql") as f:
        content = f.read()
    # split on "-- name:" markers
    chunks = re.split(r"-- name:\s*", content)[1:]
    all_passed = True
    for chunk in chunks:
        name, _, sql = chunk.partition("\n")
        name = name.strip()
        rows = conn.execute(sql.strip().rstrip(";")).fetchall()
        status = "PASS" if len(rows) == 0 else f"FAIL ({len(rows)} offending rows)"
        if rows:
            all_passed = False
        print(f"  {status:<25} {name}")
    print("\nAll tests passed." if all_passed else "\nSome tests FAILED — see above.")

def main():
    conn = sqlite3.connect(DB)
    run_models(conn, STAGING_MODELS, "staging")
    run_models(conn, MART_MODELS, "mart")
    conn.commit()
    run_tests(conn)
    conn.close()

if __name__ == "__main__":
    main()
