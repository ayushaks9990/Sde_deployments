<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
FROM node:22-alpine AS build
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

<<<<<<< HEAD
=======
=======
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
<<<<<<< HEAD
COPY --from=build /app/dist /app/dashboard
=======
<<<<<<< HEAD
COPY --from=build /app/dist /app/dashboard
=======
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
>>>>>>> e13c3925dcd96f3466ebe390655b7a534a2e5ff9
COPY backend/ backend/
COPY consumers/ consumers/
COPY generator/ generator/
COPY scripts/ scripts/
COPY database/ database/
CMD ["sh","-c","exec uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
