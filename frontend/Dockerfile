FROM node:22-alpine AS build
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build
FROM nginx:1.28-alpine
RUN apk add --no-cache ca-certificates
<<<<<<< HEAD
ENV PORT=8080 API_ORIGIN=http://nginx:8080
COPY frontend/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html

=======
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build
FROM nginx:1.28-alpine
ENV PORT=8080 API_ORIGIN=http://nginx:8080
COPY frontend/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html
>>>>>>> 2877c2b069f69e199640337af890b06886d78ec0
