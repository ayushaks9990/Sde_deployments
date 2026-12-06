"""Compare identical HTTP reads on an already finished order."""
import statistics
import time
import httpx
with httpx.Client(trust_env=False,base_url="http://nginx:8080",timeout=10) as client:
    items=client.get("/orders",params={"status":"Completed","size":1}).raise_for_status().json()["items"]
    if not items:
        raise SystemExit("Wait for one completed order, then rerun.")
    path="/orders/"+items[0]["id"]
    client.get(path).raise_for_status()
    samples={"HIT":[],"BYPASS":[],"MISS":[]}
    for _ in range(25):
        for fresh in (False,True):
            start=time.perf_counter()
            res=client.get(path,params={"fresh":fresh}).raise_for_status()
            samples[res.headers["x-cache"]].append(1000*(time.perf_counter()-start))
    for label,times in samples.items():
        if times:
            print(label,len(times),"samples, median ms",round(statistics.median(times),3))

