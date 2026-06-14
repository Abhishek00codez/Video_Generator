from __future__ import annotations

import json
import logging
import shutil
import uuid
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from pipeline import OUTPUT_DIR, ROOT, run_pipeline


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)

app = FastAPI(title="Autonomous Trending Video Creator")

STATIC_DIR = ROOT / "frontend"
STATIC_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/output", StaticFiles(directory=OUTPUT_DIR), name="output")

EXECUTOR = ThreadPoolExecutor(max_workers=1)
JOBS: dict[str, dict[str, object]] = {}


class CreateVideoRequest(BaseModel):
    mode: str = Field(default="trend", pattern="^(trend|story)$")
    topic: str | None = Field(default=None, max_length=220)
    story_prompt: str | None = Field(default=None, max_length=1800)
    language: str = Field(default="en", pattern="^(en|hi|es|fr|de|ja)$")
    target_duration_seconds: int = Field(default=45, ge=15, le=90)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/runs")
def list_runs() -> list[dict[str, object]]:
    runs = []
    for run_dir in sorted(OUTPUT_DIR.iterdir(), key=lambda path: path.stat().st_mtime, reverse=True):
        if not run_dir.is_dir():
            continue
        metadata_path = run_dir / "metadata.json"
        if not metadata_path.exists():
            continue
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            metadata = {}
        runs.append(
            {
                "id": run_dir.name,
                "title": metadata.get("title", run_dir.name),
                "topic": metadata.get("topic", ""),
                "mode": metadata.get("mode", "trend"),
                "created_at_utc": metadata.get("created_at_utc"),
                "video_url": f"/output/{run_dir.name}/final.mp4",
                "metadata_url": f"/output/{run_dir.name}/metadata.json",
            }
        )
    return runs[:20]


@app.post("/api/create")
def create_video(request: CreateVideoRequest) -> dict[str, object]:
    if request.mode == "story" and not (request.topic or request.story_prompt):
        raise HTTPException(status_code=400, detail="Story mode needs a topic or story idea.")

    job_id = uuid.uuid4().hex
    JOBS[job_id] = {
        "id": job_id,
        "status": "queued",
        "mode": request.mode,
        "topic": request.topic,
    }

    def worker() -> None:
        JOBS[job_id]["status"] = "running"
        try:
            result = run_pipeline(
                topic=request.topic,
                mode=request.mode,
                story_prompt=request.story_prompt,
                language=request.language,
                target_duration_seconds=request.target_duration_seconds,
            )
            relative_run = result.run_dir.name
            JOBS[job_id].update(
                {
                    "status": "complete",
                    "id": relative_run,
                    "job_id": job_id,
                    "topic": result.topic,
                    "title": result.title,
                    "mode": result.mode,
                    "video_url": f"/output/{relative_run}/final.mp4",
                    "metadata_url": f"/output/{relative_run}/metadata.json",
                    "script_url": f"/output/{relative_run}/script.txt",
                }
            )
        except Exception as exc:
            logging.exception("Video job failed")
            JOBS[job_id].update({"status": "failed", "error": str(exc)})

    future: Future[None] = EXECUTOR.submit(worker)
    JOBS[job_id]["future"] = future
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, object]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    return {key: value for key, value in job.items() if key != "future"}


@app.post("/api/create-sync")
def create_video_sync(request: CreateVideoRequest) -> dict[str, object]:
    if request.mode == "story" and not (request.topic or request.story_prompt):
        raise HTTPException(status_code=400, detail="Story mode needs a topic or story idea.")

    result = run_pipeline(
        topic=request.topic,
        mode=request.mode,
        story_prompt=request.story_prompt,
        language=request.language,
        target_duration_seconds=request.target_duration_seconds,
    )
    relative_run = result.run_dir.name
    return {
        "id": relative_run,
        "topic": result.topic,
        "title": result.title,
        "mode": result.mode,
        "video_url": f"/output/{relative_run}/final.mp4",
        "metadata_url": f"/output/{relative_run}/metadata.json",
        "script_url": f"/output/{relative_run}/script.txt",
    }


@app.delete("/api/runs/{run_id}")
def delete_run(run_id: str) -> dict[str, str]:
    run_dir = OUTPUT_DIR / run_id
    if not run_dir.exists():
        raise HTTPException(status_code=404, detail="Run not found.")
    if not run_dir.is_dir():
        raise HTTPException(status_code=400, detail="Invalid run ID.")

    try:
        shutil.rmtree(run_dir)
        return {"status": "deleted", "id": run_id}
    except Exception as exc:
        logging.exception("Could not delete run")
        raise HTTPException(status_code=500, detail=f"Could not delete run: {exc}")


@app.get("/api/stats")
def get_stats() -> dict[str, object]:
    runs = []
    total_size = 0
    total_duration = 0.0

    for run_dir in OUTPUT_DIR.iterdir():
        if not run_dir.is_dir():
            continue
        metadata_path = run_dir / "metadata.json"
        if not metadata_path.exists():
            continue

        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            runs.append(metadata)

            # Calculate directory size
            dir_size = sum(f.stat().st_size for f in run_dir.rglob("*") if f.is_file())
            total_size += dir_size

            # Sum durations
            if "duration_seconds" in metadata:
                total_duration += metadata["duration_seconds"]
        except (json.JSONDecodeError, OSError):
            pass

    return {
        "total_videos": len(runs),
        "total_size_mb": round(total_size / (1024 * 1024), 2),
        "total_duration_minutes": round(total_duration / 60, 1),
        "average_duration_seconds": round(total_duration / len(runs), 1) if runs else 0,
        "trend_videos": len([r for r in runs if r.get("mode") == "trend"]),
        "story_videos": len([r for r in runs if r.get("mode") == "story"]),
    }
