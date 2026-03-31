import json
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from database.connection import fetch_all, fetch_one, execute, execute_scalar
from services.elo import new_ratings, elo_delta
from services.stockfish_service import analyse_pgn
from services.email_service import send_game_report
from services.game_detector import check_game_end, register_session, clear_session
import os

router = APIRouter(prefix="/games", tags=["games"])
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

class GameStart(BaseModel):
    white_player_id: int
    black_player_id: int
    tournament_id: int | None = None
    session_id: str

class GameHeartbeat(BaseModel):
    session_id: str
    current_fen: str
    pgn: str
    white_player_id: int
    black_player_id: int
    tournament_id: int | None = None

class GameSubmit(BaseModel):
    white_player_id: int
    black_player_id: int
    pgn: str
    result: str
    end_reason: str = "manual"
    tournament_id: int | None = None

def _get_player(player_id: int) -> dict:
    p = fetch_one("SELECT * FROM Players WHERE PlayerID = ?", player_id)
    if not p:
        raise HTTPException(404, f"Player {player_id} not found")
    return p

async def _finalise_game(white, black, pgn, result, end_reason, tournament_id):
    new_w, new_b = new_ratings(white["ELO"], black["ELO"], result)
    game_id = execute_scalar(
        """INSERT INTO Games (WhitePlayerID, BlackPlayerID, TournamentID, PGN, Result, EndReason,
             WhiteELOBefore, BlackELOBefore, WhiteELOAfter, BlackELOAfter, StartedAt, EndedAt)
           OUTPUT INSERTED.GameID
           VALUES (?,?,?,?,?,?,?,?,?,?,GETDATE(),GETDATE())""",
        white["PlayerID"], black["PlayerID"], tournament_id,
        pgn, result, end_reason,
        white["ELO"], black["ELO"], new_w, new_b
    )
    try:
        analysis = analyse_pgn(pgn)
        execute(
            """INSERT INTO Analysis (GameID, WhiteAccuracy, BlackAccuracy,
               WhiteBlunders, BlackBlunders, WhiteMistakes, BlackMistakes,
               WhiteGoodMoves, BlackGoodMoves, KeyMoments, StockfishDepth)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            game_id, analysis["white_accuracy"], analysis["black_accuracy"],
            analysis["white_blunders"], analysis["black_blunders"],
            analysis["white_mistakes"], analysis["black_mistakes"],
            analysis["white_good_moves"], analysis["black_good_moves"],
            json.dumps(analysis["key_moments"]), analysis["depth"]
        )
    except Exception as e:
        print(f"Analysis failed: {e}")
        analysis = {"white_accuracy": 0, "black_accuracy": 0, "white_blunders": 0, "black_blunders": 0, "key_moments": []}

    execute("UPDATE Players SET ELO=?, Wins=Wins+?, Losses=Losses+?, Draws=Draws+? WHERE PlayerID=?",
            new_w, 1 if result=="1-0" else 0, 1 if result=="0-1" else 0, 1 if result=="1/2-1/2" else 0, white["PlayerID"])
    execute("UPDATE Players SET ELO=?, Wins=Wins+?, Losses=Losses+?, Draws=Draws+? WHERE PlayerID=?",
            new_b, 1 if result=="0-1" else 0, 1 if result=="1-0" else 0, 1 if result=="1/2-1/2" else 0, black["PlayerID"])
    execute("INSERT INTO ELOHistory (PlayerID, ELO, GameID) VALUES (?,?,?)", white["PlayerID"], new_w, game_id)
    execute("INSERT INTO ELOHistory (PlayerID, ELO, GameID) VALUES (?,?,?)", black["PlayerID"], new_b, game_id)

    for player, color, elo_b, elo_a, acc, blunders in [
        (white, "white", white["ELO"], new_w, analysis["white_accuracy"], analysis["white_blunders"]),
        (black, "black", black["ELO"], new_b, analysis["black_accuracy"], analysis["black_blunders"]),
    ]:
        if player.get("Email"):
            ctx = {
                "white_name": white["FullName"], "black_name": black["FullName"],
                "result": result, "player_name": player["FullName"],
                "opponent_name": black["FullName"] if color=="white" else white["FullName"],
                "color": color, "elo_before": elo_b, "elo_after": elo_a,
                "elo_delta": elo_delta(elo_b, elo_a), "accuracy": acc, "blunders": blunders,
                "white_accuracy": analysis["white_accuracy"], "black_accuracy": analysis["black_accuracy"],
                "key_moments": analysis["key_moments"], "game_id": game_id, "frontend_url": FRONTEND_URL
            }
            await send_game_report(player["Email"], ctx)
    return fetch_one("SELECT * FROM Games WHERE GameID = ?", game_id)

@router.post("/start")
def start_game(body: GameStart):
    _get_player(body.white_player_id)
    _get_player(body.black_player_id)
    register_session(body.session_id)
    return {"session_id": body.session_id, "status": "started"}

@router.post("/heartbeat")
async def heartbeat(body: GameHeartbeat, bg: BackgroundTasks):
    detection = check_game_end(body.session_id, body.current_fen, body.pgn)
    if detection["ended"]:
        white = _get_player(body.white_player_id)
        black = _get_player(body.black_player_id)
        bg.add_task(_finalise_game, white, black, body.pgn, detection["result"], detection["reason"], body.tournament_id)
        clear_session(body.session_id)
        return {**detection, "message": "Game finalised"}
    return detection

@router.post("/submit")
async def submit_game(body: GameSubmit, bg: BackgroundTasks):
    white = _get_player(body.white_player_id)
    black = _get_player(body.black_player_id)
    bg.add_task(_finalise_game, white, black, body.pgn, body.result, body.end_reason, body.tournament_id)
    return {"status": "processing"}

@router.get("/")
def list_games(skip: int = 0, limit: int = 20):
    return fetch_all(
        """SELECT g.GameID, g.Result, g.EndReason, g.EndedAt,
                  wp.FullName AS WhiteName, bp.FullName AS BlackName,
                  g.WhiteELOBefore, g.BlackELOBefore,
                  g.WhiteELOAfter, g.BlackELOAfter,
                  a.WhiteAccuracy, a.BlackAccuracy
           FROM Games g
           JOIN Players wp ON g.WhitePlayerID = wp.PlayerID
           JOIN Players bp ON g.BlackPlayerID = bp.PlayerID
           LEFT JOIN Analysis a ON g.GameID = a.GameID
           ORDER BY g.EndedAt DESC
           OFFSET ? ROWS FETCH NEXT ? ROWS ONLY""",
        skip, limit
    )

@router.get("/{game_id}")
def get_game(game_id: int):
    game = fetch_one(
        """SELECT g.*, wp.FullName AS WhiteName, bp.FullName AS BlackName
           FROM Games g
           JOIN Players wp ON g.WhitePlayerID = wp.PlayerID
           JOIN Players bp ON g.BlackPlayerID = bp.PlayerID
           WHERE g.GameID = ?""", game_id
    )
    if not game:
        raise HTTPException(404, "Game not found")
    analysis = fetch_one("SELECT * FROM Analysis WHERE GameID = ?", game_id)
    if analysis and analysis.get("KeyMoments"):
        analysis["KeyMoments"] = json.loads(analysis["KeyMoments"])
    return {**game, "analysis": analysis}
