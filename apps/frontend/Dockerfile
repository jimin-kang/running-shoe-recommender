
# Stage 1: Build frontend
FROM node:22-alpine AS build

WORKDIR /app

# Copy monorepo files and install dependencies
COPY package.json package-lock.json ./
COPY apps/frontend/package.json ./apps/frontend/package.json

RUN npm ci

# Copy frontend source
COPY apps/frontend ./apps/frontend

# Build frontend
WORKDIR /app/apps/frontend
RUN npm run build

# Stage 2: Serve frontend
FROM nginx:alpine

# Copy built static files into Nginx
COPY --from=build /app/apps/frontend/dist /usr/share/nginx/html

# Copy Nginx configuration
COPY apps/frontend/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 5173

CMD ["nginx", "-g", "daemon off;"]
