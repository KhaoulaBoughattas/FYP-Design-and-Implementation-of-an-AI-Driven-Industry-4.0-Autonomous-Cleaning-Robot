// pages/WastePage.jsx
import { useEffect, useState } from "react";
import { getWaste, getWasteSummary } from "../services/api";
import WasteChart from "../components/WasteChart";

export default function WastePage() {
  const [waste, setWaste] = useState([]);
  useEffect(() => {
    getWaste(100).then(setWaste).catch(() => {});
    const t = setInterval(() => getWaste(100).then(setWaste).catch(()=>{}), 10000);
    return () => clearInterval(t);
  }, []);

  return (
    <div style={{ padding: "16px" }}>
      <h2 style={{ color: "#00d4ff", marginBottom: "16px",
        fontSize: "16px", letterSpacing: "2px", textTransform: "uppercase" }}>
        🗑️ Détections Déchets
      </h2>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "16px" }}>
        <div style={{ background: "#111827", border: "1px solid #1e3a5f",
          borderRadius: "8px", padding: "16px" }}>
          <div style={{ fontSize: "11px", color: "#4a5568", letterSpacing: "2px",
            textTransform: "uppercase", marginBottom: "12px" }}>
            Statistiques
          </div>
          <WasteChart />
        </div>
        <div style={{ background: "#111827", border: "1px solid #1e3a5f",
          borderRadius: "8px", padding: "16px", overflow: "auto" }}>
          <div style={{ fontSize: "11px", color: "#4a5568", letterSpacing: "2px",
            textTransform: "uppercase", marginBottom: "12px" }}>
            Historique ({waste.length})
          </div>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
            <thead>
              <tr>{["Heure","Objet","Matériau","Conf.","Alerte","Position"].map(h=>(
                <th key={h} style={{ textAlign:"left", color:"#4a5568",
                  fontSize:"10px", letterSpacing:"1px", textTransform:"uppercase",
                  padding:"4px 8px", borderBottom:"1px solid #1e3a5f" }}>{h}</th>
              ))}</tr>
            </thead>
            <tbody>
              {waste.map((w,i) => (
                <tr key={i}>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    fontFamily:"monospace", color:"#4a5568", fontSize:"11px" }}>
                    {new Date(w.timestamp*1000).toLocaleTimeString("fr")}
                  </td>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    fontFamily:"monospace", color:"#00d4ff" }}>{w.object_class}</td>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    fontFamily:"monospace", color:"#c8d6e5" }}>{w.material||"?"}</td>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    fontFamily:"monospace",
                    color: w.confidence>.8?"#00ff88":"#ffd700" }}>
                    {((w.confidence||0)*100).toFixed(0)}%
                  </td>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    color: w.is_alert?"#ff4757":"#4a5568" }}>
                    {w.is_alert?"🚨 OUI":"—"}
                  </td>
                  <td style={{ padding:"5px 8px", borderBottom:"1px solid #1a2535",
                    fontFamily:"monospace", color:"#4a5568", fontSize:"11px" }}>
                    ({(w.robot_x||0).toFixed(1)},{(w.robot_y||0).toFixed(1)})
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
