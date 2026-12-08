# Render classroom deployment

<<<<<<< HEAD
The Blueprint describes two Docker web services in Oregon, a free PostgreSQL database and free Key Value. Supply a separate managed Kafka cluster. The dashboard's NGINX proxies /api to one public HTTPS backend. In this small cloud configuration Uvicorn shares its process with four Kafka consumer threads (each owns its own client and group). A generator subprocess waits for an authenticated Start command. Use Compose for independent scaling and two-backend balancing.
=======
<<<<<<< HEAD
The Blueprint describes two Docker web services in Oregon, a free PostgreSQL database and free Key Value. Supply a separate managed Kafka cluster. The dashboard's NGINX proxies /api to one public HTTPS backend. In this small cloud configuration Uvicorn shares its process with four Kafka consumer threads (each owns its own client and group). A generator subprocess waits for an authenticated Start command. Use Compose for independent scaling and two-backend balancing.
=======
The Blueprint describes two Docker web services in Oregon, a free PostgreSQL database and free Key Value. Supply a separate managed Kafka cluster. The dashboard's NGINX proxies /api to one public HTTPS backend. In this small cloud configuration Uvicorn shares its process with four Kafka consumer threads (each owns its own client and group). A generator subprocess starts only with explicit opt-in. Use Compose for independent scaling and two-backend balancing.
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

## Before creating services

Render lists free web, Postgres and Key Value instances. Free web instances sleep after 15 minutes without inbound traffic and share 750 active instance hours per workspace per month. Two constantly active web services can exhaust this allowance. A free database expires after 30 days and free Key Value can lose its data on restart. Its generator defaults here are paused. Workers stop while the web instance sleeps. Free web services can send private-network requests but cannot receive them. The frontend therefore uses the API's public HTTPS URL. Separate always-on background workers and multiple paid service instances incur compute charges. Managed Kafka has separate limits and pricing. Review the live estimate before applying. No cloud resources are created by downloading this project.

Official references: [Free instances](https://render.com/docs/free), [pricing](https://render.com/pricing), [private networking](https://render.com/docs/private-network), [Blueprint fields](https://render.com/docs/blueprint-spec).

## Deploy

1. Push the extracted folder contents to a repository you control with render.yaml at its root. Keep .env private.
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
2. In your managed Kafka console create orders.electronics, orders.clothing, orders.grocery, orders.completed and orders.failed. Use **two partitions on Aiven Free** or three on a compatible plan and use the provider's replication policy. Grant the service identity producer, consumer, group and describe permissions including idempotent writes if required. Allow outbound connections from your Render region. Use the SASL port and mechanism from the Aiven connection panel. The Blueprint uses SASL_SSL with PLAIN. If the service uses the Aiven project CA, open the API service in Render, add a secret file named ca.pem containing the full CA certificate from Aiven, set KAFKA_CA_FILE=/etc/secrets/ca.pem, and redeploy the API. Leave TLS verification enabled.
3. For the existing sde Blueprint, push to its linked main branch and sync it. For a fresh deployment, select New Blueprint, select your repo and review every plan and cost before applying. Enter bootstrap hosts (host:port without a URL scheme), Kafka username and password. The Blueprint sets API_ORIGIN to the known deployed backend https://orderflow-api-efyq.onrender.com; update this value in render.yaml for another account. If Render assigns a different name, update API_ORIGIN on the frontend and redeploy. Both Docker builds use the repository root.
4. Open / on either web service to load React. The backend image includes the Vite build and serves its assets directly. Both origins expose /api/health. The API also preserves /health, /docs and the original endpoints. The API bootstrap creates the schema idempotently. Health checks SQL availability. Check Kafka connectivity separately via worker logs and the Kafka table. Kafka UI is local-only. Both frontend and backend have public URLs. All normal cloud writes require X-Admin-Key, and reads expose synthetic orders publicly.
5. Open the monitor URL. Copy ADMIN_KEY from the API service environment into the dashboard. Set 1 order per second, duration 5 seconds and spike duration 0. Click **Apply settings**, then **start**. A fresh deployment begins paused. Within a few polling intervals, look for new rows, a terminal status, a consumer name and a Kafka partition. A small fraction of synthetic orders intentionally finish as Failed. Stop ends generation early. The generator submits requests to the local API port inside the Render service. Leave INGEST_URL unset to use that default. The free classroom configuration caps the database at 300 distinct orders. Set GEN_ENABLED=0 and redeploy to disable the controls entirely.
<<<<<<< HEAD
=======
=======
<<<<<<< HEAD
2. In your managed Kafka console create orders.electronics, orders.clothing, orders.grocery, orders.completed and orders.failed. Use **two partitions on Aiven Free** or three on a compatible plan and use the provider's replication policy. Grant the service identity producer, consumer, group and describe permissions including idempotent writes if required. Allow outbound connections from your Render region. The example expects SASL_SSL/PLAIN with publicly trusted TLS. Adjust KAFKA_MECHANISM for your provider.
3. Select **New Blueprint** in Render, select your repo and review every plan and cost before applying. Enter bootstrap hosts (host:port without a URL scheme), Kafka username and password. The Blueprint sets API_ORIGIN to the known deployed backend https://orderflow-api-efyq.onrender.com; update this value in render.yaml for another account. If Render assigns a different name, update API_ORIGIN on the frontend and redeploy. Both Docker builds use the repository root.
4. Open / on either web service to load React. The backend image includes the Vite build and serves its assets directly. Both origins expose /api/health. The API also preserves /health, /docs and the original endpoints. The API bootstrap creates the schema idempotently. Health checks SQL availability. Check Kafka connectivity separately via worker logs and the Kafka table. Kafka UI is local-only. Both frontend and backend have public URLs. All normal cloud writes require X-Admin-Key, and reads expose synthetic orders publicly.
=======
2. In your managed Kafka console create orders.electronics, orders.clothing, orders.grocery, orders.completed and orders.failed. Give each **three partitions** and use the provider's replication policy. Grant the service identity producer, consumer, group and describe permissions including idempotent writes if required. Allow outbound connections from your Render region. The example expects SASL_SSL/PLAIN with publicly trusted TLS. Adjust KAFKA_MECHANISM for your provider.
3. Select **New Blueprint** in Render, select your repo and review every plan and cost before applying. Enter bootstrap hosts (host:port without a URL scheme), Kafka username and password. For API_ORIGIN enter the intended public API origin including https:// and no trailing slash. If Render assigns a different name, update API_ORIGIN on the frontend and redeploy. Both Docker builds use the repository root.
4. Wait for /health on the API and the frontend dashboard. The API bootstrap creates the schema idempotently. Health checks SQL availability. Check Kafka connectivity separately via worker logs and the Kafka table. Kafka UI is local-only. Both frontend and backend have public URLs. All normal cloud writes require X-Admin-Key, and reads expose synthetic orders publicly.
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
5. For a short demonstration set INGEST_URL on the API to the frontend's actual https://YOUR-MONITOR.onrender.com/api/orders URL. Set GEN_ENABLED=1 and keep AUTO_START=0. Redeploy. Copy ADMIN_KEY from the API's secret environment into the dashboard, set 1 order/s for 30 seconds, apply and start. Confirm Completed appears and a group offset advances. Stop generation and reset GEN_ENABLED=0 when finished. Each session draws from a 300-order lifetime database cap. Keep the API and frontend origins distinct to avoid a proxy loop.
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
6. If memory is tight or you need continuous independent processing, use the local configuration or budget for dedicated workers. With dedicated workers run uvicorn directly after schema setup, and use the worker commands from Compose; running the embedded and dedicated consumers together changes the experiment. Render handles replica routing when using its paid scaling options.

## Environment reference

| Variable | Meaning |
|---|---|
| DATABASE_URL, REDIS_URL | Managed internal connection strings supplied by the Blueprint. |
| KAFKA_BOOTSTRAP, KAFKA_PROTOCOL, KAFKA_MECHANISM, KAFKA_USERNAME, KAFKA_PASSWORD | Broker hosts, TLS/auth protocol and service credentials; local broker uses plaintext inside Docker. KAFKA_CA_FILE optionally points to a mounted provider CA PEM. |
| ADMIN_KEY, REQUIRE_ADMIN_INGEST | Shared secret and public-ingestion authentication toggle. Generator control routes always require the secret. |
| GEN_ENABLED, AUTO_START, INGEST_URL | Explicit generator permission, initial running state and HTTP destination. |
| GEN_RATE, MAX_RATE, GEN_DURATION, GEN_WEIGHTS, GEN_CONCURRENCY | Default and maximum rates, duration in seconds, three JSON percentages in electronics/clothing/grocery order, and maximum in-flight requests. |
| MAX_ORDERS, HTTP_LIMIT, REQUIRE_LIMITER, ALLOW_INGEST | Durable admission cap, shared fixed-window requests per second, fail-closed limiter toggle and ingestion shutdown switch. |
| PROCESS_DELAY, FAILURE_RATE | Worker delay in seconds and terminal failure probability (0–1). |
| TOPIC, GROUP, INSTANCE | Local category subscription, consumer group and backend identity. |
| API_ORIGIN, PORT | Frontend upstream HTTP origin and Render-assigned listening port. |

This is a deployment recipe. Deployment, managed-provider compatibility, cloud resource use and latency require verification in your own account.

