rm /mnt/user-data/outputs/README.md
cat > /tmp/readme_build.py << 'PYEOF'
content = r'''<div align="center">

<br/>

```
██╗     ███████╗ ██████╗ ███╗   ██╗██╗    ██████╗  ██████╗ ██████╗  ██████╗ ████████╗
██║     ██╔════╝██╔═══██╗████╗  ██║██║    ██╔══██╗██╔═══██╗██╔══██╗██╔═══██╗╚══██╔══╝
██║     █████╗  ██║   ██║██╔██╗ ██║██║    ██████╔╝██║   ██║██████╔╝██║   ██║   ██║
██║     ██╔══╝  ██║   ██║██║╚██╗██║██║    ██╔══██╗██║   ██║██╔══██╗██║   ██║   ██║
███████╗███████╗╚██████╔╝██║ ╚████║██║    ██║  ██║╚██████╔╝██████╔╝╚██████╔╝   ██║
╚══════╝╚══════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝    ╚═╝  ╚═╝ ╚═════╝ ╚═════╝  ╚═════╝    ╚═╝
```

# 🤖 AI-Driven Industry 4.0 Autonomous Cleaning Robot

### Complete cyber-physical system for intelligent industrial floor cleaning

**LEONI Menzel Hayet · Automotive Cable Manufacturing · Tunisia**

<br/>

[![ROS2 Humble](https://img.shields.io/badge/ROS2-Humble_Hawksbill-22314E?style=for-the-badge&logo=ros&logoColor=white)](https://docs.ros.org/en/humble/)
[![Python](https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![C++17](https://img.shields.io/badge/C++-17-00599C?style=for-the-badge&logo=cplusplus&logoColor=white)](https://isocpp.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-8_Manifests-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://kubernetes.io)
[![YOLOv8](https://img.shields.io/badge/YOLOv8--nano-Ultralytics-8B5CF6?style=for-the-badge)](https://ultralytics.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Grafana](https://img.shields.io/badge/Grafana-10-F46800?style=for-the-badge&logo=grafana&logoColor=white)](https://grafana.com)
[![InfluxDB](https://img.shields.io/badge/InfluxDB-2.x-22ADF6?style=for-the-badge&logo=influxdb&logoColor=white)](https://influxdata.com)
[![MQTT](https://img.shields.io/badge/MQTT-Mosquitto_2.x-660066?style=for-the-badge)](https://mosquitto.org)
[![License](https://img.shields.io/badge/License-Apache_2.0-4CAF50?style=for-the-badge)](LICENSE)

<br/>

> 🎓 **Final Year Engineering Project (PFE)** — Data Engineering & Decision Support Systems
> 🏫 ENET'COM Sfax · Class of 2026
> 🏭 Industrial Partner: **LEONI Tunisia, Menzel Hayet Plant**
> 👩‍🏫 Academic Supervisor: Mrs. **Molka REKIK** · Industrial Supervisor: Mr. **Assaad ZARROUK**

<br/>

---

**[📋 Overview](#-overview) · [🏗 Architecture](#-system-architecture) · [🧠 AI & Perception](#-ai--perception-layer) · [🌐 Digital Twin & IoT](#-digital-twin--iot-layer) · [📊 Business Intelligence](#-business-intelligence-layer) · [🚀 Quick Start](#-quick-start) · [📁 Structure](#-repository-structure) · [📈 Results](#-validation--results)**

---

</div>

## 📋 Overview

This repository contains the complete implementation of an **Intelligent Autonomous Cleaning Robot** — a fully integrated Industry 4.0 cyber-physical system that automates and digitalizes industrial floor cleaning at LEONI Menzel Hayet, one of Tunisia's leading automotive cable manufacturing plants.

### 🏭 Industrial Context

The **LEONI Menzel Hayet** plant operates across **38,040 m²** of production floor running high-throughput cable cutting, stripping, and terminal crimping operations. These generate metallic shavings, copper particles, and plastic residues — a persistent **5S Seiso (Shine)** compliance challenge.

| Problem | Impact |
|---------|--------|
| Manual, operator-dependent cleaning | Irregular execution, audit-driven rather than production-driven |
| Zero digital traceability | No record of coverage history, contamination trends, or performance |
| No automated waste detection | Foreign objects (keys, phones) risk production quality and safety |
| No performance metrics | 5S compliance scored subjectively with no objective baseline |
| No IoT integration | Cleaning entirely disconnected from the plant's Industry 4.0 roadmap |

### ✅ Solution — Four Integrated Technology Layers

```
┌─────────────────────────────────────────────────────────────────────┐
│  Layer 4 · Business Intelligence & Deployment                       │
│  Grafana 14 panels · React 18 7 pages · FastAPI · Docker · K8s      │
├─────────────────────────────────────────────────────────────────────┤
│  Layer 3 · Digital Twin & IoT Communication                         │
│  Eclipse Ditto · SQLite 6 tables · InfluxDB · MQTT 9 topics · NR   │
├─────────────────────────────────────────────────────────────────────┤
│  Layer 2 · AI & Intelligent Perception                              │
│  YOLOv8-nano · Isolation Forest · K-Means · Linear Regression       │
├─────────────────────────────────────────────────────────────────────┤
│  Layer 1 · ROS2 Autonomous Control — 17 Packages                    │
│  Nav2 · SLAM Toolbox · Safety FSM 20Hz · Mission FSM 10Hz           │
└─────────────────────────────────────────────────────────────────────┘
```

### 💰 Economic Impact

| Metric | Value |
|--------|-------|
| Estimated unit cost | **~1,180 €** |
| Commercial alternatives | 8,000 – 50,000 € |
| Payback period (single unit) | **~2.3 months** |
| Target fleet size (NFR6) | **9 robots** |
| Projected annual savings (fleet) | **~54,738 €** |

---

## 🏗 System Architecture

### 5-Layer ROS2 Distributed Architecture

```
              ┌───────────────────────────────────────────────────┐
              │              DATA & INTEGRATION                   │
              │  DigitalTwinNode · MQTTBridgeNode · KPIEngine     │
              │  InfluxDBWriter · CloudDigitalTwin (Ditto)        │
              └───────────────────┬───────────────────────────────┘
                                  │
              ┌───────────────────▼───────────────────────────────┐
              │                MISSION LAYER                      │
              │    MissionNode (10Hz) · BatteryNode · LoggerNode  │
              │    CleaningNode · IndicatorNode                   │
              └───────────────────┬───────────────────────────────┘
                                  │
              ┌───────────────────▼───────────────────────────────┐
              │     SAFETY LAYER   ◄── HIGHEST PRIORITY          │
              │    SafetyNode (20Hz) · CmdVelMux (50ms loop)     │
              └───────────────────┬───────────────────────────────┘
                                  │
              ┌───────────────────▼───────────────────────────────┐
              │             INTELLIGENCE LAYER                    │
              │  Nav2 + DWB · SLAM Toolbox · AMCL · CoverageNode │
              │  AnomalyDetector · PredictiveCleaning             │
              └───────────────────┬───────────────────────────────┘
                                  │
              ┌───────────────────▼───────────────────────────────┐
              │              PERCEPTION LAYER                     │
              │   LiDAR 360° (15Hz) · RGB Camera (15Hz)          │
              │   YOLOv8-nano · OpenCV HSV fallback               │
              └───────────────────────────────────────────────────┘
```

### CmdVelMux Priority Arbitration

```
SafetyNode   ──► /safety_cmd_vel  ──┐  Priority 1 (override always)
Teleop       ──► /teleop_cmd_vel  ──┼──► CmdVelMux ──► /cmd_vel ──► Gazebo
NavigationNode ► /nav_cmd_vel    ──┘  Priority 3 (lowest)
```

> ⚠️ **Critical configuration:** All Nav2 nodes (`controller_server`, `bt_navigator`, `behavior_server`) are remapped from `/cmd_vel` → `/nav_cmd_vel`. Without remapping `behavior_server`, Nav2's Spin/BackUp recovery behaviors publish directly to `/cmd_vel` and bypass safety control — causing the robot to spin uncontrollably.

### Mission Finite State Machine (C++, 10 Hz)

```
                [mission_start=true, battery>20%]
         ┌────────────────────────────────────────┐
         │                                        │
         ▼                                        │
      ┌──────┐                               ┌──────────┐
      │ IDLE │◄──── battery=100% ───────     │ CLEANING │
      └──────┘                      │        └────┬─────┘
                                    │             │ safety_active=true
                               ┌──────────┐  ────┘ OR battery<20%
                               │ CHARGING │  │     OR coverage=100%
                               └────┬─────┘  │
                            bat≥95% │         ▼
                       ┌────────────▼──┐  ┌───────────┐
                       │ RETURN_TO_DOCK│  │ SAFE_STOP │
                       └───────────────┘  └─────┬─────┘
                                                │ safety=false
                                                └──► RETURN_TO_DOCK
```

### Safety Finite State Machine (C++, 20 Hz)

```
         human=true              duration > 10s
NORMAL ──────────────► EMERGENCY_STOP ──────────────► PROLONGED_DANGER
  ▲                         │    ▲                          │
  │      human=false        │    │      human=false         │
  └─────────────────────────┘    └──────────────────────────┘

Stop latency budget:
  Camera frame (15Hz)   67ms  │  67ms
  YOLO inference (CPU)  40ms  │  70ms
  ROS2 DDS transport     1ms  │   5ms
  Safety + Mux jitter    0ms  │ 100ms
                       ──────   ──────
  TOTAL               108ms ✅  242ms ⚠
                (FR5 req: ≤200ms — GPU needed for worst-case compliance)
```

### Boustrophedon Coverage Planner (C++)

```
Factory hall: 39 × 29 m  |  Row spacing: 2.0 m  |  Dock: (1.5, 1.5)
Waypoints: 6,006  |  Path length: ~522 m  |  Coverage time: ~29 min @ 0.3 m/s

y=29 ┌────────────────────────────────────────────────────────┐
     │ →→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→ │ row N
     │ ←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←← │ ...
     │    ·  ·  ·  2.0m row spacing  ·  ·  ·                │
     │ →→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→→ │ row 2
     │ ←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←←← │ row 1
y=0  └────────────────────────────────────────────────────────┘
    x=0  DOCK(1.5,1.5)                                    x=39
```

---

## 🧠 AI & Perception Layer

### YOLOv8-nano — Dataset & Training

Dataset managed and annotated via **[Roboflow](https://roboflow.com)** · 1,967 images · 10 classes · 80/20 train/val split

| Class | Images | % | Material | Alert |
|-------|--------|---|----------|-------|
| plastic | 766 | 38.9% | Polymer | — |
| metal | 386 | 19.6% | Metallic | — |
| cardboard | 219 | 11.1% | Cellulose | — |
| other | 202 | 10.3% | Mixed | — |
| wood | 154 | 7.8% | Organic | — |
| paper | 152 | 7.7% | Cellulose | — |
| cable | 37 | 1.9% | Metallic | — |
| watch | 27 | 1.4% | Metallic | 🔴 Critical |
| key | 16 | 0.8% | Metallic | 🔴 Critical |
| phone | 8 | 0.4% | Electronic | 🔴 Critical |
| **Total** | **1,967** | 100% | | |

```python
# Training configuration (CPU-only VirtualBox environment)
model.train(
    data     = "waste_dataset/dataset.yaml",
    epochs   = 30,
    imgsz    = 416,          # reduced from 640 for CPU memory
    batch    = 4,
    device   = "cpu",
    workers  = 0,            # multiprocessing fix for VirtualBox
    patience = 5,            # early stopping
    optimizer= "auto"        # AdamW, lr=0.000714, momentum=0.9
)
```

### Two-Stage Evaluation Results

| Stage | Method | mAP@50 | mAP@50-95 | Precision | Recall |
|-------|--------|--------|-----------|-----------|--------|
| Stage 1 — Dataset validation | Roboflow baseline weights, image-level check | **75.2%** | — | 59.5% | 100.0% |
| Stage 2 — Deployed model | Fine-tuned YOLOv8-nano, per-object IoU, held-out test | **33.2%** | 31.5% | 69.9% | 79.9% |

> **Understanding the gap:** Stage 1 validates *dataset quality* using baseline COCO weights at image level. Stage 2 evaluates the *fine-tuned deployed model* with strict per-object IoU. The lower mAP@50 (33.2%) is driven by class imbalance: 3 critical classes (phone: 8, key: 16, watch: 27 images) vs. plastic (766) — depressing per-class AP while overall precision/recall remain operationally acceptable.

### Dual-Mode Detection Pipeline

```
/camera/image_raw (15Hz)
        │
        ▼
 ┌─────────────────────────────────────────┐
 │  PRIMARY: YOLOv8-nano inference         │  conf=0.45, NMS IoU=0.45
 │  FALLBACK: OpenCV HSV detection         │  metallic H=0-10, plastic H=100-130
 └─────────────────────────────────────────┘
        │
        ├──► /waste_alert        JSON {class, confidence, position, material}
        ├──► /human_detected     Bool ──► Safety FSM emergency stop
        └──► SQLite waste_detections + ai_data/detections/JPEG
```

### Anomaly Detection (Isolation Forest)

```python
# Configuration: n_estimators=100, contamination=0.05, random_state=42
# Feature vector (4D, from robot_metrics)
x = [battery_level, speed, coverage_pct, distance]

# Scoring (every 30s, window of last 50 telemetry rows)
s = np.clip(-2 * np.mean(model.decision_function(X_window)), 0, 1)

# Severity routing
s ≤ 0.50  →  NORMAL    published on /anomaly_score
s ≤ 0.75  →  WARNING   /maintenance_alert + SQLite record
s > 0.75  →  CRITICAL  /maintenance_alert + Telegram + Email + SQLite

# Load-or-train startup (fault-tolerant, NFR4)
1. Load ai_data/anomaly_model.pkl      (pre-trained, if exists)
2. Train on robot_dataset.csv          (83 sessions × 47,832 records)
3. Generate 500 synthetic samples      (offline fallback)
```

### Predictive Analytics Modules

| Module | Algorithm | Update | Output |
|--------|-----------|--------|--------|
| PredictiveCleaningNode | K-Means (k=3) | Every 60s | HIGH/MEDIUM/LOW priority zones on `/ai/predicted_zones` |
| BatteryPredictorNode | Linear Regression | Every 10s | `minutes_to_dock`, `needs_charge_soon` flag on `/battery_prediction` |
| HeatmapGenerator | 2D histogram (Matplotlib Agg) | Every 60s | Coverage + waste density PNGs → `/vision/heatmap` |

---

## 🌐 Digital Twin & IoT Layer

### Real-Time Data Pipeline

```
Gazebo / ROS2 Sensors  ──► DigitalTwinNode (1Hz) ──► SQLite       (every 2s)
  /odom          20Hz         8 subscriptions         InfluxDB      (every 5s)
  /cmd_vel       20Hz         state aggregation       MQTT Bridge   (9 topics)
  /battery_level  1Hz         path[last 1000pts]      Eclipse Ditto (every 5s)
  /mission_state  event       d_total += √(Δx²+Δy²)
  /human_detected 15Hz        A_cleaned = d_total × 0.4m²
  /coverage_%     1Hz
  /spray_active   event
  /liquid_level   event

Production rate: 43,200 records/day @ 0.5Hz acquisition rate
Validation: 83 sessions → 47,832 telemetry records
```

### SQLite Schema — 6 Tables

```sql
-- Apply: sqlite3 ai_data/robot.db < ai_data/schema_v2.sql

robot_metrics            -- x,y,θ, battery, speed, coverage_pct, distance,
                         --  spray_active, liquid_level, human_nearby, mission

waste_detections         -- object_class, confidence, robot_x/y,
                         --  image_path, is_alert, material

safety_events            -- event_type, duration_sec, robot_x/y, resolved

maintenance_predictions  -- component, anomaly_score, health_score,
                         --  recommendation, status, acknowledged

mission_sessions         -- start_time, end_time, total_distance,
                         --  coverage_pct, battery_used, waste_detected, status

kpi_daily                -- missions_count, total_distance, avg_coverage,
                         --  waste_total, alerts_total, uptime_hours

-- Performance indexes
CREATE INDEX idx_m_ts ON robot_metrics(timestamp);
CREATE INDEX idx_w_ts ON waste_detections(timestamp);
CREATE INDEX idx_s_ts ON safety_events(timestamp);
```

### MQTT Bridge — 9 Uplink + 2 Downlink Topics

| Direction | ROS2 Topic | MQTT Topic | QoS |
|-----------|-----------|-----------|-----|
| ↑ Uplink | `/digital_twin/state` | `robot/twin` | 0 |
| ↑ Uplink | `/battery_level` | `robot/battery` | 0 |
| ↑ Uplink | `/mission_state` | `robot/mission` | 0 |
| ↑ Uplink | `/coverage_percentage` | `robot/coverage` | 0 |
| ↑ Uplink | `/human_detected` | `robot/alerts/human` | 0 |
| ↑ Uplink | `/waste_alert` | `robot/alerts/waste` | 0 |
| ↑ Uplink | `/maintenance_alert` | `robot/alerts/maintenance` | 0 |
| ↑ Uplink | `/anomaly_score` | `robot/anomaly` | 0 |
| ↑ Uplink | `/digital_twin/kpi` | `robot/kpi` | 0 |
| ↓ Downlink | — | `robot/commands/mission` | **1** |
| ↓ Downlink | — | `robot/commands/stop` | **1** |

### Node-RED Automation — 4 Flows (60s cooldown)

```
Flow 1: robot/battery < 20%         ──► Telegram + Email + SQLite
Flow 2: robot/alerts/human = true   ──► Telegram + Email + SQLite
Flow 3: robot/alerts/waste (alert)  ──► Telegram + SQLite
Flow 4: robot/anomaly > 0.75        ──► Telegram + Email + SQLite
```

### Eclipse Ditto Cloud Twin (Prototype)

```json
{
  "thingId": "leoni:robot-01",
  "features": {
    "position":  { "x": 12.3, "y": 8.7, "theta": 1.57 },
    "battery":   { "level": 67.4 },
    "mission":   { "state": "CLEANING", "human_nearby": false },
    "cleaning":  { "coverage_pct": 43.2, "distance": 187.4 },
    "ai":        { "anomaly_score": 0.12, "health": 88.0 }
  }
}
```
*Sync interval: 5s · Status: Architecture implemented, production cloud endpoint planned for Phase 2*

---

## 📊 Business Intelligence Layer

### KPI Engine — 7 Daily Metrics

| KPI | Source | Unit |
|-----|--------|------|
| Missions completed | `COUNT(*) FROM mission_sessions` | # |
| Total distance | `SUM(total_distance)` | m |
| Average coverage | `AVG(coverage_pct)` | % |
| Battery efficiency | `AVG(battery_used)` | % |
| Waste detections | `COUNT(*) FROM waste_detections` | # |
| Total alerts | safety events + anomaly > 0.5 | # |
| Uptime hours | `COUNT(*) / 3600.0 FROM robot_metrics` | h |

### Grafana Dashboard — 14 Panels

```
Access: http://localhost:3001  (admin/admin)  |  Auto-refresh: 5s
Datasources: SQLite (frser-sqlite-datasource) + InfluxDB 2.x (Flux)

Row 1 — Live Status
  Battery Gauge (SQLite) · Coverage Time-Series (InfluxDB) · Trajectory Scatter (SQLite)

Row 2 — Mission & Safety
  Mission State Timeline (SQLite) · Human Detection Annotations (SQLite) · Safety Alerts Table (SQLite)

Row 3 — Waste Intelligence
  Waste by Class Bar Chart (SQLite) · Waste by Material Pie (SQLite) · Detections Table (SQLite)

Row 4 — Predictive Maintenance
  Anomaly Trend (SQLite) · Anomaly Gauge (SQLite) · Daily KPI Table (SQLite) · Uptime Bar (SQLite)

Row 5 — Performance
  Speed Over Time (InfluxDB)
```

### FastAPI Backend — 11 Endpoints + WebSocket

```
Base: http://localhost:8000  |  OpenAPI: http://localhost:8000/docs

GET  /health              →  { status, mode, database }
GET  /robot/latest        →  Latest robot_metrics row
GET  /robot/history       →  Telemetry history (param: limit)
GET  /waste               →  Last N detections (default: 50)
GET  /waste/summary       →  { by_class: [{name,count}], by_material: [...] }
GET  /alerts              →  Safety event history (default: 20)
GET  /maintenance         →  Anomaly prediction history
GET  /kpi                 →  30-day KPI history (param: days)
GET  /kpi/today           →  Today aggregated KPI row
GET  /sessions            →  Mission session history (default: 10)
WS   /ws                  →  Live stream @1Hz · payload: {robot, waste, alerts, ts}
```

### React 18 Supervision Dashboard — 7 Pages · 8 Components

```
Port: 5173  |  Stack: React 18 + Vite + Tailwind + Recharts

Pages
  /             Dashboard    — Live KPIs, battery gauge, robot card, alert feed
  /map          Map Page     — HTML5 canvas 40×30m factory, robot + trajectory path
  /waste        Waste Page   — Detection log table + bar/pie charts
  /kpi          KPI Page     — 30-day trend charts + daily aggregation
  /alerts       Alerts Page  — Safety event history with severity badges
  /maintenance  Maint Page   — Anomaly predictions + component health scores
  /sessions     Sessions     — Mission timeline, coverage, battery used

Components
  RobotMap (HTML5 canvas · robot heading · 600-point trajectory)
  BatteryGauge · KpiCard · AlertsPanel · WasteChart (Recharts)
  RobotCard · Sidebar (nav + connection status) · MissionTimeline

WebSocket: useRobotSocket hook · 3s auto-reconnect · 1Hz live state stream
```

### Docker Compose — 6 Services

```yaml
services:
  ros2_core:   osrf/ros:humble-desktop  |  host network (DDS multicast)
  backend:     python:3.11-slim         |  :8000
  frontend:    node:18-alpine           |  :5173
  mqtt:        eclipse-mosquitto        |  :1883, :9001 (WebSocket)
  grafana:     grafana/grafana:10       |  :3001→:3000
  influxdb:    influxdb:2.7             |  :8086
```

### Kubernetes — 8 Manifests (namespace: leoni-robot)

```
grafana-service.yaml      →  Namespace + 3 PVCs (5Gi data · 2Gi logs · 1Gi grafana)
backend-deployment.yaml   →  FastAPI + liveness probe GET /health
backend-service.yaml      →  NodePort :30800
frontend-deployment.yaml  →  React + env vars
frontend-service.yaml     →  NodePort :30173
grafana-deployment.yaml   →  Grafana + SQLite volume
mqtt-deployment.yaml      →  Mosquitto + inline ConfigMap
mqtt-service.yaml         →  NodePort :31883 (MQTT) · :31901 (WebSocket)
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Ubuntu 22.04 LTS
sudo apt install ros-humble-desktop ros-humble-navigation2 \
                 ros-humble-slam-toolbox gazebo ros-humble-gazebo-ros-pkgs

pip3 install ultralytics scikit-learn influxdb-client paho-mqtt \
             fastapi uvicorn matplotlib pandas --break-system-packages

curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs
```

### Option A — Full ROS2 Simulation

```bash
git clone https://github.com/khoukha-boughattas/leoni-autonomous-robot.git
cd leoni-autonomous-robot
source /opt/ros/humble/setup.bash
colcon build && source install/setup.bash

# ── PHASE 1: Build factory map (first time only) ─────────────────────
# Terminal 1
ros2 launch robot_bringup gazebo.launch.py mode:=slam

# Terminal 2 — teleoperate to map all corridors
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args -r /cmd_vel:=/teleop_cmd_vel

# Terminal 3 — save map when complete
bash save_map.sh
# Then Ctrl+C Terminal 1

# ── PHASE 2: Autonomous mission ──────────────────────────────────────
# Terminal 1 — launch in nav mode, then set 2D Pose Estimate in RViz at dock
ros2 launch robot_bringup gazebo.launch.py mode:=nav

# Terminal 2 — start mission
ros2 topic pub --once /mission_start std_msgs/msg/Bool "data: true"

# Terminal 3 — AI + IoT + BI stack
ros2 run robot_vision yolo_detector &
ros2 run robot_digital_twin digital_twin_node &
ros2 run robot_mqtt mqtt_bridge_node &
ros2 run robot_ai anomaly_detector &
ros2 run robot_ai kpi_engine &
python3 phases/node_red/mqtt_automation.py &
python3 src/robot_dashboard/backend/main.py &
cd src/robot_dashboard/frontend && npm install && npm run dev
```

### Option B — Docker Compose ⭐ Recommended

```bash
git clone https://github.com/khoukha-boughattas/leoni-autonomous-robot.git
cd leoni-autonomous-robot
docker-compose up --build -d

docker-compose ps               # verify all 6 services running
docker-compose logs -f ros2_core  # follow ROS2 output

# Access
open http://localhost:5173      # React dashboard
open http://localhost:8000/docs # FastAPI OpenAPI
open http://localhost:3001      # Grafana (admin/admin)
```

### Option C — Kubernetes

```bash
kubectl apply -f k8s/grafana-service.yaml   # namespace + PVCs first
kubectl apply -f k8s/
kubectl get pods -n leoni-robot
kubectl get services -n leoni-robot

# Access via NodePort
# Frontend:  http://<node-ip>:30173
# Backend:   http://<node-ip>:30800
# MQTT:      <node-ip>:31883
```

### Option D — Static Demo (No backend needed)

```bash
# Physics-based simulation engine — perfect for demo video recording
cd src/robot_dashboard/frontend
npm install && npm run dev
# → http://localhost:5173
# Robot auto-starts cleaning mission 6 seconds after page load
# Full boustrophedon path, battery discharge, waste detections — all simulated
```

### Validation Commands

```bash
# Live monitoring
ros2 topic echo /mission_state
ros2 topic echo /battery_level
ros2 topic echo /coverage_percentage
ros2 topic echo /digital_twin/kpi

# Manual safety trigger
ros2 topic pub --once /human_detected std_msgs/msg/Bool "data: true"

# Remote MQTT control
mosquitto_pub -t "robot/commands/mission" -m '{"start": true}'
mosquitto_pub -t "robot/commands/stop"    -m '1'

# Database inspection
sqlite3 ai_data/robot.db "SELECT COUNT(*) FROM robot_metrics;"
sqlite3 ai_data/robot.db "SELECT * FROM kpi_daily ORDER BY date DESC LIMIT 5;"
sqlite3 ai_data/robot.db \
  "SELECT object_class, COUNT(*) n FROM waste_detections GROUP BY object_class ORDER BY n DESC;"

# Node graph audit
ros2 topic info /cmd_vel --verbose   # should show ONLY cmd_vel_mux as publisher
ros2 node list | sort
```

---

## 📁 Repository Structure

```
leoni-autonomous-robot/
│
├── src/                                     # ROS2 colcon workspace
│   ├── robot_description/                   # URDF · Gazebo world · RViz
│   │   ├── urdf/cleaning_robot.urdf         # 7 links · 6 joints · diff-drive
│   │   ├── worlds/leoni_factory.world       # 39×29m · 9 machines · 3 actors
│   │   └── rviz/robot.rviz
│   ├── robot_bringup/                       # Launch orchestration
│   │   ├── launch/gazebo.launch.py          # mode:=slam|nav
│   │   └── launch/nav2.launch.py            # behavior_server remap FIX
│   ├── robot_safety/src/safety_node.cpp     # FSM 20Hz: NORMAL→E_STOP→PROLONGED
│   ├── robot_cmd_mux/src/cmd_vel_mux.cpp    # Priority: Safety > Teleop > Nav
│   ├── robot_mission/src/mission_node.cpp   # FSM 10Hz: 5-state lifecycle
│   ├── robot_battery/src/battery_node.cpp   # 0.05%/s discharge · 0.50%/s charge
│   ├── robot_cleaning/src/cleaning_node.cpp # Brush + spray by mission state
│   ├── robot_indicators/src/indicator_node.cpp # LED + buzzer (FR6)
│   ├── robot_navigation/                    # Nav2 bridge + nav2_params.yaml
│   │   └── src/navigation_node.cpp
│   ├── robot_coverage/src/coverage_node.cpp # Boustrophedon 39×29m · 2m rows
│   ├── robot_slam/config/                   # SLAM Toolbox async · 0.05m/cell
│   ├── robot_logger/src/logger_node.cpp     # CSV position + events (10Hz)
│   ├── robot_vision/                        # Python AI perception
│   │   ├── yolo_detector.py                 # YOLOv8-nano + OpenCV HSV fallback
│   │   └── heatmap_generator.py             # Coverage + waste spatial heatmaps
│   ├── robot_ai/                            # Python intelligence
│   │   ├── anomaly_detector.py              # IsolationForest n=100 cont=0.05
│   │   ├── predictive_cleaning.py           # K-Means k=3 zone planner
│   │   ├── battery_predictor.py             # Linear Regression predictor
│   │   └── kpi_engine.py                    # 7 daily KPIs · 60s interval
│   ├── robot_digital_twin/                  # Python Digital Twin
│   │   ├── digital_twin_node.py             # 1Hz publish · 2s DB write
│   │   ├── cloud_digital_twin.py            # Eclipse Ditto sync @5s
│   │   └── influxdb_writer.py               # 5s writes + 65s SQLite backfill
│   ├── robot_mqtt/                          # Python IoT bridge
│   │   └── mqtt_bridge_node.py              # 9 uplink + 2 downlink QoS=1
│   └── robot_dashboard/                     # Supervision platform
│       ├── backend/main.py                  # FastAPI 11 endpoints + WS @1Hz
│       └── frontend/src/
│           ├── pages/                       # 7 pages
│           ├── components/                  # 8 components + RobotMap canvas
│           ├── hooks/
│           │   ├── useRobotSocket.js        # WS client · 3s reconnect
│           │   ├── useRobotPose.js          # Pose + trajectory
│           │   ├── useRobotSimulator.js     # Physics demo engine (standalone)
│           │   └── SimulatorProvider.jsx    # React Context (shared sim state)
│           └── services/
│               ├── api.js                  # FastAPI client (+ demo mock mode)
│               └── simStore.js             # In-memory store (demo mode)
│
├── ai_data/
│   ├── schema_v2.sql                        # 6-table SQLite schema definition
│   ├── robot.db                             # SQLite database (auto-created)
│   ├── anomaly_model.pkl                    # Trained Isolation Forest + scaler
│   ├── waste_model.pt                       # Fine-tuned YOLOv8-nano weights
│   ├── detections/                          # Annotated JPEG detection outputs
│   └── heatmaps/                            # Generated spatial heatmap PNGs
│
├── maps/                                    # SLAM-generated factory map
│   ├── my_map.yaml
│   └── my_map.pgm
│
├── logs/                                    # Mission session logs
│   ├── positions_YYYYMMDD_HHMMSS.csv
│   └── events_YYYYMMDD_HHMMSS.csv
│
├── docker/
│   ├── ros2.Dockerfile                      # osrf/ros:humble-desktop + full stack
│   └── mosquitto.conf                       # MQTT broker config
│
├── k8s/                                     # Kubernetes manifests
│   ├── grafana-service.yaml                 # Namespace leoni-robot + 3 PVCs
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml                 # NodePort :30800
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml                # NodePort :30173
│   ├── grafana-deployment.yaml
│   ├── mqtt-deployment.yaml
│   └── mqtt-service.yaml                    # :31883 MQTT · :31901 WebSocket
│
├── grafana/
│   ├── dashboard.json                       # 14-panel dashboard (importable)
│   └── grafana_setup.sh                     # Auto-provision datasources
│
├── phases/node_red/
│   └── mqtt_automation.py                   # 4 flows · 60s cooldown · .env
│
├── docker-compose.yml                       # 6-service orchestration
├── save_map.sh                              # SLAM map save helper
└── README.md
```

---

## 📈 Validation & Results

### Requirements Traceability

| Requirement | ID | Specification | Achieved | Status |
|-------------|-----|--------------|---------|--------|
| Emergency stop latency (nominal) | FR5/NFR2 | ≤ 200 ms | **108 ms** | ✅ |
| Emergency stop latency (worst case) | FR5/NFR2 | ≤ 200 ms | 242 ms | ⚠️ GPU needed |
| Safety monitoring frequency | NFR3 | ≥ 20 Hz | **20 Hz** | ✅ |
| Mission FSM frequency | — | 10 Hz | **10 Hz** | ✅ |
| Maximum navigation speed | NFR1 | 0.3 m/s | **0.3 m/s** | ✅ |
| Telemetry persistence delay | NFR7 | ≤ 2 s | **2 s** | ✅ |
| Autonomous navigation | FR1 | Yes | Nav2 + DWB | ✅ |
| SLAM mapping | FR3 | 0.05 m/cell | **0.05 m/cell** | ✅ |
| Boustrophedon coverage | FR4 | 39×29m, 2m rows | **39×29m, 2m** | ✅ |
| Dock return at battery < 20% | FR7 | < 20% | **< 20%** | ✅ |
| AI waste + human detection | FR9 | — | YOLOv8-nano | ✅ |
| MQTT telemetry | FR11 | 9 topics | **9 topics** | ✅ |
| Remote control | FR12 | MQTT cmds | 2 channels | ✅ |
| Module independence | NFR5 | Replaceable | 17 packages | ✅ |
| Fleet scalability | NFR6 | 9 robots | K8s ready | ✅ |

### Validation Statistics

| Metric | Value |
|--------|-------|
| Simulation sessions | **83 sessions** |
| Total telemetry records | **47,832 records** |
| Records per day (0.5Hz rate) | **43,200 records/day** |
| Coverage waypoints (39×29m) | **6,006 waypoints** |
| Coverage path length | **~522 m** |
| Coverage time (0.3 m/s) | **~29 minutes** |
| Battery discharge time to 20% | **~25.5 minutes** |
| YOLO dataset size | **1,967 images · 10 classes** |
| YOLOv8 mAP@50 (deployed) | **33.2%** |
| YOLOv8 Precision (deployed) | **69.9%** |
| YOLOv8 Recall (deployed) | **79.9%** |

### Package Summary

| Package | Lang | Freq | Key Output Topic |
|---------|------|------|-----------------|
| robot_description | C++ | — | `/tf` |
| robot_bringup | Python | — | launch orchestration |
| robot_safety | **C++** | **20 Hz** | `/safety_active`, `/safety_cmd_vel` |
| robot_cmd_mux | **C++** | **20 Hz** | `/cmd_vel` |
| robot_mission | **C++** | **10 Hz** | `/mission_state`, `/goal_pose` |
| robot_battery | C++ | 1 Hz | `/battery_level`, `/battery_event` |
| robot_cleaning | C++ | event | `/cleaning_motor_cmd` |
| robot_indicators | C++ | event | `/indicator_state` |
| robot_navigation | C++ | async | `/nav_cmd_vel` |
| robot_coverage | C++ | event | `/coverage_percentage` |
| robot_slam | config | — | map frames |
| robot_logger | C++ | 10 Hz | 3 CSV files/session |
| robot_vision | **Python** | **15 Hz** | `/human_detected`, `/waste_alert` |
| robot_ai | Python | 10–60s | `/anomaly_score`, `/ai/predicted_zones` |
| robot_digital_twin | Python | **1 Hz** | `/digital_twin/state`, `/digital_twin/kpi` |
| robot_mqtt | Python | event | `robot/#` (9 MQTT topics) |
| robot_dashboard | Python+JS | **1 Hz** | `:8000` REST+WS · `:5173` UI |

---

## 🔧 Configuration

### Environment Variables (.env)

```bash
# Telegram alerts
TELEGRAM_TOKEN=your_BotFather_token
TELEGRAM_CHAT=your_chat_id

# Email alerts (Gmail App Password recommended)
EMAIL_ENABLED=true
EMAIL_FROM=robot@yourdomain.com
EMAIL_TO=maintenance@leoni.com
EMAIL_PASSWORD=your_gmail_app_password

# InfluxDB
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=leoni_robot_token
INFLUXDB_ORG=leoni
INFLUXDB_BUCKET=robot_metrics

# ROS2 domain isolation
ROS_DOMAIN_ID=0

# VirtualBox / CPU-only YOLOv8 AVX2 workaround
POLARS_SKIP_CPU_CHECK=1
```

### Known Issues & Fixes

| Issue | Root Cause | Fix |
|-------|-----------|-----|
| Gazebo crashes with protobuf FATAL | `walk.dae` actor mesh missing from `~/.gazebo/models/walk` (online download failed) | Use the included `leoni_factory.world` — actors replaced with mesh-free capsule models, zero external dependencies |
| Robot spins uncontrollably | `behavior_server` not remapped, publishes directly to `/cmd_vel` bypassing CmdVelMux | Already fixed in `nav2.launch.py` — `remappings=remappings` added to `behavior_server` node |
| Teleop has no effect | Incorrect topic remap syntax | One-liner exact form: `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/teleop_cmd_vel` |
| YOLOv8 `Illegal instruction` (AVX2) | VirtualBox doesn't expose AVX2 CPU extension | Set `POLARS_SKIP_CPU_CHECK=1` and `workers=0, plots=False` in training |
| controller_server TF timeout for `odom` | Gazebo crashed before publishing transforms | Fix Gazebo crash first (protobuf issue above) — odom appears only after Gazebo successfully spawns the robot |

---

## 🛠️ Full Technology Stack

| Category | Technology | Version | Role |
|----------|-----------|---------|------|
| Middleware | ROS2 Humble Hawksbill | LTS | Node communication, DDS/QoS |
| Simulation | Gazebo Classic | 11.10.2 | Physics engine, sensor emulation |
| SLAM | slam_toolbox (async) | — | Mapping, 0.05m/cell, loop closure |
| Navigation | Nav2 + DWB local planner | — | Global/local path planning |
| Localization | AMCL | — | Particle filter, differential drive |
| AI Detection | YOLOv8-nano (Ultralytics) | 8.x | Real-time object detection, 15Hz |
| CV Fallback | OpenCV | 4.x | HSV-based fallback detection |
| Dataset | Roboflow | — | Annotation, augmentation, YOLOv8 export |
| AI Anomaly | scikit-learn IsolationForest | 1.x | Unsupervised predictive maintenance |
| AI Clustering | scikit-learn K-Means | 1.x | Zone priority prediction |
| AI Regression | scikit-learn LinearRegression | 1.x | Battery state prediction |
| Digital Twin | Eclipse Ditto | — | Cloud twin REST API (prototype) |
| IoT Broker | Eclipse Mosquitto | 2.x | MQTT pub/sub + WebSocket |
| Automation | Python / Node-RED | — | 4 alert flows, 60s cooldown |
| Time-Series DB | InfluxDB | 2.x | Robot state @5s, Flux queries |
| Relational DB | SQLite | 3.x | 6-table schema, 43,200 rec/day |
| BI Platform | Grafana | 10.x | 14 panels, dual datasource |
| API Backend | FastAPI + uvicorn | 0.100+ | 11 REST endpoints + WS @1Hz |
| Frontend | React 18 + Vite + Tailwind | 18.x | 7 pages, HTML5 canvas factory map |
| Charting | Recharts | — | KPI trends + waste analytics |
| Containerization | Docker Compose | — | 6-service reproducible stack |
| Orchestration | Kubernetes | — | 8 manifests, fleet-ready |
| Notifications | Telegram Bot API + Gmail SMTP | — | MQTT-triggered mobile alerts |
| C++ Runtime | rclcpp / rclcpp_action | — | Bounded-latency control nodes |
| Python Runtime | rclpy | — | AI, IoT, twin, dashboard nodes |

---

## 🔮 Future Work

- [ ] **Physical deployment** on NVIDIA Jetson Orin NX — GPU YOLO inference resolves 242ms worst-case latency
- [ ] **Real-world dataset expansion** — 200+ images/class for key, phone, watch under industrial lighting
- [ ] **Cloud Digital Twin** — Connect Eclipse Ditto to LEONI's IT infrastructure or AWS IoT Core
- [ ] **Multi-robot fleet** — 9-robot K8s deployment with per-robot InfluxDB buckets and shared Grafana
- [ ] **BMS integration** — Replace simulated battery model with real Battery Management System over CAN/UART
- [ ] **ROS2 lifecycle manager** — Replace 16-step manual startup with single lifecycle-managed launch file
- [ ] **Coverage resumption** — Persist boustrophedon waypoint index to SQLite for post-SAFE_STOP resumption

---

## 👤 Author

<div align="center">

**Khoukha BOUGHATTAS**
*Data Engineering & Decision Support Systems · ENET'COM Sfax · Class of 2026*

[![GitHub](https://img.shields.io/badge/GitHub-khoukha--boughattas-181717?style=for-the-badge&logo=github)](https://github.com/khoukha-boughattas)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=for-the-badge&logo=linkedin)](https://linkedin.com/in/khoukha-boughattas)

</div>

---

## 📄 License

Licensed under the **Apache License 2.0** — see [LICENSE](LICENSE) for full terms.

---

<div align="center">

*Developed as a Final Year Engineering Project in partnership with*
***LEONI Tunisia — Menzel Hayet Automotive Cable Manufacturing Plant***

<br/>

**⭐ Star this repository if it helped your ROS2 / Industry 4.0 / Digital Twin research**

<br/>

*Tags: ROS2 · Autonomous-Robotics · Industry-4.0 · Digital-Twin · YOLOv8 · MQTT · Grafana · Docker · Kubernetes · Tunisia*

</div>
'''

with open('/mnt/user-data/outputs/README.md', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"Written: {len(content.splitlines())} lines, {len(content):,} characters")
PYEOF
