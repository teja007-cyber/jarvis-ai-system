const API_BASE = window.location.origin;

// State management
let isProcessing = false;
let startTime = Date.now();

// DOM Elements
const systemStatusEl = document.getElementById('system-status');
const uptimeEl = document.getElementById('uptime');
const agentGridEl = document.getElementById('agent-grid');
const activeAgentsCountEl = document.getElementById('active-agents');
const terminalOutputEl = document.getElementById('terminal-output');
const commandForm = document.getElementById('command-form');
const commandInput = document.getElementById('command-input');
const logContentEl = document.getElementById('log-content');

// --- Initialization ---

function init() {
    updateUptime();
    setInterval(updateUptime, 1000);
    
    // Initial status fetch
    fetchStatus();
    setInterval(fetchStatus, 3000); // Poll status every 3s
    
    // Initial logs fetch
    fetchLogs();
    setInterval(fetchLogs, 5000); // Poll logs every 5s
    
    // Command handling
    commandForm.addEventListener('submit', handleCommand);
}

// --- UI Updates ---

function updateUptime() {
    const diff = Math.floor((Date.now() - startTime) / 1000);
    const hrs = String(Math.floor(diff / 3600)).padStart(2, '0');
    const mins = String(Math.floor((diff % 3600) / 60)).padStart(2, '0');
    const secs = String(diff % 60).padStart(2, '0');
    uptimeEl.textContent = `${hrs}:${mins}:${secs}`;
}

async function fetchStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        // Update Global Status
        const apiStatus = data.api_status || 'initializing';
        systemStatusEl.textContent = apiStatus.toUpperCase();
        systemStatusEl.className = `value status-${apiStatus}`;
        
        // Update Agents
        if (data.agents) {
            updateAgentGrid(data.agents);
            activeAgentsCountEl.textContent = data.total_registered || Object.keys(data.agents).length;
        }
    } catch (err) {
        console.error('Status fetch failed:', err);
        systemStatusEl.textContent = 'DISCONNECTED';
        systemStatusEl.className = 'value status-error';
    }
}

function updateAgentGrid(agents) {
    const agentsArray = Object.entries(agents);
    
    // If first time or count changed, rebuild grid
    if (agentGridEl.children.length === 0 || agentGridEl.querySelector('.agent-placeholder')) {
        agentGridEl.innerHTML = '';
        agentsArray.forEach(([name, status]) => {
            const card = document.createElement('div');
            card.className = 'agent-card';
            card.id = `agent-${name}`;
            card.innerHTML = `
                <div class="agent-name">${name.replace('_', ' ')}</div>
                <div class="agent-stat-bar">
                    <div class="stat-fill ${status === 'Ready' ? 'stat-ready' : 'stat-busy'}"></div>
                </div>
            `;
            agentGridEl.appendChild(card);
        });
    } else {
        // Otherwise just update statuses
        agentsArray.forEach(([name, status]) => {
            const card = document.getElementById(`agent-${name}`);
            if (card) {
                const fill = card.querySelector('.stat-fill');
                fill.className = `stat-fill ${status === 'Ready' ? 'stat-ready' : 'stat-busy'}`;
            }
        });
    }
}

async function fetchLogs() {
    try {
        const response = await fetch(`${API_BASE}/logs?lines=20`);
        const text = await response.text();
        logContentEl.textContent = text || 'Waiting for system activity...';
        // Auto scroll to bottom
        const container = document.getElementById('log-container');
        container.scrollTop = container.scrollHeight;
    } catch (err) {
        logContentEl.textContent = 'Error fetching logs.';
    }
}

// --- Command Handling ---

async function handleCommand(e) {
    e.preventDefault();
    const cmd = commandInput.value.trim();
    if (!cmd || isProcessing) return;
    
    // Add user line
    addTerminalLine(`> ${cmd}`, 'user');
    commandInput.value = '';
    isProcessing = true;
    
    try {
        addTerminalLine('Interpreting neural intent and formulating plan...', 'system');
        
        const response = await fetch(`${API_BASE}/process`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({request: cmd})
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            addTerminalLine(`Optimization complete. Result: ${data.message || 'Success'}`, 'system');
            if (data.plan || data.tasks) {
                addTerminalLine(JSON.stringify(data.plan || data.tasks, null, 2), 'json');
            }
        } else {
            addTerminalLine(`Processing Error: ${data.detail || data.error || 'Unknown error'}`, 'error');
        }
    } catch (err) {
        addTerminalLine(`Connection fault: ${err.message}`, 'error');
    } finally {
        isProcessing = false;
        const container = document.getElementById('terminal-output');
        container.scrollTop = container.scrollHeight;
    }
}

function addTerminalLine(text, type) {
    const line = document.createElement('div');
    line.className = `line ${type}`;
    line.textContent = text;
    terminalOutputEl.appendChild(line);
    
    // Remove old lines if too many
    while (terminalOutputEl.children.length > 50) {
        terminalOutputEl.removeChild(terminalOutputEl.firstChild);
    }
    
    terminalOutputEl.scrollTop = terminalOutputEl.scrollHeight;
}

// Start
init();
