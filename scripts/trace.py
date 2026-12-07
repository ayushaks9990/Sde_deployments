"""Find an actual completed order with both analytics records and show its path."""
import json
from backend.database import engine,rows
with engine.connect() as conn:
    orders=rows(conn,"""SELECT o.request_id,o.customer_id,o.id,o.source_at,o.instance,
      o.tableoid::regclass::text AS physical_table,o.topic,o.partition,o.kafka_offset,o.consumer_id,
      o.status,o.processed_at FROM orders o WHERE o.status='Completed'
      AND (SELECT count(*) FROM analytics a WHERE a.order_id=o.id)=2
      ORDER BY created_at DESC LIMIT 1""")
    if not orders:
        raise SystemExit("Wait for a completed order and both analytics observations.")
    item=orders[0]
    item["analytics"]=rows(conn,"SELECT topic,partition,kafka_offset,observer FROM analytics WHERE order_id=:id",
                           id=item["id"])
    print(json.dumps(item,indent=2,default=str))

