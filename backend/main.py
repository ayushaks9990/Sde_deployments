import hashlib
import hmac
import json
import logging
import os
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from starlette.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from redis import RedisError

from .database import engine, locate, rows
from .kafka_producer import TOPICS, publish_pending
from .redis_client import LIMIT, best, cached, controls, invalidate, r
from .lag import snapshot
from .schemas import Category, Config, Order, Status

app = FastAPI(title="OrderFlow Lite")
instance = os.getenv("INSTANCE",socket.gethostname())
log = logging.getLogger("uvicorn.error")

@app.middleware("http")
async def identify(request: Request, call_next):
    response = await call_next(request)
    await run_in_threadpool(best,r.hincrby,"api:requests",instance,1)
    response.headers["X-Backend-Instance"] = instance
    return response

@app.exception_handler(OperationalError)
def db_down(request, exc):
    return JSONResponse({"detail":"PostgreSQL unavailable"},status_code=503)

@app.exception_handler(RedisError)
def redis_down(request, exc):
    return JSONResponse({"detail":"Shared generator controls unavailable"},status_code=503)

def admin(x_admin_key: str = Header(default="")):
    key = os.getenv("ADMIN_KEY")
    if not key and Path("/run/orderflow/key").exists():
        key = Path("/run/orderflow/key").read_text().strip()
    if not key or not hmac.compare_digest(key.encode(), x_admin_key.encode()):
        raise HTTPException(403,"Admin key required")

@app.get("/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT used FROM intake_limit WHERE id=1")).one()
    return {"ready":True}

@app.get("/instance")
def who():
    return {"instance":instance}

@app.post("/orders")
def ingest(order: Order, response: Response, x_admin_key: str = Header(default="")):
    if os.getenv("REQUIRE_ADMIN_INGEST","0")=="1":
        admin(x_admin_key)
    if os.getenv("ALLOW_INGEST","1")!="1":
        raise HTTPException(403,"Public ingestion disabled")
    n = best(r.eval,LIMIT,1,"ingestion:window")
    if n is None and os.getenv("REQUIRE_LIMITER","0")=="1":
        raise HTTPException(503,"Rate limiter unavailable")
    if n and n>int(os.getenv("HTTP_LIMIT","250")):
        raise HTTPException(429,"Rate limit reached")
    values = order.model_dump()
    signature = hashlib.sha256(order.model_dump_json().encode()).hexdigest()
    now = datetime.now(timezone.utc)
    with engine.begin() as conn:
        inserted = rows(conn,"""INSERT INTO receipts VALUES (:req,:id,:ts,:fp)
           ON CONFLICT(request_id) DO NOTHING RETURNING id""",req=order.request_id,
           id=uuid4(),ts=now,fp=signature)
        if inserted:
            oid = inserted[0]["id"]
            admitted = rows(conn,"""UPDATE intake_limit SET used=used+1
                 WHERE id=1 AND used<:cap RETURNING used""",cap=int(os.getenv("MAX_ORDERS","20000")))
            if not admitted:
                raise HTTPException(507,"Order storage cap reached")
            conn.execute(text("SELECT ensure_month(:day)"),{"day":now.date()})
            conn.execute(text("""INSERT INTO orders(id,created_at,request_id,customer_id,product_name,
                category,quantity,unit_price,region,source_at,topic,instance)
                VALUES(:id,:now,:request_id,:customer_id,:product_name,:category,:quantity,
                :unit_price,:region,:timestamp,:topic,:instance)"""),
                dict(**values,id=oid,now=now,topic="orders."+order.category,instance=instance))
        else:
            receipt = rows(conn,"SELECT * FROM receipts WHERE request_id=:req",req=order.request_id)[0]
            if receipt["fingerprint"]!=signature:
                raise HTTPException(409,"Request ID already used for different data")
            oid = receipt["id"]
    published = publish_pending(oid)
    invalidate(oid)
    response.status_code = (201 if inserted else 200) if published else 202
    log.info(json.dumps(dict(order_id=str(oid),request_id=order.request_id,instance=instance,published=published)))
    return dict(id=oid,published=published,duplicate=not inserted)

@app.get("/orders")
def list_orders(page: int=Query(1,ge=1), size: int=Query(15,ge=1,le=100),
                category: Category|None=None,status: Status|None=None):
    params = {k:v for k,v in dict(category=category,status=status).items() if v}
    where = " WHERE "+" AND ".join(k+"=:"+k for k in params) if params else ""
    with engine.connect() as conn:
        data = rows(conn,"SELECT * FROM orders"+where+" ORDER BY created_at DESC,id LIMIT :lim OFFSET :off",
                    **params,lim=size+1,off=(page-1)*size)
    return dict(items=data[:size],has_next=len(data)>size)

@app.get("/orders/{oid}")
def detail(oid: UUID,response: Response, fresh: bool=False):
    def read():
        with engine.connect() as conn:
            return jsonable_encoder(locate(conn,oid))
    value,state = cached("order:"+str(oid),5,read,fresh)
    response.headers["X-Cache"] = state
    if value is None:
        raise HTTPException(404,"Unknown order")
    return value

@app.get("/stats")
def stats(response: Response):
    def summary():
        with engine.connect() as conn:
            data = {}
            for field in ("status","category","instance"):
                data[field]=dict((x["name"],x["n"]) for x in rows(conn,
                    f"SELECT {field} AS name,count(*) n FROM orders GROUP BY {field}"))
            data["rates"]=rows(conn,"""SELECT count(*) FILTER(WHERE created_at>=now()-interval '10s')/10.0 incoming,
                count(*) FILTER(WHERE processed_at>=now()-interval '10s')/10.0 processed FROM orders""")[0]
            data["partitions"]=rows(conn,"""SELECT c.relname name,pg_get_expr(c.relpartbound,c.oid) bounds,
                coalesce(t.n,0) n FROM pg_inherits i JOIN pg_class c ON c.oid=i.inhrelid
                LEFT JOIN (SELECT tableoid,count(*) n FROM orders GROUP BY tableoid) t ON t.tableoid=c.oid
                WHERE i.inhparent='orders'::regclass ORDER BY name""")
        return jsonable_encoder(data)
    value,state=cached("stats",2,summary)
    response.headers["X-Cache"]=state
    value["cache"]=best(r.hgetall,"cache")
    value["http"]=best(r.hgetall,"api:requests")
    return value

@app.get("/kafka/stats")
def kafka_stats():
    with engine.connect() as conn:
        activity=rows(conn,"""SELECT topic,partition,count(*) events,max(kafka_offset) last_offset
              FROM analytics GROUP BY topic,partition ORDER BY topic,partition""")
        workers=rows(conn,"""SELECT topic,partition,consumer_id,count(*) n FROM orders
              WHERE processed_at IS NOT NULL GROUP BY topic,partition,consumer_id""")
<<<<<<< HEAD
    return dict(topics=TOPICS,analytics=activity,workers=workers,**snapshot())
=======
<<<<<<< HEAD
    return dict(topics=TOPICS,analytics=activity,workers=workers,**snapshot())
=======
<<<<<<< HEAD
    return dict(topics=TOPICS,analytics=activity,workers=workers,**snapshot())
=======
    return dict(topics=TOPICS,analytics=activity,workers=workers,lag=snapshot())
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

@app.get("/generator/status")
def generator_status():
    state=controls()
<<<<<<< HEAD
    return {**state,"max_rate":int(os.getenv("MAX_RATE","500")),"metrics":r.hgetall("generator:metrics"),"online":bool(r.exists("generator:heartbeat")),
=======
<<<<<<< HEAD
    return {**state,"max_rate":int(os.getenv("MAX_RATE","500")),"metrics":r.hgetall("generator:metrics"),"online":bool(r.exists("generator:heartbeat")),
=======
<<<<<<< HEAD
    return {**state,"max_rate":int(os.getenv("MAX_RATE","500")),"metrics":r.hgetall("generator:metrics"),"online":bool(r.exists("generator:heartbeat")),
=======
    return {**state,"metrics":r.hgetall("generator:metrics"),"online":bool(r.exists("generator:heartbeat")),
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
            "allowed":os.getenv("GEN_ENABLED","1")=="1"}

def require_generation():
    if os.getenv("GEN_ENABLED","1")!="1":
        raise HTTPException(403,"Generator disabled by deployment")

@app.post("/generator/start",dependencies=[Depends(admin)])
def start_generator():
    require_generation()
    r.hset("generator:control",mapping={"running":1,"started":time.time()})
    return generator_status()

@app.post("/generator/stop",dependencies=[Depends(admin)])
def stop_generator():
    r.hset("generator:control","running","0")
    return generator_status()

@app.post("/generator/config",dependencies=[Depends(admin)])
def configure_generator(config: Config):
    require_generation()
    r.hset("generator:control",mapping={"config":config.model_dump_json(),"started":time.time()})
    return generator_status()
