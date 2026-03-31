import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getTournaments, getTournament, createTournament, addParticipant } from "../../api/leaderboard";
import { getPlayers } from "../../api/players";

const font = "'Playfair Display', Georgia, serif";
const topBar = { height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" } as React.CSSProperties;

const statusColor = (s: string) => s === "active" ? "#a8c97a" : s === "completed" ? "#3a2a14" : "#D4A96A";

export const TournamentList = () => {
  const [tournaments, setTournaments] = useState<any[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [formName, setFormName] = useState("");
  const navigate = useNavigate();

  const load = () => getTournaments().then(setTournaments).catch(console.error);
  useEffect(() => { load(); }, []);

  const handleCreate = async () => {
    if (!formName.trim()) return;
    await createTournament({ name: formName });
    setFormName(""); setShowForm(false); load();
  };

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>VizMate</div>
          <h1 style={{ fontSize: 40, fontWeight: 400, margin: 0 }}>Tournaments</h1>
        </div>
        <div style={{ display: "flex", gap: 12 }}>
          <button onClick={() => setShowForm(f => !f)} style={{ background: "#D4A96A", border: "none", color: "#120d06", padding: "10px 28px", cursor: "pointer", fontFamily: font, fontSize: 14, letterSpacing: 1 }}>
            + New Tournament
          </button>
          <button onClick={() => navigate("/")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}
            onMouseEnter={e => { (e.currentTarget as HTMLElement).style.color = "#D4A96A"; (e.currentTarget as HTMLElement).style.borderColor = "#D4A96A"; }}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.color = "#9a8a72"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.2)"; }}>
            ← Home
          </button>
        </div>
      </header>

      {showForm && (
        <div style={{ background: "#1c1208", borderBottom: "1px solid rgba(212,169,106,0.1)", padding: "24px 64px", display: "flex", gap: 12 }}>
          <input value={formName} onChange={e => setFormName(e.target.value)} placeholder="Tournament name"
            style={{ background: "#120d06", border: "1px solid rgba(212,169,106,0.2)", color: "#f0e8d5", padding: "10px 16px", fontFamily: font, fontSize: 15, width: 300 }} />
          <button onClick={handleCreate} style={{ background: "#D4A96A", border: "none", color: "#120d06", padding: "10px 28px", cursor: "pointer", fontFamily: font, fontSize: 14 }}>
            Create
          </button>
        </div>
      )}

      <div style={{ padding: "48px 64px" }}>
        {tournaments.length === 0 && <div style={{ color: "#3a2a14", fontStyle: "italic", fontSize: 18 }}>No tournaments yet. Create one to get started.</div>}
        {tournaments.map((t: any) => (
          <div key={t.TournamentID} onClick={() => navigate(`/tournaments/${t.TournamentID}`)} style={{
            display: "flex", justifyContent: "space-between", alignItems: "center",
            padding: "22px 0", borderBottom: "1px solid rgba(212,169,106,0.06)", cursor: "pointer",
            transition: "padding-left 0.2s",
          }}
          onMouseEnter={e => (e.currentTarget as HTMLElement).style.paddingLeft = "12px"}
          onMouseLeave={e => (e.currentTarget as HTMLElement).style.paddingLeft = "0"}>
            <div>
              <div style={{ fontSize: 22, marginBottom: 4 }}>{t.Name}</div>
              <div style={{ fontSize: 12, color: "#3a2a14", fontStyle: "italic" }}>{t.Format?.replace("_", " ")}</div>
            </div>
            <div style={{ display: "flex", gap: 24, alignItems: "center" }}>
              <span style={{ fontSize: 10, letterSpacing: 2, textTransform: "uppercase", color: statusColor(t.Status), border: `1px solid ${statusColor(t.Status)}`, padding: "5px 14px" }}>
                {t.Status}
              </span>
              <span style={{ color: "#D4A96A", fontSize: 18 }}>›</span>
            </div>
          </div>
        ))}
      </div>
      <div style={topBar} />
    </div>
  );
};

export const BracketView = () => {
  const { id } = useParams<{ id: string }>();
  const [tournament, setTournament] = useState<any>(null);
  const [allPlayers, setAllPlayers] = useState<any[]>([]);
  const [selectedPlayer, setSelectedPlayer] = useState<number | null>(null);
  const navigate = useNavigate();

  const load = () => { if (id) getTournament(Number(id)).then(setTournament).catch(console.error); };
  useEffect(() => { load(); getPlayers().then(setAllPlayers).catch(console.error); }, [id]);

  if (!tournament) return <div style={{ background: "#120d06", minHeight: "100vh", color: "#3a2a14", padding: 64, fontFamily: font, fontStyle: "italic" }}>Loading...</div>;

  const participants: any[] = tournament.participants ?? [];
  const games: any[] = tournament.games ?? [];

  return (
    <div style={{ minHeight: "100vh", background: "#120d06", color: "#f0e8d5", fontFamily: font }}>
      <div style={topBar} />
      <header style={{ padding: "36px 64px 28px", borderBottom: "1px solid rgba(212,169,106,0.12)", display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase", marginBottom: 8 }}>Tournament</div>
          <h1 style={{ fontSize: 36, fontWeight: 400, margin: 0 }}>{tournament.Name}</h1>
        </div>
        <button onClick={() => navigate("/tournaments")} style={{ background: "none", border: "1px solid rgba(212,169,106,0.2)", color: "#9a8a72", padding: "10px 24px", cursor: "pointer", fontFamily: font, fontSize: 13 }}>
          ← Tournaments
        </button>
      </header>

      <div style={{ padding: "48px 64px", display: "grid", gridTemplateColumns: "280px 1fr", gap: 64 }}>
        <div>
          <div style={{ fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase", marginBottom: 24 }}>Participants</div>
          {participants.map((p: any, i: number) => (
            <div key={p.PlayerID} style={{ display: "flex", justifyContent: "space-between", padding: "12px 0", borderBottom: "1px solid rgba(212,169,106,0.05)" }}>
              <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
                <span style={{ fontSize: 10, color: "#3a2a14" }}>#{i + 1}</span>
                <span style={{ fontSize: 16 }}>{p.FullName}</span>
              </div>
              <span style={{ color: "#D4A96A", fontSize: 15 }}>{p.ELO}</span>
            </div>
          ))}

          <div style={{ marginTop: 28 }}>
            <select onChange={e => setSelectedPlayer(Number(e.target.value))} style={{ background: "#1c1208", border: "1px solid rgba(212,169,106,0.15)", color: "#f0e8d5", padding: "10px 12px", width: "100%", marginBottom: 10, fontFamily: font, fontSize: 14 }}>
              <option value="">Add a player...</option>
              {allPlayers.filter(p => !participants.find((pp: any) => pp.PlayerID === p.PlayerID)).map(p => (
                <option key={p.PlayerID} value={p.PlayerID}>{p.FullName} ({p.ELO})</option>
              ))}
            </select>
            <button onClick={async () => { if (selectedPlayer && id) { await addParticipant(Number(id), selectedPlayer); load(); } }}
              style={{ background: "#D4A96A", border: "none", color: "#120d06", padding: "10px", cursor: "pointer", width: "100%", fontFamily: font, fontSize: 14 }}>
              Add to Tournament
            </button>
          </div>
        </div>

        <div>
          <div style={{ fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase", marginBottom: 24 }}>Games</div>
          {games.length === 0 && <div style={{ color: "#3a2a14", fontStyle: "italic", fontSize: 17 }}>No games played yet.</div>}
          {games.map((g: any) => (
            <div key={g.GameID} onClick={() => navigate(`/games/${g.GameID}`)} style={{
              display: "flex", justifyContent: "space-between", alignItems: "center",
              padding: "16px 20px", background: "#1c1208", border: "1px solid rgba(212,169,106,0.07)",
              marginBottom: 2, cursor: "pointer", transition: "all 0.15s",
            }}
            onMouseEnter={e => { (e.currentTarget as HTMLElement).style.background = "#221408"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.25)"; }}
            onMouseLeave={e => { (e.currentTarget as HTMLElement).style.background = "#1c1208"; (e.currentTarget as HTMLElement).style.borderColor = "rgba(212,169,106,0.07)"; }}>
              <span style={{ fontSize: 17 }}>{g.WhiteName} vs {g.BlackName}</span>
              <div style={{ display: "flex", gap: 24, alignItems: "center" }}>
                <span style={{ color: "#D4A96A", letterSpacing: 1, fontWeight: 600 }}>{g.Result}</span>
                <span style={{ fontSize: 12, color: "#3a2a14" }}>{g.EndedAt ? new Date(g.EndedAt).toLocaleDateString("en-GB") : ""}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div style={topBar} />
    </div>
  );
};