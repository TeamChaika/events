from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from ..config import settings
from ..supabase_client import get_supabase
import logging
import httpx


router = APIRouter()


class PaymentWebhook(BaseModel):
    # Поддерживаем обе схемы: наша и WAPI
    operation_id: str | None = None
    id: str | None = None
    number: str | int | None = None
    payment_purpose: str | None = None
    amount: int | None = None
    status: int | str | None = None
    operation_status_code: int | str | None = None
    operation_status_msg: str | None = None
    meta: dict | None = None


@router.post("/payment")
async def payment_webhook(payload: PaymentWebhook, x_webhook_secret: str | None = Header(None)) -> dict:
    logger = logging.getLogger("uvicorn.error")
    try:
        logger.info("[WEBHOOK] Incoming payload: %s", payload.model_dump())
    except Exception:
        pass
    # СБП не присылает секрет — делаем заголовок необязательным.
    # Если заголовок передан и не совпадает — отклоняем; если не передан — принимаем.
    if x_webhook_secret is not None and x_webhook_secret != settings.PAYMENT_WEBHOOK_SECRET:
        raise HTTPException(401, "invalid signature")
    op_id = payload.operation_id or payload.id
    if not op_id:
        return {"ok": True}
    status_candidate = payload.status if payload.status is not None else payload.operation_status_code
    status_text = (payload.operation_status_msg or "").strip().lower()
    status_str = str(status_candidate).strip().lower() if status_candidate is not None else ""
    # Маппинг конечных статусов СБП: 5-оплачен, 6-отменен, 8-просрочен
    target_status: str | None = None
    if status_str == "5" or status_text in {"оплачено", "paid", "success"}:
        target_status = "paid"
    elif status_str == "6" or "отмен" in status_text or "cancel" in status_text:
        target_status = "cancelled"
    elif status_str == "8" or "просроч" in status_text or "expire" in status_text:
        target_status = "expired"

    if target_status:
        sb = get_supabase()
        meta = payload.meta or {}
        try:
            if meta:
                insert = {
                    "id": op_id,
                    "len": meta.get("len", 1),
                    "firtsname": meta.get("firstname"),
                    "lastname": meta.get("lastname"),
                    "phone": meta.get("phone"),
                    "promo": meta.get("promocode"),
                    "event": meta.get("event_name"),
                    "id_event": meta.get("event_id"),
                    "price": meta.get("price"),
                    "status": target_status,
                }
                try:
                    logger.info("[WEBHOOK] Upsert ticket payload: %s", insert)
                except Exception:
                    pass
                sb.table("tickets").upsert(insert, on_conflict="id").execute()
            else:
                try:
                    logger.info("[WEBHOOK] Update ticket status only for id=%s -> %s", op_id, target_status)
                except Exception:
                    pass
                sb.table("tickets").update({"status": target_status}).eq("id", op_id).execute()
        except Exception as e:
            logger.exception("[WEBHOOK] Supabase write error: %s", e)
            raise HTTPException(500, f"supabase error: {e}")
        # Отправляем уведомление в Telegram о конечном статусе (ответом на исходное сообщение, если есть message_id)
        try:
            ticket_url = settings.PUBLIC_TICKET_URL.replace('{payid}', op_id)
            if target_status == "paid":
                title = "Оплата прошла успешно!"
            elif target_status == "cancelled":
                title = "Оплата отменена"
            else:
                title = "Оплата просрочена"
            text = (
                f"{title}\n"
                f"Номер транзакции: <code>{op_id}</code>\n"
                f"Ссылка на билет: {ticket_url}"
            )
            # Ищем сохранённый message_id для reply (поле smsrequest)
            try:
                sb = get_supabase()
                row = sb.table("tickets").select("smsrequest").eq("id", op_id).single().execute()
                reply_to = None
                if hasattr(row, "data") and row.data:
                    reply_to = (row.data or {}).get("smsrequest")
            except Exception:
                reply_to = None

            payload = {"chat_id": settings.TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"}
            if reply_to:
                payload["reply_to_message_id"] = int(reply_to)
                payload["allow_sending_without_reply"] = True
            async with httpx.AsyncClient(timeout=15) as client:
                tg_resp = await client.post(
                    f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage",
                    json=payload,
                )
            logger.info("[WEBHOOK] Telegram final status notify=%s", getattr(tg_resp, "status_code", "?"))
        except Exception as e:
            logger.exception("[WEBHOOK] Telegram notify failed: %s", e)
    return {"ok": True}


