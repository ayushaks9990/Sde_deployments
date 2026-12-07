"""Exercise the real HTTP entry, SQL partitions and committed analytics."""
import time
from uuid import uuid4
import httpx
from backend.database import engine,rows
from backend.kafka_producer import CATEGORIES
from generator.generator import make_order

def check():
    with httpx.Client(trust_env=False,base_url="http://nginx:8080",timeout=15) as client:
        for category in CATEGORIES:
            payload=make_order([int(c==category) for c in CATEGORIES])
            def submit():
                return client.post("/orders",json=payload).raise_for_status().json()
            first,second=submit(),submit()
            assert first["id"]==second["id"] and second["duplicate"] and first["published"]
            assert client.post("/orders",json={**payload,"customer_id":str(uuid4())}).status_code==409
            deadline=time.monotonic()+90
            while time.monotonic()<deadline:
                row=client.get("/orders/"+first["id"],params={"fresh":True}).raise_for_status().json()
                with engine.connect() as conn:
                    events=rows(conn,"SELECT topic,partition,kafka_offset FROM analytics WHERE order_id=:id",
                                id=first["id"])
                    physical=rows(conn,"SELECT tableoid::regclass::text name FROM orders WHERE id=:id",id=first["id"])
                if row["processed_at"] and len(events)==2:
                    break
                time.sleep(0.5)
            assert row["status"] in ("Completed","Failed") and row["consumer_id"]
            assert {e["topic"] for e in events}=={"orders."+category,"orders."+row["status"].lower()}
            assert 0<=row["partition"]<3
            assert physical==[{"name":"orders_"+row["created_at"][:7].replace("-","_")}]
            print(payload["request_id"],row["id"],row["instance"],physical[0]["name"],
                  row["topic"],row["partition"],row["kafka_offset"],row["consumer_id"],row["status"],events)

if __name__=="__main__":
    check()

