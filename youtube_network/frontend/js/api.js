// API Client for YouTube Network Manager

const API_BASE = 'http://localhost:5000/api';

const API = {
    // Channels
    async getChannels() {
        const response = await fetch(`${API_BASE}/channels/`);
        return response.json();
    },

    async getChannel(id) {
        const response = await fetch(`${API_BASE}/channels/${id}`);
        return response.json();
    },

    async createChannel(data) {
        const response = await fetch(`${API_BASE}/channels/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return response.json();
    },

    async updateChannel(id, data) {
        const response = await fetch(`${API_BASE}/channels/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return response.json();
    },

    async deleteChannel(id) {
        const response = await fetch(`${API_BASE}/channels/${id}`, {
            method: 'DELETE'
        });
        return response.json();
    },

    async getChannelVideos(id) {
        const response = await fetch(`${API_BASE}/channels/${id}/videos`);
        return response.json();
    },

    // Execution
    async executeChannel(id) {
        const response = await fetch(`${API_BASE}/execution/channel/${id}`, {
            method: 'POST'
        });
        return response.json();
    },

    async executeAllChannels() {
        const response = await fetch(`${API_BASE}/execution/all`, {
            method: 'POST'
        });
        return response.json();
    },

    async getExecutionStatus() {
        const response = await fetch(`${API_BASE}/execution/status`);
        return response.json();
    },

    // Logs
    async getLogs(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const response = await fetch(`${API_BASE}/logs/?${queryString}`);
        return response.json();
    },

    async getLog(id) {
        const response = await fetch(`${API_BASE}/logs/${id}`);
        return response.json();
    },

    async getLogStats() {
        const response = await fetch(`${API_BASE}/logs/stats`);
        return response.json();
    },

    // System
    async getSystemStatus() {
        const response = await fetch(`${API_BASE}/system/status`);
        return response.json();
    },

    async getConfig() {
        const response = await fetch(`${API_BASE}/system/config`);
        return response.json();
    },

    async healthCheck() {
        const response = await fetch(`${API_BASE}/system/health`);
        return response.json();
    }
};
