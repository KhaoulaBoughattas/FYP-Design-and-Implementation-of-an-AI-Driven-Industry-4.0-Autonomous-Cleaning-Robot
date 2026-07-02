// hooks/useRobotPose.js — CORRIGÉ
// Problèmes corrigés:
//   1. Récupère pose depuis WebSocket (pas polling HTTP séparé)
//   2. Calcule cleaned_area depuis distance
//   3. Historique positions pour tracer la trajectoire

import { useState, useEffect, useRef } from "react";
import useRobotSocket from "./useRobotSocket";

export default function useRobotPose() {
  const { robotData, connected } = useRobotSocket();
  const [pose, setPose] = useState({
    x: 0, y: 0, theta: 0,
    speed: 0, mission: "idle",
    battery: 100, coverage: 0,
    distance: 0, cleaned_area: 0,
    spray_active: false, human_nearby: false,
    liquid_level: 100,
  });
  const [path, setPath] = useState([]);
  const pathRef = useRef([]);

  useEffect(() => {
    if (!robotData) return;

    setPose({
      x:            robotData.x            ?? 0,
      y:            robotData.y            ?? 0,
      theta:        robotData.theta         ?? 0,
      speed:        robotData.speed         ?? 0,
      mission:      robotData.mission       ?? "idle",
      battery:      robotData.battery       ?? 100,
      coverage:     robotData.coverage      ?? robotData.coverage_pct ?? 0,
      distance:     robotData.distance      ?? 0,
      cleaned_area: robotData.cleaned_area  ?? (robotData.distance ?? 0) * 0.4,
      spray_active: robotData.spray_active  ?? false,
      human_nearby: robotData.human_nearby  ?? false,
      liquid_level: robotData.liquid_level  ?? 100,
      timestamp:    robotData.timestamp,
    });

    // Trajectoire — ajoute point si robot a bougé
    const last = pathRef.current[pathRef.current.length - 1];
    const moved = !last ||
      Math.abs((robotData.x ?? 0) - last.x) > 0.05 ||
      Math.abs((robotData.y ?? 0) - last.y) > 0.05;

    if (moved) {
      pathRef.current = [
        ...pathRef.current.slice(-500),
        { x: robotData.x ?? 0, y: robotData.y ?? 0 }
      ];
      setPath([...pathRef.current]);
    }
  }, [robotData]);

  return { pose, path, connected };
}
