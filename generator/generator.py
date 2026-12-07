import asyncio
import os
import random
import signal
import time
from datetime import datetime, timezone
from uuid import uuid4
import httpx
from faker import Faker
from redis.exceptions import RedisError
from backend.redis_client import controls, r

fake=Faker("en_IN")
catalog={
 "electronics":[("USB-C charger",1299),("Wireless keyboard",2499),("Laptop",45999)],
 "clothing":[("Cotton shirt",899),("Denim jacket",2199),("Linen trousers",1499)],
 "grocery":[("Basmati rice 1 kg",139),("Tea 250 g",165),("Milk 1 L",62)]}
customers=[f"CUST-{1000+i}" for i in range(64)]
regions=[fake.city() for _ in range(10)]

def make_order(weights):
    category=random.choices(list(catalog),weights=weights)[0]
    product,price=random.choice(catalog[category])
    return dict(request_id=str(uuid4()),customer_id=random.choice(customers),product_name=product,
                category=category,quantity=random.randint(1,4),unit_price=price,
                region=random.choice(regions),timestamp=datetime.now(timezone.utc).isoformat())

async def main():
    stop=asyncio.Event()
    loop=asyncio.get_running_loop()
    for sig in (signal.SIGTERM,signal.SIGINT):
        loop.add_signal_handler(sig,stop.set)
    counts=dict(generated=0,attempts=0,success=0,failed=0)
    tasks=set()
    limit=int(os.getenv("GEN_CONCURRENCY","16"))
    target=os.getenv("INGEST_URL","http://nginx:8080/orders")
    headers={"X-Admin-Key":os.environ["ADMIN_KEY"]} if os.getenv("REQUIRE_ADMIN_INGEST")=="1" else {}
    async with httpx.AsyncClient(timeout=10,headers=headers,trust_env=False) as client:
        async def send(payload):
            counts["generated"]+=1
            for attempt in range(3):
                counts["attempts"]+=1
                try:
                    resp=await client.post(target,json=payload,headers={"X-Request-Id":payload["request_id"]})
                    if resp.is_success:
                        counts["success"]+=1
                        return
                    if resp.status_code==507:
                        try:
                            await asyncio.to_thread(r.hset,"generator:control","running","0")
                        except RedisError:
                            pass
                        break
                    if resp.status_code not in (429,502,503,504):
                        break
                except httpx.RequestError:
                    pass
                await asyncio.sleep(0.2*(attempt+1))
            counts["failed"]+=1
        last_tick=last_report=loop.time()
        last_total=0
        credit=0.0
        state=None
        refresh=0
        while not stop.is_set():
            now=loop.time()
            if now>=refresh:
                refresh=now+0.25
                try:
                    await asyncio.to_thread(r.hsetnx,"generator:control","started",str(time.time()))
                    state=await asyncio.to_thread(controls)
                    await asyncio.to_thread(r.setex,"generator:heartbeat",3,"1")
                    if now-last_report>=1:
                        speed=(counts["success"]-last_total)/(now-last_report)
                        await asyncio.to_thread(r.hset,"generator:metrics",mapping={**counts,"success_per_s":round(speed,2)})
                        last_report,last_total=now,counts["success"]
                except RedisError:
                    state=None
            if state and state["running"] and os.getenv("GEN_ENABLED","1")=="1":
                cfg=state["config"]
                elapsed=time.time()-state["started"]
                if cfg.duration and elapsed>=cfg.duration:
                    try:
                        # Stop only the run we observed; a newer start/config wins.
                        await asyncio.to_thread(r.eval,
                            "if redis.call('HGET',KEYS[1],'started')==ARGV[1] then return redis.call('HSET',KEYS[1],'running','0') end",
                            1,"generator:control",str(state["started"]))
                    except RedisError:
                        pass
                    state=None
                else:
                    rate=cfg.spike_rate if elapsed<cfg.spike_seconds else cfg.rate
                    credit=min(limit,credit+(now-last_tick)*rate)
                    for _ in range(min(int(credit),limit-len(tasks))):
                        task=asyncio.create_task(send(make_order(cfg.weights)))
                        tasks.add(task)
                        task.add_done_callback(tasks.discard)
                        credit-=1
            else:
                credit=0
            last_tick=now
            await asyncio.sleep(0.01)
        await asyncio.gather(*tasks)
        try:
            await asyncio.to_thread(r.hset,"generator:metrics",mapping={**counts,"success_per_s":0})
            await asyncio.to_thread(r.delete,"generator:heartbeat")
        except RedisError:
            pass

if __name__=="__main__":
    asyncio.run(main())
