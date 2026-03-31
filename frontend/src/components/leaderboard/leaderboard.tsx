import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getLeaderboard } from "../../api/leaderboard";

const medals = ["♔", "♕", "♖"];
const medalColors = ["#D4A96A", "#c8b99a", "#8B5E3C"];

const Leaderboard = () => {
  const [players, setPlayers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    getLeaderboard().then(setPlayers).catch(console.error).finally(() => setLoading(false));
  }, []);

  const font = "'Playfair Display', Georgia, serif";

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={{ height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" }} />

      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>VizMate</div>
          <h1 style={{ fontSize: 40, fontWeight: 400, margin: 0 }}>Leaderboard</h1>
        </div>
        <button onClick={() => navigate("/")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13, letterSpacing: 1, transition: "all 0.2s" }}
          onMouseEnter={e => { (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; (e.currentTarget as HTMLElement).style.color = "#D4A96A"; }}
          onMouseLeave={e => { (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.2)"; (e.currentTarget as HTMLElement).style.color = "#9a8a72"; }}>
          ← Home
        </button>
      </header>

      <div style={{ padding: "48px 64px" }}>
        {loading ? (
          <div style={{ color: "#5a4a32", fontStyle: "italic" }}>Loading rankings...</div>
        ) : (
          <>
            {/* Top 3 podium */}
            {players.length >= 3 && (
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1.2fr 1fr", gap: 2, marginBottom: 48, alignItems: "end" }}>
                {[players[1], players[0], players[2]].map((p, idx) => {
                  const rank = idx === 1 ? 1 : idx === 0 ? 2 : 3;
                  const isFirst = rank === 1;
                  return (
                    <div key={p.PlayerID} onClick={() => navigate(`/players/${p.PlayerID}`)} style={{
                      background: isFirst ? "#221408" : "#161008",
                      border: isFirst ? "1px solid rgba(212,169,106,0.35)" : "1px solid rgba(212,169,106,0.08)",
                      padding: isFirst ? "40px 32px" : "28px 32px",
                      textAlign: "center", cursor: "pointer", position: "relative", overflow: "hidden",
                      transition: "all 0.2s",
                    }}
                    onMouseEnter={e => (e.currentTarget as HTMLElement).style.background = "#2a1a08"}
                    onMouseLeave={e => (e.currentTarget as HTMLElement).style.background = isFirst ? "#221408" : "#161008"}>
                      {isFirst && <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 2, background: "#D4A96A" }} />}
                      <div style={{ fontSize: 28, marginBottom: 12, color: medalColors[rank - 1] }}>{medals[rank - 1]}</div>
                      <div style={{ fontSize: 10, letterSpacing: 4, color: "#5a4a32", marginBottom: 16 }}>RANK #{rank}</div>
                      <div style={{ fontSize: 20, marginBottom: 8 }}>{p.FullName}</div>
                      <div style={{ fontSize: isFirst ? 52 : 40, color: "#D4A96A", fontWeight: 300, lineHeight: 1, marginBottom: 12 }}>{p.ELO}</div>
                      <div style={{ fontSize: 12, color: "#3a2a14", letterSpacing: 1 }}>
                        {p.Wins}W · {p.Losses}L · {p.Draws}D
                      </div>
                      <div style={{ fontSize: 11, color: "#D4A96A", marginTop: 8 }}>{p.WinRate}% win rate</div>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Chess strip */}
            <div style={{ display: "flex", height: 4, marginBottom: 40 }}>
              {Array.from({ length: 40 }).map((_, i) => (
                <div key={i} style={{ flex: 1, background: i % 2 === 0 ? "#2a1a08" : "#3d2a14" }} />
              ))}
            </div>

            {/* Full table */}
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr style={{ borderBottom: "1px solid rgba(212,169,106,0.2)" }}>
                  {["Rank", "Player", "ELO", "Won", "Lost", "Drawn", "Win Rate", "Games"].map(h => (
                    <th key={h} style={{ padding: "14px 16px", fontSize: 10, letterSpacing: 3, color: "#D4A96A", textTransform: "uppercase", fontWeight: 400, textAlign: "left", fontFamily: font }}>
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {players.map((p, i) => (
                  <tr key={p.PlayerID}
                    onClick={() => navigate(`/players/${p.PlayerID}`)}
                    style={{ borderBottom: "1px solid rgba(212,169,106,0.05)", cursor: "pointer", transition: "background 0.15s" }}
                    onMouseEnter={e => (e.currentTarget as HTMLElement).style.background = "#1c1208"}
                    onMouseLeave={e => (e.currentTarget as HTMLElement).style.background = "transparent"}>
                    <td style={{ padding: "16px", color: i < 3 ? "#D4A96A" : "#3a2a14", fontStyle: i === 0 ? "normal" : "normal", fontSize: 14 }}>
                      {i < 3 ? medals[i] : `#${i + 1}`}
                    </td>
                    <td style={{ padding: "16px", fontSize: 18 }}>{p.FullName}</td>
                    <td style={{ padding: "16px", fontSize: 24, color: "#D4A96A", fontWeight: 300 }}>{p.ELO}</td>
                    <td style={{ padding: "16px", color: "#a8c97a", fontSize: 15 }}>{p.Wins}</td>
                    <td style={{ padding: "16px", color: "#c97a7a", fontSize: 15 }}>{p.Losses}</td>
                    <td style={{ padding: "16px", color: "#5a4a32", fontSize: 15 }}>{p.Draws}</td>
                    <td style={{ padding: "16px", fontSize: 15 }}>{p.WinRate}%</td>
                    <td style={{ padding: "16px", color: "#3a2a14", fontSize: 15 }}>{p.TotalGames}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </div>

      <div style={{ height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" }} />
    </div>
  );
};

export default Leaderboard;