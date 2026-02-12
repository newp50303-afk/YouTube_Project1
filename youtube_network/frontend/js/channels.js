// Channels Management

let currentChannels = [];

async function loadChannels() {
    try {
        const channels = await API.getChannels();
        currentChannels = channels;
        renderChannelsTable(channels);
    } catch (error) {
        console.error('Error loading channels:', error);
        showMessage('Failed to load channels', 'error');
    }
}

function renderChannelsTable(channels) {
    const tbody = document.getElementById('channels-tbody');
    
    if (channels.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" class="loading">No channels yet. Click "Add Channel" to create one.</td></tr>';
        return;
    }
    
    tbody.innerHTML = channels.map(channel => `
        <tr>
            <td>${channel.id}</td>
            <td><strong>${channel.name}</strong></td>
            <td>${channel.niche}</td>
            <td><span class="status-badge status-${channel.status}">${channel.status}</span></td>
            <td>${channel.total_videos || 0}</td>
            <td>${channel.last_run ? formatDate(channel.last_run) : 'Never'}</td>
            <td class="actions">
                <button class="btn btn-small btn-success" onclick="executeChannel(${channel.id})">▶ Run</button>
                <button class="btn btn-small" onclick="editChannel(${channel.id})">Edit</button>
                <button class="btn btn-small btn-danger" onclick="deleteChannel(${channel.id})">Delete</button>
            </td>
        </tr>
    `).join('');
}

async function executeChannel(id) {
    if (!confirm('Start content creation for this channel?')) return;
    
    try {
        const result = await API.executeChannel(id);
        showMessage(`Execution started for channel ${id}`, 'success');
        setTimeout(loadChannels, 2000);
    } catch (error) {
        console.error('Error executing channel:', error);
        showMessage('Failed to execute channel', 'error');
    }
}

async function deleteChannel(id) {
    if (!confirm('Delete this channel? All videos and history will be removed.')) return;
    
    try {
        await API.deleteChannel(id);
        showMessage('Channel deleted successfully', 'success');
        loadChannels();
    } catch (error) {
        console.error('Error deleting channel:', error);
        showMessage('Failed to delete channel', 'error');
    }
}

function editChannel(id) {
    const channel = currentChannels.find(c => c.id === id);
    if (!channel) return;
    
    document.getElementById('modal-title').textContent = 'Edit Channel';
    document.getElementById('input-name').value = channel.name;
    document.getElementById('input-niche').value = channel.niche;
    document.getElementById('input-youtube-id').value = channel.youtube_channel_id || '';
    document.getElementById('input-status').value = channel.status;
    
    const form = document.getElementById('channel-form');
    form.onsubmit = async (e) => {
        e.preventDefault();
        await updateChannelSubmit(id);
    };
    
    openModal();
}

async function updateChannelSubmit(id) {
    const data = {
        name: document.getElementById('input-name').value,
        niche: document.getElementById('input-niche').value,
        youtube_channel_id: document.getElementById('input-youtube-id').value,
        status: document.getElementById('input-status').value
    };
    
    try {
        await API.updateChannel(id, data);
        showMessage('Channel updated successfully', 'success');
        closeModal();
        loadChannels();
    } catch (error) {
        console.error('Error updating channel:', error);
        showMessage('Failed to update channel', 'error');
    }
}

function openAddChannelModal() {
    document.getElementById('modal-title').textContent = 'Add Channel';
    document.getElementById('input-name').value = '';
    document.getElementById('input-niche').value = '';
    document.getElementById('input-youtube-id').value = '';
    document.getElementById('input-status').value = 'active';
    
    const form = document.getElementById('channel-form');
    form.onsubmit = async (e) => {
        e.preventDefault();
        await createChannelSubmit();
    };
    
    openModal();
}

async function createChannelSubmit() {
    const data = {
        name: document.getElementById('input-name').value,
        niche: document.getElementById('input-niche').value,
        youtube_channel_id: document.getElementById('input-youtube-id').value,
        status: document.getElementById('input-status').value
    };
    
    try {
        await API.createChannel(data);
        showMessage('Channel created successfully', 'success');
        closeModal();
        loadChannels();
    } catch (error) {
        console.error('Error creating channel:', error);
        showMessage('Failed to create channel', 'error');
    }
}

async function executeAllChannels() {
    if (!confirm('Start content creation for ALL active channels?')) return;
    
    try {
        await API.executeAllChannels();
        showMessage('Batch execution started for all active channels', 'success');
        setTimeout(loadChannels, 2000);
    } catch (error) {
        console.error('Error executing all channels:', error);
        showMessage('Failed to execute all channels', 'error');
    }
}

// Modal functions
function openModal() {
    document.getElementById('channel-modal').style.display = 'block';
}

function closeModal() {
    document.getElementById('channel-modal').style.display = 'none';
}

// Utility
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}
