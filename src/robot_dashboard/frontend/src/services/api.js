// services/api.js — CORRIGÉ
// Problèmes corrigés:
//   1. Seulement baseURL défini → aucune fonction API
//   2. Pas de gestion erreur
//   3. Pas de routes waste/alerts/kpi/maintenance/sessions

import axios from "axios";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

const API = axios.create({
  baseURL: BASE,
  timeout: 5000,
});

// Intercepteur erreur global
API.interceptors.response.use(
  (res) => res,
  (err) => {
    console.error("API erreur:", err.message);
    return Promise.reject(err);
  }
);

// ── Robot ──────────────────────────────────────────────────
export const getRobotLatest = () =>
  API.get("/robot/latest").then((r) => r.data);

export const getRobotHistory = (limit = 100) =>
  API.get(`/robot/history?limit=${limit}`).then((r) => r.data);

// ── Waste ──────────────────────────────────────────────────
export const getWaste = (limit = 50) =>
  API.get(`/waste?limit=${limit}`).then((r) => r.data);

export const getWasteSummary = () =>
  API.get("/waste/summary").then((r) => r.data);

// ── Alerts ─────────────────────────────────────────────────
export const getAlerts = (limit = 20) =>
  API.get(`/alerts?limit=${limit}`).then((r) => r.data);

// ── Maintenance ────────────────────────────────────────────
export const getMaintenance = (limit = 20) =>
  API.get(`/maintenance?limit=${limit}`).then((r) => r.data);

// ── KPI ────────────────────────────────────────────────────
export const getKPI = (days = 30) =>
  API.get(`/kpi?days=${days}`).then((r) => r.data);

export const getKPIToday = () =>
  API.get("/kpi/today").then((r) => r.data);

// ── Sessions ───────────────────────────────────────────────
export const getSessions = (limit = 10) =>
  API.get(`/sessions?limit=${limit}`).then((r) => r.data);

// ── Health ─────────────────────────────────────────────────
export const getHealth = () =>
  API.get("/health").then((r) => r.data);

export default API;
