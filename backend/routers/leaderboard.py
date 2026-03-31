from fastapi import APIRouter
from database.connection import fetch_all, fetch_one

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])

@router.get("/")
def get_leaderboard():
    players = fetch_all(
        """SELECT PlayerID, FullName, ELO, Wins, Losses, Draws,
                  (Wins + Losses + Draws) AS TotalGames,
                  CASE WHEN (Wins+Losses+Draws) = 0 THEN 0.0
                       ELSE ROUND(100.0 * Wins / (Wins+Losses+Draws), 1)
                  END AS WinRate
           FROM Players
           ORDER BY ELO DESC"""
    )
    for p in players:
        p["elo_history"] = fetch_all(
            """SELECT TOP 10 ELO, RecordedAt FROM ELOHistory
               WHERE PlayerID = ?
               ORDER BY RecordedAt DESC""",
            p["PlayerID"]
        )
        p["elo_history"].reverse()
    return players
