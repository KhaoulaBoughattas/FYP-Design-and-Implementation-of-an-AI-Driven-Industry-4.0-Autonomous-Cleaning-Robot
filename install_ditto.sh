#!/bin/bash
# ============================================================
# install_ditto.sh — Eclipse Ditto Local Digital Twin
# Option A: gratuit, tourne localement
# Run: bash install_ditto.sh
# ============================================================

echo "╔══════════════════════════════════════════╗"
echo "║  Eclipse Ditto — Installation Locale     ║"
echo "╚══════════════════════════════════════════╝"

# ── Docker (requis pour Ditto) ───────────────────────────────
echo ""
echo "=== Installation Docker ==="
if ! command -v docker &>/dev/null; then
    sudo apt-get install -y docker.io docker-compose
    sudo systemctl start docker
    sudo systemctl enable docker
    sudo usermod -aG docker $USER
    echo "✅ Docker installé"
else
    echo "✅ Docker déjà installé"
fi

# ── Eclipse Ditto via Docker Compose ─────────────────────────
echo ""
echo "=== Démarrage Eclipse Ditto ==="

mkdir -p ~/ditto && cd ~/ditto

cat > docker-compose.yml << 'COMPOSE'
version: '3'
services:
  mongodb:
    image: mongo:4.4
    ports: ["27017:27017"]
    volumes: ["mongo_data:/data/db"]

  policies:
    image: eclipse/ditto-policies:latest
    environment:
      - INSTANCE_INDEX=1
      - BIND_HOSTNAME=0.0.0.0

  things:
    image: eclipse/ditto-things:latest
    environment:
      - INSTANCE_INDEX=1
      - BIND_HOSTNAME=0.0.0.0

  things-search:
    image: eclipse/ditto-things-search:latest
    environment:
      - INSTANCE_INDEX=1
      - BIND_HOSTNAME=0.0.0.0

  connectivity:
    image: eclipse/ditto-connectivity:latest
    environment:
      - INSTANCE_INDEX=1
      - BIND_HOSTNAME=0.0.0.0

  gateway:
    image: eclipse/ditto-gateway:latest
    ports: ["8080:8080"]
    environment:
      - INSTANCE_INDEX=1
      - BIND_HOSTNAME=0.0.0.0
      - ENABLE_PRE_AUTHENTICATION=true

  nginx:
    image: nginx:1.21
    ports: ["80:80"]
    depends_on: [gateway]

volumes:
  mongo_data:
COMPOSE

docker-compose up -d

echo "✅ Ditto démarré sur http://localhost:8080"
echo "   Login: ditto / ditto"

# ── Vérifier ─────────────────────────────────────────────────
sleep 15
echo ""
echo "=== Test Ditto ==="
curl -s -u ditto:ditto http://localhost:8080/api/2/things \
  -H "Accept: application/json" | head -50 || \
  echo "Ditto encore en démarrage... attendre 30s"

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║  Ditto installé!                         ║"
echo "║  URL: http://localhost:8080              ║"
echo "║  API: http://localhost:8080/api/2/things ║"
echo "╚══════════════════════════════════════════╝"
