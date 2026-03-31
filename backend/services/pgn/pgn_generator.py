"""
PGN Generation using python-chess

Generates valid PGN from move sequences.
Handles game headers, result detection, and move validation.
"""

import chess
import chess.pgn
from typing import List, Optional, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
from io import StringIO


@dataclass
class GameResult:
    """Represents the result of a chess game"""
    result: str           # "1-0", "0-1", "1/2-1/2", or "*"
    termination: str      # "checkmate", "stalemate", "resignation", etc.
    winner: Optional[str] # "white", "black", or None for draw/ongoing


class PGNGenerator:
    """
    Generates PGN from detected moves.
    
    Features:
    1. Validates moves before adding to PGN
    2. Detects game results (checkmate, stalemate, etc.)
    3. Handles invalid transitions safely
    4. Supports custom headers
    """
    
    def __init__(self):
        self.game = chess.pgn.Game()
        self.board = chess.Board()
        self.current_node = self.game
        self.move_count = 0
        
    def add_move(self, move_uci: str, fen_before: Optional[str] = None) -> bool:
        """
        Add a move to the PGN.
        
        Args:
            move_uci: Move in UCI notation (e.g., "e2e4")
            fen_before: Optional FEN to validate position before move
            
        Returns:
            True if move was added successfully, False otherwise
        """
        try:
            # Validate FEN if provided
            if fen_before and self.board.fen() != fen_before:
                try:
                    self.board = chess.Board(fen_before)
                    # Reset game to this position (simplified)
                    self.game = chess.pgn.Game()
                    self.game.setup(self.board)
                    self.current_node = self.game
                except ValueError:
                    return False
            
            # Parse and validate move
            move = chess.Move.from_uci(move_uci)
            
            if move not in self.board.legal_moves:
                return False
            
            # Add move to PGN
            self.current_node = self.current_node.add_variation(move)
            self.board.push(move)
            self.move_count += 1
            
            return True
            
        except Exception as e:
            return False
    
    def add_move_san(self, move_san: str, fen_before: Optional[str] = None) -> bool:
        """
        Add a move using SAN notation.
        """
        try:
            if fen_before:
                self.board = chess.Board(fen_before)
                
            move = self.board.parse_san(move_san)
            return self.add_move(move.uci(), None)
            
        except Exception:
            return False
    
    def set_headers(self, headers: Dict[str, str]):
        """Set PGN headers"""
        for key, value in headers.items():
            self.game.headers[key] = value
    
    def set_standard_headers(
        self,
        event: str = "ChessVision Analysis",
        site: str = "ChessVision AI",
        date: Optional[str] = None,
        white: str = "White",
        black: str = "Black",
        result: str = "*"
    ):
        """Set standard PGN headers"""
        if date is None:
            date = datetime.now().strftime("%Y.%m.%d")
            
        self.game.headers["Event"] = event
        self.game.headers["Site"] = site
        self.game.headers["Date"] = date
        self.game.headers["White"] = white
        self.game.headers["Black"] = black
        self.game.headers["Result"] = result
    
    def detect_result(self) -> GameResult:
        """
        Detect the game result from current board state.
        """
        if self.board.is_checkmate():
            winner = "black" if self.board.turn == chess.WHITE else "white"
            return GameResult(
                result="0-1" if winner == "black" else "1-0",
                termination="checkmate",
                winner=winner
            )
        elif self.board.is_stalemate():
            return GameResult(
                result="1/2-1/2",
                termination="stalemate",
                winner=None
            )
        elif self.board.is_insufficient_material():
            return GameResult(
                result="1/2-1/2",
                termination="insufficient material",
                winner=None
            )
        elif self.board.is_seventyfive_moves():
            return GameResult(
                result="1/2-1/2",
                termination="75-move rule",
                winner=None
            )
        elif self.board.is_fivefold_repetition():
            return GameResult(
                result="1/2-1/2",
                termination="fivefold repetition",
                winner=None
            )
        else:
            return GameResult(
                result="*",
                termination="ongoing",
                winner=None
            )
    
    def update_result(self):
        """Update the Result header based on current board state"""
        result = self.detect_result()
        self.game.headers["Result"] = result.result
        return result
    
    def get_pgn(self) -> str:
        """Generate PGN string"""
        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=False)
        return self.game.accept(exporter)
    
    def get_board_fen(self) -> str:
        """Get current position FEN"""
        return self.board.fen()
    
    def get_move_count(self) -> int:
        """Get number of moves played"""
        return self.move_count
    
    def reset(self, starting_fen: Optional[str] = None):
        """Reset for new game"""
        if starting_fen:
            self.board = chess.Board(starting_fen)
        else:
            self.board = chess.Board()
            
        self.game = chess.pgn.Game()
        self.game.setup(self.board)
        self.current_node = self.game
        self.move_count = 0


class SafePGNBuilder:
    """
    Safely builds PGN with validation and error recovery.
    
    Handles cases where:
    - Move sequence has gaps
    - Individual moves are invalid
    - Position becomes inconsistent
    """
    
    def __init__(self):
        self.pgn_gen = PGNGenerator()
        self.move_buffer: List[Dict] = []  # Buffered moves
        self.last_valid_fen: Optional[str] = None
        self.errors: List[str] = []
        
    def add_move_safe(
        self, 
        move_uci: str, 
        move_san: str,
        fen_before: str, 
        fen_after: str,
        timestamp: float
    ) -> bool:
        """
        Add move with full validation and error handling.
        
        Returns True if move was successfully integrated.
        """
        try:
            # Validate the move makes sense
            board = chess.Board(fen_before)
            
            if move_uci not in [m.uci() for m in board.legal_moves]:
                self.errors.append(f"Illegal move: {move_uci} at position {fen_before}")
                return False
            
            # Apply move and check result
            move = chess.Move.from_uci(move_uci)
            board.push(move)
            
            # Verify resulting position matches expected
            if board.fen().split()[0] != fen_after.split()[0]:
                self.errors.append(f"Position mismatch after move {move_uci}")
                return False
            
            # Add to PGN
            success = self.pgn_gen.add_move(move_uci, fen_before)
            
            if success:
                self.last_valid_fen = fen_after
                
            return success
            
        except Exception as e:
            self.errors.append(f"Error processing move {move_uci}: {str(e)}")
            return False
    
    def recover_position(self, correct_fen: str):
        """
        Attempt to recover from inconsistent state.
        Resets board to provided FEN.
        """
        try:
            self.pgn_gen.board = chess.Board(correct_fen)
            self.pgn_gen.game.setup(self.pgn_gen.board)
            self.pgn_gen.current_node = self.pgn_gen.game
            self.last_valid_fen = correct_fen
        except Exception as e:
            self.errors.append(f"Failed to recover to FEN {correct_fen}: {str(e)}")
    
    def get_pgn_with_errors(self) -> Dict[str, Any]:
        """
        Get PGN and any errors that occurred.
        """
        return {
            "pgn": self.pgn_gen.get_pgn(),
            "errors": self.errors,
            "is_valid": len(self.errors) == 0,
            "final_fen": self.pgn_gen.get_board_fen(),
            "move_count": self.pgn_gen.get_move_count()
        }
    
    def reset(self):
        """Reset builder state"""
        self.pgn_gen.reset()
        self.move_buffer.clear()
        self.last_valid_fen = None
        self.errors.clear()


def validate_pgn(pgn_string: str) -> Tuple[bool, str]:
    """
    Validate a PGN string is parseable and legal.
    
    Returns:
        (is_valid, error_message)
    """
    try:
        pgn_io = StringIO(pgn_string)
        game = chess.pgn.read_game(pgn_io)
        
        if game is None:
            return False, "Could not parse PGN"
        
        # Try to replay all moves
        board = game.board()
        for move in game.mainline_moves():
            if move not in board.legal_moves:
                return False, f"Illegal move in PGN: {move}"
            board.push(move)
        
        return True, "Valid PGN"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"