// components/RobotMap.jsx — CORRIGÉ
// Problèmes corrigés:
//   1. Canvas sans dimensions fixes → invisible
//   2. Pas de machines dessinées
//   3. Pas de trajectoire
//   4. Robot sans direction

import { useEffect, useRef } from "react";

const FACTORY_W = 40;
const FACTORY_H = 30;

// Machines (positions réelles usine Leoni)
const MACHINES = [
  [10,8],[18,8],[26,8],
  [10,16],[18,16],[26,16],
  [10,24],[18,24],[26,24],
];

export default function RobotMap({ pose, path = [] }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    const M = 30;
    const scale = Math.min((W - 2*M) / FACTORY_W, (H - 2*M) / FACTORY_H);

    const w2c = (wx, wy) => ({
      cx: M + wx * scale,
      cy: H - M - wy * scale,
    });

    // Background
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = "#060a12";
    ctx.fillRect(0, 0, W, H);

    // Grid
    ctx.strokeStyle = "#0d1a2e";
    ctx.lineWidth = 1;
    for (let x = 0; x <= FACTORY_W; x += 5) {
      const { cx } = w2c(x, 0);
      ctx.beginPath();
      ctx.moveTo(cx, M);
      ctx.lineTo(cx, H - M);
      ctx.stroke();
    }
    for (let y = 0; y <= FACTORY_H; y += 5) {
      const { cy } = w2c(0, y);
      ctx.beginPath();
      ctx.moveTo(M, cy);
      ctx.lineTo(W - M, cy);
      ctx.stroke();
    }

    // Factory boundary
    const tl = w2c(0, FACTORY_H);
    const br = w2c(FACTORY_W, 0);
    ctx.strokeStyle = "#1e3a5f";
    ctx.lineWidth = 2;
    ctx.strokeRect(tl.cx, tl.cy, br.cx - tl.cx, br.cy - tl.cy);

    // Machines (jaune)
    MACHINES.forEach(([mx, my]) => {
      const { cx, cy } = w2c(mx, my);
      const sz = 2.2 * scale;
      ctx.fillStyle = "rgba(133,112,0,0.35)";
      ctx.strokeStyle = "#856e00";
      ctx.lineWidth = 1;
      ctx.fillRect(cx - sz/2, cy - sz/2, sz, sz);
      ctx.strokeRect(cx - sz/2, cy - sz/2, sz, sz);
    });

    // Dock (vert)
    const dk = w2c(1.5, 1.5);
    ctx.fillStyle = "rgba(0,200,80,0.25)";
    ctx.strokeStyle = "#00c850";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(dk.cx, dk.cy, 10, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#00c850";
    ctx.font = "10px monospace";
    ctx.fillText("DOCK", dk.cx + 12, dk.cy + 4);

    // Trajectoire
    if (path.length > 1) {
      ctx.strokeStyle = "rgba(0,212,255,0.4)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      path.forEach((pt, i) => {
        const { cx, cy } = w2c(pt.x, pt.y);
        i === 0 ? ctx.moveTo(cx, cy) : ctx.lineTo(cx, cy);
      });
      ctx.stroke();
    }

    // Robot
    const { cx: rx, cy: ry } = w2c(pose?.x ?? 1.5, pose?.y ?? 1.5);
    const theta = pose?.theta ?? 0;

    ctx.fillStyle = "#ff4757";
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(rx, ry, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Direction
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(rx, ry);
    ctx.lineTo(rx + 18 * Math.cos(theta), ry - 18 * Math.sin(theta));
    ctx.stroke();

    // Coordonnées
    ctx.fillStyle = "#00d4ff";
    ctx.font = "11px monospace";
    ctx.fillText(
      `(${(pose?.x ?? 0).toFixed(1)}, ${(pose?.y ?? 0).toFixed(1)})`,
      rx + 12, ry - 12
    );
  }, [pose, path]);

  return (
    <canvas
      ref={canvasRef}
      width={560}
      height={380}
      style={{
        width: "100%",
        height: "380px",
        background: "#060a12",
        borderRadius: "6px",
        border: "1px solid #1e3a5f",
        display: "block",
      }}
    />
  );
}
