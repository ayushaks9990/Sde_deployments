"""One-process demo supervising four independent Kafka clients beside Uvicorn."""
import logging
import os
import subprocess
import sys
import threading
from pathlib import Path
from contextlib import asynccontextmanager
import uvicorn
from sqlalchemy import text
from backend.database import engine
from backend.main import app
<<<<<<< HEAD
from backend.web import dashboard_app
=======
<<<<<<< HEAD
from backend.web import dashboard_app
=======
<<<<<<< HEAD
from backend.web import dashboard_app
=======
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
from backend.kafka_producer import CATEGORIES, TOPICS
from consumers import order_consumer as worker
from consumers.analytics_consumer import observe

def supervise(topics,group,handler,stop):
    while not stop.is_set():
        try:
            worker.run(topics,group,handler)
        except Exception:
            logging.exception("Consumer %s restarting",group)
            stop.wait(3)

@asynccontextmanager
async def lifespan(app):
    with engine.begin() as conn:
        conn.execute(text("SELECT pg_advisory_xact_lock(48103)"))
        conn.connection.driver_connection.execute(Path("database/init.sql").read_text())
    stop=threading.Event()
    groups=[([f"orders.{c}"],f"{c}-processing-group",worker.process) for c in CATEGORIES]
    groups.append((TOPICS,"analytics-group",observe))
    threads=[threading.Thread(target=supervise,args=(*g,stop),daemon=True) for g in groups]
    for thread in threads:
        thread.start()
    gen=None
    if os.getenv("GEN_ENABLED")=="1":
<<<<<<< HEAD
        os.environ.setdefault("INGEST_URL", f"http://127.0.0.1:{os.getenv('PORT', '8000')}/orders")
=======
<<<<<<< HEAD
        os.environ.setdefault("INGEST_URL", f"http://127.0.0.1:{os.getenv('PORT', '8000')}/orders")
=======
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
        gen=subprocess.Popen([sys.executable,"-m","generator.generator"])
    try:
        yield
    finally:
        stop.set()
        worker.stopping=True
        if gen:
            gen.terminate()
            gen.wait(timeout=40)
        for thread in threads:
            thread.join(timeout=6)

if __name__=="__main__":
<<<<<<< HEAD
    web = dashboard_app(app, Path("dashboard"), lifespan)
    uvicorn.run(web,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
=======
<<<<<<< HEAD
    web = dashboard_app(app, Path("dashboard"), lifespan)
    uvicorn.run(web,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
=======
<<<<<<< HEAD
    web = dashboard_app(app, Path("dashboard"), lifespan)
    uvicorn.run(web,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
=======
    app.router.lifespan_context=lifespan
    uvicorn.run(app,host="0.0.0.0",port=int(os.getenv("PORT","8000")))
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

