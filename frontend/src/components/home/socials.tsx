const Socials = () => {
  const socials = [
    {"network": "github", "url": "https://github.com/Pbatch/CameraChessWeb", "bgColor": "#111111"},
    {"network": "youtube", "url": "https://www.youtube.com/channel/UCtgc3RevHj6UHq1D8Ymarmw"},
  ]

  const icons: any[] = [];
  socials.forEach(social => {
    icons.push(
      <div key={social.network} className="col">
        <a href={social.url} target="_blank" rel="noreferrer"
           style={{ color: "#D4A96A", fontSize: 24, textDecoration: "none" }}>
          {social.network === "github" ? "🐙" : social.network === "youtube" ? "▶️" : "🔗"}
        </a>
      </div>
    );
  });
  return icons;
};

export default Socials;
