"""
FEN Generation from YOLO Detections

Core logic for building FEN strings from detected pieces.
Handles missing detections, noisy frames, and board reconstruction.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict, deque
import chess


@dataclass
class PieceDetection:
    """Single piece detection from YOLO"""
    label: str  # 'P', 'p', 'N', 'n', etc.
    confidence: float
    bbox: Tuple[float, float, float, float]  # x, y, w, h (normalized)
    square: Optional[str] = None  # Assigned square (a1-h8)


@dataclass  
class FENCandidate:
    """Candidate FEN with metadata"""
    fen: str
    confidence: float
    detection_count: int
    missing_squares: List[str]
    timestamp: float


class FENGenerator:
    """
    Generates FEN from piece detections.
    
    Key features:
    1. Maps detections to squares using board homography
    2. Handles missing detections (empty squares)
    3. Resolves conflicts (multiple pieces on same square)
    4. Validates against chess rules
    """
    
    # Piece label to FEN character mapping
    LABEL_TO_FEN = {
        'P': 'P', 'N': 'N', 'B': 'B', 'R': 'R', 'Q': 'Q', 'K': 'K',
        'p': 'p', 'n': 'n', 'b': 'b', 'r': 'r', 'q': 'q', 'k': 'k'
    }
    
    def __init__(self, board_size: int = 8):
        self.board_size = board_size
        
    def generate_fen(
        self,
        detections: List[PieceDetection],
        active_color: str = 'w',
        castling: str = 'KQkq',
        en_passant: str = '-',
        halfmove: int = 0,
        fullmove: int = 1
    ) -> FENCandidate:
        """
        Generate FEN from piece detections.
        
        Args:
            detections: List of detected pieces with positions
            active_color: 'w' or 'b' - whose turn to move
            castling: Castling availability string
            en_passant: En passant target square or '-'
            halfmove: Halfmove clock for 50-move rule
            fullmove: Full move number
            
        Returns:
            FENCandidate with generated FEN and metadata
        """
        # Initialize empty board (8x8 grid)
        board = [[None for _ in range(8)] for _ in range(8)]
        
        # Assign detections to squares
        assignments = self._assign_to_squares(detections)
        
        # Place pieces on board, handling conflicts
        for detection in assignments:
            if detection.square:
                file_idx = ord(detection.square[0]) - ord('a')
                rank_idx = int(detection.square[1]) - 1
                
                # Handle conflicts: keep highest confidence piece
                if board[rank_idx][file_idx] is None:
                    board[rank_idx][file_idx] = detection
                elif detection.confidence > board[rank_idx][file_idx].confidence:
                    board[rank_idx][file_idx] = detection
        
        # Build position string
        position = self._board_to_position_string(board)
        
        # Calculate confidence metrics
        detection_count = sum(1 for row in board for p in row if p is not None)
        missing_squares = self._find_missing_squares(board)
        avg_confidence = self._calculate_average_confidence(board)
        
        # Build full FEN
        fen_parts = [
            position,
            active_color,
            castling if castling else '-',
            en_passant if en_passant else '-',
            str(halfmove),
            str(fullmove)
        ]
        
        full_fen = ' '.join(fen_parts)
        
        return FENCandidate(
            fen=full_fen,
            confidence=avg_confidence,
            detection_count=detection_count,
            missing_squares=missing_squares,
            timestamp=0.0  # Set by caller
        )
    
    def _assign_to_squares(self, detections: List[PieceDetection]) -> List[PieceDetection]:
        """Assign each detection to a chess square based on bbox position"""
        assigned = []
        
        for det in detections:
            # Calculate center of bounding box
            cx = det.bbox[0] + det.bbox[2] / 2
            cy = det.bbox[1] + det.bbox[3] / 2
            
            # Map to square (assuming normalized coordinates 0-1)
            # Board is viewed from white's perspective (a1 bottom-left)
            file_idx = int(cx * 8)
            file_idx = max(0, min(7, file_idx))
            
            rank_idx = int((1 - cy) * 8)  # Flip Y for chess coordinates
            rank_idx = max(0, min(7, rank_idx))
            
            file_char = chr(ord('a') + file_idx)
            rank_char = str(rank_idx + 1)
            
            det.square = f"{file_char}{rank_char}"
            assigned.append(det)
            
        return assigned
    
    def _board_to_position_string(self, board: List[List[Optional[PieceDetection]]]) -> str:
        """Convert 2D board to FEN position notation"""
        rows = []
        
        # Process ranks from 8 to 1
        for rank_idx in range(7, -1, -1):
            row = board[rank_idx]
            row_str = ''
            empty_count = 0
            
            for file_idx in range(8):
                piece = row[file_idx]
                
                if piece is None:
                    empty_count += 1
                else:
                    if empty_count > 0:
                        row_str += str(empty_count)
                        empty_count = 0
                    row_str += self.LABEL_TO_FEN.get(piece.label, '?')
            
            if empty_count > 0:
                row_str += str(empty_count)
                
            rows.append(row_str)
            
        return '/'.join(rows)
    
    def _find_missing_squares(self, board: List[List[Optional[PieceDetection]]]) -> List[str]:
        """Find squares where pieces were expected but not detected"""
        missing = []
        
        for rank_idx in range(8):
            for file_idx in range(8):
                if board[rank_idx][file_idx] is None:
                    file_char = chr(ord('a') + file_idx)
                    rank_char = str(rank_idx + 1)
                    missing.append(f"{file_char}{rank_char}")
                    
        return missing
    
    def _calculate_average_confidence(self, board: List[List[Optional[PieceDetection]]]) -> float:
        """Calculate average detection confidence"""
        confidences = [
            p.confidence for row in board for p in row if p is not None
        ]
        
        if not confidences:
            return 0.0
            
        return sum(confidences) / len(confidences)
    
    def validate_fen(self, fen: str) -> Tuple[bool, str]:
        """
        Validate FEN string is legal.
        Returns (is_valid, error_message)
        """
        try:
            board = chess.Board(fen)
            
            # Check for valid position
            if board.is_valid():
                return True, "Valid"
            else:
                return False, "Invalid board position"
                
        except ValueError as e:
            return False, str(e)
        except Exception as e:
            return False, f"Validation error: {str(e)}"


class FENStabilizer:
    """
    Stabilizes FEN output over multiple frames to reduce noise.
    
    Strategy:
    1. Keep history of recent FENs
    2. Require N consecutive identical FENs before accepting
    3. Detect and filter out flickering states
    """
    
    def __init__(
        self,
        history_size: int = 10,
        stabilization_threshold: int = 3,  # Required consecutive matches
        confidence_threshold: float = 0.6
    ):
        self.history_size = history_size
        self.stabilization_threshold = stabilization_threshold
        self.confidence_threshold = confidence_threshold
        
        self.fen_history: deque = deque(maxlen=history_size)
        self.last_stable_fen: Optional[str] = None
        self.consecutive_matches = 0
        
    def update(self, candidate: FENCandidate) -> Optional[FENCandidate]:
        """
        Add new FEN candidate and return stabilized FEN if available.
        
        Returns None if FEN hasn't stabilized yet.
        """
        # Filter low confidence
        if candidate.confidence < self.confidence_threshold:
            self.consecutive_matches = 0
            return None
        
        # Extract position part (first field of FEN)
        position = candidate.fen.split()[0]
        
        # Check if matches recent history
        if self.fen_history:
            last_position = self.fen_history[-1].fen.split()[0]
            
            if position == last_position:
                self.consecutive_matches += 1
            else:
                self.consecutive_matches = 1  # Start new streak
        else:
            self.consecutive_matches = 1
            
        self.fen_history.append(candidate)
        
        # Check if stabilized
        if self.consecutive_matches >= self.stabilization_threshold:
            # Return the most recent candidate with stabilized flag
            candidate.is_stabilized = True
            self.last_stable_fen = candidate.fen
            return candidate
            
        return None
    
    def get_most_likely_fen(self) -> Optional[str]:
        """Get the most frequently occurring FEN in history"""
        if not self.fen_history:
            return None
            
        position_counts = defaultdict(int)
        for candidate in self.fen_history:
            position = candidate.fen.split()[0]
            position_counts[position] += 1
            
        most_common = max(position_counts.items(), key=lambda x: x[1])
        
        # Find full FEN for this position
        for candidate in self.fen_history:
            if candidate.fen.split()[0] == most_common[0]:
                return candidate.fen
                
        return None
    
    def reset(self):
        """Clear history (useful when new game starts)"""
        self.fen_history.clear()
        self.last_stable_fen = None
        self.consecutive_matches = 0