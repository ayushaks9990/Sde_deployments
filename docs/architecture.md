# Follow one order

```mermaid
flowchart TD
  G[Async generator] --> N[NGINX]
  UI[React dashboard] --> N
  N --> A[FastAPI 1]
  N --> B[FastAPI 2]
  A & B --> D[(PostgreSQL)]
  A & B --> R[(Redis)]
  A & B --> K[Kafka category topics]
  K --> W[Category workers]
  W --> D
  W --> R
  W --> T[Kafka result topics]
  K & T --> M[Analytics group]
  M --> D
```

## Read the path in code

1. **generator/generator.py** uses Faker to seed region names, chooses a customer from a reusable pool, and samples the product catalog using category weights. An asyncio loop budgets requests against a monotonic clock, caps active HTTPX tasks and reuses one client. A completed task frees a slot. During slowdown it drops excess scheduling credit; observed throughput can fall below the target. The payload and its request ID are built once per logical order. Retry attempts share both. Redis controls refresh every quarter second. A Redis error suspends new schedules; in-flight requests may finish.
2. **nginx/nginx.conf** accepts requests on port 8080. The upstream block names api1 and api2. NGINX forwards the HTTP request and proxy headers and passes back X-Backend-Instance. Each API records its identifier in the order. The frontend uses a same-origin /api proxy, so the browser needs no service credentials or CORS configuration.
3. **backend/main.py** validates the body. FastAPI runs synchronous SQL, Redis and Kafka endpoints in a thread pool. SQLAlchemy reuses pooled psycopg connections. In one PostgreSQL transaction, ingest claims the request ID, checks the durable capacity counter, and inserts the order into its UTC month. A retry with the original payload returns the original order. A conflicting payload returns 409. An exhausted cap rolls back the receipt and returns 507. This simple counter serializes short admissions and can eventually limit peak throughput.
4. **backend/kafka_producer.py** locks the order row, checks its publication marker, serializes a JSON created event and uses the customer ID as the Kafka key. After broker delivery it records the partition and offset. A delivery failure records an error and returns published=false. The manual republisher retries these rows. The API calls Kafka after the first SQL transaction commits. This is a **dual write**: a crash after broker acknowledgement but before the SQL marker commits can produce a second Kafka record. Stable event IDs and idempotent consumers protect the lab's durable outcomes. A transactional outbox would record a pending event alongside the order and let a relay publish it continuously.
5. **consumers/order_consumer.py** subscribes to one topic in its group. It durably changes Pending to Processing, waits a configurable interval, then locks the row before writing one terminal outcome. A replay resumes Processing or reuses the saved terminal status. Once durable, the consumer invalidates Redis, emits the stable result event and commits the input offset. A crash after result publication can duplicate a result event. A delay can repeat after a crash; external side effects would need their own idempotency strategy. An infrastructure exception exits the local worker; Compose restarts it from the last committed offset.
6. **consumers/analytics_consumer.py** subscribes independently to all five topics. Its transaction inserts one row per event ID and commits before acknowledging Kafka. Repeated deliveries leave durable counts intact. A processing worker and an analytics worker can each read the original created event. **frontend/src/main.jsx** polls the API every 2.5 seconds and shows SQL status, unique observed Kafka events, offsets, historical processing workers and measured generator counters. Topic lag comes from broker offsets, cached for 10 seconds; a dash means unavailable or uncommitted.

Run `docker compose exec api1 python -m scripts.trace` to see the actual request ID, order ID, authoritative receipt month, ingress instance, Kafka input coordinates, consumer, outcome and observed result coordinates. Find the request ID in `docker compose logs nginx` and the UUID in the worker logs. Refresh the dashboard using its category and status filters. At high rates older orders move to subsequent pages.

## Kafka vocabulary in this project

| Topic | Key | Processing group | Additional reader |
|---|---|---|---|
| orders.electronics | customer_id | electronics-processing-group | analytics-group |
| orders.clothing | customer_id | clothing-processing-group | analytics-group |
| orders.grocery | customer_id | grocery-processing-group | analytics-group |
| orders.completed | order_id | analytics-group | — |
| orders.failed | order_id | analytics-group | — |

Each topic has three append-only partition logs. A broker stores those logs; the KRaft controller manages cluster metadata. A producer supplies key and value bytes. The partitioner maps the key to a partition; the broker assigns the next offset. Offsets are meaningful within one topic partition. A group coordinator assigns partitions to members, tracks membership and rebalances when members join or leave. The group's committed offset points to the next record to read. Lag is the log-end offset minus that committed position. A group can see a different lag on the same data.

The producer requests acknowledgements from all in-sync replicas and enables idempotence for transport retries. Local replication factor 1 means the single broker is the only replica. Production clusters commonly place replicas on multiple brokers and configure minimum in-sync replicas for stronger durability. Kafka retains local messages for roughly one day independent of whether any group read them; cleanup happens by log segment. Records expiring during a long outage may prevent catch-up. Keep an eye on local disk use; the SQL admission cap limits distinct orders and Kafka retention manages broker data separately.

## PostgreSQL partitioning and indexes

**Range** divides one logical table by a bounded value, here UTC receipt month. One row physically lives in one child. The primary key (created_at,id) includes the partition column. The unpartitioned receipts table enforces global uniqueness for request IDs and order UUIDs and supplies the receipt time for a targeted order lookup. That is why detail queries can locate a month even when the client has only a UUID.

**Hash** distributes customer IDs using a hash remainder. Open psql with `docker compose exec postgres psql -U lab -d lab`, then run the following examples. The hash demo table is isolated from ingestion. The list demo uses temporary tables for the current session.

```sql
INSERT INTO customers_demo VALUES ('CUST-1001'),('CUST-1002') ON CONFLICT DO NOTHING;
SELECT customer_id,tableoid::regclass FROM customers_demo;
CREATE TEMP TABLE routes_demo(category text) PARTITION BY LIST(category);
CREATE TEMP TABLE tech PARTITION OF routes_demo FOR VALUES IN ('electronics');
CREATE TEMP TABLE other_goods PARTITION OF routes_demo FOR VALUES IN ('clothing','grocery');
INSERT INTO routes_demo VALUES ('electronics'),('grocery');
SELECT category,tableoid::regclass FROM routes_demo;
```

**List** assigns specific values to named children. **Pruning** removes children whose bounds exclude the predicate. An **index** helps locate matching rows inside a remaining table or partition. A sequential scan may cost less for a small table or a wide scan. Use the benchmark to inspect the actual plan. Partitioning here leaves all children on one PostgreSQL server. **Sharding** distributes ownership across database servers. Kafka partitions divide ordered event logs for parallel readers; PostgreSQL partitions divide stored rows for placement, maintenance and query planning.

## Redis and NGINX

**Redis.** String keys cache JSON orders for five seconds and stats for two seconds. A hit bypasses the SQL read. A miss reads SQL then sets a TTL. Workers delete order and stats keys when statuses change. A concurrent fill or missed invalidation may briefly serve an older value until TTL expiry; fresh=true reads SQL directly. Hashes store generator controls and process counters. A single Lua command combines INCR and expiry so a crashed client cannot leave an immortal rate-limit key. Both APIs see the same one-second fixed window. It permits boundary bursts. Locally, Redis failure bypasses caching and rate limiting; the public configuration requires the limiter. Temporary Redis counters may reset, and health-check requests count toward instance totals. Inspect `docker compose exec redis redis-cli HGETALL cache` or TTL on a recently read order key.

**NGINX.** A reverse proxy accepts the client connection and opens an upstream connection. Round-robin rotates among healthy upstreams. Least-connections favors the server handling fewer active requests, useful when response times vary. Connection and read timeouts bound different phases. Forwarded headers preserve client and protocol context for trusted proxies. A connection error counts toward passive failure detection. A GET can retry another upstream; the configuration leaves NGINX's non-idempotent retry opt-in disabled. The HTTP client owns logical POST retries and their request IDs. Horizontal scaling adds replicas sharing SQL, Redis and Kafka. Vertical scaling adds CPU or memory to a single replica.

## Interview prompts and failure checks

| Technology | Interview question | Answer to demonstrate |
|---|---|---|
| Python, Faker, HTTPX | Why reuse the client and bound asynchronous tasks? | Connection pooling limits handshake work; a task cap bounds outstanding I/O. Compare attempts, successes and observed rates during a spike. |
| FastAPI, Pydantic | What happens when a price or category is invalid? | The request schema rejects it before a receipt or event exists. Try an unknown category in /docs and inspect the 422 response. |
| SQLAlchemy, PostgreSQL | Why put the receipt, capacity update and order in one transaction? | They commit or roll back together. Repeat a request in the smoke test and inspect the single row. A database outage produces a 503. |
| Kafka | Why can a record be processed again after success? | SQL commit, Kafka result publication and offset commit occur separately. A retry can emit a duplicate result with the same event ID. Inspect the offset and durable analytics key. |
| Redis | Which state survives a cache flush? | PostgreSQL retains orders and analytics; Redis controls and counters depend on its own persistence. Stop Redis briefly to observe paused scheduling and SQL reads. Restart with docker compose start redis. |
| NGINX | How can one replica disappear without losing the session? | API instances hold no client session. Stop api1 in experiment 12 and inspect response headers and SQL instance IDs. |
| React, Vite | Why might the screen lag behind a SQL change? | Vite builds static browser assets; React polls snapshots. Poll interval and cache TTL affect freshness. Failed requests display errors; the next poll retries. |
| Docker, Compose | How does the same consumer code scale independently? | Each service passes a different topic/group to the same image. Compose adds containers with separate Kafka memberships. Inspect service logs and group assignments. |
| Render | What happens to background processing when a free demo sleeps? | In-process workers stop with the web instance. Managed Kafka can retain records for later catch-up, subject to its retention setting. Check broker lag after waking the API. |

