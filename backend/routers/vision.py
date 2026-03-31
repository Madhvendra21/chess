"""
Vision processing router for ChessVision AI.
Handles both video upload and live camera detection flows.
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Optional, Callable
from datetime import datetime
import uuid

from services.processing.pipelines import VideoUploadPipeline, LiveDetectionPipeline
from services.fen.fen_generator import FENGenerator, FENStabilizer
from services.move.move_detector import MoveDetector, MoveStabilizer
from services.pgn.pgn_generator import PGNGenerator, SafePGNBuilder
from services.detection.frame_sampler import FrameSampler

router = APIRouter(prefix="/vision", tags=["vision"])

# In-memory job storage (replace with Redis/DB in production)
video_jobs = {}
live_sessions = {}


# Request/Response Models
class VideoUploadRequest(BaseModel):
    target_fps: float = 2.0
    fen_stability_threshold: int = 2


class VideoUploadResponse(BaseModel):
    job_id: str
    status: str
    message: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: float
    frames_processed: int
    moves_detected: int
    error: Optional[str] = None


class JobResultResponse(BaseModel):
    job_id: str
    status: str
    pgn: Optional[str] = None
    moves: List[str] = []
    final_fen: Optional[str] = None
    game_result: Optional[str] = None
    error: Optional[str] = None


class LiveStartRequest(BaseModel):
    session_id: Optional[str] = None
    target_fps: float = 5.0
    fen_stability_threshold: int = 5
    move_confirmation_frames: int = 3


class LiveStartResponse(BaseModel):
    session_id: str
    status: str
    message: str


class LiveFrameRequest(BaseModel):
    session_id: str
    frame_data: str  # Base64 encoded frame
    timestamp: Optional[float] = None


class LiveFrameResponse(BaseModel):
    session_id: str
    fen: Optional[str] = None
    fen_confidence: float = 0.0
    last_move: Optional[str] = None
    moves_count: int = 0
    processing_time_ms: float = 0.0


class LiveStateResponse(BaseModel):
    session_id: str
    current_fen: Optional[str] = None
    moves: List[str] = []
    pgn: Optional[str] = None
    is_active: bool = False
    frames_processed: int = 0


class LiveStopRequest(BaseModel):
    session_id: str


class LiveStopResponse(BaseModel):
    session_id: str
    status: str
    pgn: Optional[str] = None
    moves: List[str] = []
    message: str


# Video Upload Endpoints
@router.post("/upload", response_model=VideoUploadResponse)
async def upload_video(
    file: UploadFile = File(...),
    target_fps: float = Form(2.0),
    fen_stability_threshold: int = Form(2)
):
    """
    Upload a video for chess game processing.
    
    - **file**: Video file to process
    - **target_fps**: Frames per second to extract (default: 2)
    - **fen_stability_threshold**: Consecutive matches required for FEN confirmation (default: 2)
    """
    job_id = str(uuid.uuid4())
    
    # Initialize job
    video_jobs[job_id] = {
        "job_id": job_id,
        "status": "queued",
        "progress": 0.0,
        "frames_processed": 0,
        "moves_detected": 0,
        "file": file,
        "error": None,
        "result": None
    }
    
    # TODO: Trigger async processing here
    # For now, just acknowledge receipt
    
    return VideoUploadResponse(
        job_id=job_id,
        status="queued",
        message="Video uploaded successfully. Processing will begin shortly."
    )


@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """Get the current status of a video processing job."""
    if job_id not in video_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = video_jobs[job_id]
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        frames_processed=job["frames_processed"],
        moves_detected=job["moves_detected"],
        error=job.get("error")
    )


@router.get("/result/{job_id}", response_model=JobResultResponse)
async def get_job_result(job_id: str):
    """Get the final result of a completed video processing job."""
    if job_id not in video_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = video_jobs[job_id]
    
    if job["status"] not in ["completed", "failed"]:
        raise HTTPException(
            status_code=400, 
            detail=f"Job is still {job['status']}. Please check status endpoint."
        )
    
    return JobResultResponse(
        job_id=job_id,
        status=job["status"],
        pgn=job.get("result", {}).get("pgn") if job["result"] else None,
        moves=job.get("result", {}).get("moves", []) if job["result"] else [],
        final_fen=job.get("result", {}).get("final_fen") if job["result"] else None,
        game_result=job.get("result", {}).get("game_result") if job["result"] else None,
        error=job.get("error")
    )


# Live Detection Endpoints
@router.post("/live/start", response_model=LiveStartResponse)
async def start_live_detection(request: LiveStartRequest):
    """
    Start a new live camera detection session.
    
    - **session_id**: Optional custom session ID (auto-generated if not provided)
    - **target_fps**: Target frames per second for processing (default: 5)
    - **fen_stability_threshold**: Consecutive matches for FEN confirmation (default: 5)
    - **move_confirmation_frames**: Frames to confirm a move (default: 3)
    """
    session_id = request.session_id or str(uuid.uuid4())
    
    if session_id in live_sessions:
        raise HTTPException(status_code=400, detail="Session ID already exists")
    
    # Initialize session
    live_sessions[session_id] = {
        "session_id": session_id,
        "is_active": True,
        "pipeline": LiveDetectionPipeline(
            fps=request.target_fps,
            fen_stability_threshold=request.fen_stability_threshold,
            move_confirmation_frames=request.move_confirmation_frames
        ),
        "current_fen": None,
        "moves": [],
        "frames_processed": 0,
        "start_time": datetime.now()
    }
    
    return LiveStartResponse(
        session_id=session_id,
        status="active",
        message="Live detection session started successfully."
    )


@router.post("/live/frame", response_model=LiveFrameResponse)
async def process_live_frame(request: LiveFrameRequest):
    """Process a single frame from the live camera feed."""
    if request.session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[request.session_id]
    
    if not session["is_active"]:
        raise HTTPException(status_code=400, detail="Session is not active")
    
    # TODO: Decode frame_data from base64 and process
    # For now, return mock response
    
    session["frames_processed"] += 1
    
    return LiveFrameResponse(
        session_id=request.session_id,
        fen=None,  # Would be actual FEN from processing
        fen_confidence=0.0,
        last_move=None,
        moves_count=len(session["moves"]),
        processing_time_ms=0.0
    )


@router.get("/live/state/{session_id}", response_model=LiveStateResponse)
async def get_live_state(session_id: str):
    """Get the current state of a live detection session."""
    if session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[session_id]
    
    return LiveStateResponse(
        session_id=session_id,
        current_fen=session.get("current_fen"),
        moves=session.get("moves", []),
        pgn=None,  # Would be generated from moves
        is_active=session["is_active"],
        frames_processed=session["frames_processed"]
    )


@router.post("/live/stop", response_model=LiveStopResponse)
async def stop_live_detection(request: LiveStopRequest):
    """Stop a live detection session and return final results."""
    if request.session_id not in live_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = live_sessions[request.session_id]
    session["is_active"] = False
    
    # Generate final PGN
    pgn = None
    if session.get("moves"):
        builder = SafePGNBuilder()
        for move in session["moves"]:
            builder.add_move(move)
        pgn = builder.get_pgn()
    
    return LiveStopResponse(
        session_id=request.session_id,
        status="stopped",
        pgn=pgn,
        moves=session.get("moves", []),
        message="Live detection session stopped successfully."
    )