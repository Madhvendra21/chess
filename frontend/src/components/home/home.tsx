import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getLeaderboard } from "../../api/leaderboard";
import { getGames } from "../../api/games";

const Home = () => {
  const navigate = useNavigate();
  const [topPlayers, setTopPlayers] = useState<any[]>([]);
  const [recentGames, setRecentGames] = useState<any[]>([]);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    Promise.all([
      getLeaderboard().then(d => setTopPlayers(d.slice(0, 3))).catch(() => {}),
      getGames(0, 3).then(setRecentGames).catch(() => {}),
    ]).finally(() => setTimeout(() => setLoaded(true), 100));
  }, []);

  const navItems = [
    { label: "Live Record", sub: "Camera — auto-detect moves", path: "/record", hot: true },
    { label: "Upload Video", sub: "Process a recorded game", path: "/upload", hot: false },
    { label: "Leaderboard", sub: "ELO rankings & streaks", path: "/leaderboard", hot: false },
    { label: "Game History", sub: "Every game ever played", path: "/games", hot: false },
    { label: "Players", sub: "Profiles & statistics", path: "/players", hot: false },
    { label: "Tournaments", sub: "Brackets & results", path: "/tournaments", hot: false },
  ];

  const s: Record<string, React.CSSProperties> = {
    root: {
      minHeight: "100vh",
      background: "#120d06",
      fontFamily: "'Playfair Display', Georgia, serif",
      color: "#f0e8d5",
      opacity: loaded ? 1 : 0,
      transition: "opacity 0.7s ease",
    },
    topBar: { height: 3, background: "linear-gradient(90deg, #6b4423, #D4A96A, #f0d49a, #D4A96A, #6b4423)" },
    header: {
      padding: "36px 64px 28px",
      borderBottom: "1px solid rgba(212,169,106,0.15)",
      display: "flex", justifyContent: "space-between", alignItems: "flex-end",
    },
    logo: { fontSize: 52, margin: 0, fontWeight: 400, letterSpacing: -2, color: "#f0e8d5" },
    tagline: { fontSize: 13, color: "#9a7a5a", fontStyle: "italic", marginLeft: 16 },
    eyebrow: { fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase" as const, marginBottom: 8 },
    date: { textAlign: "right" as const, fontSize: 12, color: "#5a4a32", lineHeight: "1.9" },
    main: { padding: "0 64px 80px" },
    chessStrip: { height: 7, display: "flex", marginBottom: 52 },
    statGrid: { display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 2, marginBottom: 2 },
    statCard: {
      background: "#1c1208", border: "1px solid rgba(212,169,106,0.12)",
      padding: "28px 32px", position: "relative" as const, overflow: "hidden" as const,
    },
    statLabel: { fontSize: 10, letterSpacing: 4, color: "#5a4a32", textTransform: "uppercase" as const, marginBottom: 14 },
    statValue: { fontSize: 44, color: "#D4A96A", fontWeight: 300, marginBottom: 4, lineHeight: 1 },
    statSub: { fontSize: 12, color: "#5a4a32", fontStyle: "italic" },
    navGrid: { display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 2, marginBottom: 2 },
    navNum: { fontSize: 10, letterSpacing: 4, color: "#D4A96A", textTransform: "uppercase" as const, marginBottom: 14 },
    navLabel: { fontSize: 22, marginBottom: 8, fontWeight: 400 },
    navSub: { fontSize: 13, color: "#5a4a32", fontStyle: "italic" },
    section: { marginTop: 52, borderTop: "1px solid rgba(212,169,106,0.12)", paddingTop: 40 },
    sectionTitle: { fontSize: 10, letterSpacing: 5, color: "#D4A96A", textTransform: "uppercase" as const, marginBottom: 28 },
    gameRow: {
      display: "flex", justifyContent: "space-between", alignItems: "center",
      padding: "15px 0", borderBottom: "1px solid rgba(212,169,106,0.06)",
      cursor: "pointer", transition: "padding-left 0.2s ease",
    },
    podium: { display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 2 },
    podiumCard: { padding: "24px", textAlign: "center" as const, cursor: "pointer" },
    footer: {
      borderTop: "1px solid rgba(212,169,106,0.08)", padding: "18px 64px",
      display: "flex", justifyContent: "space-between",
      fontSize: 10, color: "#2a1e0a", letterSpacing: 3,
    },
  };

  return (
    <div style={s.root}>
      <div style={s.topBar} />

      <header style={s.header}>
        <div>
          <div style={s.eyebrow}>Office Chess Intelligence Platform</div>
          <div style={{ display: "flex", alignItems: "baseline" }}>
            <h1 style={s.logo}>VizMate</h1>
            <span style={s.tagline}>— See Every Move</span>
          </div>
        </div>
        <div style={s.date}>
          <div>{new Date().toLocaleDateString("en-GB", { weekday: "long" })}</div>
          <div style={{ color: "#D4A96A" }}>
            {new Date().toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" })}
          </div>
        </div>
      </header>

      <main style={s.main}>
        {/* Chess strip */}
        <div style={s.chessStrip}>
          {Array.from({ length: 40 }).map((_, i) => (
            <div key={i} style={{ flex: 1, background: i % 2 === 0 ? "#2a1a08" : "#3d2a14" }} />
          ))}
        </div>

        {/* Stats */}
        <div style={s.statGrid}>
          {[
            { label: "Top ELO Rating", value: topPlayers[0]?.ELO ?? "—", sub: topPlayers[0]?.FullName ?? "No players yet" },
            { label: "Games Recorded", value: recentGames.length || "0", sub: "Automatically tracked" },
            { label: "Active Players", value: topPlayers.length || "0", sub: "Registered competitors" },
          ].map((c, i) => (
            <div key={i} style={s.statCard}>
              <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 2, background: i === 0 ? "#D4A96A" : "rgba(212,169,106,0.12)" }} />
              <div style={s.statLabel}>{c.label}</div>
              <div style={s.statValue}>{c.value}</div>
              <div style={s.statSub}>{c.sub}</div>
            </div>
          ))}
        </div>

        {/* Nav */}
        <div style={s.navGrid}>
          {navItems.map((item, i) => (
            <button key={item.path} onClick={() => navigate(item.path)} style={{
              background: item.hot ? "#2a1608" : "#161008",
              border: item.hot ? "1px solid rgba(212,169,106,0.35)" : "1px solid rgba(212,169,106,0.08)",
              color: "#f0e8d5", padding: "32px", textAlign: "left",
              cursor: "pointer", fontFamily: "'Playfair Display', Georgia, serif",
              transition: "all 0.2s ease", position: "relative", overflow: "hidden",
            }}
            onMouseEnter={e => {
              const el = e.currentTarget as HTMLElement;
              el.style.background = "#2a1a08";
              el.style.borderColor = "rgba(212,169,106,0.4)";
              el.style.paddingLeft = "40px";
            }}
            onMouseLeave={e => {
              const el = e.currentTarget as HTMLElement;
              el.style.background = item.hot ? "#2a1608" : "#161008";
              el.style.borderColor = item.hot ? "rgba(212,169,106,0.35)" : "rgba(212,169,106,0.08)";
              el.style.paddingLeft = "32px";
            }}>
              {item.hot && <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 2, background: "#D4A96A" }} />}
              <div style={s.navNum}>{item.hot ? "● Live" : `0${i + 1}`}</div>
              <div style={s.navLabel}>{item.label}</div>
              <div style={s.navSub}>{item.sub}</div>
            </button>
          ))}
        </div>

        {/* Recent games */}
        {recentGames.length > 0 && (
          <div style={s.section}>
            <div style={s.sectionTitle}>Recent Games</div>
            {recentGames.map((g: any) => (
              <div key={g.GameID} style={s.gameRow}
                onClick={() => navigate(`/games/${g.GameID}`)}
                onMouseEnter={e => (e.currentTarget as HTMLElement).style.paddingLeft = "16px"}
                onMouseLeave={e => (e.currentTarget as HTMLElement).style.paddingLeft = "0"}>
                <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
                  <span style={{ fontSize: 17 }}>{g.WhiteName}</span>
                  <span style={{ fontSize: 11, color: "#3a2a14", letterSpacing: 2 }}>VS</span>
                  <span style={{ fontSize: 17 }}>{g.BlackName}</span>
                </div>
                <div style={{ display: "flex", gap: 32, alignItems: "center" }}>
                  <span style={{ color: g.Result === "1-0" ? "#a8c97a" : g.Result === "0-1" ? "#c97a7a" : "#9a8a72", fontWeight: 600, letterSpacing: 2, fontSize: 13 }}>
                    {g.Result}
                  </span>
                  <span style={{ fontSize: 11, color: "#3a2a14" }}>{g.EndedAt ? new Date(g.EndedAt).toLocaleDateString("en-GB") : ""}</span>
                  <span style={{ color: "#D4A96A", fontSize: 16 }}>›</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Podium */}
        {topPlayers.length > 0 && (
          <div style={s.section}>
            <div style={s.sectionTitle}>Top Ranked Players</div>
            <div style={s.podium}>
              {topPlayers.map((p, i) => (
                <div key={p.PlayerID} style={{
                  ...s.podiumCard,
                  background: i === 0 ? "#221408" : "#161008",
                  border: i === 0 ? "1px solid rgba(212,169,106,0.3)" : "1px solid rgba(212,169,106,0.07)",
                }} onClick={() => navigate(`/players/${p.PlayerID}`)}>
                  <div style={{ fontSize: 10, color: "#D4A96A", letterSpacing: 4, marginBottom: 14 }}>RANK #{i + 1}</div>
                  <div style={{ fontSize: 19, marginBottom: 6 }}>{p.FullName}</div>
                  <div style={{ fontSize: 38, color: "#D4A96A", fontWeight: 300, lineHeight: 1 }}>{p.ELO}</div>
                  <div style={{ fontSize: 11, color: "#3a2a14", marginTop: 10, letterSpacing: 1 }}>
                    {p.Wins}W · {p.Losses}L · {p.Draws}D
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      <footer style={s.footer}>
        <span>VIZMATE — SEE EVERY MOVE</span>
        <span>OFFICE CHESS INTELLIGENCE</span>
      </footer>
      <div style={s.topBar} />
    </div>
  );
};

export default Home;