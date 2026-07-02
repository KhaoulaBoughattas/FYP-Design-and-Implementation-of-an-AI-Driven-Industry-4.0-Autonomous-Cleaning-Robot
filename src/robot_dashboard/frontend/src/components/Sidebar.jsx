// components/Sidebar.jsx — CORRIGÉ
// Problèmes: liens actifs non gérés, pas d'icônes cohérentes

import { NavLink } from "react-router-dom";

const LINKS = [
  { to: "/",            icon: "🏠", label: "Dashboard"   },
  { to: "/map",         icon: "📍", label: "Carte Live"  },
  { to: "/waste",       icon: "🗑️", label: "Déchets"     },
  { to: "/maintenance", icon: "🔧", label: "Maintenance" },
  { to: "/kpi",         icon: "📊", label: "KPIs"        },
  { to: "/alerts",      icon: "🚨", label: "Alertes"     },
  { to: "/sessions",    icon: "📋", label: "Sessions"    },
];

export default function Sidebar({ connected }) {
  return (
    <nav style={{
      width: "220px",
      minHeight: "100vh",
      background: "#111827",
      borderRight: "1px solid #1e3a5f",
      display: "flex",
      flexDirection: "column",
      padding: "0",
      flexShrink: 0,
    }}>
      {/* Logo */}
      <div style={{
        padding: "20px 16px",
        borderBottom: "1px solid #1e3a5f",
      }}>
        <div style={{
          fontSize: "16px", fontWeight: 700,
          color: "#00d4ff", letterSpacing: "2px",
          textTransform: "uppercase",
        }}>
          🤖 LEONI
        </div>
        <div style={{
          fontSize: "10px", color: "#4a5568",
          letterSpacing: "1px", marginTop: "2px",
        }}>
          INDUSTRY 4.0 ROBOT
        </div>

        {/* Statut connexion */}
        <div style={{
          display: "flex", alignItems: "center",
          gap: "6px", marginTop: "10px",
        }}>
          <div style={{
            width: "7px", height: "7px",
            borderRadius: "50%",
            background: connected ? "#00ff88" : "#ff4757",
          }} />
          <span style={{
            fontSize: "10px",
            color: connected ? "#00ff88" : "#ff4757",
            fontFamily: "monospace",
          }}>
            {connected ? "LIVE" : "OFFLINE"}
          </span>
        </div>
      </div>

      {/* Navigation */}
      <div style={{ padding: "12px 8px", flex: 1 }}>
        {LINKS.map(({ to, icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            style={({ isActive }) => ({
              display: "flex",
              alignItems: "center",
              gap: "10px",
              padding: "10px 12px",
              borderRadius: "6px",
              marginBottom: "4px",
              textDecoration: "none",
              fontSize: "13px",
              fontWeight: isActive ? 600 : 400,
              color: isActive ? "#00d4ff" : "#4a5568",
              background: isActive
                ? "rgba(0,212,255,0.1)" : "transparent",
              borderLeft: isActive
                ? "2px solid #00d4ff" : "2px solid transparent",
              transition: "all 0.2s",
            })}
          >
            <span style={{ fontSize: "16px" }}>{icon}</span>
            <span>{label}</span>
          </NavLink>
        ))}
      </div>

      {/* Liens externes */}
      <div style={{
        padding: "12px 8px",
        borderTop: "1px solid #1e3a5f",
      }}>
        <a href="http://localhost:3000" target="_blank"
          rel="noreferrer"
          style={{
            display: "flex", alignItems: "center",
            gap: "10px", padding: "8px 12px",
            borderRadius: "6px", textDecoration: "none",
            fontSize: "12px", color: "#4a5568",
          }}>
          <span>📊</span> Grafana
        </a>
        <a href="http://localhost:8086" target="_blank"
          rel="noreferrer"
          style={{
            display: "flex", alignItems: "center",
            gap: "10px", padding: "8px 12px",
            borderRadius: "6px", textDecoration: "none",
            fontSize: "12px", color: "#4a5568",
          }}>
          <span>🗄️</span> InfluxDB
        </a>
      </div>
    </nav>
  );
}
