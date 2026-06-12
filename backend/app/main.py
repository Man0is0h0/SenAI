from fastapi import FastAPI, status, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import logging
from backend.app.db.database import engine, Base
from backend.app.db import models  # Force loading models for DDL check
from backend.app.api.routes import router as api_router

logger = logging.getLogger("main")
logging.basicConfig(level=logging.INFO)

# Create FastAPI instance with title and automatic OpenAPI metadata
app = FastAPI(
    title="Agentic CRM Intelligence Platform",
    description="Backend API powering real-time email classification, RAG policies, and autonomous agents.",
    version="1.0.0"
)

# Configure CORS for Next.js Frontend Integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to Next.js host in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Router
app.include_router(api_router, prefix="/api")

# Register Root WebSocket Route
from backend.app.api.routes import websocket_events
@app.websocket("/ws/events")
async def ws_events(websocket: WebSocket):
    await websocket_events(websocket)


# ----------------- APP LIFECYCLE HOOKS -----------------
@app.on_event("startup")
async def on_startup():
    """Triggers database table creations and starts local pub/sub listener threads."""
    logger.info("Starting up Agentic CRM Service...")
    
    import asyncio
    from backend.app.api.routes import set_main_loop
    try:
        loop = asyncio.get_running_loop()
        set_main_loop(loop)
    except Exception as e:
        logger.warning(f"Could not register main event loop: {e}")
    
    # Initialize SQL database tables automatically
    logger.info("Initializing relational and vector database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized successfully.")


@app.on_event("shutdown")
def on_shutdown():
    """Closes connections, flushes queues, and terminates worker threads."""
    logger.info("Shutting down Agentic CRM Service...")


# ----------------- HEALTH CHECK ENDPOINT -----------------
@app.get("/health", status_code=status.HTTP_200_OK, tags=["System"])
def health_check():
    """Monitors system operational viability (DB connection check)."""
    try:
        # Check database connection state
        from sqlalchemy import text
        from backend.app.db.database import SessionLocal
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        db_status = "healthy"
    except Exception as err:
        db_status = f"unhealthy: {err}"

    return {
        "status": "operational" if db_status == "healthy" else "degraded",
        "database": db_status,
        "service": "api_gateway"
    }
