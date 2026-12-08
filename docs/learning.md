# A 12-day learning path

Spend days 1–2 tracing HTTP and reading the schema, days 3–5 on Kafka routing and offsets, days 6–7 on consumer scaling and recovery, days 8–9 on Redis and NGINX, day 10 on partition benchmarks, day 11 on failure experiments, and day 12 on the cloud configuration. Start each lab from a healthy Compose stack unless a step says otherwise. The dashboard is at localhost:3000 and Kafka UI is at localhost:8081.

## Fifteen experiments

### 1 · Follow one real order
Run `docker compose exec api1 python -m scripts.trace`. Compare the output with the dashboard and the API's GET /orders/{id}. The request ID identifies the generator's logical request; the order UUID links SQL and both Kafka events. The backend assignment, monthly table, category topic, offset and final worker all come from stored observations. Search for the UUID in API and worker logs. Teams use these identifiers to investigate delayed work. The trace shows a completed path; HTTP success alone includes queued orders.

### 2 · Measure HTTP distribution
Run `docker compose exec api1 python -c "import httpx; print([httpx.get('http://nginx:8080/instance').json() for _ in range(10)])"`. Compare generator order counts by instance with total HTTP counters. NGINX selects the next healthy upstream per request; dashboard polling and health checks interleave with your requests, so your sample may not alternate perfectly. Companies spread stateless requests across replicas. Request totals reset with Redis state.

### 3 · Find the physical month
Run `docker compose exec postgres psql -U lab -d lab -c "SELECT tableoid::regclass,count(*) FROM orders GROUP BY 1"`. Compare physical names with bounds on the dashboard. PostgreSQL routes by the UTC server receipt timestamp; a delayed client timestamp stays in source_at. Time-series teams use partitions for bounded scans and retention. The default generator produces current traffic; experiment 14 supplies historical dates.

### 4 · Follow category routing
Run `docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --describe --topic orders.electronics`. In Kafka UI, open Messages on each category topic. Compare the JSON category with the topic suffix. Separate streams let teams subscribe to a product line. A cross-category report must read multiple topics.

### 5 · Follow one customer key
Open the shell with `docker compose exec kafka bash`, then run `/opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server kafka:9092 --topic orders.electronics --from-beginning --max-messages 100 --property print.key=true --property print.partition=true`. Find a repeated CUST key and compare partitions. Kafka's producer hashes serialized key bytes across partitions. This groups a customer's records for one category; ordering follows broker append order within that partition. Different topics and concurrent HTTP requests have independent order. Changing partition count can remap keys.

### 6 · Divide three partitions
Run each line and inspect electronics-processing-group members and assignments in Kafka UI after each rebalance.

```sh
docker compose up -d --scale electronics-consumer=1 electronics-consumer
docker compose up -d --scale electronics-consumer=2 electronics-consumer
docker compose up -d --scale electronics-consumer=3 electronics-consumer
```

Look for assignment sizes 3, then 2+1, then 1+1+1. The group coordinator reassigns partitions when membership changes. Companies scale whichever product stream has a backlog. Partition ownership alone does not guarantee a throughput increase if another component is saturated.

### 7 · Add a fourth worker
Run `docker compose up -d --scale electronics-consumer=4 electronics-consumer`. Inspect group membership in Kafka UI or run the CLI below. One member receives zero partitions because a group grants each partition to one member at a time. A different group, analytics-group, still reads every category. Extra replicas beyond the partition count help as standby capacity but add rebalance overhead.

```sh
docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --group electronics-processing-group --describe --members --verbose
```

### 8 · Create a backlog
Run `docker compose stop electronics-consumer`. Leave generation active. Inspect the dashboard lag or use `docker compose exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --describe --group electronics-processing-group`. For a previously active group its committed offset stays still while the log end grows. Companies can absorb bursts until retention or storage runs out. A group with no committed offset can show an unknown lag.

### 9 · Drain the backlog
Run `docker compose up -d --scale electronics-consumer=2 electronics-consumer`. Watch Pending fall and committed offsets advance. A restarted group resumes its durable position while the independent analytics group retains its own position. This supports worker maintenance. After one day's local retention old unread messages may be gone.

### 10 · Separate requested and achieved rate
Run `docker compose exec api1 cat /run/orderflow/key`, enter the key and apply 50 orders/s for 30 seconds. Compare generated logical orders, HTTP attempts, successful requests/s, SQL incoming/s and terminal updates/s. Retries, concurrency, broker acknowledgements and DB transactions can constrain throughput. Capacity testing measures the slowest stage. Generator counters describe the current generator process; SQL rates use a 10-second window.

### 11 · Create an electronics hotspot
Run `docker compose up -d --scale electronics-consumer=1 electronics-consumer`. Apply category weights 80/10/10, 50/s and a 30-second duration; click Start. Watch per-topic lag and add electronics workers with experiment 6. Companies isolate a busy stream this way. Percentages are random sampling weights; a hot individual key still binds to one partition. To simulate an initial burst, set a spike of 100/s for 5 seconds.

### 12 · Lose one API
Run `docker compose stop api1`; observe new orders and repeat experiment 2. Then run `docker compose start api1`. A connection failure can temporarily mark a backend unavailable; NGINX tries eligible upstreams on configured failures. Some requests may fail during detection. The generator retries transient responses with the same request ID. Companies use replicas to survive instance loss. One local NGINX remains a single failure point.

### 13 · Measure cache-aside reads
Run `docker compose exec api1 python -m scripts.load_test`. It alternates direct database reads with cached reads of the same completed order, prints measured medians, and reports hits separately from misses. Inspect X-Cache in Swagger or a browser network panel. Shared Redis saves repeated database work across APIs. Small local queries can be as fast as a network cache lookup; TTL and concurrent updates allow brief staleness.

### 14 · Compare physical query plans
Run `docker compose exec api1 python -m scripts.seed_database --rows 10000`. Repeat at 100000 or 1000000 if resources permit. Compare returned sums, relation names, buffers and measured execution times over two passes. The benchmark uses identical dates, predicates, indexes and rows across twelve months. The planner can remove irrelevant partitions before scanning. Teams use this for large time ranges. Memory residency, row layout, selectivity and planning overhead influence results; record the actual output before drawing conclusions.

### 15 · Force a business failure
Set FAILURE_RATE=1 in .env, then run `docker compose up -d --force-recreate electronics-consumer`. Generate electronics orders; inspect the Failed status, orders.failed key (order UUID), and analytics event. Restore FAILURE_RATE=0.02 and recreate that service. A business rejection is a durable terminal result. An unavailable database or broker instead leaves the input offset uncommitted for retry. This lab models a rejection; it does not connect to a payment or inventory system.

