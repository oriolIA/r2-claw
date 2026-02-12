/**
 * r2-claw Dashboard - Full Implementation
 * Inspired by R2-D2: resourceful, calm, loyal, heroic
 */

const API_BASE = 'http://localhost:8000/api';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    setInterval(loadDashboard, 30000); // Refresh every 30s
});

async function loadDashboard() {
    await Promise.all([
        loadSystem(),
        loadProjects(),
        loadCronJobs(),
        loadSessions(),
        loadMemory()
    ]);
}

// ==================== SYSTEM ====================

async function loadSystem() {
    try {
        const response = await fetch(`${API_BASE}/system`);
        const data = await response.json();
        
        document.getElementById('cpu-val').textContent = `${data.cpu_percent || 0}%`;
        document.getElementById('mem-val').textContent = `${data.memory_percent || 0}%`;
        document.getElementById('disk-val').textContent = `${data.disk_usage || 0}%`;
        document.getElementById('status-val').textContent = data.openclaw_process || 'unknown';
        
        const statusEl = document.getElementById('status-val');
        statusEl.className = `sys-value ${data.openclaw_process === 'running' ? 'status-ok' : 'status-warn'}`;
    } catch (e) {
        console.error('System load error:', e);
    }
}

// ==================== PROJECTS ====================

async function loadProjects() {
    try {
        const response = await fetch(`${API_BASE}/projects`);
        const data = await response.json();
        
        const container = document.getElementById('projects-list');
        if (data.projects && data.projects.length > 0) {
            container.innerHTML = data.projects.map(p => `
                <div class="project-card">
                    <div class="project-header">
                        <h3>${p.name}</h3>
                        ${p.git ? `<span class="git-badge">${p.git.branch}</span>` : ''}
                    </div>
                    <p class="project-desc">${p.description || 'Sense descripció'}</p>
                    <div class="project-actions">
                        <button class="btn-small" onclick="gitStatus('${p.name}')">
                            <i class="fas fa-code-branch"></i> Status
                        </button>
                        <button class="btn-small" onclick="gitPull('${p.name}')">
                            <i class="fas fa-download"></i> Pull
                        </button>
                        <button class="btn-small" onclick="browseFiles('${p.name}')">
                            <i class="fas fa-folder"></i> Fitxers
                        </button>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty">No hi ha projectes</p>';
        }
    } catch (e) {
        document.getElementById('projects-list').innerHTML = '<p class="error">Error carregant projectes</p>';
    }
}

async function gitStatus(name) {
    try {
        const response = await fetch(`${API_BASE}/projects/${name}/git?command=status`);
        const data = await response.json();
        showToast(data.output || 'OK', 'success');
    } catch (e) {
        showToast('Error', 'error');
    }
}

async function gitPull(name) {
    if (!confirm('Fer pull?')) return;
    try {
        const response = await fetch(`${API_BASE}/projects/${name}/git?command=pull`, { method: 'POST' });
        const data = await response.json();
        showToast(data.output || 'Pull complet', 'success');
    } catch (e) {
        showToast('Error', 'error');
    }
}

function browseFiles(name) {
    window.open(`/files.html?project=${name}`, '_blank');
}

// ==================== CRON JOBS ====================

async function loadCronJobs() {
    try {
        const response = await fetch(`${API_BASE}/cron`);
        const data = await response.json();
        
        const container = document.getElementById('cron-list');
        if (data.jobs && data.jobs.length > 0) {
            container.innerHTML = data.jobs.map(job => `
                <div class="cron-item ${job.enabled ? '' : 'disabled'}">
                    <div class="cron-info">
                        <strong>${job.name || job.id}</strong>
                        <span class="cron-schedule">${job.schedule?.expr || job.schedule || 'N/A'}</span>
                    </div>
                    <div class="cron-actions">
                        <button class="btn-small" onclick="runCron('${job.id}')" title="Executar">
                            <i class="fas fa-play"></i>
                        </button>
                        <button class="btn-small" onclick="toggleCron('${job.id}', ${!job.enabled})" title="${job.enabled ? 'Pausar' : 'Activar'}">
                            <i class="fas fa-power-off"></i>
                        </button>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty">No hi ha tasques cron</p>';
        }
    } catch (e) {
        document.getElementById('cron-list').innerHTML = '<p class="error">Error carregant tasques</p>';
    }
}

async function runCron(jobId) {
    if (!confirm('Executar aquesta tasca?')) return;
    try {
        const response = await fetch(`${API_BASE}/cron/${jobId}/run`, { method: 'POST' });
        const data = await response.json();
        showToast(data.output || 'Executat!', 'success');
    } catch (e) {
        showToast('Error executant tasca', 'error');
    }
}

async function toggleCron(jobId, enabled) {
    try {
        await fetch(`${API_BASE}/cron/${jobId}/toggle?enabled=${enabled}`, { method: 'POST' });
        loadCronJobs();
    } catch (e) {
        showToast('Error canviant estat', 'error');
    }
}

// ==================== SESSIONS ====================

async function loadSessions() {
    try {
        const response = await fetch(`${API_BASE}/sessions`);
        const data = await response.json();
        
        const container = document.getElementById('sessions-list');
        if (data.sessions && data.sessions.length > 0) {
            container.innerHTML = data.sessions.map(s => `
                <div class="session-item">
                    <span class="session-name">${s.session}</span>
                    <span class="session-time">${formatTime(s.last_activity)}</span>
                    <span class="session-count">${s.message_count || 0} msgs</span>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty">No hi ha sessions actives</p>';
        }
    } catch (e) {
        document.getElementById('sessions-list').innerHTML = '<p class="error">Error carregant sessions</p>';
    }
}

// ==================== MEMORY ====================

async function loadMemory() {
    try {
        const response = await fetch(`${API_BASE}/memory`);
        const data = await response.json();
        
        const container = document.getElementById('memory-list');
        if (data.files && data.files.length > 0) {
            container.innerHTML = data.files.slice(0, 5).map(f => `
                <div class="memory-item" onclick="viewMemory('${f.name.replace('.md', '')}')">
                    <span class="memory-date">${f.date}</span>
                    <span class="memory-size">${formatSize(f.size)}</span>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty">No hi ha memòria</p>';
        }
    } catch (e) {
        document.getElementById('memory-list').innerHTML = '<p class="error">Error carregant memòria</p>';
    }
}

function viewMemory(date) {
    fetch(`${API_BASE}/memory/${date}`)
        .then(r => r.json())
        .then(data => {
            document.getElementById('memory-content').innerText = data.content || '';
            document.getElementById('memory-modal').classList.remove('hidden');
        });
}

function closeMemoryModal() {
    document.getElementById('memory-modal').classList.add('hidden');
}

function showAddMemory() {
    document.getElementById('add-memory-modal').classList.remove('hidden');
}

function closeAddMemoryModal() {
    document.getElementById('add-memory-modal').classList.add('hidden');
    document.getElementById('memory-note').value = '';
}

async function addMemory() {
    const note = document.getElementById('memory-note').value;
    const tag = document.getElementById('memory-tag').value;
    
    if (!note.trim()) {
        showToast('Escriu una nota', 'error');
        return;
    }
    
    try {
        await fetch(`${API_BASE}/memory?note=${encodeURIComponent(note)}&tag=${tag}`, { method: 'POST' });
        showToast('Nota guardada!', 'success');
        closeAddMemoryModal();
        loadMemory();
    } catch (e) {
        showToast('Error guardant nota', 'error');
    }
}

// ==================== UTILITIES ====================

function formatTime(timestamp) {
    if (!timestamp || timestamp === 'unknown') return 'N/A';
    try {
        const date = new Date(timestamp);
        return date.toLocaleString('ca');
    } catch {
        return timestamp;
    }
}

function formatSize(bytes) {
    if (bytes < 1024) return `${bytes}B`;
    if (bytes < 1024*1024) return `${(bytes/1024).toFixed(1)}KB`;
    return `${(bytes/(1024*1024)).toFixed(1)}MB`;
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `<i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i> ${message}`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

// Refresh button
document.getElementById('refresh-btn')?.addEventListener('click', loadDashboard);
