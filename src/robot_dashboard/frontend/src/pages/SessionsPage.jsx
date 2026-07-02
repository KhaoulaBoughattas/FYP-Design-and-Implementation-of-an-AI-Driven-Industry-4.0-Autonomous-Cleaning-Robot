// pages/SessionsPage.jsx
import { useEffect, useState } from "react";
import { getSessions } from "../services/api";
import MissionTimeline from "../components/MissionTimeline";

export default function SessionsPage() {
  const [sessions, setSessions] = useState([]);

  useEffect(() => {
    getSessions(20).then(setSessions).catch(() => {});
  }, []);

  const total_dist = sessions.reduce((s, x) => s + (x.total_distance || 0), 0);
  const avg_cov    = sessions.length
    ? sessions.reduce((s, x) => s + (x.coverage_pct || 0), 0) / sessions.length
    : 0;
  const total_waste = sessions.reduce((s, x) => s + (x.waste_detected || 0), 0);

  return (
    <div style={{ padding: "16px" }}>
      <h2 style={{ color: "#00d4ff", marginBottom: "16px",
        fontSize: "16px", letterSpacing: "2px",
        textTransform: "uppercase" }}>
        📋 Sessions de Mission
      </h2>

      {/* Stats globales */}
      <div style={{ display: "grid",
        gridTemplateColumns: "repeat(4,1fr)",
        gap: "12px", marginBottom: "16px" }}>
        {[
          { l: "Total Sessions", v: sessions.length, c: "#00d4ff" },
          { l: "Distance Totale", v: `${total_dist.toFixed(1)}m`, c: "#ffd700" },
          { l: "Couv. Moyenne", v: `${avg_cov.toFixed(1)}%`, c: "#00ff88" },
          { l: "Déchets Total", v: total_waste, c: "#ff6b35" },
        ].map(({ l, v, c }) => (
          <div key={l} style={{ background: "#111827",
            border: "1px solid #1e3a5f", borderRadius: "8px",
            padding: "16px", textAlign: "center" }}>
            <div style={{ fontFamily: "monospace", fontSize: "24px",
              fontWeight: 700, color: c }}>{v}</div>
            <div style={{ fontSize: "10px", color: "#4a5568",
              letterSpacing: "1px", textTransform: "uppercase",
              marginTop: "4px" }}>{l}</div>
          </div>
        ))}
      </div>

      {/* Timeline */}
      <div style={{ background: "#111827", border: "1px solid #1e3a5f",
        borderRadius: "8px", padding: "16px" }}>
        <div style={{ fontSize: "11px", color: "#4a5568",
          letterSpacing: "2px", textTransform: "uppercase",
          marginBottom: "12px" }}>Timeline</div>
        <MissionTimeline />
      </div>
    </div>
  );
}
