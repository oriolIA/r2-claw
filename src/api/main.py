"""
r2-claw Dashboard API
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import subprocess
import json
import psutil
from datetime import datetime

app = FastAPI(
    title="r2-claw Dashboard",
    description="OpenClaw Dashboard - Inspired by R2-D2",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def root():
    return {
        "service": "r2-claw Dashboard",
        "version": "1.0.0",
        "status": "active",
        "motto": "Beep boop - I'll figure it out"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


# ==================== PROJECTS ====================

@app.get("/api/projects")
async def list_projects():
    """List all projects in /home/oriol/git/"""
    projects = []
    PROJECTS_DIR = Path("/home/oriol/git")
    
    for d in PROJECTS_DIR.iterdir():
        if d.is_dir() and (d / "README.md").exists():
            readme = (d / "README.md").read_text()
            first_line = readme.split('\n')[0].replace('#', '').strip()
            
            # Get git status
            git_status = {}
            try:
                result = subprocess.run(
                    ["git", "status", "--porcelain"],
                    cwd=str(d), capture_output=True, text=True
                )
                result_branch = subprocess.run(
                    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                    cwd=str(d), capture_output=True, text=True
                )
                git_status = {
                    "branch": result_branch.stdout.strip() or "main",
                    "changes": len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
                }
            except:
                pass
            
            projects.append({
                "name": d.name,
                "description": first_line,
                "path": str(d),
                "git": git_status
            })
    
    return {"projects": projects}


@app.get("/api/projects/{name}")
async def get_project(name: str):
    """Get project details"""
    path = Path(f"/home/oriol/git/{name}")
    if not path.exists():
        return {"error": "Projecte no trobat"}
    
    return {
        "name": name,
        "path": str(path),
        "files": [f.name for f in path.rglob("*") if f.is_file()][:50]
    }


@app.post("/api/projects/{name}/git")
async def git_command(name: str, command: str = "status"):
    """Execute git command"""
    path = Path(f"/home/oriol/git/{name}")
    if not path.exists():
        return {"error": "Projecte no trobat"}
    
    try:
        result = subprocess.run(
            command.split(), cwd=str(path), capture_output=True, text=True
        )
        return {"output": result.stdout or result.stderr, "returncode": result.returncode}
    except Exception as e:
        return {"error": str(e)}


# ==================== CRON JOBS ====================

@app.get("/api/cron")
async def list_cron():
    """List all cron jobs"""
    try:
        result = subprocess.run(
            ["openclaw", "cron", "list", "--json"],
            capture_output=True, text=True
        )
        jobs = json.loads(result.stdout) if result.stdout else []
        return {"jobs": jobs}
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/cron/{job_id}/run")
async def run_cron(job_id: str):
    """Run a cron job manually"""
    try:
        result = subprocess.run(
            ["openclaw", "cron", "run", job_id],
            capture_output=True, text=True, timeout=30
        )
        return {"output": result.stdout or result.stderr, "success": result.returncode == 0}
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/cron/{job_id}/toggle")
async def toggle_cron(job_id: str, enabled: bool = True):
    """Enable/disable a cron job"""
    action = "enable" if enabled else "disable"
    try:
        result = subprocess.run(
            ["openclaw", "cron", action, job_id],
            capture_output=True, text=True
        )
        return {"success": result.returncode == 0, "output": result.stdout or result.stderr}
    except Exception as e:
        return {"error": str(e)}


# ==================== SESSIONS ====================

@app.get("/api/sessions")
async def list_sessions():
    """List active sessions"""
    sessions = []
    sessions_dir = Path("/home/oriol/.openclaw/sessions")
    
    if sessions_dir.exists():
        for f in sorted(sessions_dir.glob("*.jsonl"), reverse=True)[:10]:
            try:
                lines = f.read_text().strip().split('\n')
                last_line = json.loads(lines[-1]) if lines else {}
                sessions.append({
                    "session": f.name.replace(".jsonl", ""),
                    "last_activity": last_line.get("timestamp", "unknown"),
                    "message_count": len(lines)
                })
            except:
                pass
    
    return {"sessions": sessions}


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session messages"""
    session_file = Path(f"/home/oriol/.openclaw/sessions/{session_id}.jsonl")
    if not session_file.exists():
        return {"error": "Sessió no trobada"}
    
    try:
        lines = session_file.read_text().strip().split('\n')
        messages = [json.loads(l) for l in lines[-20:]]
        return {"messages": messages}
    except Exception as e:
        return {"error": str(e)}


# ==================== MEMORY ====================

@app.get("/api/memory")
async def list_memory():
    """List memory files"""
    memory_dir = Path("/home/oriol/git/oriolIA/memory")
    
    files = []
    if memory_dir.exists():
        for f in sorted(memory_dir.glob("*.md"), reverse=True):
            files.append({
                "name": f.name,
                "date": f.name.replace(".md", ""),
                "size": f.stat().st_size
            })
    
    return {"files": files}


@app.get("/api/memory/{date}")
async def get_memory(date: str):
    """Get memory file content"""
    memory_file = Path(f"/home/oriol/git/oriolIA/memory/{date}.md")
    if not memory_file.exists():
        return {"error": "Fiche no trobat"}
    
    return {"date": date, "content": memory_file.read_text()}


@app.post("/api/memory")
async def add_memory(note: str, tag: str = "general"):
    """Add a note to today's memory"""
    today = datetime.now().strftime("%Y-%m-%d")
    memory_file = Path(f"/home/oriol/git/oriolIA/memory/{today}.md")
    
    if not memory_file.exists():
        memory_file.write_text(f"# {today}\n\n")
    
    content = memory_file.read_text()
    timestamp = datetime.now().strftime("%H:%M")
    content += f"\n## {tag.upper()}\n- {timestamp}: {note}\n"
    
    memory_file.write_text(content)
    return {"status": "added", "date": today}


# ==================== SYSTEM ====================

@app.get("/api/system")
async def system_status():
    """Get system status"""
    return {
        "uptime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_percent": psutil.cpu_percent(),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_usage": psutil.disk_usage("/").percent,
        "openclaw_process": "running" if any("openclaw" in p.name() for p in psutil.process_iter()) else "stopped"
    }


# ==================== FILES ====================

@app.get("/api/files{path:path}")
async def list_files(path: str = ""):
    """List files in a directory"""
    dir_path = Path(f"/home/oriol/git/{path}")
    
    if not dir_path.exists() or not dir_path.is_dir():
        return {"error": "Directori no trobat"}
    
    items = []
    for f in sorted(dir_path.iterdir()):
        items.append({
            "name": f.name,
            "is_dir": f.is_dir(),
            "size": f.stat().st_size if f.is_file() else 0
        })
    
    return {"path": path, "items": items}


@app.get("/api/files{path:path}/read")
async def read_file(path: str):
    """Read a file"""
    file_path = Path(f"/home/oriol/git/{path}")
    if not file_path.exists() or not file_path.is_file():
        return {"error": "Fitxer no trobat"}
    
    try:
        content = file_path.read_text()
        return {"path": path, "content": content}
    except Exception as e:
        return {"error": str(e)}


@app.post("/api/files{path:path}")
async def write_file(path: str, content: str):
    """Write to a file"""
    file_path = Path(f"/home/oriol/git/{path}")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        file_path.write_text(content)
        return {"status": "saved", "path": path}
    except Exception as e:
        return {"error": str(e)}
