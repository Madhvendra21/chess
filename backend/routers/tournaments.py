from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database.connection import fetch_all, fetch_one, execute, execute_scalar

router = APIRouter(prefix="/tournaments", tags=["tournaments"])


class TournamentCreate(BaseModel):
    name: str
    format: str = "single_elimination"
    start_date: str | None = None
    end_date: str | None = None


class AddParticipant(BaseModel):
    player_id: int
    seed: int | None = None


@router.get("/")
def list_tournaments():
    return fetch_all(
        "SELECT * FROM Tournaments ORDER BY CreatedAt DESC"
    )


@router.get("/{tournament_id}")
def get_tournament(tournament_id: int):
    t = fetch_one(
        "SELECT * FROM Tournaments WHERE TournamentID = ?", tournament_id
    )
    if not t:
        raise HTTPException(404, "Tournament not found")

    participants = fetch_all(
        """SELECT p.PlayerID, p.FullName, p.ELO, tp.Seed
           FROM TournamentParticipants tp
           JOIN Players p ON tp.PlayerID = p.PlayerID
           WHERE tp.TournamentID = ?
           ORDER BY tp.Seed""",
        tournament_id
    )

    games = fetch_all(
        """SELECT g.GameID, g.Result, g.EndedAt,
                  wp.FullName AS WhiteName, bp.FullName AS BlackName
           FROM Games g
           JOIN Players wp ON g.WhitePlayerID = wp.PlayerID
           JOIN Players bp ON g.BlackPlayerID = bp.PlayerID
           WHERE g.TournamentID = ?
           ORDER BY g.EndedAt""",
        tournament_id
    )

    return {**t, "participants": participants, "games": games}


@router.post("/", status_code=201)
def create_tournament(body: TournamentCreate):
    t_id = execute_scalar(
        """INSERT INTO Tournaments (Name, Format, StartDate, EndDate)
           OUTPUT INSERTED.TournamentID
           VALUES (?,?,?,?)""",
        body.name, body.format, body.start_date, body.end_date
    )
    return fetch_one(
        "SELECT * FROM Tournaments WHERE TournamentID = ?", t_id
    )


@router.post("/{tournament_id}/participants", status_code=201)
def add_participant(tournament_id: int, body: AddParticipant):
    t = fetch_one(
        "SELECT * FROM Tournaments WHERE TournamentID = ?", tournament_id
    )
    if not t:
        raise HTTPException(404, "Tournament not found")
    execute(
        """INSERT INTO TournamentParticipants (TournamentID, PlayerID, Seed)
           VALUES (?,?,?)""",
        tournament_id, body.player_id, body.seed
    )
    return {"status": "added"}


@router.patch("/{tournament_id}/status")
def update_status(tournament_id: int, status: str):
    if status not in ("upcoming", "active", "completed"):
        raise HTTPException(400, "Invalid status")
    execute(
        "UPDATE Tournaments SET Status=? WHERE TournamentID=?",
        status, tournament_id
    )
    return fetch_one(
        "SELECT * FROM Tournaments WHERE TournamentID=?", tournament_id
    )