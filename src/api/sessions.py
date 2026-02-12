"""
Sessions API - Sessions actives OpenClaw
"""

from fastapi import APIRouter
import json
from pathlib import Path

router = APIRouter(prefix="/sessions", tags=["Sessions"])

OPENCLAW_DIR = Path("/home/oriol/.openclaw")


@router.get("/")
async def list_sessions():
    """Llistar sessions actives."""
    sessions = []
    
    # Try to find session info
    sessions_dir = OPENCLAW_DIR / "sessions"
    if sessions_dir.exists():
        for f in sessions_dir.glob("*.jsonl"):
            try:
                lines = f.read_text().strip().split('\n')
                last_line = json.loads(lines[-1]) if lines else {}
                sessions.append({
                    "session": f.name.replace(".jsonl", ""),
                    "last_activity": last_line.get("timestamp", "unknown")
                })
            except:
                pass
    
    return {"sessions": sessions}


@router.get("/{session_id}")
async def get_session(session_id: str):
    """Obtenir detalls d'una sessió."""
    session_file = OPENCLAW_DIR / "sessions" / f"{session_id}.jsonl"
    
    if not session_file.exists():
        return {"error": "Sessió no trobada"}
    
    try:
        lines = session_file.read_text().strip().split('\n')
        messages = [json.loads(l) for l in lines[-10:]]  # Last 10 messages
        return {"messages": messages}
    except Exception as e:
        return {"error": str(e)}
