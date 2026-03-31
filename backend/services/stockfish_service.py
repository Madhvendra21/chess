"""
Stockfish analysis service.
Analyses a completed PGN and returns per-side accuracy, blunders,
mistakes, good moves, and key moments (blunders + brilliant moves).
"""

import io
import os
import json
import chess
import chess.pgn
from stockfish import Stockfish
from dotenv import load_dotenv

load_dotenv()

STOCKFISH_PATH = os.getenv("STOCKFISH_PATH", "stockfish")
DEPTH = int(os.getenv("STOCKFISH_DEPTH", "18"))

# Centipawn thresholds
BLUNDER_THRESHOLD  = 300   # cp loss ≥ 300 = blunder
MISTAKE_THRESHOLD  = 100   # cp loss ≥ 100 = mistake
GOOD_THRESHOLD     = 50    # cp gain ≥ 50  = good move


def _cp(eval_dict: dict) -> float:
    """Convert Stockfish eval dict to centipawns (from White's perspective)."""
    if eval_dict["type"] == "cp":
        return float(eval_dict["value"])
    # Mate score — treat as ±10000 cp
    return 10000.0 if eval_dict["value"] > 0 else -10000.0


def analyse_pgn(pgn_str: str, depth: int = DEPTH) -> dict:
    """
    Returns:
    {
        white_accuracy, black_accuracy,
        white_blunders, black_blunders,
        white_mistakes, black_mistakes,
        white_good_moves, black_good_moves,
        key_moments: [ {move_number, san, color, type, eval_after} ],
        depth
    }
    """
    sf = Stockfish(STOCKFISH_PATH, depth=depth)

    game = chess.pgn.read_game(io.StringIO(pgn_str))
    if game is None:
        return _empty_result(depth)

    board = game.board()

    white_stats = {"blunders": 0, "mistakes": 0, "good": 0, "total": 0}
    black_stats = {"blunders": 0, "mistakes": 0, "good": 0, "total": 0}
    key_moments = []
    move_number = 1

    sf.set_fen_position(board.fen())
    prev_eval_cp = _cp(sf.get_evaluation())

    for node in game.mainline():
        move = node.move
        color = "white" if board.turn == chess.WHITE else "black"
        stats = white_stats if color == "white" else black_stats
        stats["total"] += 1

        board.push(move)
        sf.set_fen_position(board.fen())
        after_eval = sf.get_evaluation()
        after_cp = _cp(after_eval)

        # Delta from the moving side's perspective
        if color == "white":
            delta = after_cp - prev_eval_cp      # positive = good for white
        else:
            delta = prev_eval_cp - after_cp      # positive = good for black (lower cp = better)

        move_type = None
        if delta <= -BLUNDER_THRESHOLD:
            stats["blunders"] += 1
            move_type = "blunder"
        elif delta <= -MISTAKE_THRESHOLD:
            stats["mistakes"] += 1
            move_type = "mistake"
        elif delta >= GOOD_THRESHOLD:
            stats["good"] += 1
            move_type = "good"

        if move_type in ("blunder", "good"):
            key_moments.append({
                "move_number": move_number,
                "san": node.san(),
                "color": color,
                "type": move_type,
                "eval_after": round(after_cp / 100, 2)   # in pawns
            })

        prev_eval_cp = after_cp
        if color == "black":
            move_number += 1

    def accuracy(s: dict) -> float:
        if s["total"] == 0:
            return 100.0
        non_blunder = s["total"] - s["blunders"]
        return round(100.0 * non_blunder / s["total"], 1)

    return {
        "white_accuracy":   accuracy(white_stats),
        "black_accuracy":   accuracy(black_stats),
        "white_blunders":   white_stats["blunders"],
        "black_blunders":   black_stats["blunders"],
        "white_mistakes":   white_stats["mistakes"],
        "black_mistakes":   black_stats["mistakes"],
        "white_good_moves": white_stats["good"],
        "black_good_moves": black_stats["good"],
        "key_moments":      key_moments,
        "depth":            depth,
    }


def _empty_result(depth: int) -> dict:
    return {
        "white_accuracy": 0.0, "black_accuracy": 0.0,
        "white_blunders": 0, "black_blunders": 0,
        "white_mistakes": 0, "black_mistakes": 0,
        "white_good_moves": 0, "black_good_moves": 0,
        "key_moments": [], "depth": depth,
    }