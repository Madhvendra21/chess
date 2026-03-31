import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getGame } from "../../api/games";

const font = "'Playfair Display', Georgia, serif";
const topBar = { height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" } as React.CSSProperties;

const GameReplay = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [game, setGame] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (id) getGame(Number(id)).then(setGame).catch(console.error).finally(() => setLoading(false));
  }, [id]);

  if (loading) return <div style={{ background: "#120d06", minHeight: "100vh", color: "#3a2a14", padding: 64, fontFamily: font, fontStyle: "italic" }}>Loading game...</div>;
  if (!game) return <div style={{ background: "#120d06", minHeight: "100vh", color: "#c97a7a", padding: 64, fontFamily: font }}>Game not found.</div>;

  const analysis = game.analysis;
  const resultColor = game.Result === "1-0" ? "#a8c97a" : game.Result === "0-1" ? "#c97a7a" : "#9a8a72";

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>Game #{id}</div>
          <h1 style={{ fontSize: 36, fontWeight: 400, margin: 0 }}>
            {game.WhiteName} <span style={{ color: "#3a2a14", fontSize: 20, fontStyle: "italic" }}>vs</span> {game.BlackName}
          </h1>
        </div>
        <div style={{ display: "flex", gap: 24, alignItems: "center" }}>
          <span style={{ fontSize: 22, color: resultColor, letterSpacing: 2, fontWeight: 600 }}>{game.Result}</span>
          <button onClick={() => navigate("/games")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}
            onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = "#D4A96A"; (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; }}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = "#9a8a72"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.2)"; }}>
            ← All Games
          </button>
        </div>
      </header>

      <div style={{ padding: "48px 64px" }}>
        {analysis ? (
          <div>
            {/* Accuracy */}
            <div style={{ fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase", marginBottom: 24 }}>Accuracy & Performance</div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 2, marginBottom: 48 }}>
              {[
                { name: game.WhiteName, acc: analysis.WhiteAccuracy, blunders: analysis.WhiteBlunders, mistakes: analysis.WhiteMistakes, good: analysis.WhiteGoodMoves },
                { name: game.BlackName, acc: analysis.BlackAccuracy, blunders: analysis.BlackBlunders, mistakes: analysis.BlackMistakes, good: analysis.BlackGoodMoves },
              ].map((s, i) => (
                <div key={i} style={{ background: "#1c1208", border: "1px solid rgba(212,169,106,0.1)", padding: "32px", position: "relative" }}>
                  <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 2, background: i === 0 ? "#f0e8d5" : "#3a2a14" }} />
                  <div style={{ fontSize: 11, color: "#3a2a14", letterSpacing: 2, marginBottom: 8 }}>{i === 0 ? "WHITE" : "BLACK"}</div>
                  <div style={{ fontSize: 19, marginBottom: 20 }}>{s.name}</div>
                  <div style={{ fontSize: 52, color: "#D4A96A", fontWeight: 300, lineHeight: 1, marginBottom: 20 }}>{s.acc}%</div>
                  <div style={{ display: "flex", gap: 24, fontSize: 13 }}>
                    <span style={{ color: "#c97a7a" }}>{s.blunders} blunders</span>
                    <span style={{ color: "#c8a06a" }}>{s.mistakes} mistakes</span>
                    <span style={{ color: "#a8c97a" }}>{s.good} good moves</span>
                  </div>
                </div>
              ))}
            </div>

            {/* Chess strip */}
            <div style={{ display: "flex", height: 4, marginBottom: 40 }}>
              {Array.from({ length: 40 }).map((_, i) => (
                <div key={i} style={{ flex: 1, background: i % 2 === 0 ? "#2a1a08" : "#3d2a14" }} />
              ))}
            </div>

            {/* Key moments */}
            {analysis.KeyMoments?.length > 0 && (
              <div>
                <div style={{ fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase", marginBottom: 24 }}>Key Moments</div>
                {analysis.KeyMoments.map((m: any, i: number) => (
                  <div key={i} style={{
                    display: "flex", alignItems: "center", gap: 20,
                    padding: "16px 0", borderBottom: "1px solid rgba(212,169,106,0.05)",
                  }}>
                    <div style={{
                      width: 80, fontSize: 10, letterSpacing: 1, textTransform: "uppercase",
                      color: m.type === "blunder" ? "#c97a7a" : "#a8c97a",
                      background: m.type === "blunder" ? "rgba(201,122,122,0.08)" : "rgba(168,201,122,0.08)",
                      padding: "4px 10px", textAlign: "center",
                    }}>
                      {m.type}
                    </div>
                    <div style={{ fontSize: 18, fontFamily: "monospace", color: "#f0e8d5" }}>{m.move_number}. {m.san}</div>
                    <div style={{ marginLeft: "auto", fontSize: 13, color: "#3a2a14", fontStyle: "italic" }}>
                      {m.color} — eval {m.eval_after}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ) : (
          <div style={{ color: "#3a2a14", fontStyle: "italic", fontSize: 18 }}>Analysis running — check back in a moment.</div>
        )}
      </div>
      <div style={topBar} />
    </div>
  );
};

export default GameReplay;