# Stage 1: Build Production React + TypeScript + Tailwind + Framer Motion Studio UI
FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Stage 2: Production Python 3.11 Runtime serving FastAPI + Compiled React Studio
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt requirements.lock.txt ./
RUN pip install --no-cache-dir -r requirements.lock.txt

COPY config/ ./config/
COPY backend/ ./backend/
COPY eval/ ./eval/
COPY tests/ ./tests/
COPY --from=frontend-builder /frontend/dist ./frontend/dist

EXPOSE 8000
CMD ["uvicorn", "backend.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
