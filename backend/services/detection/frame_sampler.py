"""
Frame Sampling Strategy for Video Processing

Differences between Live and Upload flows:
- Live: Adaptive sampling based on board stability, prioritize low latency
- Upload: Aggressive sampling for accuracy, can afford processing time
"""

import time
from dataclasses import dataclass
from typing import Optional, Callable
from collections import deque


@dataclass
class FrameSample:
    """Represents a sampled frame with metadata"""
    frame_index: int
    timestamp: float
    image_data: bytes  # or numpy array reference
    confidence: float = 0.0


class FrameSampler:
    """
    Intelligent frame sampling to avoid processing every frame.
    
    Strategy:
    1. Skip frames during rapid motion (board is unstable)
    2. Sample more frequently when board stabilizes
    3. Minimum guaranteed sampling rate to catch quick moves
    """
    
    def __init__(
        self,
        target_fps: float = 5.0,  # Target processing rate
        min_fps: float = 2.0,     # Minimum guaranteed rate
        motion_threshold: float = 0.15,  # Pixel change ratio threshold
        stability_window: int = 3   # Frames to consider for stability
    ):
        self.target_interval = 1.0 / target_fps
        self.min_interval = 1.0 / min_fps
        self.motion_threshold = motion_threshold
        self.stability_window = stability_window
        
        self.last_sample_time = 0.0
        self.last_frame_hash: Optional[str] = None
        self.motion_history: deque = deque(maxlen=stability_window)
        self.consecutive_stable = 0
        
    def should_sample(self, frame_index: int, current_time: float) -> bool:
        """Determine if current frame should be processed"""
        time_since_last = current_time - self.last_sample_time
        
        # Always sample at minimum rate
        if time_since_last >= self.min_interval:
            return True
            
        # Sample at target rate if stable
        if time_since_last >= self.target_interval and self.is_stable():
            return True
            
        return False
    
    def is_stable(self) -> bool:
        """Check if board state has been stable recently"""
        if len(self.motion_history) < self.stability_window:
            return True  # Not enough data, assume stable
        
        # Stable if recent frames show low motion
        recent_motion = sum(self.motion_history) / len(self.motion_history)
        return recent_motion < self.motion_threshold
    
    def record_sample(self, timestamp: float, frame_hash: str):
        """Record that a sample was taken"""
        self.last_sample_time = timestamp
        
        if self.last_frame_hash is not None:
            # Simple hash difference as motion metric
            motion = self._calculate_motion(frame_hash, self.last_frame_hash)
            self.motion_history.append(motion)
        
        self.last_frame_hash = frame_hash
    
    def _calculate_motion(self, hash1: str, hash2: str) -> float:
        """Calculate motion between two frame hashes (0.0 - 1.0)"""
        if len(hash1) != len(hash2):
            return 1.0
        
        diff = sum(c1 != c2 for c1, c2 in zip(hash1, hash2))
        return diff / len(hash1)


class LiveFrameSampler(FrameSampler):
    """
    Optimized for live camera detection.
    
    Priorities:
    1. Low latency (respond quickly to moves)
    2. Skip processing when board hasn't changed
    3. Aggressive sampling during known transition periods
    """
    
    def __init__(self):
        super().__init__(
            target_fps=8.0,   # Higher for live to catch moves quickly
            min_fps=3.0,      # Ensure we don't miss anything
            motion_threshold=0.08,  # More sensitive to changes
            stability_window=5
        )
        self.pending_move_detected = False
        
    def mark_pending_move(self):
        """Called when a move might be in progress"""
        self.pending_move_detected = True
        
    def should_sample(self, frame_index: int, current_time: float) -> bool:
        # Aggressive sampling when move pending
        if self.pending_move_detected:
            time_since_last = current_time - self.last_sample_time
            if time_since_last >= 0.1:  # 10 FPS during pending move
                self.pending_move_detected = False
                return True
        
        return super().should_sample(frame_index, current_time)


class UploadFrameSampler(FrameSampler):
    """
    Optimized for video file processing.
    
    Priorities:
    1. Accuracy (don't miss any board states)
    2. Can afford to process more frames
    3. Batch processing friendly
    """
    
    def __init__(self):
        super().__init__(
            target_fps=10.0,  # Higher for upload
            min_fps=5.0,
            motion_threshold=0.20,  # Less sensitive (more frames = more data)
            stability_window=10     # Larger window for smoother detection
        )
        self.keyframe_buffer: deque = deque(maxlen=50)
        
    def should_sample(self, frame_index: int, current_time: float) -> bool:
        """Upload flow samples more aggressively"""
        time_since_last = current_time - self.last_sample_time
        
        # Sample at high rate initially
        if time_since_last >= 0.1:  # 10 FPS
            return True
            
        return False
    
    def add_keyframe_candidate(self, sample: FrameSample):
        """Store potential keyframes for batch processing"""
        self.keyframe_buffer.append(sample)