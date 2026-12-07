import json
import os
import threading
import time
from confluent_kafka import Producer
from .database import engine, locate, update_order

CATEGORIES = ("electronics", "clothing", "grocery")
TOPICS = tuple("orders." + c for c in (*CATEGORIES, "completed", "failed"))

def settings():
    cfg = {"bootstrap.servers": os.environ["KAFKA_BOOTSTRAP"]}
    for env, key in [("KAFKA_PROTOCOL","security.protocol"),("KAFKA_MECHANISM","sasl.mechanism"),
                     ("KAFKA_USERNAME","sasl.username"),("KAFKA_PASSWORD","sasl.password"),
                     ("KAFKA_CA_FILE","ssl.ca.location")]:
        if os.getenv(env):
            cfg[key] = os.environ[env]
    return cfg

# librdkafka's producer is thread-safe. Each delivery callback belongs to one event.
producer_lock = threading.Lock()
producer = None

def publish(topic, key, payload):
    global producer
    with producer_lock:
        if producer is None:
            producer = Producer({**settings(), "enable.idempotence": True,
                                 "acks":"all", "message.timeout.ms":4000})
    result = []
    producer.produce(topic, key=str(key).encode(), value=json.dumps(payload).encode(),
                     on_delivery=lambda err,msg: result.append((err,msg)))
    deadline = time.monotonic() + 5
    while not result and time.monotonic() < deadline:
        producer.poll(0.05)
    if not result or result[0][0]:
        raise RuntimeError(str(result[0][0]) if result else "delivery timed out")
    msg = result[0][1]
    return msg.partition(), msg.offset()

def event(row, kind):
    return dict(event_id=f"{row['id']}:{kind}", order_id=str(row["id"]),
                customer_id=row["customer_id"], category=row["category"], event_type=kind,
                timestamp=(row["created_at"] if kind=="created" else row["processed_at"]).isoformat())

def publish_pending(order_id):
    with engine.begin() as conn:
        row = locate(conn, order_id, lock=True)
        if row["published"]:
            return True
        try:
            p, offset = publish(row["topic"], row["customer_id"], event(row,"created"))
        except Exception as exc:
            update_order(conn,row,"publish_error=:err",err=str(exc)[:500])
            return False
        update_order(conn,row,"published=true,publish_error=NULL,partition=coalesce(partition,:p),kafka_offset=coalesce(kafka_offset,:off)",
                     p=p,off=offset)
        return True

