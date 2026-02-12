# API Documentation

Base URL: `http://localhost:5000/api`

## Channels

### Get All Channels
```http
GET /api/channels/
```

**Response:**
```json
[
  {
    "id": 1,
    "name": "Wildlife Lions",
    "niche": "Lions",
    "status": "active",
    "total_videos": 5,
    "last_run": "2024-01-15T10:30:00",
    "youtube_channel_id": null,
    "config": {}
  }
]
```

### Get Single Channel
```http
GET /api/channels/{id}
```

### Create Channel
```http
POST /api/channels/
Content-Type: application/json

{
  "name": "Ocean Creatures",
  "niche": "Deep Ocean",
  "status": "active",
  "daily_quota": 1,
  "youtube_channel_id": "UC..."
}
```

### Update Channel
```http
PUT /api/channels/{id}
Content-Type: application/json

{
  "status": "paused"
}
```

### Delete Channel
```http
DELETE /api/channels/{id}
```

### Get Channel Videos
```http
GET /api/channels/{id}/videos
```

## Execution

### Execute Single Channel
```http
POST /api/execution/channel/{id}
```

**Response:**
```json
{
  "message": "Execution started for channel 1",
  "status": "running"
}
```

### Execute All Active Channels
```http
POST /api/execution/all
```

### Get Execution Status
```http
GET /api/execution/status
```

## Logs

### Get Execution Logs
```http
GET /api/logs/?channel_id={id}&status={status}&limit={limit}
```

**Query Parameters:**
- `channel_id` (optional): Filter by channel
- `status` (optional): Filter by status (success, failed, running)
- `limit` (optional): Max results (default: 100)

**Response:**
```json
[
  {
    "id": 1,
    "channel_id": 1,
    "job_type": "manual",
    "status": "success",
    "started_at": "2024-01-15T10:30:00",
    "completed_at": "2024-01-15T10:35:00",
    "error_message": null,
    "details": {
      "video_id": 123
    }
  }
]
```

### Get Log Statistics
```http
GET /api/logs/stats
```

**Response:**
```json
{
  "total": 100,
  "success": 85,
  "failed": 10,
  "running": 5
}
```

## System

### Get System Status
```http
GET /api/system/status
```

**Response:**
```json
{
  "status": "running",
  "channels": {
    "total": 10,
    "active": 8
  },
  "videos": {
    "total": 50
  },
  "executions": {
    "success": 45,
    "failed": 5
  }
}
```

### Get Configuration
```http
GET /api/system/config
```

### Health Check
```http
GET /api/system/health
```

**Response:**
```json
{
  "status": "healthy"
}
```

## WebSocket Events

Connect to: `ws://localhost:5000`

### Events

**execution_status:**
```json
{
  "message": "Starting execution for Wildlife Lions"
}
```

## Error Responses

All endpoints return standard error responses:

```json
{
  "error": "Error message here"
}
```

**Status Codes:**
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error
