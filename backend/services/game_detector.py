"""
Game end auto-detection service.

The frontend calls POST /games/heartbeat every second with the current FEN
and PGN. This service decides whether the game has ended and why.

Detection rules (in priority order):
  1. Checkmate    — chess engine confirms no legal moves, king in check
  2. Stalemate    — no legal moves, king NOT in check
  3. Insufficient material — only kings (or king + minor piece) remain
  4. 50-move rule — built into python-chess
  5. Inactivity   — no new move for INACTIVITY_TIMEOUT_SECONDS
"""

import os
import time
import chess
import chess.pgn
import io
from dotenv import load_dotenv

load_dotenv()

INACTIVITY_TIMEOUT = int(os.getenv("INACTIVITY_TIMEOUT_SECONDS", "180"))

# In-memory store: session_id → {last_fen, last_move_time, move_count}
# For production scale this should be Redis, but for an office board it's fine
_sessions: dict[str, dict] = {}


def register_session(session_id: str) -> None:
    _sessions[session_id] = {
        "last_fen": chess.STARTING_FEN,
        "last_move_time": time.time(),
        "move_count": 0,
    }


def clear_session(session_id: str) -> None:
    _sessions.pop(session_id, None)


def check_game_end(
    session_id: str,
    current_fen: str,
    pgn: str,
) -> dict:
    """
    Called every second with the latest detected board state.

    Returns:
        {
          "ended": bool,
          "reason": str | None,   # 'checkmate'|'stalemate'|'insufficient'|
                                  # 'fifty_move'|'inactivity'|None
          "result": str | None,   # '1-0'|'0-1'|'1/2-1/2'|None
        }
    """
    session = _sessions.get(session_id)
    if session is None:
        register_session(session_id)
        session = _sessions[session_id]

    now = time.time()

    # ── 1. Parse FEN into a chess.Board ─────────────────────────
    try:
        board = chess.Board(current_fen)
    except ValueError:
        return {"ended": False, "reason": None, "result": None}

    # ── 2. Chess-rule terminal conditions ────────────────────────
    if board.is_checkmate():
        clear_session(session_id)
        # The side that just moved won
        winner = "black" if board.turn == chess.WHITE else "white"
        return {
            "ended": True,
            "reason": "checkmate",
            "result": "1-0" if winner == "white" else "0-1",
        }

    if board.is_stalemate():
        clear_session(session_id)
        return {"ended": True, "reason": "stalemate", "result": "1/2-1/2"}

    if board.is_insufficient_material():
        clear_session(session_id)
        return {"ended": True, "reason": "insufficient", "result": "1/2-1/2"}

    if board.is_fifty_moves():
        clear_session(session_id)
        return {"ended": True, "reason": "fifty_move", "result": "1/2-1/2"}

    # ── 3. Inactivity detection ──────────────────────────────────
    # Count moves from PGN to see if a new move was played
    move_count = _count_moves(pgn)
    if move_count > session["move_count"]:
        session["move_count"] = move_count
        session["last_move_time"] = now
        session["last_fen"] = current_fen

    elapsed = now - session["last_move_time"]
    if move_count > 0 and elapsed >= INACTIVITY_TIMEOUT:
        # Determine result from last position material balance
        result = _estimate_result_from_fen(current_fen)
        clear_session(session_id)
        return {"ended": True, "reason": "inactivity", "result": result}

    return {"ended": False, "reason": None, "result": None}


def _count_moves(pgn: str) -> int:
    if not pgn or not pgn.strip():
        return 0
    try:
        game = chess.pgn.read_game(io.StringIO(pgn))
        if game is None:
            return 0
        return sum(1 for _ in game.mainline_moves())
    except Exception:
        return 0


def _estimate_result_from_fen(fen: str) -> str:
    """
    Very rough estimate: count material, give win to the side ahead.
    Used only for inactivity timeouts.
    """
    PIECE_VALUES = {
        chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3,
        chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0
    }
    try:
        board = chess.Board(fen)
        white_mat = sum(
            PIECE_VALUES[p.piece_type]
            for p in board.piece_map().values()
            if p.color == chess.WHITE
        )
        black_mat = sum(
            PIECE_VALUES[p.piece_type]
            for p in board.piece_map().values()
            if p.color == chess.BLACK
        )
        if white_mat > black_mat + 2:
            return "1-0"
        if black_mat > white_mat + 2:
            return "0-1"
        return "1/2-1/2"
    except Exception:
        return "1/2-1/2"