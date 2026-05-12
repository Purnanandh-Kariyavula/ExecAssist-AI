"""
AI Executive Assistant — FastAPI Application

JIT-only architecture: no credentials loaded at startup.
Virtual token comes from the frontend per request.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routes.transcript import router as transcript_router
from routes.integrations import router as integrations_router
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the database on startup."""
    await init_db()
    print("✅ Database initialized")
    print(f"🔗 Gateway: {settings.GATEWAY_URL or 'not configured'}")
    print(f"   └─ API calls routed via IAM Gateway Egress Proxy")
    yield


app = FastAPI(
    title="AI Executive Assistant",
    description="Processes meeting transcripts and syncs with Jira & Google Calendar",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS — allow the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(transcript_router)
app.include_router(integrations_router)


@app.get("/")
async def root():
    return {
        "name": "AI Executive Assistant",
        "version": "2.0.0",
        "status": "running",
        "gateway": settings.GATEWAY_URL or "not configured",
        "mode": "IAM Gateway Egress Proxy",
    }


@app.get("/api/config")
async def get_config():
    """Expose the virtual token to the frontend to bypass login."""
    return {"virtualToken": settings.VIRTUAL_TOKEN}
