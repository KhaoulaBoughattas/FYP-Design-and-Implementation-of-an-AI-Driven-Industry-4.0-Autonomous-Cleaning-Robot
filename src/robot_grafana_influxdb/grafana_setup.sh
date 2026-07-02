#!/bin/bash
# ============================================================
# grafana_setup.sh — Installation Grafana + InfluxDB + SQLite Plugin
# Run: bash grafana_setup.sh
# ============================================================

echo "╔══════════════════════════════════════════╗"
echo "║  Grafana + InfluxDB Setup — Leoni Robot  ║"
echo "╚══════════════════════════════════════════╝"

# ── 1. Grafana ───────────────────────────────────────────────
echo ""
echo "=== Installation Grafana ==="
if ! command -v grafana-server &>/dev/null; then
    sudo apt-get install -y apt-transport-https wget -q
    wget -q -O /tmp/grafana.gpg https://apt.grafana.com/gpg.key
    sudo cp /tmp/grafana.gpg /usr/share/keyrings/grafana.key
    echo "deb [signed-by=/usr/share/keyrings/grafana.key] \
        https://apt.grafana.com stable main" | \
        sudo tee /etc/apt/sources.list.d/grafana.list
    sudo apt-get update -q
    sudo apt-get install grafana -y -q
fi
sudo systemctl enable grafana-server
sudo systemctl start grafana-server
echo "✅ Grafana: http://localhost:3000 (admin/admin)"

# ── 2. SQLite Plugin ─────────────────────────────────────────
echo ""
echo "=== Installation plugin SQLite ==="
sudo grafana-cli plugins install frser-sqlite-datasource 2>/dev/null || \
    echo "Plugin SQLite déjà installé ou erreur réseau"
sudo systemctl restart grafana-server
echo "✅ Plugin SQLite installé"

# ── 3. InfluxDB ──────────────────────────────────────────────
echo ""
echo "=== Installation InfluxDB 2.x ==="
if ! command -v influxd &>/dev/null; then
    wget -q https://dl.influxdata.com/influxdb/releases/influxdb2-2.7.1-amd64.deb
    sudo dpkg -i influxdb2-2.7.1-amd64.deb
    rm -f influxdb2-2.7.1-amd64.deb
fi
sudo systemctl enable influxdb
sudo systemctl start influxdb
echo "✅ InfluxDB: http://localhost:8086"

# ── 4. Configurer InfluxDB ───────────────────────────────────
echo ""
echo "=== Configuration InfluxDB ==="
sleep 3
influx setup \
    --username admin \
    --password leoniRobot2024 \
    --org leoni \
    --bucket robot_metrics \
    --token leoni_robot_token \
    --force 2>/dev/null || echo "InfluxDB déjà configuré"

# ── 5. Python client InfluxDB ────────────────────────────────
echo ""
echo "=== Installation client Python InfluxDB ==="
pip3 install influxdb-client --break-system-packages -q
echo "✅ influxdb-client installé"

# ── 6. Créer datasources Grafana automatiquement ─────────────
echo ""
echo "=== Configuration datasources Grafana ==="
sleep 5  # attendre Grafana

# SQLite datasource
curl -s -X POST http://admin:admin@localhost:3000/api/datasources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Robot SQLite",
    "type": "frser-sqlite-datasource",
    "access": "proxy",
    "jsonData": {
      "path": "/home/'"$USER"'/cleaning_robot_ws/ai_data/robot.db"
    },
    "isDefault": true
  }' > /dev/null && echo "✅ SQLite datasource créé"

# InfluxDB datasource
curl -s -X POST http://admin:admin@localhost:3000/api/datasources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Robot InfluxDB",
    "type": "influxdb",
    "access": "proxy",
    "url": "http://localhost:8086",
    "jsonData": {
      "version": "Flux",
      "organization": "leoni",
      "defaultBucket": "robot_metrics"
    },
    "secureJsonData": {
      "token": "leoni_robot_token"
    }
  }' > /dev/null && echo "✅ InfluxDB datasource créé"

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║  Installation terminée!                      ║"
echo "║  Grafana  → http://localhost:3000             ║"
echo "║  InfluxDB → http://localhost:8086             ║"
echo "║  Login    → admin / admin                    ║"
echo "╚══════════════════════════════════════════════╝"
echo ""
echo "Prochaine étape:"
echo "  python3 influxdb_writer.py   # écrire métriques"
