"""
Claw Dashboard - Main API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

app = FastAPI(
    title="Claw Dashboard API",
    description="Dashboard per controlar OpenClaw",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def root():
    return {
        "service": "Claw Dashboard",
        "version": "1.0.0",
        "status": "active"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


# Import routers
from . import projects, cron, sessions, memory

app.include_router(projects.router, prefix="/api")
app.include_router(cron.router, prefix="/api")
app.include_router(sessions.router, prefix="/api")
app.include_router(memory.router, prefix="/api")
