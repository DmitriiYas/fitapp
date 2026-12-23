# Frontend image: builds the React app, then nginx serves it on port 80 and forwards /api/* to
# the backend service (nginx.conf).
FROM node:22-alpine AS build
WORKDIR /srv/frontend

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /srv/frontend/dist /usr/share/nginx/html
