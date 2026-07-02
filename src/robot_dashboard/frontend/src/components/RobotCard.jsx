// components/RobotCard.jsx — CORRIGÉ
// Problèmes: statut hardcodé "online", pas de données réelles

const MISSION_COLORS = {
  idle:           { bg: "#1a2535", text: "#4a5568" },
  cleaning:       { bg: "rgba(0,255,136,.15)", text: "#00ff88" },
  return_to_dock: { bg: "rgba(255,215,0,.15)", text: "#ffd700" },
  safe_stop:      { bg: "rgba(255,71,87,.15)", text: "#ff4757" },
  charging:       { bg: "rgba(0,212,255,.15)", text: "#00d4ff" },
};

export default function RobotCard({ pose, connected }) {
  const mission = pose?.mission ?? "idle";
  const mc = MISSION_COLORS[mission] || MISSION_COLORS.idle;

  const rows = [
    { label: "Position",   value: `X=${(pose?.x??0).toFixed(2)}  Y=${(pose?.y??0).toFixed(2)}` },
    { label: "Vitesse",    value: `${(pose?.speed??0).toFixed(2)} m/s` },
    { label: "Couverture", value: `${(pose?.coverage??0).toFixed(1)}%` },
    { label: "Distance",   value: `${(pose?.distance??0).toFixed(1)} m` },
    { label: "Surface",    value: `${(pose?.cleaned_area??0).toFixed(1)} m²` },
    { label: "Liquide",    value: `${(pose?.liquid_level??100).toFixed(0)}%` },
  ];

  return (
    <div>
      {/* Statut connexion */}
      <div style={{
        display: "flex", alignItems: "center",
        gap: "8px", marginBottom: "12px",
      }}>
        <div style={{
          width: "8px", height: "8px",
          borderRadius: "50%",
          background: connected ? "#00ff88" : "#ff4757",
          boxShadow: connected
            ? "0 0 8px #00ff88" : "0 0 8px #ff4757",
          animation: connected
            ? "pulse 1.5s infinite" : "none",
        }} />
        <span style={{
          fontSize: "12px",
          color: connected ? "#00ff88" : "#ff4757",
          fontFamily: "monospace",
        }}>
          {connected ? "CONNECTÉ" : "DÉCONNECTÉ"}
        </span>
      </div>

      {/* Badge mission */}
      <div style={{ marginBottom: "12px" }}>
        <span style={{
          display: "inline-block",
          padding: "5px 14px",
          borderRadius: "20px",
          fontSize: "12px",
          fontWeight: 600,
          letterSpacing: "1px",
          textTransform: "uppercase",
          fontFamily: "monospace",
          background: mc.bg,
          color: mc.text,
        }}>
          {mission.replace(/_/g, " ")}
        </span>
      </div>

      {/* Indicateurs spray / humain */}
      <div style={{
        display: "flex", gap: "16px",
        marginBottom: "12px", flexWrap: "wrap",
      }}>
        <div style={{
          display: "flex", alignItems: "center", gap: "6px",
        }}>
          <div style={{
            width: "9px", height: "9px",
            borderRadius: "50%",
            background: pose?.spray_active ? "#00ff88" : "#1a2535",
            boxShadow: pose?.spray_active
              ? "0 0 6px #00ff88" : "none",
          }} />
          <span style={{ fontSize: "12px", color: "#c8d6e5" }}>
            Spray
          </span>
        </div>
        <div style={{
          display: "flex", alignItems: "center", gap: "6px",
        }}>
          <div style={{
            width: "9px", height: "9px",
            borderRadius: "50%",
            background: pose?.human_nearby ? "#ff4757" : "#00ff88",
            boxShadow: pose?.human_nearby
              ? "0 0 6px #ff4757" : "none",
          }} />
          <span style={{ fontSize: "12px", color: "#c8d6e5" }}>
            {pose?.human_nearby ? "⚠️ Humain" : "Zone libre"}
          </span>
        </div>
      </div>

      {/* Métriques */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "1fr 1fr",
        gap: "6px",
      }}>
        {rows.map(({ label, value }) => (
          <div key={label} style={{
            background: "#0d1520",
            border: "1px solid #1e3a5f",
            borderRadius: "6px",
            padding: "8px",
          }}>
            <div style={{
              fontSize: "9px", color: "#4a5568",
              letterSpacing: "1px", textTransform: "uppercase",
              marginBottom: "2px",
            }}>
              {label}
            </div>
            <div style={{
              fontSize: "13px", color: "#c8d6e5",
              fontFamily: "monospace", fontWeight: 600,
            }}>
              {value}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
