import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getGames } from "../../api/games";

const font = "'Playfair Display', Georgia, serif";
const topBar = { height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" } as React.CSSProperties;

const resultColor = (r: string) => r === "1-0" ? "#a8c97a" : r === "0-1" ? "#c97a7a" : "#9a8a72";

const GameHistory = () => {
  const [games, setGames] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(0);
  const PAGE = 15;
  const navigate = useNavigate();

  useEffect(() => {
    setLoading(true);
    getGames(page * PAGE, PAGE).then(setGames).catch(console.error).finally(() => setLoading(false));
  }, [page]);

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>VizMate</div>
          <h1 style={{ fontSize: 40, fontWeight: 400, margin: 0 }}>Game History</h1>
        </div>
        <button onClick={() => navigate("/")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}
          onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = "#D4A96A"; (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; }}
          onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = "#9a8a72"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.2)"; }}>
          ← Home
        </button>
      </header>

      <div style={{ padding: "48px 64px" }}>
        {/* Column headers */}
        <div style={{ display: "grid", gridTemplateColumns: "2fr 2fr 100px 100px 100px 120px", gap: 16, padding: "12px 0", borderBottom: "1px solid rgba(212,169,106,0.2)", marginBottom: 4 }}>
          {["White", "Black", "Result", "White Acc.", "Black Acc.", "Date"].map(h => (
            <div key={h} style={{ fontSize: 10, letterSpacing: 3, color: "#D4A96A", textTransform: "uppercase" }}>{h}</div>
          ))}
        </div>

        {loading ? (
          <div style={{ color: "#3a2a14", fontStyle: "italic", padding: "32px 0" }}>Loading games...</div>
        ) : games.map((g: any) => (
          <div key={g.GameID}
            onClick={() => navigate(`/games/${g.GameID}`)}
            style={{ display: "grid", gridTemplateColumns: "2fr 2fr 100px 100px 100px 120px", gap: 16, padding: "16px 0", borderBottom: "1px solid rgba(212,169,106,0.05)", cursor: "pointer", alignItems: "center", transition: "background 0.15s" }}
            onMouseEnter={e => (e.currentTarget as HTMLElement).style.background = "#1c1208"}
            onMouseLeave={e => (e.currentTarget as HTMLElement).style.background = "transparent"}>
            <div style={{ fontSize: 17 }}>{g.WhiteName}</div>
            <div style={{ fontSize: 17 }}>{g.BlackName}</div>
            <div style={{ color: resultColor(g.Result), fontWeight: 600, letterSpacing: 1, fontSize: 14 }}>{g.Result}</div>
            <div style={{ color: "#9a8a72", fontSize: 14 }}>{g.WhiteAccuracy != null ? `${g.WhiteAccuracy}%` : "—"}</div>
            <div style={{ color: "#9a8a72", fontSize: 14 }}>{g.BlackAccuracy != null ? `${g.BlackAccuracy}%` : "—"}</div>
            <div style={{ color: "#3a2a14", fontSize: 13 }}>{g.EndedAt ? new Date(g.EndedAt).toLocaleDateString("en-GB") : "—"}</div>
          </div>
        ))}

        <div style={{ display: "flex", gap: 12, marginTop: 40 }}>
          {[{ label: "← Previous", action: () => setPage(p => p - 1), disabled: page === 0 },
            { label: "Next →", action: () => setPage(p => p + 1), disabled: games.length < PAGE }
          ].map(btn => (
            <button key={btn.label} disabled={btn.disabled} onClick={btn.action} style={{
              background: "none", border: "1px solid rgba(212,169,106,0.15)", color: btn.disabled ? "#2a1a08" : "#9a8a72",
              padding: "10px 28px", cursor: btn.disabled ? "not-allowed" : "pointer", fontFamily: font, fontSize: 14, letterSpacing: 1,
              transition: "all 0.2s",
            }}
            onMouseEnter={e => { if (!btn.disabled) { (e.currentTarget as HTMLElement).style.color = "#D4A96A"; (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; }}}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = btn.disabled ? "#2a1a08" : "#9a8a72"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.15)"; }}>
              {btn.label}
            </button>
          ))}
        </div>
      </div>
      <div style={topBar} />
    </div>
  );
};

export default GameHistory;