"""
Memory API - Memòria recent
"""

from fastapi import APIRouter
from pathlib import Path
import json
from datetime import datetime

router = APIRouter(prefix="/memory", tags=["Memòria"])


@router.get("/")
async def list_memory_files():
    """Llistar fitxers de memòria."""
    memory_dir = Path("/home/oriol/git/oriolIA/memory")
    
    if not memory_dir.exists():
        return {"files": []}
    
    files = []
    for f in sorted(memory_dir.glob("*.md"), reverse=True):
        files.append({
            "name": f.name,
            "date": f.name.replace(".md", ""),
            "size": f.stat().st_size
        })
    
    return {"files": files}


@router.get("/{date}")
async def get_memory_file(date: str):
    """Obtenir contingut d'un fitxer de memòria."""
    memory_file = Path(f"/home/oriol/git/oriolIA/memory/{date}.md")
    
    if not memory_file.exists():
        return {"error": "Fitxer no trobat"}
    
    return {
        "date": date,
        "content": memory_file.read_text()
    }


@router.post("/")
async def add_memory_note(note: str, tag: str = "general"):
    """Afegir una nota a la memòria d'avui."""
    today = datetime.now().strftime("%Y-%m-%d")
    memory_file = Path(f"/home/oriol/git/oriolIA/memory/{today}.md")
    
    if not memory_file.exists():
        memory_file.write_text(f"# {today}\n\n")
    
    content = memory_file.read_text()
    timestamp = datetime.now().strftime("%H:%M")
    content += f"\n## {tag.upper()}\n- {timestamp}: {note}\n"
    
    memory_file.write_text(content)
    
    return {"status": "added", "date": today}
