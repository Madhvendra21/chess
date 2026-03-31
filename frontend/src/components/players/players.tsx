import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getPlayers, getPlayer, createPlayer } from "../../api/players";

const font = "'Playfair Display', Georgia, serif";
const topBar = { height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" } as React.CSSProperties;

const inputStyle: React.CSSProperties = {
  background: "#1c1208", border: "1px solid rgba(212,169,106,0.2)", color: "#f0e8d5",
  padding: "10px 16px", fontFamily: font, fontSize: 15, outline: "none",
};

export const PlayerList = () => {
  const [players, setPlayers] = useState<any[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const navigate = useNavigate();

  const load = () => {
    getPlayers()
      .then(data => {
        if (Array.isArray(data)) {
          setPlayers(data);
        } else {
          console.error("Expected array from getPlayers, got:", typeof data);
          setPlayers([]);
        }
      })
      .catch(err => {
        console.error("Failed to load players:", err);
        setPlayers([]);
      });
  };
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    if (!name.trim()) return;
    await createPlayer({ full_name: name, email: email || undefined });
    setName(""); setEmail(""); setShowForm(false); load();
  };

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>VizMate</div>
          <h1 style={{ fontSize: 40, fontWeight: 400, margin: 0 }}>Players</h1>
        </div>
        <div style={{ display: "flex", gap: 12 }}>
          <button onClick={() => setShowForm(f => !f)} style={{ background: "#D4A96A", border: "none", color: "#120d06", padding: "10px 28px", cursor: "pointer", fontFamily: font, fontSize: 14, letterSpacing: 1 }}>
            + Add Player
          </button>
          <button onClick={() => navigate("/")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}
            onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = "#D4A96A"; (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; }}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = "#9a8a72"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.2)"; }}>
            ← Home
          </button>
        </div>
      </header>

      {showForm && (
        <div style={{ background: "#1c1208", borderBottom: "1px solid rgba(212,169,106,0.1)", padding: "24px 64px", display: "flex", gap: 12, alignItems: "flex-end" }}>
          <div>
            <div style={{ fontSize: 10, color: "#3a2a14", letterSpacing: 2, marginBottom: 8 }}>FULL NAME</div>
            <input value={name} onChange={e => setName(e.target.value)} placeholder="e.g. Alice Smith" style={{ ...inputStyle, width: 220 }} />
          </div>
          <div>
            <div style={{ fontSize: 10, color: "#3a2a14", letterSpacing: 2, marginBottom: 8 }}>EMAIL (OPTIONAL)</div>
            <input value={email} onChange={e => setEmail(e.target.value)} placeholder="alice@company.com" style={{ ...inputStyle, width: 260 }} />
          </div>
          <button onClick={handleCreate} style={{ background: "#D4A96A", border: "none", color: "#120d06", padding: "11px 28px", cursor: "pointer", fontFamily: font, fontSize: 14 }}>
            Create
          </button>
        </div>
      )}

      <div style={{ padding: "48px 64px", display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 2 }}>
        {players.map((p: any) => (
          <div key={p.PlayerID} onClick={() => navigate(`/players/${p.PlayerID}`)} style={{
            background: "#1c1208", border: "1px solid rgba(212,169,106,0.08)",
            padding: "28px", cursor: "pointer", transition: "all 0.2s", position: "relative", overflow: "hidden",
          }}
          onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = "#221408"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.3)"; }}
          onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "#1c1208"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.08)"; }}>
            <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 1, background: "rgba(212,169,106,0.1)" }} />
            <div style={{ fontSize: 11, color: "#3a2a14", letterSpacing: 2, marginBottom: 12 }}>ELO RATING</div>
            <div style={{ fontSize: 44, color: "#D4A96A", fontWeight: 300, lineHeight: 1, marginBottom: 12 }}>{p.ELO}</div>
            <div style={{ fontSize: 20, marginBottom: 16 }}>{p.FullName}</div>
            <div style={{ display: "flex", gap: 20, fontSize: 13 }}>
              <span style={{ color: "#a8c97a" }}>{p.Wins} wins</span>
              <span style={{ color: "#c97a7a" }}>{p.Losses} losses</span>
              <span style={{ color: "#3a2a14" }}>{p.Draws} draws</span>
            </div>
          </div>
        ))}
      </div>
      <div style={topBar} />
    </div>
  );
};

export const PlayerProfile = () => {
  const { id } = useParams<{ id: string }>();
  const [player, setPlayer] = useState<any>(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (id) getPlayer(Number(id)).then(setPlayer).catch(console.error);
  }, [id]);

  if (!player) return <div style={{ background: "#120d06", minHeight: "100vh", color: "#3a2a14", padding: 64, fontFamily: font, fontStyle: "italic" }}>Loading...</div>;

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>Player Profile</div>
          <h1 style={{ fontSize: 40, fontWeight: 400, margin: 0 }}>{player.FullName}</h1>
        </div>
        <button onClick={() => navigate("/players")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}>
          ← All Players
        </button>
      </header>

      <div style={{ padding: "48px 64px" }}>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 2, marginBottom: 52 }}>
          {[
            { label: "ELO Rating", value: player.ELO, color: "#D4A96A" },
            { label: "Games Won", value: player.Wins, color: "#a8c97a" },
            { label: "Games Lost", value: player.Losses, color: "#c97a7a" },
            { label: "Draws", value: player.Draws, color: "#3a2a14" },
          ].map(s => (
            <div key={s.label} style={{ background: "#1c1208", border: "1px solid rgba(212,169,106,0.08)", padding: "28px", textAlign: "center" }}>
              <div style={{ fontSize: 10, color: "#3a2a14", letterSpacing: 3, textTransform: "uppercase", marginBottom: 16 }}>{s.label}</div>
              <div style={{ fontSize: 48, color: s.color, fontWeight: 300, lineHeight: 1 }}>{s.value}</div>
            </div>
          ))}
        </div>

        {player.recent_games?.length > 0 && (
          <div>
            <div style={{ fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase", marginBottom: 24 }}>Recent Games</div>
            {player.recent_games.map((g: any) => {
              const isWhite = g.WhiteName === player.FullName;
              const eloChange = isWhite ? (g.WhiteELOAfter - g.WhiteELOBefore) : (g.BlackELOAfter - g.BlackELOBefore);
              const won = (isWhite && g.Result === "1-0") || (!isWhite && g.Result === "0-1");
              return (
                <div key={g.GameID} onClick={() => navigate(`/games/${g.GameID}`)} style={{
                  display: "flex", justifyContent: "space-between", alignItems: "center",
                  padding: "16px 0", borderBottom: "1px solid rgba(212,169,106,0.05)", cursor: "pointer",
                  transition: "padding-left 0.2s",
                }}
                onMouseEnter={e => (e.currentTarget as HTMLElement).style.paddingLeft = "12px"}
                onMouseLeave={e => (e.currentTarget as HTMLElement).style.paddingLeft = "0"}>
                  <div style={{ fontSize: 16 }}>
                    {isWhite ? "White" : "Black"} vs {isWhite ? g.BlackName : g.WhiteName}
                  </div>
                  <div style={{ display: "flex", gap: 32, alignItems: "center" }}>
                    <span style={{ color: won ? "#a8c97a" : g.Result === "1/2-1/2" ? "#9a8a72" : "#c97a7a", letterSpacing: 1, fontWeight: 600 }}>{g.Result}</span>
                    <span style={{ color: eloChange >= 0 ? "#a8c97a" : "#c97a7a", fontSize: 14 }}>{eloChange >= 0 ? "+" : ""}{eloChange} ELO</span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
      <div style={topBar} />
    </div>
  );
};