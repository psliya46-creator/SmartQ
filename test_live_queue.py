from database import get_db_connection
from smartq_engine import calculate_queue_metrics
import time

conn = get_db_connection("smartq_phase4_test.db")

rows = conn.execute("""
    SELECT token_id, user_id, status, readiness,
           counter, priority, joined_at, ready_at
    FROM tokens
    WHERE status IN ('WAITING', 'SERVING')
    ORDER BY token_id
""").fetchall()

results = calculate_queue_metrics(rows, now_epoch=int(time.time()))

for result in results:
    print(result)

conn.close()