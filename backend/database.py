import os
from sqlalchemy import create_engine, text

url = os.environ["DATABASE_URL"].replace("postgres://", "postgresql://", 1)
engine = create_engine(url.replace("postgresql://", "postgresql+psycopg://", 1),
                       pool_size=5, max_overflow=5, pool_pre_ping=True,
                       connect_args={"options": "-c timezone=UTC", "connect_timeout": 5})

def rows(conn, sql, **params):
    return [dict(r) for r in conn.execute(text(sql), params).mappings()]

def locate(conn, order_id, lock=False):
    return next(iter(rows(conn, """SELECT o.* FROM receipts r JOIN orders o
        ON (o.created_at,o.id)=(r.created_at,r.id) WHERE r.id=:id"""
        + (" FOR UPDATE OF o" if lock else ""), id=order_id)), None)

def update_order(conn, row, clause, **params):
    conn.execute(text("UPDATE orders SET " + clause + " WHERE id=:id AND created_at=:created"),
                 dict(id=row["id"], created=row["created_at"], **params))

