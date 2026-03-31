"""
Move Detection Engine

Compares FEN states to detect chess moves.
Handles captures, castling, promotions, and en passant.
Avoids duplicate/false moves from noisy frames.
"""

import chess
from typing import Optional, Tuple, List, Dict
from dataclasses import dataclass
from collections import deque


@dataclass
class DetectedMove:
    """Represents a detected chess move"""
    move: chess.Move              # The move object
    move_uci: str                 # UCI notation (e.g., "e2e4")
    move_san: str                 # SAN notation (e.g., "e4")
    fen_before: str               # Position before move
    fen_after: str                # Position after move
    is_capture: bool
    is_castling: bool
    is_promotion: bool
    is_en_passant: bool
    confidence: float             # Detection confidence
    timestamp: float


class MoveDetector:
    """
    Detects moves by comparing consecutive FEN positions.
    
    Key features:
    1. Validates moves against chess rules using python-chess
    2. Handles special moves (castling, promotion, en passant)
    3. Filters out impossible transitions
    4. Maintains move history for context
    """
    
    def __init__(self):
        self.board = chess.Board()  # Internal board for validation
        self.move_history: List[DetectedMove] = []
        self.pending_move: Optional[DetectedMove] = None
        self.confirmation_count = 0
        self.confirmation_threshold = 2  # Require N confirmations
        
    def detect_move(self, previous_fen: str, current_fen: str, timestamp: float) -> Optional[DetectedMove]:
        """
        Detect if a move occurred between two FEN positions.
        
        Args:
            previous_fen: FEN before potential move
            current_fen: FEN after potential move
            timestamp: When the detection occurred
            
        Returns:
            DetectedMove if a valid move was found, None otherwise
        """
        # Quick check: if FENs are identical, no move occurred
        if self._normalize_fen(previous_fen) == self._normalize_fen(current_fen):
            return None
            
        try:
            # Set up board with previous position
            board_before = chess.Board(previous_fen)
            board_after = chess.Board(current_fen)
            
            # Find the move that transforms before -> after
            move = self._find_move(board_before, board_after)
            
            if move is None:
                return None
                
            # Validate the move is legal
            if move not in board_before.legal_moves:
                return None
                
            # Build detected move object
            detected = self._build_detected_move(
                move, board_before, board_after, 
                previous_fen, current_fen, timestamp
            )
            
            return detected
            
        except Exception as e:
            # Invalid FEN or other error
            return None
    
    def _find_move(self, board_before: chess.Board, board_after: chess.Board) -> Optional[chess.Move]:
        """
        Find the single move that transforms board_before to board_after.
        Returns None if no single move can explain the transformation.
        """
        # Get position strings (piece placement only)
        pos_before = board_before.board_fen()
        pos_after = board_after.board_fen()
        
        # Find squares that changed
        changed_squares = self._find_changed_squares(board_before, board_after)
        
        if len(changed_squares) < 2:
            return None  # Need at least 2 squares for a move
        
        # Generate candidate moves from changed squares
        candidates = []
        
        for move in board_before.legal_moves:
            # Simulate the move
            test_board = board_before.copy()
            test_board.push(move)
            
            # Check if this results in the target position
            if test_board.board_fen() == pos_after:
                candidates.append(move)
        
        if len(candidates) == 1:
            return candidates[0]
        elif len(candidates) > 1:
            # Ambiguous - need additional heuristics
            return self._disambiguate_moves(candidates, board_before, board_after, changed_squares)
        
        return None
    
    def _find_changed_squares(self, board_before: chess.Board, board_after: chess.Board) -> List[chess.Square]:
        """Find squares where pieces changed between positions"""
        changed = []
        
        for square in chess.SQUARES:
            piece_before = board_before.piece_at(square)
            piece_after = board_after.piece_at(square)
            
            if piece_before != piece_after:
                changed.append(square)
                
        return changed
    
    def _disambiguate_moves(
        self, 
        candidates: List[chess.Move], 
        board_before: chess.Board,
        board_after: chess.Board,
        changed_squares: List[chess.Square]
    ) -> Optional[chess.Move]:
        """
        When multiple moves produce the same position, choose the most likely.
        This can happen in cases like castling (some engines use different notations).
        """
        # Prefer moves that involve all changed squares
        for move in candidates:
            move_squares = {move.from_square, move.to_square}
            if move.promotion:
                # Promotion changes an additional square
                pass
            
            coverage = len(move_squares.intersection(set(changed_squares)))
            if coverage >= len(move_squares):
                return move
        
        # Default to first candidate
        return candidates[0] if candidates else None
    
    def _build_detected_move(
        self,
        move: chess.Move,
        board_before: chess.Board,
        board_after: chess.Board,
        fen_before: str,
        fen_after: str,
        timestamp: float
    ) -> DetectedMove:
        """Build DetectedMove object from move and board states"""
        
        # Determine move characteristics
        is_capture = board_before.is_capture(move)
        is_castling = board_before.is_castling(move)
        is_en_passant = board_before.is_en_passant(move)
        is_promotion = move.promotion is not None
        
        # Get SAN notation
        san = board_before.san(move)
        
        return DetectedMove(
            move=move,
            move_uci=move.uci(),
            move_san=san,
            fen_before=fen_before,
            fen_after=fen_after,
            is_capture=is_capture,
            is_castling=is_castling,
            is_promotion=is_promotion,
            is_en_passant=is_en_passant,
            confidence=1.0,  # Can be adjusted based on detection quality
            timestamp=timestamp
        )
    
    def _normalize_fen(self, fen: str) -> str:
        """Normalize FEN for comparison (position part only)"""
        return fen.split()[0] if fen else ""
    
    def update_game_state(self, move: DetectedMove):
        """Update internal board with detected move"""
        try:
            self.board.push(move.move)
            self.move_history.append(move)
        except Exception as e:
            # Reset board if state is inconsistent
            self.board = chess.Board(move.fen_after)
            self.move_history = [move]


class MoveStabilizer:
    """
    Stabilizes move detection to avoid duplicate/false moves.
    
    Strategy:
    1. Require multiple confirmations before accepting a move
    2. Track pending moves across frames
    3. Filter out rapid state changes (flickering)
    """
    
    def __init__(
        self,
        confirmation_threshold: int = 3,
        cooldown_frames: int = 5
    ):
        self.confirmation_threshold = confirmation_threshold
        self.cooldown_frames = cooldown_frames
        
        self.pending_move: Optional[DetectedMove] = None
        self.confirmation_count = 0
        self.cooldown_counter = 0
        self.last_confirmed_fen: Optional[str] = None
        self.recent_fens: deque = deque(maxlen=10)
        
    def process_fen(self, fen: str, timestamp: float) -> Optional[DetectedMove]:
        """
        Process new FEN and return confirmed move if detected.
        
        Flow:
        1. If in cooldown, ignore changes
        2. If FEN changed from last confirmed, start tracking pending move
        3. Require N consecutive identical FENs to confirm move
        4. After confirmation, enter cooldown period
        """
        # Normalize FEN (position only)
        position = fen.split()[0] if fen else ""
        
        # Add to history
        self.recent_fens.append(position)
        
        # Check cooldown
        if self.cooldown_counter > 0:
            self.cooldown_counter -= 1
            return None
        
        # If no last confirmed position, set it and return
        if self.last_confirmed_fen is None:
            self.last_confirmed_fen = position
            return None
        
        # If position unchanged, nothing to do
        if position == self.last_confirmed_fen:
            self.pending_move = None
            self.confirmation_count = 0
            return None
        
        # Position changed - check if we have a pending move
        if self.pending_move is None:
            # Start tracking new pending move
            detector = MoveDetector()
            self.pending_move = detector.detect_move(
                self._rebuild_fen(self.last_confirmed_fen),
                fen,
                timestamp
            )
            self.confirmation_count = 1
            return None
        
        # We have a pending move - check if FEN matches expected
        expected_fen = self.pending_move.fen_after.split()[0]
        
        if position == expected_fen:
            # FEN matches pending move, increment confirmation
            self.confirmation_count += 1
            
            if self.confirmation_count >= self.confirmation_threshold:
                # Move confirmed!
                confirmed_move = self.pending_move
                self.last_confirmed_fen = position
                self.pending_move = None
                self.confirmation_count = 0
                self.cooldown_counter = self.cooldown_frames
                return confirmed_move
        else:
            # FEN changed to something unexpected - reset
            self.pending_move = None
            self.confirmation_count = 0
        
        return None
    
    def _rebuild_fen(self, position: str) -> str:
        """Rebuild minimal FEN from position string"""
        return f"{position} w - - 0 1"  # Default to white to move
    
    def force_confirm(self, timestamp: float) -> Optional[DetectedMove]:
        """
        Force confirmation of pending move (useful when move timeout reached).
        Returns pending move if exists, None otherwise.
        """
        if self.pending_move and self.confirmation_count > 0:
            confirmed = self.pending_move
            self.last_confirmed_fen = confirmed.fen_after.split()[0]
            self.pending_move = None
            self.confirmation_count = 0
            self.cooldown_counter = self.cooldown_frames
            return confirmed
        return None
    
    def reset(self, starting_fen: str = chess.STARTING_FEN):
        """Reset stabilizer for new game"""
        self.pending_move = None
        self.confirmation_count = 0
        self.cooldown_counter = 0
        self.last_confirmed_fen = starting_fen.split()[0]
        self.recent_fens.clear()


class MoveSequenceValidator:
    """
    Validates entire move sequences for logical consistency.
    Catches cases where individual moves are valid but sequence is impossible.
    """
    
    def __init__(self):
        self.board = chess.Board()
        self.move_history: List[DetectedMove] = []
        
    def validate_next_move(self, move: DetectedMove) -> Tuple[bool, str]:
        """
        Validate that move logically follows from current position.
        
        Returns:
            (is_valid, error_message)
        """
        try:
            # Check FEN consistency
            current_fen = self.board.fen()
            if move.fen_before != current_fen:
                # Position mismatch - try to recover
                try:
                    self.board = chess.Board(move.fen_before)
                except:
                    return False, f"Position mismatch: expected {current_fen}, got {move.fen_before}"
            
            # Check if move is legal
            if move.move not in self.board.legal_moves:
                return False, f"Illegal move: {move.move_san}"
            
            # Apply move
            self.board.push(move.move)
            self.move_history.append(move)
            
            # Verify resulting position
            actual_fen = self.board.fen()
            if actual_fen.split()[0] != move.fen_after.split()[0]:
                return False, "Resulting position mismatch"
            
            return True, "Valid"
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def get_pgn(self) -> str:
        """Generate PGN from move history"""
        if not self.move_history:
            return ""
        
        pgn_lines = []
        board = chess.Board()
        
        for i, move in enumerate(self.move_history):
            move_num = (i // 2) + 1
            is_white = i % 2 == 0
            
            if is_white:
                pgn_lines.append(f"{move_num}. {move.move_san}")
            else:
                pgn_lines.append(f" {move.move_san}")
        
        return " ".join(pgn_lines)
    
    def reset(self):
        """Reset for new game"""
        self.board = chess.Board()
        self.move_history.clear()