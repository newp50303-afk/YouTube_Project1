// Logs Management

async function loadLogs() {
    try {
        const statusFilter = document.getElementById('log-filter-status').value;
        const params = {};
        
        if (statusFilter) {
            params.status = statusFilter;
        }
        
        const logs = await API.getLogs(params);
        renderLogsTable(logs);
    } catch (error) {
        console.error('Error loading logs:', error);
        showMessage('Failed to load logs', 'error');
    }
}

function renderLogsTable(logs) {
    const tbody = document.getElementById('logs-tbody');
    
    if (logs.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading">No execution logs found.</td></tr>';
        return;
    }
    
    tbody.innerHTML = logs.map(log => {
        const duration = log.completed_at 
            ? calculateDuration(log.started_at, log.completed_at)
            : 'In progress...';
        
        return `
            <tr>
                <td>${log.id}</td>
                <td>${log.channel_id || 'System'}</td>
                <td>${log.job_type}</td>
                <td><span class="status-badge status-${log.status}">${log.status}</span></td>
                <td>${formatDate(log.started_at)}</td>
                <td>${duration}</td>
                <td>
                    ${log.error_message 
                        ? `<span style="color: #ef4444;">${log.error_message}</span>` 
                        : '<span style="color: #10b981;">Success</span>'}
                </td>
            </tr>
        `;
    }).join('');
}

function calculateDuration(start, end) {
    const startDate = new Date(start);
    const endDate = new Date(end);
    const diff = endDate - startDate;
    
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    
    if (hours > 0) {
        return `${hours}h ${minutes % 60}m`;
    } else if (minutes > 0) {
        return `${minutes}m ${seconds % 60}s`;
    } else {
        return `${seconds}s`;
    }
}
