FROM node:24-alpine AS build

WORKDIR /frontend
COPY package.json package-lock.json ./
RUN npm ci
COPY public ./public
COPY src ./src
RUN npm run build

FROM caddy:2.7-alpine
COPY --from=build /frontend/build /srv
CMD ["caddy", "file-server", "--root", "/srv", "--listen", ":3000"]
