FROM node:22-alpine AS build
WORKDIR /app
COPY frontend/package*.json ./
<<<<<<< HEAD
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build
FROM nginx:1.28-alpine
RUN apk add --no-cache ca-certificates
=======
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build
FROM nginx:1.28-alpine
>>>>>>> 29e7754b5dfa2f15969c26ba702eeda16855e852
ENV PORT=8080 API_ORIGIN=http://nginx:8080
COPY frontend/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html

