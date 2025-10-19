# FastAPI backend for Gastrodvor

Эндпоинты:
- POST /api/qr/create — создать QR и платёж (проксирует WAPI)
- POST /api/telegram/send — отправить сообщение в Telegram
- POST /api/webhook/payment — вебхук подтверждения платежа; создаёт билет в Supabase

Запуск:
```
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
