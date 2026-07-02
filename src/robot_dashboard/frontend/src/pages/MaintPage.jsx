// pages/MaintPage.jsx
import { useEffect, useState } from "react";
import { getMaintenance } from "../services/api";

const STATUS_COLORS = {
  NORMAL: "#00ff88", WARNING: "#ffd700", CRITICAL: "#ff4757",
};

export default function MaintPage() {
  const [preds, setPreds] = useState([]);

  useEffect(() => {
    getMaintenance(30).then(setPreds).catch(() => {});
    const t = setInterval(() =>
      getMaintenance(30).then(setPreds).catch(() => {}), 30000);
    return () => clearInterval(t);
  }, []);

  // Score moyen santé
  const avgHealth = preds.length > 0
    ? preds.reduce((s, p) => s + (p.health_score || 100), 0) / preds.length
    : 100;

  return (
    <div style={{ padding: "16px" }}>
      <h2 style={{ color: "#00d4ff", marginBottom: "16px",
        fontSize: "16px", letterSpacing: "2px",
        textTransform: "uppercase" }}>
        🔧 Maintenance Prédictive IA
      </h2>

      {/* Score global */}
      <div style={{ display: "grid",
        gridTemplateColumns: "repeat(3, 1fr)",
        gap: "12px", marginBottom: "16px" }}>
        {[
          { label: "Score Santé Moyen",
            value: `${avgHealth.toFixed(0)}%`,
            color: avgHealth > 70 ? "#00ff88" :
                   avgHealth > 40 ? "#ffd700" : "#ff4757" },
          { label: "Prédictions Totales",
            value: preds.length, color: "#00d4ff" },
          { label: "Alertes Critiques",
            value: preds.filter(p => p.status === "CRITICAL").length,
            color: "#ff4757" },
        ].map(({ label, value, color }) => (
          <div key={label} style={{ background: "#111827",
            border: "1px solid #1e3a5f", borderRadius: "8px",
            padding: "16px", textAlign: "center" }}>
            <div style={{ fontFamily: "monospace", fontSize: "28px",
              fontWeight: 700, color }}>{value}</div>
            <div style={{ fontSize: "10px", color: "#4a5568",
              letterSpacing: "1px", textTransform: "uppercase",
              marginTop: "4px" }}>{label}</div>
          </div>
        ))}
      </div>

      {/* Table prédictions */}
      <div style={{ background: "#111827", border: "1px solid #1e3a5f",
        borderRadius: "8px", padding: "16px" }}>
        <div style={{ fontSize: "11px", color: "#4a5568",
          letterSpacing: "2px", textTransform: "uppercase",
          marginBottom: "12px" }}>Historique Prédictions</div>
        {preds.length === 0 ? (
          <div style={{ color: "#4a5568", textAlign: "center",
            padding: "40px" }}>
            ✅ Système sain — Aucune anomalie détectée
          </div>
        ) : (
          <table style={{ width: "100%", borderCollapse: "collapse",
            fontSize: "12px" }}>
            <thead>
              <tr>{["Heure","Composant","Score Anomalie",
                "Santé","Statut","Recommandation"].map(h => (
                <th key={h} style={{ textAlign: "left", color: "#4a5568",
                  fontSize: "10px", letterSpacing: "1px",
                  textTransform: "uppercase", padding: "6px 10px",
                  borderBottom: "1px solid #1e3a5f" }}>{h}</th>
              ))}</tr>
            </thead>
            <tbody>
              {preds.map((p, i) => {
                const sc = p.status || "NORMAL";
                const color = STATUS_COLORS[sc] || "#4a5568";
                return (
                  <tr key={i}>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace", color: "#4a5568",
                      fontSize: "11px" }}>
                      {new Date(p.timestamp*1000).toLocaleString("fr")}
                    </td>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535",
                      color: "#00d4ff", fontFamily: "monospace" }}>
                      {p.component}
                    </td>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace",
                      color: p.anomaly_score > 0.7 ? "#ff4757" :
                             p.anomaly_score > 0.4 ? "#ffd700" : "#00ff88" }}>
                      {(p.anomaly_score||0).toFixed(3)}
                    </td>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace", color }}>
                      {(p.health_score||100).toFixed(0)}%
                    </td>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535", color }}>
                      {sc}
                    </td>
                    <td style={{ padding: "7px 10px",
                      borderBottom: "1px solid #1a2535",
                      color: "#c8d6e5", fontSize: "11px" }}>
                      {p.recommendation || "—"}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
