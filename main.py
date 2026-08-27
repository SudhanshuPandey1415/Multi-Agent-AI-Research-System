from pathlib import Path
from queue import Queue
from threading import Thread
import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import get_allowed_origins
from pipeline import run_research_pipeline


# ============================================================
# PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="Multi-Agent Research System",
    description="AI-powered research system using Gemini, Tavily and BeautifulSoup",
    version="1.0.0",
)


# ============================================================
# STATIC FILES
# ============================================================

app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)


# ============================================================
# CORS
# ============================================================

# The UI and API are served from the same origin in normal use. Additional
# browser origins must be explicitly listed in ALLOWED_ORIGINS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# REQUEST MODEL
# ============================================================

class ResearchRequest(BaseModel):
    topic: str


# ============================================================
# FRONTEND
# ============================================================

@app.get("/")
def home():
    return FileResponse(TEMPLATES_DIR / "index.html")


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "multi-agent-research-system",
    }


# ============================================================
# SERVER-SENT EVENTS
# ============================================================

def sse_event(event: str, data: dict) -> str:
    return (
        f"event: {event}\n"
        f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
    )


@app.post("/research/stream")
def research_stream(request: ResearchRequest):
    """
    Run the research pipeline in a background thread and stream
    real pipeline progress to the browser using SSE.
    """

    topic = request.topic.strip()

    if not topic:
        raise HTTPException(
            status_code=400,
            detail="Research topic cannot be empty.",
        )

    events = Queue()

    def send_progress(percent: int, stage: str, message: str):
        events.put({
            "type": "progress",
            "percent": percent,
            "stage": stage,
            "message": message,
        })

    def run_research():
        try:
            result = run_research_pipeline(
                topic,
                progress_callback=send_progress,
            )

            events.put({
                "type": "complete",
                "success": True,
                "topic": topic,
                "report": result.get("report", ""),
                "score": result.get("score", 0),
                "feedback": result.get("feedback", ""),
                "revisions": result.get("revisions", 0),
            })

        except Exception as exc:
            print("\nRESEARCH ERROR:")
            print(exc)
            print()

            events.put({
                "type": "error",
                "success": False,
                "message": str(exc),
            })

    Thread(
        target=run_research,
        daemon=True,
    ).start()

    def event_stream():
        while True:
            payload = events.get()

            if payload["type"] == "progress":
                yield sse_event("progress", payload)

            elif payload["type"] == "complete":
                yield sse_event("complete", payload)
                break

            elif payload["type"] == "error":
                yield sse_event("error", payload)
                break

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ============================================================
# NORMAL JSON API
# ============================================================

@app.post("/research")
def research(request: ResearchRequest):
    """
    Synchronous JSON endpoint retained for API testing and
    external clients that do not need streaming progress.
    """

    topic = request.topic.strip()

    if not topic:
        raise HTTPException(
            status_code=400,
            detail="Research topic cannot be empty.",
        )

    try:
        result = run_research_pipeline(topic)

        return {
            "success": True,
            "topic": topic,
            "report": result.get("report", ""),
            "score": result.get("score", 0),
            "feedback": result.get("feedback", ""),
            "revisions": result.get("revisions", 0),
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Research failed: {str(exc)}",
        )
