#!/usr/bin/env bash
# Simulazione live per demo commerciale: usa il server già avviato.
set -euo pipefail

cd "$(dirname "$0")/.."
if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

API_URL="${DEMO_API_URL:-${API_URL:-http://127.0.0.1:3000/api/v1/demo/trigger-alarm}}"
VEHICLE_PLATE="${VEHICLE_PLATE:-DEMO-01}"
ALARM_TYPE="${ALARM_TYPE:-SOS_PANIC_BUTTON}"

echo "Avvio simulazione evento critico su mezzo $VEHICLE_PLATE..."

payload=$(cat <<JSON
{
  "plate": "$VEHICLE_PLATE",
  "alarm_type": "$ALARM_TYPE",
  "severity": "CRITICAL",
  "lat": 41.9028,
  "lng": 12.4964,
  "speed_kmh": 0,
  "channels": ["email", "sms", "voice_tts"]
}
JSON
)

curl -sS -X POST "$API_URL" \
  -H "Content-Type: application/json" \
  -d "$payload" | python3 -m json.tool

echo "Evento registrato. Controlla la scheda SOC e la coda Outbox."
