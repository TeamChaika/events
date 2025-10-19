from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import httpx
from ..config import settings
from ..supabase_client import get_supabase
import logging
from urllib.parse import urlparse, urlunparse
import re


router = APIRouter()


class CreateQrRequest(BaseModel):
    sum: int = Field(..., ge=1)
    qr_size: int = 600
    payment_purpose: str
    meta: dict | None = None  # сохранится и придёт в webhook
    notification_url: str | None = None  # если задан, перезапишет URL вебхука


class CreateQrResponse(BaseModel):
    operation_id: str
    qr_link: str
    qr_img: str
    ticket: dict | None = None


@router.post("/create", response_model=CreateQrResponse)
async def create_qr(req: CreateQrRequest):
    logger = logging.getLogger("uvicorn.error")
    try:
      logger.info("[QR CREATE] Incoming request body: %s", req.model_dump())
    except Exception:
      pass
    headers = {"X-Api-Key": settings.WAPI_KEY}
    sum_cop = int(req.sum) * 100

    # В СБП отправляем ТОЛЬКО номер телефона в назначении платежа
    def normalize_phone_for_wapi(phone_raw: str | None) -> str:
        digits = re.sub(r"\D+", "", phone_raw or "")
        if not digits:
            return ""
        # Нормализуем к 11-значному формату, начинающемуся на 7
        if len(digits) >= 11 and digits[0] in ("7", "8"):
            digits = "7" + digits[-10:]
        elif len(digits) == 10:
            digits = "7" + digits
        # Иначе берём последние 11, если есть, или всё что есть
        elif len(digits) > 11:
            digits = digits[-11:]
        return digits

    phone_only = normalize_phone_for_wapi((req.meta or {}).get("phone"))
    # Если телефон пуст, отправим короткое значение, иначе только телефон
    safe_purpose = phone_only or "70000000000"
    try:
        logger.info("[QR CREATE] WAPI payment_purpose (phone only): %s", safe_purpose)
    except Exception:
        pass

    # URL вебхука: приоритет у явного из запроса, иначе из настроек PUBLIC_BASE_URL
    webhook_url = req.notification_url or f"{settings.PUBLIC_BASE_URL}/api/webhook/payment"
    payload = {
        "sum": sum_cop,
        "qr_size": req.qr_size,
        "payment_purpose": safe_purpose,
        "notification_url": webhook_url,
        "meta": req.meta or {},
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(settings.WAPI_URL, headers=headers, json=payload)
    try:
      logger.info("[QR CREATE] WAPI response status=%s body=%s", r.status_code, r.text[:2000])
    except Exception:
      pass
    if r.status_code >= 300:
        raise HTTPException(r.status_code, r.text)
    data = r.json().get("results", {})
    operation_id = data.get("operation_id", "")

    # Создаём/фиксируем предварительный билет в Supabase (status=pending)
    ticket_data = None
    try:
        sb = get_supabase()
        meta = req.meta or {}
        insert = {
            "id": operation_id,
            "len": meta.get("len", 1),
            "firtsname": meta.get("firstname"),
            "lastname": meta.get("lastname"),
            "phone": meta.get("phone"),
            "promo": meta.get("promocode"),
            "event": meta.get("event_name"),
            "id_event": meta.get("event_id"),
            "price": meta.get("price"),
            "status": "pending",
        }
        try:
          logger.info("[QR CREATE] Upsert ticket payload: %s", insert)
        except Exception:
          pass
        resp = sb.table("tickets").upsert(insert, on_conflict="id").execute()
        if getattr(resp, "data", None):
            ticket_data = resp.data[0] if isinstance(resp.data, list) else resp.data
        if getattr(resp, "error", None):
            logger.error("[QR CREATE] Supabase upsert error: %s", resp.error)
    except Exception as e:
        # Не рвём основной сценарий, просто возвращаем без ticket
        ticket_data = {"error": str(e)}
        logger.exception("[QR CREATE] Exception during Supabase upsert: %s", e)

    # Переписываем qr_link на web.qr.nspk.ru при необходимости
    qr_link = data.get("qr_link", "") or ""
    try:
        parsed = urlparse(qr_link)
        if parsed.netloc == "qr.nspk.ru":
            parsed = parsed._replace(netloc="web.qr.nspk.ru")
            qr_link = urlunparse(parsed)
    except Exception:
        pass

    # Отправим уведомление в Telegram о попытке покупки
    try:
        meta = req.meta or {}
        first = meta.get("firstname") or "—"
        last = meta.get("lastname") or "—"
        phone = meta.get("phone") or "—"
        guests = meta.get("len") or 1
        event_name = meta.get("event_name") or "—"
        promo = meta.get("promocode") or "—"
        ticket_url_tpl = settings.PUBLIC_TICKET_URL
        try:
            ticket_url = ticket_url_tpl.replace('{payid}', operation_id)
        except Exception:
            ticket_url = ticket_url_tpl
        text = (
            f"Покупка билета на вечеринку {event_name}\n"
            f"Ссылка на оплату: {qr_link}\n"
            f"Ссылка на билет: {ticket_url}\n"
            f"Имя: {first} {last}\n"
            f"Телефон: {phone}\n"
            f"Количество гостей: {guests}\n"
            f"Промокод: {promo}\n\n"
            f"Номер транзакции: <code>{operation_id}</code>"
        )
        tg_url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
        async with httpx.AsyncClient(timeout=15) as client:
            tg_resp = await client.post(tg_url, json={
                "chat_id": settings.TELEGRAM_CHAT_ID,
                "text": text,
                "parse_mode": "HTML",
            })
        logger.info("[QR CREATE] Telegram send status=%s body=%s", getattr(tg_resp, "status_code", "?"), getattr(tg_resp, "text", "")[:500])
        # Сохраняем message_id как ссылку для ответа в webhook (используем поле smsrequest)
        try:
            tg_json = tg_resp.json()
            msg_id = (tg_json.get("result") or {}).get("message_id")
            if msg_id is not None:
                sb = get_supabase()
                sb.table("tickets").update({"smsrequest": str(msg_id)}).eq("id", operation_id).execute()
        except Exception as e:
            logger.exception("[QR CREATE] Save Telegram message_id failed: %s", e)
    except Exception as e:
        logger.exception("[QR CREATE] Telegram notify failed: %s", e)

    return CreateQrResponse(
        operation_id=operation_id,
        qr_link=qr_link,
        qr_img=data.get("qr_img", ""),
        ticket=ticket_data,
    )


