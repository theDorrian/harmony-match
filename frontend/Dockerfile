FROM node:24-bookworm-slim
WORKDIR /srv
ENV NEXT_TELEMETRY_DISABLED=1
COPY package*.json .
RUN npm ci
COPY . .
RUN npm run build
CMD ["npm","start"]
