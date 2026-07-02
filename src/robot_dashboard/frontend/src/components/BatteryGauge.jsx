// components/BatteryGauge.jsx — CORRIGÉ
// Problèmes: valeur statique, pas de couleur dynamique, pas d'animation

export default function BatteryGauge({ value = 100 }) {
  const color =
    value > 50 ? "#00ff88" :
    value > 20 ? "#ffd700" : "#ff4757";

  const segments = 10;
  const filled = Math.round((value / 100) * segments);

  return (
    <div style={{ textAlign: "center" }}>
      {/* Barre batterie style industriel */}
      <div style={{
        display: "flex", gap: "3px",
        justifyContent: "center", marginBottom: "8px"
      }}>
        {Array.from({ length: segments }).map((_, i) => (
          <div key={i} style={{
            width: "16px", height: "28px",
            borderRadius: "3px",
            background: i < filled ? color : "#1a2535",
            border: `1px solid ${i < filled ? color : "#2a3545"}`,
            boxShadow: i < filled ? `0 0 6px ${color}40` : "none",
            transition: "all 0.3s ease",
          }} />
        ))}
        {/* Borne positive */}
        <div style={{
          width: "6px", height: "14px",
          background: "#4a5568", borderRadius: "2px",
          alignSelf: "center", marginLeft: "2px",
        }} />
      </div>

      {/* Valeur numérique */}
      <div style={{
        fontFamily: "monospace",
        fontSize: "28px",
        fontWeight: 700,
        color,
        lineHeight: 1,
        transition: "color 0.5s",
      }}>
        {value.toFixed(1)}%
      </div>

      {/* Statut */}
      <div style={{
        fontSize: "11px",
        color: value < 20 ? "#ff4757" : "#4a5568",
        marginTop: "4px",
        letterSpacing: "1px",
        textTransform: "uppercase",
      }}>
        {value < 5  ? "⛔ CRITIQUE" :
         value < 20 ? "⚠️ FAIBLE" :
         value < 50 ? "🔋 MOYEN" : "✅ BON"}
      </div>
    </div>
  );
}
