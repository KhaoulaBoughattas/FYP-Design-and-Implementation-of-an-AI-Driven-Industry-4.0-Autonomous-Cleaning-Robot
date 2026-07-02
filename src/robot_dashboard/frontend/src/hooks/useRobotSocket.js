// hooks/useRobotSocket.js — CORRIGÉ
// Problèmes corrigés:
//   1. Pas de reconnexion automatique si WebSocket coupe
//   2. Reçoit seulement {battery,speed...} → reçoit {robot,waste,alerts}
//   3. Pas de gestion erreur

import { useEffect, useState, useRef, useCallback } from "react";

const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws";
const RECONNECT_DELAY = 3000;

export default function useRobotSocket() {
  const [robotData, setRobotData] = useState(null);
  const [waste, setWaste] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [connected, setConnected] = useState(false);
  const socketRef = useRef(null);
  const reconnectRef = useRef(null);

  const connect = useCallback(() => {
    // Éviter double connexion
    if (socketRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(WS_URL);
    socketRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      console.log("WebSocket connecté:", WS_URL);
      if (reconnectRef.current) {
        clearTimeout(reconnectRef.current);
        reconnectRef.current = null;
      }
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        // CORRIGÉ: extrait robot/waste/alerts du payload complet
        if (data.robot) {
          setRobotData(data.robot);
        } else {
          // Fallback si le backend envoie directement les données robot
          setRobotData(data);
        }
        if (data.waste)  setWaste(data.waste);
        if (data.alerts) setAlerts(data.alerts);
      } catch (e) {
        console.error("WebSocket parse erreur:", e);
      }
    };

    ws.onerror = (err) => {
      console.error("WebSocket erreur:", err);
    };

    // CORRIGÉ: reconnexion automatique
    ws.onclose = () => {
      setConnected(false);
      console.log(`WebSocket fermé → reconnexion dans ${RECONNECT_DELAY}ms`);
      reconnectRef.current = setTimeout(connect, RECONNECT_DELAY);
    };
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectRef.current) clearTimeout(reconnectRef.current);
      if (socketRef.current) socketRef.current.close();
    };
  }, [connect]);

  return { robotData, waste, alerts, connected };
}
