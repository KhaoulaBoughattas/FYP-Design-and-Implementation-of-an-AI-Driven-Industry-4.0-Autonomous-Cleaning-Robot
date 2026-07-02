#!/usr/bin/env python3
"""
mqtt_automation.py — CORRIGÉ avec vraie config Telegram + Email
Modifie les variables CONFIG ci-dessous puis lance:
  python3 mqtt_automation.py
"""
import json, sqlite3, os, time, smtplib ,sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import paho.mqtt.client as mqtt

# ============================================================
# ⚙️  CONFIG — Modifier ici avec tes vraies valeurs
# ============================================================

# ── Telegram ─────────────────────────────────────────────────
# 1. Ouvre Telegram → cherche @BotFather
# 2. /newbot → donner un nom → copier le TOKEN
# 3. Cherche @userinfobot → envoyer /start → copier ton CHAT_ID
TELEGRAM_TOKEN  = os.environ.get('TELEGRAM_TOKEN', '')
TELEGRAM_CHAT   = os.environ.get('TELEGRAM_CHAT',  '')

# ── Email (Gmail) ─────────────────────────────────────────────
# Pour Gmail: activer "Mots de passe d'application" dans ton compte
# https://myaccount.google.com/apppasswords
EMAIL_ENABLED   = os.environ.get('EMAIL_ENABLED', 'false').lower() == 'true'
EMAIL_FROM      = os.environ.get('EMAIL_FROM',     '')
EMAIL_TO        = os.environ.get('EMAIL_TO',       '')
EMAIL_PASSWORD  = os.environ.get('EMAIL_PASSWORD', '')
EMAIL_SMTP      = 'smtp.gmail.com'
EMAIL_PORT      = 587

# ── MQTT ─────────────────────────────────────────────────────
BROKER = os.environ.get('MQTT_BROKER', 'localhost')
PORT   = int(os.environ.get('MQTT_PORT', '1883'))

# ── DB ───────────────────────────────────────────────────────
DB_PATH = os.path.expanduser('~/cleaning_robot_ws/ai_data/robot.db')

# ── Cooldowns (secondes entre alertes similaires) ────────────
COOLDOWN = 60

# ============================================================

last_alerts = {}


def telegram_ok():
    return bool(TELEGRAM_TOKEN and TELEGRAM_CHAT and
                TELEGRAM_TOKEN != 'TON_TOKEN_ICI')


def email_ok():
    return EMAIL_ENABLED and bool(EMAIL_FROM and EMAIL_TO and EMAIL_PASSWORD)


def send_telegram(text):
    """Envoie un message Telegram."""
    if not telegram_ok():
        print(f'[TELEGRAM SIMULÉ] {text[:60]}')
        return
    try:
        import urllib.request
        data = json.dumps({
            'chat_id':    TELEGRAM_CHAT,
            'text':       text,
            'parse_mode': 'HTML'
        }).encode()
        req = urllib.request.Request(
            f'https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage',
            data=data,
            headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req, timeout=5)
        print(f'✅ Telegram: {text[:50]}...')
    except Exception as e:
        print(f'❌ Telegram erreur: {e}')


def send_email(subject, html_body):
    """Envoie un email HTML."""
    if not email_ok():
        print(f'[EMAIL SIMULÉ] {subject}')
        return
    try:
        msg = MIMEMultipart('alternative')
        msg['From']    = EMAIL_FROM
        msg['To']      = EMAIL_TO
        msg['Subject'] = subject
        msg.attach(MIMEText(html_body, 'html'))
        with smtplib.SMTP(EMAIL_SMTP, EMAIL_PORT) as s:
            s.starttls()
            s.login(EMAIL_FROM, EMAIL_PASSWORD)
            s.send_message(msg)
        print(f'✅ Email: {subject}')
    except Exception as e:
        print(f'❌ Email erreur: {e}')


def can_alert(key):
    """Vérifie le cooldown."""
    now = time.time()
    if now - last_alerts.get(key, 0) > COOLDOWN:
        last_alerts[key] = now
        return True
    return False


def save_db(table, data):
    """Sauvegarde données MQTT dans SQLite."""
    if not os.path.exists(DB_PATH):
        return
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        if table == 'robot_metrics':
            conn.execute("""
                INSERT OR IGNORE INTO robot_metrics
                (timestamp, battery, mission, x, y, coverage_pct)
                VALUES(?,?,?,?,?,?)""",
                (data.get('ts', time.time()),
                 data.get('v', data.get('battery', 0)),
                 data.get('state', 'idle'),
                 data.get('x', 0), data.get('y', 0),
                 data.get('coverage', 0)))
        elif table == 'waste_detections':
            conn.execute("""
                INSERT INTO waste_detections
                (timestamp, object_class, confidence,
                 robot_x, robot_y, is_alert, material)
                VALUES(?,?,?,?,?,?,?)""",
                (data.get('timestamp', time.time()),
                 data.get('class', 'unknown'),
                 data.get('confidence', 0),
                 data.get('robot_x', 0), data.get('robot_y', 0),
                 1 if data.get('is_alert') else 0,
                 data.get('material', 'unknown')))
        elif table == 'safety_events':
            conn.execute("""
                INSERT INTO safety_events
                (timestamp, event_type)
                VALUES(?,?)""",
                (time.time(), data.get('event', 'MQTT_EVENT')))
        elif table == 'maintenance_predictions':
            conn.execute("""
                INSERT INTO maintenance_predictions
                (timestamp, component, anomaly_score,
                 recommendation, status)
                VALUES(?,?,?,?,?)""",
                (time.time(),
                 data.get('component', 'system'),
                 data.get('score', 0),
                 data.get('recommendation', ''),
                 data.get('severity', 'NORMAL')))
        conn.commit()
    except Exception as e:
        print(f'DB erreur ({table}): {e}')
    finally:
        if conn: conn.close()


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print('✅ MQTT connecté')
        topics = [
            'robot/battery', 'robot/twin', 'robot/mission',
            'robot/alerts/human', 'robot/alerts/waste',
            'robot/alerts/maintenance', 'robot/anomaly',
        ]
        for t in topics:
            client.subscribe(t, 0)
            print(f'   📡 {t}')
    else:
        print(f'❌ MQTT connexion échouée rc={rc}')


def on_message(client, userdata, msg):
    topic   = msg.topic
    payload = msg.payload.decode('utf-8', errors='ignore')
    now     = time.time()

    try:
        data = json.loads(payload)
    except Exception:
        data = {}

    # ── Batterie ────────────────────────────────────────────
    if topic == 'robot/battery':
        bat = data.get('v', 100)
        save_db('robot_metrics',
                {'battery': bat, 'ts': data.get('ts', now)})
        if bat < 20 and can_alert('battery_low'):
            send_telegram(
                f'🔋 <b>BATTERIE FAIBLE — Leoni Robot</b>\n'
                f'Niveau: <b>{bat:.1f}%</b>\n'
                f'⏰ {time.strftime("%H:%M:%S")}\n'
                f'Action: Retour au dock en cours...')
            send_email(
                f'⚠️ Batterie Faible: {bat:.1f}%',
                f'<h2>Batterie Faible</h2>'
                f'<p>Le robot Leoni a une batterie à '
                f'<b>{bat:.1f}%</b>.</p>'
                f'<p>Retour automatique au dock déclenché.</p>')

    # ── État complet ─────────────────────────────────────────
    elif topic == 'robot/twin':
        save_db('robot_metrics', data)

    # ── Alerte humain ─────────────────────────────────────────
    elif topic == 'robot/alerts/human':
        if data.get('detected') and can_alert('human'):
            ts = time.strftime('%H:%M:%S')
            send_telegram(
                f'👤 <b>HUMAIN DÉTECTÉ — Robot Arrêté!</b>\n'
                f'⏰ {ts}\n'
                f'✅ Robot arrêté automatiquement (<200ms)')
            send_email(
                '🚨 Humain Détecté — Leoni Robot',
                '<h2 style="color:red">Humain Détecté</h2>'
                '<p>Un humain a été détecté devant le robot.</p>'
                '<p>Le robot a été arrêté automatiquement.</p>'
                f'<p><b>Heure:</b> {ts}</p>')
            save_db('safety_events',
                    {'event': 'HUMAN_DETECTED_MQTT'})

    # ── Alerte déchet ─────────────────────────────────────────
    elif topic == 'robot/alerts/waste':
        cls  = data.get('class', '?')
        conf = data.get('confidence', 0)
        x    = data.get('robot_x', 0)
        y    = data.get('robot_y', 0)
        if can_alert(f'waste_{cls}'):
            send_telegram(
                f'🗑️ <b>DÉCHET DÉTECTÉ</b>\n'
                f'Objet: <b>{cls}</b>\n'
                f'Confiance: {conf*100:.0f}%\n'
                f'Position: ({x:.1f}, {y:.1f})')
            save_db('waste_detections', data)

    # ── Alerte maintenance ────────────────────────────────────
    elif topic == 'robot/alerts/maintenance':
        score = data.get('score', 0)
        sev   = data.get('severity', 'WARNING')
        rec   = data.get('recommendation', '')
        if score > 0.5 and can_alert('maintenance'):
            send_telegram(
                f'🔧 <b>ALERTE MAINTENANCE — {sev}</b>\n'
                f'Score anomalie: {score:.3f}\n'
                f'Action: {rec}')
            if sev == 'CRITICAL':
                send_email(
                    f'🚨 Maintenance CRITIQUE — Score: {score:.3f}',
                    f'<h2>Maintenance Critique</h2>'
                    f'<p><b>Score anomalie:</b> {score:.3f}</p>'
                    f'<p><b>Action requise:</b> {rec}</p>')
            save_db('maintenance_predictions', data)

    print(f'📨 [{topic}] {payload[:60]}')


def setup_guide():
    """Afficher le guide de configuration."""
    print("""
╔══════════════════════════════════════════════════════╗
║  CONFIGURATION TELEGRAM + EMAIL                      ║
╚══════════════════════════════════════════════════════╝

OPTION 1 — Variables d'environnement (recommandé):
  export TELEGRAM_TOKEN="1234567890:ABCdef..."
  export TELEGRAM_CHAT="987654321"
  export EMAIL_ENABLED="true"
  export EMAIL_FROM="robot@gmail.com"
  export EMAIL_TO="admin@leoni.com"
  export EMAIL_PASSWORD="abcd efgh ijkl mnop"
  python3 mqtt_automation.py

OPTION 2 — Fichier .env:
  Créer ~/cleaning_robot_ws/.env:
    TELEGRAM_TOKEN=1234567890:ABCdef...
    TELEGRAM_CHAT=987654321
    EMAIL_ENABLED=true
    EMAIL_FROM=robot@gmail.com
    EMAIL_TO=admin@leoni.com
    EMAIL_PASSWORD=abcd efgh ijkl mnop
  Puis: source ~/cleaning_robot_ws/.env && python3 mqtt_automation.py

COMMENT OBTENIR LES TOKENS:

📱 Telegram:
  1. Ouvre Telegram → cherche @BotFather
  2. Envoie /newbot
  3. Donne un nom: LeoniRobotBot
  4. Copie le TOKEN affiché
  5. Cherche @userinfobot → /start → copie ton Chat ID

📧 Gmail:
  1. Google Account → Sécurité → Validation en 2 étapes
  2. Mots de passe d'application
  3. Sélectionner: Mail + Windows
  4. Copier le mot de passe de 16 caractères

TEST:
  Sans config (simulation):  python3 mqtt_automation.py
  Avec Telegram uniquement:  TELEGRAM_TOKEN=... TELEGRAM_CHAT=... python3 mqtt_automation.py
""")

def main():
    global TELEGRAM_TOKEN, TELEGRAM_CHAT
    global EMAIL_ENABLED, EMAIL_FROM, EMAIL_TO, EMAIL_PASSWORD
    global BROKER, PORT

    # Charger .env si existe
    env_file = os.path.expanduser('~/cleaning_robot_ws/.env')

    if os.path.exists(env_file):
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if '=' in line and not line.startswith('#'):
                    k, v = line.split('=', 1)
                    os.environ[k.strip()] = v.strip()

        print(f'✅ .env chargé: {env_file}')

    # Recharger les variables APRÈS le chargement du .env
    TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN', '')
    TELEGRAM_CHAT  = os.environ.get('TELEGRAM_CHAT', '')

    EMAIL_ENABLED = (
        os.environ.get('EMAIL_ENABLED', 'false').lower() == 'true'
    )
    EMAIL_FROM = os.environ.get('EMAIL_FROM', '')
    EMAIL_TO = os.environ.get('EMAIL_TO', '')
    EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', '')

    BROKER = os.environ.get('MQTT_BROKER', 'localhost')
    PORT = int(os.environ.get('MQTT_PORT', '1883'))

    print('╔══════════════════════════════════════════╗')
    print('║  MQTT Automation — Leoni Robot           ║')
    print('╚══════════════════════════════════════════╝')
    print(f'  Telegram: {"✅ configuré" if telegram_ok() else "⚠️  simulation"}')
    print(f'  Email:    {"✅ configuré" if email_ok() else "⚠️  désactivé"}')
    print(f'  MQTT:     {BROKER}:{PORT}')
    print(f'  DB:       {DB_PATH}')

    # DEBUG (tu peux supprimer après test)
    print(f'  EMAIL_ENABLED={EMAIL_ENABLED}')
    print(f'  EMAIL_FROM={EMAIL_FROM}')
    print(f'  TELEGRAM_CHAT={TELEGRAM_CHAT}')
    print(f'  TOKEN_OK={bool(TELEGRAM_TOKEN)}')

    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        setup_guide()
        return

    print('\nDémarrage...\n')

    client = mqtt.Client(client_id='leoni_automation')
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, PORT, keepalive=60)
        client.loop_forever()
    except KeyboardInterrupt:
        print('\n⛔ Arrêt automation')
    except Exception as e:
        print(f'❌ Erreur: {e}')
        print('Vérifier: sudo systemctl start mosquitto')


if __name__ == '__main__':
    main()
