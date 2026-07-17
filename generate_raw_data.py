"""
Generates messy-ish raw CSV data simulating source systems for a
wealth-management analytics engineering practice project
(mirrors the AssetMark / insurance-BI job descriptions: advisors,
clients, accounts, transactions).
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

OUT = "/home/claude/data_eng_practice/raw_data"

first_names = ["James","Maria","John","Linda","Robert","Patricia","Michael","Jennifer",
               "David","Elizabeth","William","Barbara","Richard","Susan","Joseph","Jessica"]
last_names = ["Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis",
              "Rodriguez","Martinez","Hernandez","Lopez","Wilson","Anderson","Thomas"]
states = ["NC","SC","VA","GA","TN","FL"]
account_types = ["Traditional IRA","Roth IRA","Brokerage","Trust","401k Rollover"]
statuses = ["active","active","active","closed","pending"]  # weighted toward active

# --- advisors.csv ---
advisors = []
with open(f"{OUT}/advisors.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["advisor_id","advisor_name","region","hire_date"])
    for i in range(1, 21):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        region = random.choice(states)
        hire_date = (datetime(2015,1,1) + timedelta(days=random.randint(0, 3500))).date()
        advisors.append(i)
        w.writerow([i, name, region, hire_date])

# --- clients.csv (intentionally a bit messy: mixed case, some nulls) ---
clients = []
with open(f"{OUT}/clients.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["client_id","client_name","advisor_id","state","signup_date","email"])
    for i in range(1, 301):
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        if random.random() < 0.1:
            name = name.upper()  # messy casing to clean in staging
        advisor_id = random.choice(advisors)
        state = random.choice(states)
        signup_date = (datetime(2018,1,1) + timedelta(days=random.randint(0, 2800))).date()
        email = f"{name.lower().replace(' ', '.')}@example.com" if random.random() > 0.03 else ""
        clients.append(i)
        w.writerow([i, name, advisor_id, state, signup_date, email])

# --- accounts.csv ---
accounts = []
with open(f"{OUT}/accounts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["account_id","client_id","account_type","open_date","status","balance"])
    aid = 1
    for c in clients:
        for _ in range(random.randint(1, 3)):
            acct_type = random.choice(account_types)
            open_date = (datetime(2018,1,1) + timedelta(days=random.randint(0, 2800))).date()
            status = random.choice(statuses)
            balance = round(random.uniform(1000, 500000), 2)
            accounts.append(aid)
            w.writerow([aid, c, acct_type, open_date, status, balance])
            aid += 1

# --- transactions.csv (includes a few duplicate rows + a null amount, on purpose, for data-quality tests) ---
with open(f"{OUT}/transactions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["transaction_id","account_id","txn_date","txn_type","amount"])
    tid = 1
    rows = []
    for acct in accounts:
        for _ in range(random.randint(2, 8)):
            txn_type = random.choice(["deposit","withdrawal","fee","dividend"])
            txn_date = (datetime(2023,1,1) + timedelta(days=random.randint(0, 900))).date()
            amount = round(random.uniform(-5000, 10000), 2)
            rows.append([tid, acct, txn_date, txn_type, amount])
            tid += 1
    # inject a null amount
    rows[10][4] = ""
    # inject 3 duplicate transaction rows (same transaction_id reused) -> uniqueness test should catch this
    rows.append(rows[5][:])
    rows.append(rows[42][:])
    for r in rows:
        w.writerow(r)

print(f"advisors: {len(advisors)}, clients: {len(clients)}, accounts: {len(accounts)}, transactions: {tid+2}")
