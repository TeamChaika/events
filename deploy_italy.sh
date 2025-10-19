#!/usr/bin/env bash
set -euo pipefail

DOMAIN="italy.chaika.team"
FRONT_DIR="/opt/italy/web_vue"
BACK_DIR="/opt/italy/server_fastapi"
WEB_ROOT="/var/www/italy"
API_BIND_HOST="127.0.0.1"
API_BIND_PORT="8000"
SYSTEMD_SERVICE="italy-api.service"
NGINX_SITE="/etc/nginx/sites-available/${DOMAIN}.conf"
ENABLE_SSL="false"   # true/false
LETSENCRYPT_EMAIL="admin@${DOMAIN}"

echo "[1/7] APT пакеты"
sudo apt-get update -y
sudo apt-get install -y nginx python3-venv python3-pip curl

if ! command -v node >/dev/null 2>&1; then
  echo "Устанавливаю Node.js LTS..."
  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi

echo "[2/7] Backend (FastAPI) venv + зависимости"
cd "${BACK_DIR}"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f ".env" ]; then
  echo "ВНИМАНИЕ: ${BACK_DIR}/.env не найден — создаю шаблон (заполните реальные значения)"
  cat > .env <<'EOF'
WAPI_URL=https://app.wapiserv.qrm.ooo/operations/qr-code/
WAPI_KEY=u4ZRlhcy.u67dKgCGqoUAYQpBsuy5ZZRmdg1MY0MY

TELEGRAM_BOT_TOKEN=5412565515:AAHV3z7GbncJMjWto2cS7tGUSFF-aK1CFB8
TELEGRAM_CHAT_ID=-1001549167478

SUPABASE_URL=https://board.chaika.team/
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.ewogICJyb2xlIjogImFub24iLAogICJpc3MiOiAic3VwYWJhc2UiLAogICJpYXQiOiAxNzI1NDgzNjAwLAogICJleHAiOiAxODgzMjUwMDAwCn0.B7-MhcmGj3V7q1eatc17XJ0ygevbsB8E_YVj57t-1GQ


PAYMENT_WEBHOOK_SECRET=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.ewogICJyb2xlIjogImFub24iLAogICJpc3MiOiAic3VwYWJhc2UiLAogICJpYXQiOiAxNzI1NDgzNjAwLAogICJleHAiOiAxODgzMjUwMDAwCn0.B7-MhcmGj3V7q1eatc17XJ0ygevbsB8E_YVj57t-1GQ
PUBLIC_BASE_URL=https://italy.chaika.team
PUBLIC_TICKET_URL=https://italy.chaika.team/Ticket?payid={payid}
EOF
fi

echo "[3/7] systemd-сервис для FastAPI"
sudo tee "/etc/systemd/system/${SYSTEMD_SERVICE}" >/dev/null <<EOF
[Unit]
Description=Italy FastAPI
After=network.target

[Service]
User=${USER}
WorkingDirectory=${BACK_DIR}
Environment="PYTHONUNBUFFERED=1"
ExecStart=${BACK_DIR}/.venv/bin/uvicorn app.main:app --host ${API_BIND_HOST} --port ${API_BIND_PORT}
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable "${SYSTEMD_SERVICE}"
sudo systemctl restart "${SYSTEMD_SERVICE}"

echo "[4/7] Сборка фронтенда"
cd "${FRONT_DIR}"
npm ci || npm i
npm run build

echo "[5/7] Выкладка статики"
sudo mkdir -p "${WEB_ROOT}"
sudo rsync -a --delete "${FRONT_DIR}/dist/" "${WEB_ROOT}/"

echo "[6/7] Nginx конфиг"
sudo tee "${NGINX_SITE}" >/dev/null <<'EOF'
server {
  listen 80;
  server_name italy.chaika.team;

  root /var/www/italy;
  index index.html;

  # Прокси API: /api/v1/* -> http://127.0.0.1:8000/api/*
  location /api/v1/ {
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_http_version 1.1;
    proxy_pass http://127.0.0.1:8000/api/;
  }

  # SPA fallback
  location / {
    try_files $uri $uri/ /index.html;
  }

  # Сжатие
  gzip on;
  gzip_types text/plain text/css application/json application/javascript application/xml+rss application/xml image/svg+xml;
  gzip_min_length 256;
}
EOF

sudo ln -sf "${NGINX_SITE}" "/etc/nginx/sites-enabled/${DOMAIN}.conf"
sudo nginx -t
sudo systemctl reload nginx

if [ "${ENABLE_SSL}" = "true" ]; then
  echo "[7/7] SSL через certbot"
  sudo apt-get install -y certbot python3-certbot-nginx
  sudo certbot --nginx -d "${DOMAIN}" -m "${LETSENCRYPT_EMAIL}" --agree-tos --redirect -n
else
  echo "[7/7] SSL пропущен (ENABLE_SSL=false). Можно позже: sudo certbot --nginx -d ${DOMAIN}"
fi

echo "Готово:
- Front: https://${DOMAIN}
- API: https://${DOMAIN}/api/v1 -> ${API_BIND_HOST}:${API_BIND_PORT}/api
- systemd: ${SYSTEMD_SERVICE} (sudo systemctl status ${SYSTEMD_SERVICE})
- Nginx: ${NGINX_SITE}
"
