// pages/AlertsPage.jsx
import { useEffect, useState } from "react";
import { getAlerts } from "../services/api";

const TYPE_ICONS = {
  HUMAN_DETECTED: "👤", HUMAN_CLEARED: "✅",
  DANGER: "🚨", PROLONGED_DANGER: "🚨",
  DEFAULT: "⚠️",
};
const TYPE_COLORS = {
  HUMAN_DETECTED: "#ff4757", DANGER: "#ff4757",
  PROLONGED_DANGER: "#ff4757", HUMAN_CLEARED: "#00ff88",
  DEFAULT: "#ffd700",
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    getAlerts(50).then(setAlerts).catch(() => {});
    const t = setInterval(() =>
      getAlerts(50).then(setAlerts).catch(() => {}), 10000);
    return () => clearInterval(t);
  }, []);

  return (
    <div style={{ padding: "16px" }}>
      <h2 style={{ color: "#00d4ff", marginBottom: "16px",
        fontSize: "16px", letterSpacing: "2px",
        textTransform: "uppercase" }}>
        🚨 Alertes Sécurité
      </h2>
      <div style={{ background: "#111827", border: "1px solid #1e3a5f",
        borderRadius: "8px", padding: "16px" }}>
        {alerts.length === 0 ? (
          <div style={{ color: "#4a5568", textAlign: "center",
            padding: "40px", fontSize: "14px" }}>
            ✅ Aucune alerte enregistrée
          </div>
        ) : (
          <table style={{ width: "100%", borderCollapse: "collapse",
            fontSize: "12px" }}>
            <thead>
              <tr>{["Type","Heure","Position","Durée","Résolu"].map(h => (
                <th key={h} style={{ textAlign: "left", color: "#4a5568",
                  fontSize: "10px", letterSpacing: "1px",
                  textTransform: "uppercase", padding: "6px 10px",
                  borderBottom: "1px solid #1e3a5f" }}>{h}</th>
              ))}</tr>
            </thead>
            <tbody>
              {alerts.map((a, i) => {
                const color = TYPE_COLORS[a.event_type] || TYPE_COLORS.DEFAULT;
                const icon  = TYPE_ICONS[a.event_type]  || TYPE_ICONS.DEFAULT;
                return (
                  <tr key={i} style={{
                    background: i % 2 === 0 ? "transparent" : "#0d1520",
                  }}>
                    <td style={{ padding: "8px 10px",
                      borderBottom: "1px solid #1a2535",
                      color, fontFamily: "monospace",
                      display: "flex", alignItems: "center", gap: "6px" }}>
                      <span>{icon}</span>
                      <span>{a.event_type?.replace(/_/g," ")}</span>
                    </td>
                    <td style={{ padding: "8px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace", color: "#4a5568",
                      fontSize: "11px" }}>
                      {new Date(a.timestamp*1000).toLocaleString("fr")}
                    </td>
                    <td style={{ padding: "8px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace", color: "#c8d6e5" }}>
                      ({(a.robot_x||0).toFixed(1)}, {(a.robot_y||0).toFixed(1)})
                    </td>
                    <td style={{ padding: "8px 10px",
                      borderBottom: "1px solid #1a2535",
                      fontFamily: "monospace", color: "#c8d6e5" }}>
                      {a.duration_sec > 0
                        ? `${a.duration_sec.toFixed(1)}s` : "—"}
                    </td>
                    <td style={{ padding: "8px 10px",
                      borderBottom: "1px solid #1a2535",
                      color: a.resolved ? "#00ff88" : "#ff4757" }}>
                      {a.resolved ? "✅ Oui" : "⚠️ Non"}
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
