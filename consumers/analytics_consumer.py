import json
from sqlalchemy import text
from backend.database import engine
from backend.kafka_producer import TOPICS
from .order_consumer import run, worker

def observe(msg, client):
    data=json.loads(msg.value())
    with engine.begin() as conn:
        conn.execute(text("""INSERT INTO analytics(event_id,order_id,topic,partition,kafka_offset,observer)
            VALUES (:event_id,:order_id,:topic,:partition,:off,:worker) ON CONFLICT DO NOTHING"""),
            dict(**data,topic=msg.topic(),partition=msg.partition(),off=msg.offset(),worker=worker))

if __name__=="__main__":
    run(TOPICS,"analytics-group",observe)

