# OrderFlow Lite

Watch a synthetic order move from an HTTP request to a database row, a keyed Kafka record and a completed order. Start with the automatic generator at 5 orders/s. The local database accepts at most 20,000 distinct orders (about 67 minutes at the default rate).

<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
## Render dashboard

Both the API web service and the monitor web service serve the React dashboard at their public root. The original API endpoints, /docs and /health remain available on the API service. The monitor sends /api requests through NGINX. For this deployment its upstream is https://orderflow-api-efyq.onrender.com. The dashboard discovers the available Kafka partitions from the broker.

<<<<<<< HEAD
For the existing GitHub repository and Render Blueprint, follow START-HERE.md in the release ZIP. The complete source is included. Store your current Aiven credentials and ADMIN_KEY in Render. After Render deploys the new commit to both web services, run the read-only check with their actual public URLs:
=======
<<<<<<< HEAD
For the existing GitHub repository and Render Blueprint, follow START-HERE.md in the release ZIP. The complete source is included. Store your current Aiven credentials and ADMIN_KEY in Render. After Render deploys the new commit to both web services, run the read-only check with their actual public URLs:
=======
The release archive includes an upgrade patch for the existing main branch. Apply the patch from your repository root, commit and push. Keep existing Aiven credentials and the generated ADMIN_KEY in Render. After Render deploys the new commit to both web services, run the read-only check with their actual public URLs:
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

    python -m scripts.verify_render https://orderflow-api-efyq.onrender.com https://YOUR-MONITOR.onrender.com

See docs/render.md for setup and generator controls.

<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
=======
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
## First run

Install Docker Desktop with Linux containers (Windows/macOS), or Docker Engine with the Compose v2 plugin (Linux). Start Docker, extract the ZIP, and open a terminal inside the folder containing docker-compose.yml. Internet access is needed for the first build. A multi-core machine with about 4 GB available to Docker is a reasonable starting point.

```sh
docker compose config --quiet
docker compose up --build -d
docker compose ps -a
```

Open **http://localhost:3000** for the dashboard, **http://localhost:8081** for Kafka UI, and **http://localhost:8080/docs** for the API. Wait for the first image build, Kafka readiness and consumer assignment. The topics and admin-key jobs should exit with code 0. The generator starts on its own.

```sh
docker compose exec api1 cat /run/orderflow/key
```

Paste the printed key into the dashboard to pause, resume or apply settings. The browser keeps it in page memory. To run a short session, apply a duration of 60 seconds. Duration 0 means continuous. Apply resets the session timer. The initial spike runs for the configured number of seconds after Apply or Start. Stop allows already submitted orders to finish. Actual success/s counts HTTP acceptances, including a 202 awaiting Kafka publication.

## Verify the system on your machine

```sh
docker compose exec api1 python -m unittest scripts.test_contracts scripts.test_delivery
docker compose exec api1 python -m scripts.smoke
docker compose exec api1 python -m scripts.trace
docker compose exec api1 python -m scripts.seed_database --rows 10000
docker compose exec api1 python -m scripts.load_test
```

The smoke test inserts three orders via NGINX, repeats each request, rejects a conflicting replay, and checks each SQL partition, Kafka category, terminal status and both analytics observations. Run it with all services up, storage available and moderate traffic. Trace prints a real completed order, including its consumer and offset. Open its ID at /orders/{id} in Swagger. The benchmark scripts print measurements from your own running services. See PROGRESS.md for exactly what was executed before delivery.

## Explore the code

| Start here | Follow this function or file | Question to answer |
|---|---|---|
| Automatic traffic | generator/generator.py · make_order and send | Why does every retry carry the same request ID? |
| HTTP routing | nginx/nginx.conf · upstream backend | Which instance receives the next request? |
| Admission | backend/main.py · ingest | Which writes commit together? |
| Database layout | database/init.sql · receipts, orders, ensure_month | Why can a request ID be globally unique across months? |
| Kafka production | backend/kafka_producer.py · publish_pending and publish | What does the producer know after the broker acknowledges? |
| Kafka processing | consumers/order_consumer.py · run and process | Why commit the offset last? |
| Independent analytics | consumers/analytics_consumer.py · observe | Why can two groups read one record? |
| Cache and controls | backend/redis_client.py · cached, controls and LIMIT | Which data can we rebuild from SQL? |
| Dashboard | frontend/src/main.jsx · poll and control | What is measured, and over what interval? |

<<<<<<< HEAD
Read [the architecture](docs/architecture.md), follow [the fifteen experiments](docs/learning.md), then use [the Render deployment guide](docs/render.md). Python direct dependencies are pinned in requirements.txt, frontend versions in frontend/package.json, and infrastructure versions in docker-compose.yml. Both Docker images install the frontend dependencies from frontend/package-lock.json using npm ci.
=======
<<<<<<< HEAD
Read [the architecture](docs/architecture.md), follow [the fifteen experiments](docs/learning.md), then use [the Render deployment guide](docs/render.md). Python direct dependencies are pinned in requirements.txt, frontend versions in frontend/package.json, and infrastructure versions in docker-compose.yml. Both Docker images install the frontend dependencies from frontend/package-lock.json using npm ci.
=======
<<<<<<< HEAD
Read [the architecture](docs/architecture.md), follow [the fifteen experiments](docs/learning.md), then use [the Render deployment guide](docs/render.md). Python direct dependencies are pinned in requirements.txt, frontend versions in frontend/package.json, and infrastructure versions in docker-compose.yml. Both Docker images install the frontend dependencies from frontend/package-lock.json using npm ci.
=======
Read [the architecture](docs/architecture.md), follow [the fifteen experiments](docs/learning.md), then use [the Render deployment guide](docs/render.md). Python direct dependencies are pinned in requirements.txt, frontend versions in frontend/package.json, and infrastructure versions in docker-compose.yml. The frontend image resolves transitive npm dependencies at build time.
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

## Operate the lab

```sh
docker compose logs --tail=50 api1 api2 order-generator electronics-consumer
docker compose logs -f analytics-consumer
docker compose restart order-generator
docker compose ps -a
docker network inspect orderflow-lite_default
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list
docker compose exec postgres psql -U lab -d lab -c "\\d+ orders"
docker compose exec redis redis-cli --scan
docker compose stop
docker compose start
docker compose down
```

Named volumes retain data across down/up. The local SQL credentials are for this loopback lab. Docker service DNS carries internal traffic; only the three browser-facing ports are published on loopback. The .env.example file lists optional overrides. Copy it to .env, edit values and run docker compose up -d to recreate affected services. One generator per deployment is supported.

**Lighter mode.** Start the flow without React, Kafka UI or analytics using `docker compose up --build -d order-generator electronics-consumer clothing-consumer grocery-consumer`. Use /docs and logs. Start the omitted services with `docker compose up -d --build frontend analytics-consumer kafka-ui`. The analytics consumer can catch up within topic retention.

**Diagnose a quiet dashboard.** Check /health, docker compose ps -a and logs. Check generator online/paused, storage cap, pending publish errors, and group lag. A failed broker returns published=false (HTTP 202) for a saved order. After broker recovery run `docker compose exec api1 python -m scripts.republish`. If the cap is reached, stop generation or raise MAX_ORDERS deliberately, recreate the APIs, then resume. To create next month's partition early, execute `SELECT ensure_month((current_date + interval '1 month')::date);` in psql. Current and next months are initialized automatically; insertion can create a missing receipt month.

**Change load balancing.** Copy nginx/least-connections.conf over nginx/nginx.conf and recreate nginx with `docker compose up -d --force-recreate nginx`. Reload/recreate the proxy after replacing an API container if its private IP changes.

