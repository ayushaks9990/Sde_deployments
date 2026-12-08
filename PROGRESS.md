<<<<<<< HEAD
=======
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
# Updated Render release verification

Built the pinned React 18 application using npm ci and Vite. Ran the production bundle in headless Chromium at both HTTP roots with FastAPI, NGINX, PostgreSQL 16, Redis and Kafka 3.9.1 running locally. Verified receipt deduplication, terminal SQL status, category and result analytics observations, two partitions per topic, order table rendering, filtering, generator Start and timed stop. Six backend contract and delivery tests also passed.

The test used native service processes, a local plaintext broker and local HTTP upstream. The Docker image builds, hosted Render certificates, Aiven credentials and public rollout require cloud verification. Run scripts/verify_render.py on both actual public URLs after deployment.
<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0

## Full release checks

The Windows release was rebuilt with npm ci and npm run build. Six Python tests passed without external services. The compiled UI ran in headless Chromium at both the API and monitor origins with NGINX, PostgreSQL 16, Redis and Kafka 3.9.1. The test clicked Apply and Start, verified a terminal order and result-topic analytics, filtered the dashboard and confirmed the timed stop. The five topics had two partitions each. The stronger read-only verification script passed on both origins. Docker Compose v2.39.4 parsed the Compose file, both YAML mappings passed duplicate-key checks and the Blueprint matched Render's published JSON schema. Docker image builds and the live hosted rollout remain to be checked in the user's account.
<<<<<<< HEAD
=======
=======
=======
# Implementation and verification

| Phase | Delivered | Verification before packaging |
|---|---|---|
| 1 · HTTP intake and data | Request validation, globally unique receipts, monthly range partitions, customer hash demo, async generator | Schema tests passed. A real loopback HTTP server returned 503 on the first attempt for each order. The generator sent 17 distinct valid payloads across 34 attempts, accepted all 17 on retry and drained on SIGTERM. This isolated run substituted Redis controls and the city provider and simulated a controls outage. |
| 2 · Kafka | Explicit KRaft topics, keyed producer, three processing groups, independent analytics, lag and recovery | Isolated tests passed for customer-keyed routing, storing delivery coordinates, recording broker failure and replay after a result-publication failure without repeating the terminal transition. Broker and database adapters were substituted. |
| 3 · Redis | Cache-aside reads, shared limit, controls and counters | FastAPI in-process checks exercised admin rejection, validation, rate-limit rejection, storage cap, conflicting retry and 202 for saved/unpublished orders. External I/O was substituted. Redis TTL and the Lua limiter await a real service run. |
| 4 · Containers and NGINX | Local service graph, loopback ports, named volumes, health gates and least-connections variant | Parsed Compose YAML, checked service dependencies and Dockerfile paths, shell-checked the topic initializer. The proxy and containers require a live Docker run. |
| 5 · Dashboard | React/Vite monitor with polling, controls, filters, pagination, group lag and store statistics | JSX parsed and transpiled successfully. npm installation, the Vite production build and browser interaction with live services remain unverified. |
| 6 · Learning and deployment | 15 experiments, real trace and benchmark scripts, free-tier Render recipe | Parsed Blueprint YAML and reviewed Render documentation. No cloud deployment or charges. |

Python source compiled. Three input/configuration tests and three delivery/replay tests passed. The validation host provided Python 3.12, FastAPI 0.141.1, Pydantic 2.13.4 and HTTPX 0.28.1. Container pins are in requirements.txt. This workspace lacked Docker, PostgreSQL, Kafka, NGINX and Redis executables; the dependency registries were unreachable. There is no observed end-to-end success, production bundle, or database/cache benchmark number from this host.

The README's five verification commands run the contracts and delivery tests, live smoke checks, real-order trace, SQL benchmark and cache benchmark. Compare the real commands' output with the expectations in docs/learning.md. An order in a terminal Failed state is an expected business outcome at the default 2% failure probability; smoke verifies its result topic just as it verifies a completed order.

>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
