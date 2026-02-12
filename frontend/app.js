/**
 * Claw Dashboard - Main Application
 */

const API_BASE = 'http://localhost:8000/api';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    setInterval(loadDashboard, 30000); // Refresh every 30s
});

async function loadDashboard() {
    await Promise.all([
        loadProjects(),
        loadCronJobs(),
        loadSessions(),
        loadMemory()
    ]);
}

// ==================== PROJECTS ====================

async function loadProjects() {
    try {
        const response = await fetch(`${API_BASE}/projects/`);
        const data = await response.json();
        
        const container = document.getElementById('projects-list');
        if (data.projects && data.projects.length > 0) {
            container.innerHTML = data.projects.map(p => `
                <div class="project-card">
                    <h3>${p.name}</h3>
                    <p>${p.description || 'Sense descripció'}</p>
                    <button class="btn-small" onclick="gitStatus('${p.name}')">
                        <i class="fas fa-code-branch"></i> Status
                    </button>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p class="empty">No hi ha projectes</p>';
        }
    } catch (e) {
        document.getElementById('projects-list').innerHTML = '<p class="error">Error carregant projectes</p>';
    }
}

// ==================== CRON JOBS ====================

async function loadCronJobs() {
    try {
        const response = await fetch(`${API_BASE}/cron/`);
        const data = await response.json();
        
        const container = document.getElementById('cron-list');
        if (data.jobs && data.jobs.length > 0) {
            container.innerHTML = data.jobs.map(job => `
                <div class="cron-item ${job.enabled ? '' : 'disabled'}">
                    <div class="cron-info">
                        <strong>${job.name || job.id}</strong>
                        <span class="cron-schedule">${job.schedule?.expr || 'N/A'}</span>
                    </div>
                    <div class="cron-actions">
                        <button class="btn-small" onclick="runCron('${job.id}')">
                            <i class="fas fa-play"></i>
                        </button>
                        <button class="btn-small" onclick="toggleCron('${job.id}', ${!job.enabled})">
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
        const response = await fetch(`${API_BASE}/sessions/`);
        const data = await response.json();
        
        const container = document.getElementById('sessions-list');
        if (data.sessions && data.sessions.length > 0) {
            container.innerHTML = data.sessions.map(s => `
                <div class="session-item">
                    <span class="session-name">${s.session}</span>
                    <span class="session-time">${s.last_activity || 'N/A'}</span>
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
        const response = await fetch(`${API_BASE}/memory/`);
        const data = await response.json();
        
        const container = document.getElementById('memory-list');
        if (data.files && data.files.length > 0) {
            container.innerHTML = data.files.slice(0, 5).map(f => `
                <div class="memory-item" onclick="viewMemory('${f.name.replace('.md', '')}')">
                    <span class="memory-date">${f.date}</span>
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
    // Show memory content modal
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

// ==================== UTILITIES ====================

async function gitStatus(projectName) {
    try {
        const response = await fetch(`${API_BASE}/projects/${projectName}/git?command=status`);
        const data = await response.json();
        alert(data.output || 'Error');
    } catch (e) {
        showToast('Error', 'error');
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    
    setTimeout(() => toast.remove(), 4000);
}

// Refresh button
document.getElementById('refresh-btn')?.addEventListener('click', loadDashboard);
