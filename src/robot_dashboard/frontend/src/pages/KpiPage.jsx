// pages/KpiPage.jsx
import { useEffect, useState } from "react";
import { getKPI, getKPIToday } from "../services/api";
import { LineChart, Line, XAxis, YAxis, Tooltip,
  CartesianGrid, ResponsiveContainer, Legend } from "recharts";

export default function KpiPage() {
  const [history, setHistory] = useState([]);
  const [today, setToday]     = useState(null);

  useEffect(() => {
    getKPI(30).then(setHistory).catch(()=>{});
    getKPIToday().then(setToday).catch(()=>{});
  }, []);

  const today_rows = today ? [
    { label:"Missions",  value: today.missions_count||0,           unit:"",    color:"#00d4ff" },
    { label:"Distance",  value: (today.total_distance||0).toFixed(1), unit:"m", color:"#ffd700" },
    { label:"Couverture",value: (today.avg_coverage||0).toFixed(1), unit:"%",  color:"#00ff88" },
    { label:"Déchets",   value: today.waste_total||0,              unit:"",    color:"#ff6b35" },
    { label:"Alertes",   value: today.alerts_total||0,             unit:"",    color:"#ff4757" },
    { label:"Uptime",    value: (today.uptime_hours||0).toFixed(1), unit:"h",  color:"#a29bfe" },
  ] : [];

  return (
    <div style={{ padding:"16px" }}>
      <h2 style={{ color:"#00d4ff", marginBottom:"16px",
        fontSize:"16px", letterSpacing:"2px", textTransform:"uppercase" }}>
        📊 KPIs Business Intelligence
      </h2>

      {/* Today cards */}
      <div style={{ display:"grid", gridTemplateColumns:"repeat(6,1fr)",
        gap:"12px", marginBottom:"16px" }}>
        {today_rows.map(({ label, value, unit, color }) => (
          <div key={label} style={{ background:"#111827",
            border:"1px solid #1e3a5f", borderRadius:"8px",
            padding:"16px", textAlign:"center" }}>
            <div style={{ fontFamily:"monospace", fontSize:"24px",
              fontWeight:700, color }}>{value}{unit}</div>
            <div style={{ fontSize:"10px", color:"#4a5568",
              letterSpacing:"1px", textTransform:"uppercase",
              marginTop:"4px" }}>{label}</div>
          </div>
        ))}
      </div>

      {/* Chart 30 days */}
      <div style={{ background:"#111827", border:"1px solid #1e3a5f",
        borderRadius:"8px", padding:"16px" }}>
        <div style={{ fontSize:"11px", color:"#4a5568",
          letterSpacing:"2px", textTransform:"uppercase",
          marginBottom:"12px" }}>Tendances 30 jours</div>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={history}
            margin={{ top:0, right:20, left:-20, bottom:0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1a2535" />
            <XAxis dataKey="date" tick={{ fill:"#4a5568", fontSize:10 }}
              tickLine={false} axisLine={false} />
            <YAxis tick={{ fill:"#4a5568", fontSize:10 }}
              tickLine={false} axisLine={false} />
            <Tooltip contentStyle={{ background:"#111827",
              border:"1px solid #1e3a5f", borderRadius:"6px",
              fontSize:"12px" }} />
            <Legend wrapperStyle={{ fontSize:"11px" }} />
            <Line type="monotone" dataKey="avg_coverage"
              name="Couverture %" stroke="#00d4ff"
              strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="waste_total"
              name="Déchets" stroke="#ff6b35"
              strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="uptime_hours"
              name="Uptime h" stroke="#00ff88"
              strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
