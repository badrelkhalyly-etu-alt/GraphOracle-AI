FROM node:22-alpine
WORKDIR /app
COPY backend/package*.json backend/
RUN cd backend && npm ci --omit=dev || (cd backend && npm install --omit=dev)
COPY backend backend
COPY results results
COPY frontend/public/demo frontend/public/demo
ENV GO_REPO=/app
EXPOSE 4000
CMD ["node", "backend/src/server.js"]
