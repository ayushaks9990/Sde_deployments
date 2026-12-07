# Updated Render release verification

Built the pinned React 18 application using npm ci and Vite. Ran the production bundle in headless Chromium at both HTTP roots with FastAPI, NGINX, PostgreSQL 16, Redis and Kafka 3.9.1 running locally. Verified receipt deduplication, terminal SQL status, category and result analytics observations, two partitions per topic, order table rendering, filtering, generator Start and timed stop. Six backend contract and delivery tests also passed.

The test used native service processes, a local plaintext broker and local HTTP upstream. The Docker image builds, hosted Render certificates, Aiven credentials and public rollout require cloud verification. Run scripts/verify_render.py on both actual public URLs after deployment.
