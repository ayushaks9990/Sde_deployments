# Updated Render release verification

Built the pinned React 18 application using npm ci and Vite. Ran the production bundle in headless Chromium at both HTTP roots with FastAPI, NGINX, PostgreSQL 16, Redis and Kafka 3.9.1 running locally. Verified receipt deduplication, terminal SQL status, category and result analytics observations, two partitions per topic, order table rendering, filtering, generator Start and timed stop. Six backend contract and delivery tests also passed.

The test used native service processes, a local plaintext broker and local HTTP upstream. The Docker image builds, hosted Render certificates, Aiven credentials and public rollout require cloud verification. Run scripts/verify_render.py on both actual public URLs after deployment.

## Full release checks

The Windows release was rebuilt with npm ci and npm run build. Six Python tests passed without external services. The compiled UI ran in headless Chromium at both the API and monitor origins with NGINX, PostgreSQL 16, Redis and Kafka 3.9.1. The test clicked Apply and Start, verified a terminal order and result-topic analytics, filtered the dashboard and confirmed the timed stop. The five topics had two partitions each. The stronger read-only verification script passed on both origins. Docker Compose v2.39.4 parsed the Compose file, both YAML mappings passed duplicate-key checks and the Blueprint matched Render's published JSON schema. Docker image builds and the live hosted rollout remain to be checked in the user's account.
