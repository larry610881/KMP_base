# Build stage
FROM node:20-alpine as build-stage

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

# In local dev we might just run `npm run dev`, but for containerization "integration" usually implies caching modules.
# However, if we want to run dev server in docker compose:
# CMD ["npm", "run", "dev", "--", "--host"]

# Production build stage (Verification per plan)
RUN npm run build

# For serving in Docker Compose dev env, we can stick to a simple node image or Nginx.
# Given "Web Application Development" prefers dev server for local:
FROM node:20-alpine as dev-stage
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host"]
