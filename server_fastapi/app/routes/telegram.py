from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import httpx
from ..config import settings


router = APIRouter()


class TelegramMessage(BaseModel):
    text: str
    chat_id: str | None = None
    parse_mode: str | None = "HTML"


@router.post("/send")
async def send_message(msg: TelegramMessage) -> dict:
    payload = {
        "chat_id": msg.chat_id or settings.TELEGRAM_CHAT_ID,
        "text": msg.text,
        "parse_mode": msg.parse_mode or "HTML",
    }
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(url, json=payload)
    if r.status_code >= 300:
        raise HTTPException(r.status_code, r.text)
    return r.json()


