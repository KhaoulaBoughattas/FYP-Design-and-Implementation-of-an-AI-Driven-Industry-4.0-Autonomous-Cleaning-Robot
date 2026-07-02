// components/AlertsPanel.jsx — CORRIGÉ
// Problèmes: données statiques hardcodées, pas de timestamp réel

import { useEffect, useState } from "react";
import { getAlerts } from "../services/api";

const ICONS = {
  HUMAN_DETECTED:        "👤",
  HUMAN_CLEARED:         "✅",
  DANGER:                "🚨",
  PROLONGED_DANGER:      "🚨",
  HUMAN_DETECTED_VISION: "👁️",
  DEFAULT:               "⚠️",
};

const COLORS = {
  HUMAN_DETECTED:   "#ff4757",
  DANGER:           "#ff4757",
  PROLONGED_DANGER: "#ff4757",
  HUMAN_CLEARED:    "#00ff88",
  DEFAULT:          "#ffd700",
};

export default function AlertsPanel({ liveAlerts = [] }) {
  const [dbAlerts, setDbAlerts] = useState([]);

  // Charger alertes depuis API au montage
  useEffect(() => {
    getAlerts(15)
      .then(setDbAlerts)
      .catch(() => {});
  }, []);

  // Combiner alertes live (WebSocket) + DB
  const all = [
    ...liveAlerts.map(a => ({ ...a, source: "live" })),
    ...dbAlerts.map(a => ({
      event_type: a.event_type,
      timestamp:  a.timestamp,
      source:     "db",
    })),
  ].slice(0, 20);

  return (
    <div style={{ maxHeight: "220px", overflowY: "auto" }}>
      {all.length === 0 ? (
        <div style={{
          color: "#4a5568", fontSize: "12px",
          padding: "12px", textAlign: "center",
        }}>
          ✅ Aucune alerte
        </div>
      ) : (
        all.map((alert, i) => {
          const type  = alert.event_type || alert.type || "DEFAULT";
          const icon  = ICONS[type]  || ICONS.DEFAULT;
          const color = COLORS[type] || COLORS.DEFAULT;
          const ts    = alert.timestamp
            ? new Date(alert.timestamp * 1000).toLocaleTimeString("fr")
            : "--:--:--";

          return (
            <div key={i} style={{
              display: "flex", gap: "8px",
              padding: "6px 0",
              borderBottom: "1px solid #1a2535",
              alignItems: "flex-start",
            }}>
              <span style={{ fontSize: "14px", flexShrink: 0 }}>
                {icon}
              </span>
              <div>
                <div style={{
                  fontSize: "10px", color: "#4a5568",
                }}>
                  {ts}
                  {alert.source === "live" && (
                    <span style={{
                      marginLeft: "6px",
                      background: "#00d4ff20",
                      color: "#00d4ff",
                      padding: "1px 5px",
                      borderRadius: "3px",
                      fontSize: "9px",
                    }}>
                      LIVE
                    </span>
                  )}
                </div>
                <div style={{
                  fontSize: "12px", color,
                  fontFamily: "monospace",
                }}>
                  {alert.message || type.replace(/_/g, " ")}
                </div>
              </div>
            </div>
          );
        })
      )}
    </div>
  );
}
