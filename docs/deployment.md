# Deployment Guide: Local & Containerized Setup

This guide describes how to configure, deploy, run, and troubleshoot the AI-powered CRM Intelligence Platform in local development environments and Docker container pools.

---

## 1. Environment Variables Configuration

Create a `.env` file in the `backend/` directory (or supply them on the host when starting containers):

| Variable Name | Description | Default Value / Example |
|---|---|---|
| `DATABASE_URL` | Relational + vector database URI connection | `sqlite:///./crm.db` (Local fallback) |
| `REDIS_URL` | Redis message broker connection URI | `redis://localhost:6379/0` (In-memory mock fallback if redis omitted) |
| `GEMINI_API_KEY` | Google AI Studio developer API credential | `AIzaSy...` |

---

## 2. Docker Compose Containerization (Recommended)

Docker Compose orchestrates the full tech stack, including startup orders, pgvector databases initialization, local RAG document seeds, Redis caches, and Next.js assets building.

### Commands to Run

```bash
# 1. Set developer Gemini API key on your host shell
export GEMINI_API_KEY="your_actual_gemini_api_key"

# 2. Build and bootstrap all containers
docker-compose up --build -d

# 3. Monitor container health status
docker-compose ps
```

### Services Exposed
- **FastAPI API Server**: `http://localhost:8000`
- **Next.js Operations Dashboard**: `http://localhost:3000`
- **PostgreSQL Database**: `http://localhost:5432` (User/Password/Database: `postgres` / `postgres` / `crm`)
- **Redis Queue Manager**: `http://localhost:6379`

---

## 3. Local Native Deployment (Alternative)

For lightweight, non-Docker development:

### Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Run initial knowledge base splits & vectors seeding (creates SQLite crm.db file natively)
python -m scripts.index_knowledge_base

# Start FastAPI Gateway
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Frontend Setup
```bash
cd ../frontend
npm install
npm run build # production verification
npm run dev # start dev server
```
Open browser to `http://localhost:3000`.

---

## 4. Operational Health Checks

Confirm system status by hitting the backend health gateway:
`GET http://localhost:8000/health`

### Expected Output
```json
{
  "status": "operational",
  "database": "healthy",
  "service": "api_gateway"
}
```

---

## 5. Troubleshooting Runbook

### 1. Vector Search cosine matches return empty lists
- **Root Cause**: Knowledge base chunks are not seeded.
- **Remedy**: Re-run the indexer script natively (`python -m scripts.index_knowledge_base`) or restart the docker compose cluster to force the indexer volume refresh.

### 2. Next.js fails to establish WebSocket connection
- **Symptom**: Dashboard badge displays `🔴 Disconnected`.
- **Root Cause**: Backend FastAPI server is offline, or CORS/WebSockets ports are firewalled.
- **Remedy**: Confirm backend logs (`docker-compose logs backend`) show uvicorn running successfully on port `8000`. Verify host port `8000` is open and accessible.

### 3. Redis Connection Failures
- **Symptom**: Warning logs `Redis connection failed... Falling back to in-memory Mock`.
- **Remedy**: The backend gracefully degrades to an in-process mock client for local testing without breaking, but confirm Redis container status via `docker-compose ps` to run the background job queue.
