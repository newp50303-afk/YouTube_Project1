// Main App Controller

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

async function initializeApp() {
    // Initialize WebSocket for real-time updates
    initializeWebSocket();
    
    // Load initial data
    await loadSystemStats();
    await loadChannels();
    await loadLogs();
    await loadSettings();
    
    // Setup event listeners
    setupEventListeners();
    
    // Auto-refresh
    setInterval(async () => {
        await loadSystemStats();
        
        // Refresh current tab
        const activeTab = document.querySelector('.tab-content.active').id;
        if (activeTab === 'tab-channels') {
            await loadChannels();
        } else if (activeTab === 'tab-logs') {
            await loadLogs();
        }
    }, 10000); // Refresh every 10 seconds
}

function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', function() {
            switchTab(this.dataset.tab);
        });
    });
    
    // Channel actions
    document.getElementById('btn-add-channel').addEventListener('click', openAddChannelModal);
    document.getElementById('btn-execute-all').addEventListener('click', executeAllChannels);
    document.getElementById('btn-refresh').addEventListener('click', loadChannels);
    
    // Logs actions
    document.getElementById('btn-refresh-logs').addEventListener('click', loadLogs);
    document.getElementById('log-filter-status').addEventListener('change', loadLogs);
    
    // Modal
    document.querySelector('.close').addEventListener('click', closeModal);
    document.getElementById('btn-cancel-modal').addEventListener('click', closeModal);
    
    // Close modal on outside click
    window.addEventListener('click', function(event) {
        const modal = document.getElementById('channel-modal');
        if (event.target === modal) {
            closeModal();
        }
    });
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
    
    // Update content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`tab-${tabName}`).classList.add('active');
    
    // Load data for tab
    if (tabName === 'channels') {
        loadChannels();
    } else if (tabName === 'logs') {
        loadLogs();
    } else if (tabName === 'settings') {
        loadSettings();
    }
}

async function loadSystemStats() {
    try {
        const status = await API.getSystemStatus();
        const logStats = await API.getLogStats();
        
        document.getElementById('stat-channels').textContent = status.channels.active || 0;
        document.getElementById('stat-videos').textContent = status.videos.total || 0;
        
        const successRate = logStats.total > 0 
            ? Math.round((logStats.success / logStats.total) * 100)
            : 0;
        document.getElementById('stat-success-rate').textContent = `${successRate}%`;
    } catch (error) {
        console.error('Error loading system stats:', error);
    }
}

async function loadSettings() {
    try {
        const config = await API.getConfig();
        
        document.getElementById('setting-scheduler-enabled').textContent = 
            config.scheduler.enabled ? 'Yes' : 'No';
        document.getElementById('setting-daily-run-time').textContent = 
            config.scheduler.daily_run_time;
        document.getElementById('setting-max-concurrent').textContent = 
            config.scheduler.max_concurrent_channels;
        document.getElementById('setting-video-duration').textContent = 
            `${config.content.video_duration_seconds[0]}-${config.content.video_duration_seconds[1]}s`;
        document.getElementById('setting-resolution').textContent = 
            config.content.resolution;
    } catch (error) {
        console.error('Error loading settings:', error);
    }
}

function initializeWebSocket() {
    try {
        const socket = io('http://localhost:5000');
        
        socket.on('connect', () => {
            console.log('WebSocket connected');
        });
        
        socket.on('execution_status', (data) => {
            console.log('Execution status:', data.message);
            showMessage(data.message, 'info');
        });
        
        socket.on('disconnect', () => {
            console.log('WebSocket disconnected');
        });
    } catch (error) {
        console.log('WebSocket not available:', error);
    }
}

function showMessage(message, type = 'info') {
    const container = document.getElementById('status-messages');
    const messageEl = document.createElement('div');
    messageEl.className = `status-message ${type}`;
    messageEl.textContent = message;
    
    container.appendChild(messageEl);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        messageEl.style.opacity = '0';
        setTimeout(() => messageEl.remove(), 300);
    }, 5000);
}

// Make functions globally available
window.executeChannel = executeChannel;
window.deleteChannel = deleteChannel;
window.editChannel = editChannel;
window.showMessage = showMessage;
