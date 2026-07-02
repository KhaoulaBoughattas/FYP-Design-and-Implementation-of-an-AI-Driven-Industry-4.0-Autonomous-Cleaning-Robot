// App.jsx — CORRIGÉ
// Problèmes: routes manquantes, pas de layout avec Sidebar

import { BrowserRouter, Routes, Route } from "react-router-dom";
import Sidebar    from "./components/Sidebar";
import Dashboard  from "./pages/Dashboard";
import MapPage    from "./pages/MapPage";
import WastePage  from "./pages/WastePage";
import KpiPage    from "./pages/KpiPage";
import AlertsPage from "./pages/AlertsPage";
import MaintPage  from "./pages/MaintPage";
import Sessions   from "./pages/SessionsPage";
import useRobotSocket from "./hooks/useRobotSocket";

function Layout({ children, connected }) {
  return (
    <div style={{
      display: "flex",
      minHeight: "100vh",
      background: "#0a0e17",
      color: "#c8d6e5",
      fontFamily: "'Segoe UI', sans-serif",
    }}>
      <Sidebar connected={connected} />
      <main style={{ flex: 1, overflow: "auto" }}>
        {children}
      </main>
    </div>
  );
}

export default function App() {
  const { connected } = useRobotSocket();

  return (
    <BrowserRouter>
      <Layout connected={connected}>
        <Routes>
          <Route path="/"            element={<Dashboard />} />
          <Route path="/map"         element={<MapPage />} />
          <Route path="/waste"       element={<WastePage />} />
          <Route path="/kpi"         element={<KpiPage />} />
          <Route path="/alerts"      element={<AlertsPage />} />
          <Route path="/maintenance" element={<MaintPage />} />
          <Route path="/sessions"    element={<Sessions />} />
          <Route path="*"            element={<Dashboard />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
