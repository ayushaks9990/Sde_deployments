import json
import os
import random
import signal
import socket
import time
import threading
from uuid import UUID
from confluent_kafka import Consumer, KafkaException
from backend.database import engine, locate, update_order
from backend.kafka_producer import event, publish, settings
from backend.redis_client import best, invalidate, r

worker = socket.gethostname()
stopping = False

def process(message, client):
    data = json.loads(message.value())
    oid = UUID(data["order_id"])
    with engine.begin() as conn:
        row = locate(conn,oid,lock=True)
        if row["status"]=="Pending":
            update_order(conn,row,"status='Processing',consumer_id=:w,partition=:p,kafka_offset=:off",
                         w=worker,p=message.partition(),off=message.offset())
    invalidate(oid)
    if row["status"] in ("Pending","Processing"):
        time.sleep(float(os.getenv("PROCESS_DELAY","0.08")))
    with engine.begin() as conn:
        row = locate(conn,oid,lock=True)
        if row["status"]=="Processing":
            status = "Failed" if random.random()<float(os.getenv("FAILURE_RATE","0.02")) else "Completed"
            update_order(conn,row,"status=:s,processed_at=now(),consumer_id=:w",s=status,w=worker)
            row = locate(conn,oid)
            best(r.hincrby,"worker:outcomes",status,1)
    invalidate(oid)
    kind = row["status"].lower()
    publish("orders."+kind,oid,event(row,kind))
    print(json.dumps(dict(order_id=str(oid),consumer=worker,status=kind,partition=message.partition(),
                          offset=message.offset())),flush=True)

def run(topics, group, handler):
    global stopping
    def stop(*args):
        global stopping
        stopping=True
    if threading.current_thread() is threading.main_thread():
        signal.signal(signal.SIGTERM,stop)
        signal.signal(signal.SIGINT,stop)
    client = Consumer({**settings(),"group.id":group,"client.id":worker,"enable.auto.commit":False,
                       "auto.offset.reset":"earliest","allow.auto.create.topics":False})
    client.subscribe(list(topics))
    try:
        while not stopping:
            msg=client.poll(1)
            if msg is None:
                continue
            if msg.error():
                raise KafkaException(msg.error())
            handler(msg,client)
            client.commit(message=msg,asynchronous=False)
    finally:
        client.close()

if __name__=="__main__":
    run([os.environ["TOPIC"]], os.environ["GROUP"], process)

