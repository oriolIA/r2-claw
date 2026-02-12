"""
Cron API - Tasques programades
"""

from fastapi import APIRouter
import subprocess
import json
from pathlib import Path

router = APIRouter(prefix="/cron", tags=["Cron Jobs"])


@router.get("/")
async def list_cron_jobs():
    """Llistar tasques cron."""
    try:
        result = subprocess.run(
            ["openclaw", "cron", "list", "--json"],
            capture_output=True,
            text=True
        )
        return {"jobs": json.loads(result.stdout) if result.stdout else []}
    except Exception as e:
        return {"error": str(e)}


@router.post("/{job_id}/run")
async def run_cron_job(job_id: str):
    """Executar una tasca cron manualment."""
    try:
        result = subprocess.run(
            ["openclaw", "cron", "run", job_id],
            capture_output=True,
            text=True
        )
        return {"output": result.stdout or result.stderr}
    except Exception as e:
        return {"error": str(e)}


@router.post("/{job_id}/toggle")
async def toggle_cron_job(job_id: str, enabled: bool = True):
    """Activar/desactivar una tasca cron."""
    action = "enable" if enabled else "disable"
    try:
        result = subprocess.run(
            ["openclaw", "cron", action, job_id],
            capture_output=True,
            text=True
        )
        return {"output": result.stdout or result.stderr}
    except Exception as e:
        return {"error": str(e)}
