// pages/MapPage.jsx
import RobotMap from "../components/RobotMap";
import useRobotPose from "../hooks/useRobotPose";

export function MapPage() {
  const { pose, path, connected } = useRobotPose();
  return (
    <div style={{ padding: "16px" }}>
      <h2 style={{ color: "#00d4ff", marginBottom: "16px",
        fontSize: "16px", letterSpacing: "2px",
        textTransform: "uppercase" }}>
        📍 Carte Usine — Temps Réel
      </h2>
      <div style={{ background: "#111827", border: "1px solid #1e3a5f",
        borderRadius: "8px", padding: "16px" }}>
        <RobotMap pose={pose} path={path} />
        <div style={{ marginTop: "12px", fontFamily: "monospace",
          fontSize: "12px", color: "#4a5568",
          display: "flex", gap: "24px" }}>
          <span>X: <span style={{ color: "#00d4ff" }}>{(pose?.x??0).toFixed(3)}</span></span>
          <span>Y: <span style={{ color: "#00d4ff" }}>{(pose?.y??0).toFixed(3)}</span></span>
          <span>θ: <span style={{ color: "#00d4ff" }}>{((pose?.theta??0)*180/Math.PI).toFixed(1)}°</span></span>
          <span>Points: <span style={{ color: "#00d4ff" }}>{path.length}</span></span>
          <span style={{ color: connected ? "#00ff88" : "#ff4757" }}>
            {connected ? "● LIVE" : "○ OFFLINE"}
          </span>
        </div>
      </div>
    </div>
  );
}
export default MapPage;
