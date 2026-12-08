"""Session-local tables disappear on disconnect. Safe alongside live traffic."""
import argparse
from backend.database import engine
p=argparse.ArgumentParser()
p.add_argument("--rows",type=int,choices=(10000,100000,1000000),default=10000)
n=p.parse_args().rows
with engine.begin() as conn:
    sql=conn.exec_driver_sql
    sql("CREATE TEMP TABLE bench_range(id int,created date,price int) PARTITION BY RANGE(created)")
    sql("CREATE TEMP TABLE bench_plain(id int,created date,price int)")
    for month in range(1,13):
        start=f"2025-{month:02}-01"
        end=f"2025-{month+1:02}-01" if month<12 else "2026-01-01"
        sql(f"CREATE TEMP TABLE bench_{month} PARTITION OF bench_range FOR VALUES FROM ('{start}') TO ('{end}')")
    sql(f"INSERT INTO bench_range SELECT g,date '2025-01-01'+mod(g,365),100+mod(g,2000) FROM generate_series(1,{n}) g")
    sql("INSERT INTO bench_plain SELECT * FROM bench_range ORDER BY id")
    for table in ("bench_range","bench_plain"):
        sql(f"CREATE INDEX ON {table}(created)")
        sql(f"ANALYZE {table}")
    for run in range(2):
        for table in (("bench_range","bench_plain") if run==0 else ("bench_plain","bench_range")):
            print(f"Pass {run+1}: {table}, {n} rows")
            query=f"SELECT sum(price) FROM {table} WHERE created >= '2025-03-10' AND created < '2025-03-12'"
            print("Result:",sql(query).scalar_one())
            for line, in sql("EXPLAIN (ANALYZE,BUFFERS) "+query):
                print(line)

