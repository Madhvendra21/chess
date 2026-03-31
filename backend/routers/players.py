from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from database.connection import fetch_all, fetch_one, execute, execute_scalar

router = APIRouter(prefix="/players", tags=["players"])


class PlayerCreate(BaseModel):
    full_name: str
    email: str | None = None


class PlayerUpdate(BaseModel):
    full_name: str | None = None
    email: str | None = None
    is_active: bool | None = None


@router.get("/")
def list_players(active_only: bool = True):
    sql = "SELECT * FROM Players"
    if active_only:
        sql += " WHERE IsActive = 1"
    sql += " ORDER BY ELO DESC"
    return fetch_all(sql)


@router.get("/{player_id}")
def get_player(player_id: int):
    player = fetch_one(
        "SELECT * FROM Players WHERE PlayerID = ?", player_id
    )
    if not player:
        raise HTTPException(404, "Player not found")

    # ELO history for sparkline
    history = fetch_all(
        """SELECT ELO, RecordedAt FROM ELOHistory
           WHERE PlayerID = ?
           ORDER BY RecordedAt ASC""",
        player_id
    )

    # Recent games
    games = fetch_all(
        """SELECT TOP 10
               g.GameID, g.Result, g.EndedAt,
               wp.FullName AS WhiteName, bp.FullName AS BlackName,
               g.WhiteELOBefore, g.BlackELOBefore,
               g.WhiteELOAfter,  g.BlackELOAfter
           FROM Games g
           JOIN Players wp ON g.WhitePlayerID = wp.PlayerID
           JOIN Players bp ON g.BlackPlayerID = bp.PlayerID
           WHERE g.WhitePlayerID = ? OR g.BlackPlayerID = ?
           ORDER BY g.EndedAt DESC""",
        player_id, player_id
    )

    return {**player, "elo_history": history, "recent_games": games}


@router.post("/", status_code=201)
def create_player(body: PlayerCreate):
    player_id = execute_scalar(
        """INSERT INTO Players (FullName, Email)
           OUTPUT INSERTED.PlayerID
           VALUES (?, ?)""",
        body.full_name, body.email
    )
    return fetch_one("SELECT * FROM Players WHERE PlayerID = ?", player_id)


@router.patch("/{player_id}")
def update_player(player_id: int, body: PlayerUpdate):
    player = fetch_one(
        "SELECT * FROM Players WHERE PlayerID = ?", player_id
    )
    if not player:
        raise HTTPException(404, "Player not found")

    updates = []
    params = []
    if body.full_name is not None:
        updates.append("FullName = ?")
        params.append(body.full_name)
    if body.email is not None:
        updates.append("Email = ?")
        params.append(body.email)
    if body.is_active is not None:
        updates.append("IsActive = ?")
        params.append(1 if body.is_active else 0)

    if updates:
        params.append(player_id)
        execute(
            f"UPDATE Players SET {', '.join(updates)} WHERE PlayerID = ?",
            *params
        )

    return fetch_one("SELECT * FROM Players WHERE PlayerID = ?", player_id)