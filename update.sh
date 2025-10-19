#!/usr/bin/env bash
set -euo pipefail

FRONT_DIR="/opt/italy/web_vue"
BACK_DIR="/opt/italy/server_fastapi"
WEB_ROOT="/var/www/italy"
SERVICE="italy-api.service"

# Бэкенд
cd "$BACK_DIR"
. .venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart "$SERVICE"

# Фронтенд
cd "$FRONT_DIR"
npm ci || npm i
npm run build
sudo rsync -a --delete dist/ "$WEB_ROOT/"
sudo nginx -t && sudo systemctl reload nginx

echo "Обновление завершено"
