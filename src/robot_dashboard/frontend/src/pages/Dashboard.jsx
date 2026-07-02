// pages/Dashboard.jsx — CORRIGÉ
// Page principale avec tous les composants connectés

import { useEffect, useState } from "react";
import RobotMap        from "../components/RobotMap";
import RobotCard       from "../components/RobotCard";
import BatteryGauge    from "../components/BatteryGauge";
import KpiCard         from "../components/KpiCard";
import AlertsPanel     from "../components/AlertsPanel";
import WasteChart      from "../components/WasteChart";
import MissionTimeline from "../components/MissionTimeline";
import useRobotPose    from "../hooks/useRobotPose";
import useRobotSocket  from "../hooks/useRobotSocket";
import { getKPIToday } from "../services/api";

const card = {
  background: "#111827",
  border: "1px solid #1e3a5f",
  borderRadius: "8px",
  padding: "16px",
  position: "relative",
  overflow: "hidden",
};
const cardTop = {
  position: "absolute", top: 0, left: 0, right: 0,
  height: "2px",
  background: "linear-gradient(90deg,#00d4ff,#00ff88)",
};
const title = {
  fontSize: "11px", fontWeight: 600, color: "#4a5568",
  letterSpacing: "2px", textTransform: "uppercase",
  marginBottom: "12px",
};

export default function Dashboard() {
  const { pose, path, connected } = useRobotPose();
  const { alerts, waste }         = useRobotSocket();
  const [kpi, setKpi]             = useState(null);

  useEffect(() => {
    getKPIToday().then(setKpi).catch(() => {});
    const t = setInterval(() => {
      getKPIToday().then(setKpi).catch(() => {});
    }, 60000);
    return () => clearInterval(t);
  }, []);

  return (
    <div style={{ padding: "16px", maxWidth: "1600px", margin: "0 auto" }}>

      {/* Header */}
      <div style={{
        display: "flex", justifyContent: "space-between",
        alignItems: "center", marginBottom: "16px",
      }}>
        <h1 style={{
          fontSize: "18px", fontWeight: 700,
          color: "#00d4ff", letterSpacing: "2px",
          textTransform: "uppercase",
        }}>
          Tableau de Bord — Leoni Robot
        </h1>
        <div style={{
          fontSize: "11px", color: "#4a5568",
          fontFamily: "monospace",
        }}>
          {new Date().toLocaleString("fr")}
        </div>
      </div>

      {/* KPI Cards row */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(6, 1fr)",
        gap: "12px", marginBottom: "16px",
      }}>
        <KpiCard icon="🔋" label="Batterie"
          value={pose?.battery?.toFixed(1)} unit="%"
          color={pose?.battery > 40 ? "#00ff88" :
                 pose?.battery > 20 ? "#ffd700" : "#ff4757"} />
        <KpiCard icon="🗺️" label="Couverture"
          value={pose?.coverage?.toFixed(1)} unit="%"
          color="#00d4ff" />
        <KpiCard icon="📏" label="Distance"
          value={pose?.distance?.toFixed(1)} unit="m"
          color="#ffd700" />
        <KpiCard icon="🧹" label="Surface"
          value={pose?.cleaned_area?.toFixed(1)} unit="m²"
          color="#ff6b35" />
        <KpiCard icon="🗑️" label="Déchets"
          value={kpi?.waste_total ?? 0} unit=""
          color="#ff4757" />
        <KpiCard icon="⏱️" label="Uptime"
          value={kpi?.uptime_hours?.toFixed(1) ?? "0"} unit="h"
          color="#a29bfe" />
      </div>

      {/* Main grid */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "2fr 1fr",
        gap: "16px",
      }}>

        {/* Colonne gauche */}
        <div style={{
          display: "flex", flexDirection: "column", gap: "16px",
        }}>

          {/* Carte usine */}
          <div style={card}>
            <div style={cardTop} />
            <div style={title}>📍 Carte Usine — Position Robot</div>
            <RobotMap pose={pose} path={path} />
          </div>

          {/* Déchets */}
          <div style={card}>
            <div style={cardTop} />
            <div style={title}>🗑️ Détections Déchets (IA)</div>
            <WasteChart />
          </div>

          {/* Timeline missions */}
          <div style={card}>
            <div style={cardTop} />
            <div style={title}>📋 Historique Missions</div>
            <MissionTimeline />
          </div>

        </div>

        {/* Colonne droite */}
        <div style={{
          display: "flex", flexDirection: "column", gap: "16px",
        }}>

          {/* Batterie */}
          <div style={card}>
            <div style={cardTop} />
            <div style={title}>🔋 Niveau Batterie</div>
            <BatteryGauge value={pose?.battery ?? 100} />
          </div>

          {/* Robot State */}
          <div style={card}>
            <div style={cardTop} />
            <div style={title}>🤖 État Robot</div>
            <RobotCard pose={pose} connected={connected} />
          </div>

          {/* Alertes */}
          <div style={card}>
            <div style={cardTop} />
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: "12px",
            }}>
              <span style={title}>🚨 Alertes</span>
              {alerts.length > 0 && (
                <span style={{
                  background: "#ff4757",
                  color: "#fff",
                  borderRadius: "10px",
                  padding: "2px 8px",
                  fontSize: "11px",
                  fontWeight: 700,
                }}>
                  {alerts.length}
                </span>
              )}
            </div>
            <AlertsPanel liveAlerts={alerts} />
          </div>

        </div>
      </div>
    </div>
  );
}
