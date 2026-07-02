// components/MissionTimeline.jsx — CORRIGÉ
// Problèmes: données hardcodées, pas de durée calculée

import { useEffect, useState } from "react";
import { getSessions } from "../services/api";

const STATUS_COLORS = {
  completed:   "#00ff88",
  running:     "#00d4ff",
  interrupted: "#ff4757",
};

const STATUS_ICONS = {
  completed:   "✅",
  running:     "🔄",
  interrupted: "⛔",
};

function formatDuration(start, end) {
  const s = end > 0 ? end - start : Date.now() / 1000 - start;
  const m = Math.floor(s / 60);
  const h = Math.floor(m / 60);
  if (h > 0) return `${h}h ${m % 60}m`;
  return `${m}m ${Math.floor(s % 60)}s`;
}

export default function MissionTimeline() {
  const [sessions, setSessions] = useState([]);

  useEffect(() => {
    getSessions(8).then(setSessions).catch(() => {});
    const t = setInterval(() => {
      getSessions(8).then(setSessions).catch(() => {});
    }, 30000);
    return () => clearInterval(t);
  }, []);

  if (sessions.length === 0) {
    return (
      <div style={{
        color: "#4a5568", fontSize: "12px",
        textAlign: "center", padding: "20px",
      }}>
        Aucune session enregistrée
      </div>
    );
  }

  return (
    <div style={{
      maxHeight: "280px", overflowY: "auto",
    }}>
      {sessions.map((s, i) => {
        const color  = STATUS_COLORS[s.status] || "#4a5568";
        const icon   = STATUS_ICONS[s.status]  || "❓";
        const start  = new Date(s.start_time * 1000)
          .toLocaleTimeString("fr", {
            hour: "2-digit", minute: "2-digit",
          });
        const dur    = formatDuration(s.start_time, s.end_time);

        return (
          <div key={i} style={{
            display: "flex", gap: "12px",
            padding: "10px 0",
            borderBottom: "1px solid #1a2535",
            alignItems: "flex-start",
          }}>
            {/* Timeline dot */}
            <div style={{
              display: "flex", flexDirection: "column",
              alignItems: "center", flexShrink: 0,
              paddingTop: "2px",
            }}>
              <div style={{
                fontSize: "14px", lineHeight: 1,
              }}>
                {icon}
              </div>
              {i < sessions.length - 1 && (
                <div style={{
                  width: "2px", height: "24px",
                  background: "#1e3a5f", marginTop: "4px",
                }} />
              )}
            </div>

            {/* Contenu */}
            <div style={{ flex: 1 }}>
              <div style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: "4px",
              }}>
                <span style={{
                  fontSize: "12px", fontFamily: "monospace",
                  color,
                }}>
                  Session #{s.id} — {start}
                </span>
                <span style={{
                  fontSize: "10px", color: "#4a5568",
                }}>
                  {dur}
                </span>
              </div>

              <div style={{
                display: "flex", gap: "12px",
                flexWrap: "wrap",
              }}>
                {[
                  { l: "Cov", v: `${(s.coverage_pct||0).toFixed(0)}%` },
                  { l: "Dist", v: `${(s.total_distance||0).toFixed(1)}m` },
                  { l: "Bat", v: `${(s.battery_used||0).toFixed(0)}%` },
                  { l: "Déchets", v: s.waste_detected||0 },
                ].map(({ l, v }) => (
                  <div key={l} style={{ fontSize: "11px" }}>
                    <span style={{ color: "#4a5568" }}>{l}: </span>
                    <span style={{
                      color: "#c8d6e5", fontFamily: "monospace",
                    }}>
                      {v}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
