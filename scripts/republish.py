from backend.database import engine, rows
from backend.kafka_producer import publish_pending

with engine.connect() as conn:
    pending=rows(conn,"SELECT id FROM orders WHERE NOT published ORDER BY created_at")
for row in pending:
    print(row["id"],publish_pending(row["id"]))

