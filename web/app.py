import asyncio
import threading
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

from web.collector import collect_outputs
from web.runner import run_pipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = Path(__file__).resolve().parent / "public"

app = FastAPI(title="Reuven Web Engine")

# In-memory job store: jobId -> {status, started_at, result, error}
JOBS: dict[str, dict] = {}


class RunRequest(BaseModel):
    topic: str

    @field_validator("topic")
    @classmethod
    def topic_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("topic must not be empty")
        return v.strip()


def _run_job(job_id: str, topic: str) -> None:
    """Execute the pipeline in a background thread and store the result."""
    try:
        asyncio.run(run_pipeline(topic))
        outputs = collect_outputs(PROJECT_ROOT, JOBS[job_id]["started_at"])
        JOBS[job_id]["result"] = {"topic": topic, **outputs}
        JOBS[job_id]["status"] = "done"
    except Exception as exc:  # noqa: BLE001 - surface any failure to the client
        JOBS[job_id]["status"] = "error"
        JOBS[job_id]["error"] = str(exc)


@app.post("/api/run")
def run(req: RunRequest) -> dict:
    job_id = uuid.uuid4().hex
    JOBS[job_id] = {
        "status": "running",
        "started_at": time.time(),
        "result": None,
        "error": None,
    }
    threading.Thread(target=_run_job, args=(job_id, req.topic), daemon=True).start()
    return {"jobId": job_id}


@app.get("/api/status/{job_id}")
def status(job_id: str) -> dict:
    job = JOBS.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")
    return {"status": job["status"], "error": job["error"]}


@app.get("/api/result/{job_id}")
def result(job_id: str) -> dict:
    job = JOBS.get(job_id)
    if job is None or job["result"] is None:
        raise HTTPException(status_code=404, detail="result not ready")
    return job["result"]


@app.get("/")
def index() -> FileResponse:
    return FileResponse(PUBLIC_DIR / "index.html")


# Static assets (styles.css, app.js). Mounted last so /api/* takes precedence.
app.mount("/", StaticFiles(directory=str(PUBLIC_DIR)), name="static")
