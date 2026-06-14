# API Documentation

## Base URLs
- Backend: `http://127.0.0.1:8000`
- Frontend: `http://127.0.0.1:3000`

## Endpoints

### 1. Create Video
**POST** `/api/create`

Create a new video with automatic or manual mode.

**Request Body:**
```json
{
  "mode": "trend|story",
  "topic": "optional topic string",
  "story_prompt": "optional story details",
  "language": "en|hi|es|fr|de|ja",
  "target_duration_seconds": 45
}
```

**Parameters:**
- `mode` (string, required): Either "trend" for auto-discovery or "story" for manual input
- `topic` (string, optional): Topic for the video. If empty in trend mode, uses auto-discovery
- `story_prompt` (string, optional): Story details or background for storytelling mode
- `language` (string, optional, default: "en"): Language for voiceover
  - "en": English
  - "hi": Hindi
  - "es": Spanish
  - "fr": French
  - "de": German
  - "ja": Japanese
- `target_duration_seconds` (integer, optional, default: 45): Video duration (15-90 seconds)

**Response:**
```json
{
  "job_id": "unique_job_identifier",
  "status": "queued"
}
```

**Status Codes:**
- `200`: Video creation started
- `400`: Invalid request parameters
- `500`: Server error

---

### 2. Get Job Status
**GET** `/api/jobs/{job_id}`

Poll the status of a video creation job.

**Response (Queued/Running):**
```json
{
  "id": "job_id",
  "status": "queued|running",
  "mode": "trend|story",
  "topic": "topic name"
}
```

**Response (Complete):**
```json
{
  "id": "run_directory_name",
  "job_id": "original_job_id",
  "status": "complete",
  "mode": "trend|story",
  "topic": "topic name",
  "title": "generated title",
  "video_url": "/output/run_id/final.mp4",
  "metadata_url": "/output/run_id/metadata.json",
  "script_url": "/output/run_id/script.txt"
}
```

**Response (Failed):**
```json
{
  "status": "failed",
  "error": "error message"
}
```

---

### 3. List Recent Runs
**GET** `/api/runs`

Get list of recently generated videos (last 20).

**Response:**
```json
[
  {
    "id": "20260614-070119-robot-learning",
    "title": "A Lonely Robot Learning Friendship",
    "topic": "A lonely robot learning friendship",
    "mode": "story",
    "created_at_utc": "2026-06-14T07:01:19.123456+00:00",
    "video_url": "/output/20260614-070119-robot-learning/final.mp4",
    "metadata_url": "/output/20260614-070119-robot-learning/metadata.json"
  }
]
```

---

### 4. Get Statistics
**GET** `/api/stats`

Get aggregate statistics about all generated videos.

**Response:**
```json
{
  "total_videos": 10,
  "total_size_mb": 245.5,
  "total_duration_minutes": 7.5,
  "average_duration_seconds": 45.3,
  "trend_videos": 6,
  "story_videos": 4
}
```

---

### 5. Delete Run
**DELETE** `/api/runs/{run_id}`

Delete a specific video run and all associated files.

**Response:**
```json
{
  "status": "deleted",
  "id": "run_id"
}
```

**Status Codes:**
- `200`: Run successfully deleted
- `404`: Run not found
- `500`: Server error during deletion

---

## File Serving

All generated video files and metadata are served under `/output/`:

- **Video**: `/output/{run_id}/final.mp4`
- **Metadata**: `/output/{run_id}/metadata.json`
- **Script**: `/output/{run_id}/script.txt`
- **Trend Data**: `/output/{run_id}/trend.json`
- **Frames**: `/output/{run_id}/frames/frame_*.png`

---

## Polling Pattern

For long-running video generation:

```javascript
async function pollJob(jobId) {
  for (let attempt = 0; attempt < 180; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 2500));
    
    const response = await fetch(`/api/jobs/${jobId}`);
    const job = await response.json();
    
    if (job.status === 'complete') {
      return job;
    } else if (job.status === 'failed') {
      throw new Error(job.error);
    }
  }
  throw new Error('Job timeout');
}
```

---

## Error Handling

All errors follow this format:

```json
{
  "detail": "Error message explaining what went wrong"
}
```

Common errors:
- `"Story mode needs a topic or story idea"` - Missing required fields
- `"Could not load recent runs"` - Database/filesystem error
- `"Run not found"` - Requested run ID doesn't exist

---

## Rate Limiting

No built-in rate limiting. The system processes one video at a time (single-worker ThreadPoolExecutor).

---

## Authentication

Currently no authentication. For production, add:
- API key validation
- JWT tokens
- Rate limiting per user
- Request logging

---

## Examples

### Create Auto-Trend Video
```bash
curl -X POST http://127.0.0.1:8000/api/create \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "trend"
  }'
```

### Create Story Video
```bash
curl -X POST http://127.0.0.1:8000/api/create \
  -H "Content-Type: application/json" \
  -d '{
    "mode": "story",
    "topic": "A robot learning friendship",
    "story_prompt": "A lonely robot discovers music and makes its first friend",
    "language": "en",
    "target_duration_seconds": 60
  }'
```

### Poll Job Status
```bash
curl http://127.0.0.1:8000/api/jobs/abc123def456
```

### List Runs
```bash
curl http://127.0.0.1:8000/api/runs
```

### Get Stats
```bash
curl http://127.0.0.1:8000/api/stats
```

### Delete Run
```bash
curl -X DELETE http://127.0.0.1:8000/api/runs/20260614-070119-robot-learning
```
