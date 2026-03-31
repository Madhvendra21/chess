"""
Processing Pipelines for Video Upload and Live Detection

Implements TWO distinct pipelines:
1. Video Upload Flow - Batch/async processing
2. Live Detection Flow - Real-time/near-real-time

Key Differences:
- Video: Full frame extraction, batch FEN generation, post-processing
- Live: Frame sampling, immediate FEN, stabilization before move detection
"""

import asyncio
import uuid
from typing import Optional, Callable, Dict, List, Any, AsyncIterator
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import logging

from ..detection.frame_sampler import FrameSampler
from ..fen.fen_generator import FENGenerator, FENStabilizer, PieceDetection
from ..move.move_detector import MoveDetector, MoveStabilizer, MoveSequenceValidator
from ..pgn.pgn_generator import PGNGenerator, SafePGNBuilder


logger = logging.getLogger(__name__)


class JobStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ProcessingResult:
    """Result from video/live processing"""
    job_id: str
    status: JobStatus
    pgn: Optional[str] = None
    moves: List[Dict] = field(default_factory=list)
    final_fen: Optional[str] = None
    game_result: Optional[Dict] = None
    error: Optional[str] = None
    progress: float = 0.0  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# VIDEO UPLOAD PIPELINE (Batch/Async)
# ============================================================================

class VideoUploadPipeline:
    """
    Pipeline for processing uploaded chess videos.
    
    Flow:
    1. Extract frames from video
    2. Batch process frames through YOLO
    3. Generate FEN for each frame
    4. Run move detection on complete sequence
    5. Generate final PGN
    
    Characteristics:
    - Can use higher quality/detailed processing
    - Full frame extraction for completeness
    - Post-processing optimization
    - Async job tracking
    """
    
    def __init__(
        self,
        frame_extraction_fps: float = 2.0,  # Extract 2 frames per second
        batch_size: int = 10,
        stabilization_threshold: int = 2
    ):
        self.frame_extraction_fps = frame_extraction_fps
        self.batch_size = batch_size
        
        self.fen_generator = FENGenerator()
        self.fen_stabilizer = FENStabilizer(
            stabilization_threshold=stabilization_threshold
        )
        self.move_validator = MoveSequenceValidator()
        self.pgn_builder = SafePGNBuilder()
        
        self._jobs: Dict[str, ProcessingResult] = {}
        
    async def submit_job(self, video_path: str) -> str:
        """
        Submit video for processing.
        Returns job_id for tracking.
        """
        job_id = str(uuid.uuid4())
        
        result = ProcessingResult(
            job_id=job_id,
            status=JobStatus.PENDING
        )
        self._jobs[job_id] = result
        
        # Start processing in background
        asyncio.create_task(self._process_video(job_id, video_path))
        
        return job_id
    
    async def _process_video(self, job_id: str, video_path: str):
        """Main processing loop for video"""
        result = self._jobs[job_id]
        result.status = JobStatus.PROCESSING
        
        try:
            # Step 1: Extract frames
            logger.info(f"[{job_id}] Extracting frames from {video_path}")
            frames = await self._extract_frames(video_path)
            result.progress = 0.1
            
            # Step 2: Batch YOLO detection
            logger.info(f"[{job_id}] Running YOLO detection")
            detections_per_frame = await self._batch_detect(frames)
            result.progress = 0.4
            
            # Step 3: Generate FENs with stabilization
            logger.info(f"[{job_id}] Generating FENs")
            fens = self._generate_fens_batch(detections_per_frame)
            result.progress = 0.6
            
            # Step 4: Detect moves
            logger.info(f"[{job_id}] Detecting moves")
            moves = self._detect_moves_from_fens(fens)
            result.progress = 0.8
            
            # Step 5: Build PGN
            logger.info(f"[{job_id}] Building PGN")
            pgn = self._build_pgn(moves)
            result.progress = 1.0
            
            # Update result
            result.pgn = pgn
            result.moves = [self._move_to_dict(m) for m in moves]
            result.final_fen = self.move_validator.board.fen()
            result.status = JobStatus.COMPLETED
            
        except Exception as e:
            logger.error(f"[{job_id}] Processing failed: {e}")
            result.status = JobStatus.FAILED
            result.error = str(e)
    
    async def _extract_frames(self, video_path: str) -> List[Any]:
        """Extract frames from video at specified FPS"""
        # Implementation would use cv2 or similar
        # For now, placeholder
        sampler = FrameSampler(target_fps=self.frame_extraction_fps)
        # frames = sampler.extract_from_video(video_path)
        return []
    
    async def _batch_detect(self, frames: List[Any]) -> List[List[PieceDetection]]:
        """Run YOLO detection on frames in batches"""
        all_detections = []
        
        for i in range(0, len(frames), self.batch_size):
            batch = frames[i:i + self.batch_size]
            # Run detection on batch
            # batch_detections = yolo_model.detect(batch)
            all_detections.extend([[] for _ in batch])  # Placeholder
            
        return all_detections
    
    def _generate_fens_batch(
        self, 
        detections_per_frame: List[List[PieceDetection]]
    ) -> List[str]:
        """Generate FENs from detections with stabilization"""
        fens = []
        self.fen_stabilizer.reset()
        
        for detections in detections_per_frame:
            # Generate candidate FEN
            candidate = self.fen_generator.generate_fen(detections)
            
            # Stabilize
            stabilized = self.fen_stabilizer.update(candidate)
            
            if stabilized:
                fens.append(stabilized.fen)
            elif fens:
                # Use last stable FEN if not stabilized yet
                fens.append(fens[-1])
            else:
                fens.append(candidate.fen)
        
        return fens
    
    def _detect_moves_from_fens(self, fens: List[str]) -> List[Any]:
        """Detect moves from sequence of FENs"""
        moves = []
        
        for i in range(1, len(fens)):
            prev_fen = fens[i-1]
            curr_fen = fens[i]
            
            detector = MoveDetector()
            move = detector.detect_move(prev_fen, curr_fen, timestamp=i)
            
            if move:
                # Validate against sequence
                is_valid, _ = self.move_validator.validate_next_move(move)
                if is_valid:
                    moves.append(move)
        
        return moves
    
    def _build_pgn(self, moves: List[Any]) -> str:
        """Build PGN from detected moves"""
        self.pgn_builder.reset()
        
        for move in moves:
            self.pgn_builder.pgn_gen.add_move(move.move_uci, move.fen_before)
        
        result = self.pgn_builder.get_pgn_with_errors()
        return result["pgn"]
    
    def _move_to_dict(self, move: Any) -> Dict:
        """Convert move object to dictionary"""
        return {
            "uci": move.move_uci,
            "san": move.move_san,
            "fen_before": move.fen_before,
            "fen_after": move.fen_after,
            "is_capture": move.is_capture,
            "is_castling": move.is_castling,
            "timestamp": move.timestamp
        }
    
    def get_status(self, job_id: str) -> Optional[ProcessingResult]:
        """Get current status of processing job"""
        return self._jobs.get(job_id)


# ============================================================================
# LIVE DETECTION PIPELINE (Real-time)
# ============================================================================

class LiveDetectionPipeline:
    """
    Pipeline for real-time/live chess detection.
    
    Flow:
    1. Sample frames from webcam stream
    2. Run YOLO on sampled frames
    3. Generate FEN immediately
    4. Stabilize FEN before triggering move detection
    5. Only confirm move when board stabilizes
    
    Characteristics:
    - Low latency prioritized
    - Frame sampling to reduce processing load
    - Aggressive stabilization before move detection
    - Real-time feedback to user
    """
    
    def __init__(
        self,
        target_fps: float = 5.0,  # Process 5 frames per second
        fen_stabilization_threshold: int = 5,  # Require more stability for live
        move_confirmation_threshold: int = 3,
        cooldown_frames: int = 10
    ):
        self.target_fps = target_fps
        
        self.frame_sampler = FrameSampler(target_fps=target_fps)
        
        self.fen_generator = FENGenerator()
        self.fen_stabilizer = FENStabilizer(
            history_size=15,  # Longer history for live
            stabilization_threshold=fen_stabilization_threshold,
            confidence_threshold=0.5
        )
        
        self.move_stabilizer = MoveStabilizer(
            confirmation_threshold=move_confirmation_threshold,
            cooldown_frames=cooldown_frames
        )
        
        self.pgn_builder = SafePGNBuilder()
        
        self._is_running = False
        self._current_fen: Optional[str] = None
        self._confirmed_moves: List[Any] = []
        self._callbacks: List[Callable] = []
        
    async def start(self, frame_source: Callable[[], Any]):
        """
        Start live detection from frame source.
        
        frame_source: Callable that returns frames (e.g., from webcam)
        """
        self._is_running = True
        self._reset_state()
        
        last_process_time = 0
        
        while self._is_running:
            try:
                # Get frame
                frame = frame_source()
                if frame is None:
                    await asyncio.sleep(0.001)
                    continue
                
                # Process frame
                await self._process_frame(frame, last_process_time)
                last_process_time = asyncio.get_event_loop().time()
                
                # Maintain target FPS
                await asyncio.sleep(1.0 / self.target_fps)
                
            except Exception as e:
                logger.error(f"Live processing error: {e}")
                await asyncio.sleep(0.1)
    
    async def _process_frame(self, frame: Any, frame_number: int):
        """Process single frame through pipeline"""
        timestamp = frame_number / self.target_fps
        
        # Step 1: YOLO Detection
        detections = await self._detect_frame(frame)
        
        # Step 2: Generate FEN
        candidate = self.fen_generator.generate_fen(detections)
        candidate.timestamp = timestamp
        
        # Step 3: Stabilize FEN
        stabilized = self.fen_stabilizer.update(candidate)
        
        if stabilized:
            self._current_fen = stabilized.fen
            
            # Step 4: Check for move
            detected_move = self.move_stabilizer.process_fen(
                stabilized.fen, 
                timestamp
            )
            
            if detected_move:
                # Step 5: Add to PGN
                self._confirmed_moves.append(detected_move)
                self.pgn_builder.add_move_safe(
                    detected_move.move_uci,
                    detected_move.move_san,
                    detected_move.fen_before,
                    detected_move.fen_after,
                    timestamp
                )
                
                # Notify callbacks
                await self._notify_move_detected(detected_move)
    
    async def _detect_frame(self, frame: Any) -> List[PieceDetection]:
        """Run YOLO detection on single frame"""
        # Placeholder - would call actual YOLO model
        # return yolo_model.detect(frame)
        return []
    
    async def _notify_move_detected(self, move: Any):
        """Notify all registered callbacks of new move"""
        for callback in self._callbacks:
            try:
                if asyncio.iscoroutinefunction(callback):
                    await callback(move)
                else:
                    callback(move)
            except Exception as e:
                logger.error(f"Callback error: {e}")
    
    def stop(self):
        """Stop live detection"""
        self._is_running = False
    
    def _reset_state(self):
        """Reset all state for new session"""
        self.fen_stabilizer.reset()
        self.move_stabilizer.reset()
        self.pgn_builder.reset()
        self._current_fen = None
        self._confirmed_moves.clear()
    
    def register_callback(self, callback: Callable):
        """Register callback for move detection events"""
        self._callbacks.append(callback)
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get current detection state"""
        pgn_result = self.pgn_builder.get_pgn_with_errors()
        
        return {
            "current_fen": self._current_fen,
            "confirmed_moves": len(self._confirmed_moves),
            "pgn": pgn_result["pgn"],
            "is_running": self._is_running,
            "stable_fen": self.fen_stabilizer.last_stable_fen
        }
    
    def get_current_fen(self) -> Optional[str]:
        """Get the current stabilized FEN"""
        return self._current_fen


# ============================================================================
# PIPELINE FACTORY
# ============================================================================

class PipelineFactory:
    """Factory for creating appropriate pipeline"""
    
    @staticmethod
    def create_video_pipeline(
        fps: float = 2.0,
        batch_size: int = 10
    ) -> VideoUploadPipeline:
        """Create video upload pipeline"""
        return VideoUploadPipeline(
            frame_extraction_fps=fps,
            batch_size=batch_size
        )
    
    @staticmethod
    def create_live_pipeline(
        fps: float = 5.0
    ) -> LiveDetectionPipeline:
        """Create live detection pipeline"""
        return LiveDetectionPipeline(target_fps=fps)