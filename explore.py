import sqlite3

conn = sqlite3.connect("warehouse.db")
cur = conn.cursor()

query = "SELECT * " \
"FROM mart_advisor_performance " \
"ORDER BY net_flow DESC LIMIT 10"

for row in cur.execute(query):
    print(row)

conn.close()