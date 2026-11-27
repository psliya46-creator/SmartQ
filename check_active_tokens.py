import sqlite3

conn = sqlite3.connect("smartq_phase4_test.db")

rows = conn.execute("""
    SELECT token_id, status, readiness, counter
    FROM tokens
    WHERE token_id IN (35, 37, 38)
    ORDER BY token_id
""").fetchall()

for row in rows:
    print(row)

conn.close()