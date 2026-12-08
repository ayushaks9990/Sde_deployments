import json
import os
from redis import Redis, RedisError
from .schemas import Config

r = Redis.from_url(os.environ["REDIS_URL"], decode_responses=True,
                   socket_connect_timeout=0.5, socket_timeout=1)
def best(fn, *args):
    try:
        return fn(*args)
    except RedisError:
        return None

def invalidate(order_id):
    best(r.delete, f"order:{order_id}", "stats")

def defaults():
    return Config(rate=int(os.getenv("GEN_RATE","5")), duration=int(os.getenv("GEN_DURATION","0")),
                  weights=json.loads(os.getenv("GEN_WEIGHTS","[34,33,33]")))

def controls():
    raw = r.hgetall("generator:control")
    return dict(config=Config.model_validate_json(raw.get("config",defaults().model_dump_json())),
                running=raw.get("running",os.getenv("AUTO_START","1"))=="1",
                started=float(raw.get("started",0)))

LIMIT = """local n=redis.call('INCR',KEYS[1])
if n==1 then redis.call('EXPIRE',KEYS[1],1) end
return n"""

def cached(key, ttl, fetch, bypass=False):
    if bypass:
        return fetch(), "BYPASS"
    val = best(r.get,key)
    if val is not None:
        best(r.hincrby,"cache","hit",1)
        return json.loads(val), "HIT"
    best(r.hincrby,"cache","miss",1)
    value = fetch()
    if value is not None:
        best(r.setex,key,ttl,json.dumps(value,default=str))
    return value, "MISS"