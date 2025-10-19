from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import payments, telegram, webhook

app = FastAPI(title="Gastrodvor Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(payments.router, prefix="/api/qr", tags=["payments"])
# Локальный алиас без /api для совместимости с фронтом в dev
app.include_router(payments.router, prefix="/qr", tags=["payments-compat"]) 
app.include_router(webhook.router, prefix="/api/webhook", tags=["webhook"])
app.include_router(webhook.router, prefix="/api/v1/webhook", tags=["webhook-v1"]) 
app.include_router(telegram.router, prefix="/api/telegram", tags=["telegram"])

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


