"""
Projects API - Gestió de projectes
"""

from fastapi import APIRouter
import subprocess
from pathlib import Path

router = APIRouter(prefix="/projects", tags=["Projectes"])

PROJECTS_DIR = Path("/home/oriol/git")


@router.get("/")
async def list_projects():
    """Llistar tots els projectes."""
    projects = []
    
    for d in PROJECTS_DIR.iterdir():
        if d.is_dir() and (d / "README.md").exists():
            # Try to get project info
            readme = (d / "README.md").read_text()
            first_line = readme.split('\n')[0].replace('#', '').strip()
            
            projects.append({
                "name": d.name,
                "description": first_line,
                "path": str(d)
            })
    
    return {"projects": projects}


@router.get("/{name}")
async def get_project(name: str):
    """Obtenir detalls d'un projecte."""
    path = PROJECTS_DIR / name
    
    if not path.exists():
        return {"error": "Projecte no trobat"}
    
    return {
        "name": name,
        "path": str(path),
        "files": [f.name for f in path.rglob("*") if f.is_file()][:20]
    }


@router.post("/{name}/git")
async def git_command(name: str, command: str = "status"):
    """Executar comandament git."""
    path = PROJECTS_DIR / name
    
    if not path.exists():
        return {"error": "Projecte no trobat"}
    
    try:
        result = subprocess.run(
            ["git", command],
            cwd=str(path),
            capture_output=True,
            text=True
        )
        return {
            "output": result.stdout or result.stderr,
            "returncode": result.returncode
        }
    except Exception as e:
        return {"error": str(e)}
