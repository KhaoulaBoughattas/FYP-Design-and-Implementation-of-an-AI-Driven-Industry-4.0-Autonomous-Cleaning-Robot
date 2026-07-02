// components/KpiCard.jsx — CORRIGÉ
// Problèmes: pas de couleurs dynamiques, pas d'icônes, layout cassé

export default function KpiCard({
  label, value, unit = "", icon = "📊",
  color = "#00d4ff", trend = null,
}) {
  return (
    <div style={{
      background: "#0d1520",
      border: "1px solid #1e3a5f",
      borderRadius: "8px",
      padding: "16px",
      textAlign: "center",
      position: "relative",
      overflow: "hidden",
    }}>
      {/* Barre couleur en haut */}
      <div style={{
        position: "absolute", top: 0, left: 0, right: 0,
        height: "2px", background: color,
      }} />

      {/* Icône */}
      <div style={{ fontSize: "20px", marginBottom: "6px" }}>
        {icon}
      </div>

      {/* Valeur */}
      <div style={{
        fontFamily: "monospace",
        fontSize: "26px",
        fontWeight: 700,
        color,
        lineHeight: 1,
        marginBottom: "4px",
      }}>
        {value ?? "—"}{unit}
      </div>

      {/* Label */}
      <div style={{
        fontSize: "10px",
        color: "#4a5568",
        letterSpacing: "1.5px",
        textTransform: "uppercase",
      }}>
        {label}
      </div>

      {/* Tendance optionnelle */}
      {trend !== null && (
        <div style={{
          fontSize: "11px",
          color: trend >= 0 ? "#00ff88" : "#ff4757",
          marginTop: "4px",
        }}>
          {trend >= 0 ? "▲" : "▼"} {Math.abs(trend).toFixed(1)}%
        </div>
      )}
    </div>
  );
}
