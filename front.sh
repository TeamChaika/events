# 1) Создайте prod-окружение для фронта
cat >/opt/italy/web_vue/.env.production << 'EOF'
VITE_SUPABASE_URL=https://board.chaika.team
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.ewogICJyb2xlIjogImFub24iLAogICJpc3MiOiAic3VwYWJhc2UiLAogICJpYXQiOiAxNzI1NDgzNjAwLAogICJleHAiOiAxODgzMjUwMDAwCn0.B7-MhcmGj3V7q1eatc17XJ0ygevbsB8E_YVj57t-1GQ
# опционально, если хотите переопределить API-базу
VITE_API_BASE=https://italy.chaika.team/api/v1
EOF

# 2) Пересоберите и выложите фронт
cd /opt/italy/web_vue
npm ci || npm i
npm run build
sudo rsync -a --delete dist/ /var/www/italy/
sudo nginx -t && sudo systemctl reload nginx
