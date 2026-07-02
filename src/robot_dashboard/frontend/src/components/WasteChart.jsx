// components/WasteChart.jsx — CORRIGÉ
// Problèmes: données statiques, pas de recharts import correct

import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip,
  PieChart, Pie, Cell, ResponsiveContainer, Legend,
} from "recharts";
import { getWasteSummary } from "../services/api";

const COLORS = [
  "#00d4ff","#00ff88","#ffd700",
  "#ff6b35","#ff4757","#a29bfe",
];

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{
      background: "#111827", border: "1px solid #1e3a5f",
      borderRadius: "6px", padding: "8px 12px",
      fontSize: "12px", fontFamily: "monospace",
    }}>
      <div style={{ color: "#c8d6e5" }}>{label}</div>
      <div style={{ color: "#00d4ff" }}>
        {payload[0].value} détection(s)
      </div>
    </div>
  );
};

export default function WasteChart() {
  const [summary, setSummary] = useState({
    by_class: [], by_material: [],
  });
  const [view, setView] = useState("class"); // "class" | "material"

  useEffect(() => {
    getWasteSummary()
      .then(setSummary)
      .catch(() => {});

    // Refresh toutes les 30s
    const interval = setInterval(() => {
      getWasteSummary().then(setSummary).catch(() => {});
    }, 30000);
    return () => clearInterval(interval);
  }, []);

  const data = view === "class"
    ? summary.by_class
    : summary.by_material;

  if (!data || data.length === 0) {
    return (
      <div style={{
        color: "#4a5568", fontSize: "12px",
        textAlign: "center", padding: "20px",
      }}>
        Aucune détection
      </div>
    );
  }

  return (
    <div>
      {/* Toggle */}
      <div style={{
        display: "flex", gap: "6px", marginBottom: "12px",
      }}>
        {["class", "material"].map((v) => (
          <button
            key={v}
            onClick={() => setView(v)}
            style={{
              padding: "4px 10px",
              borderRadius: "4px",
              border: "1px solid #1e3a5f",
              background: view === v ? "#00d4ff" : "#0d1520",
              color: view === v ? "#000" : "#4a5568",
              cursor: "pointer",
              fontSize: "11px",
              fontWeight: 600,
            }}
          >
            {v === "class" ? "Par type" : "Par matériau"}
          </button>
        ))}
      </div>

      {/* Bar Chart */}
      <ResponsiveContainer width="100%" height={160}>
        <BarChart data={data}
          margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
          <XAxis
            dataKey="name"
            tick={{ fill: "#4a5568", fontSize: 10 }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: "#4a5568", fontSize: 10 }}
            axisLine={false}
            tickLine={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <Bar dataKey="count" radius={[4, 4, 0, 0]}>
            {data.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
