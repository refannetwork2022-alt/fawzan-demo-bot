# whatsapp.py
# WhatsApp Webhook Handler
# Inapokea messages → AI inajibu → escalate ukihitaji

import os
import httpx
from fastapi import APIRouter, Request, HTTPException
from database import get_or_create_ticket, save_message, update_ticket
from ai_brain import get_ai_response
from notifier import notify_staff_whatsapp

router = APIRouter()

WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
WHATSAPP_PHONE_ID = os.environ.get("WHATSAPP_PHONE_ID", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "fawzan_demo_2026")
DASHBOARD_URL = os.environ.get("DASHBOARD_URL", "")


# ============================================================
# WEBHOOK VERIFICATION (Meta inaitaji mara ya kwanza)
# ============================================================

@router.get("/webhook/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    """Meta inatuma GET request kuthibitisha webhook URL"""
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("✅ WhatsApp webhook verified!")
        return int(challenge)

    raise HTTPException(status_code=403, detail="Verification failed")


# ============================================================
# RECEIVE MESSAGES (Customer anatuma message)
# ============================================================

@router.post("/webhook/whatsapp")
async def receive_whatsapp_message(request: Request):
    """Pokea message kutoka WhatsApp na ijibu"""
    try:
        data = await request.json()

        # Angalia kama ni message halisi
        entry = data.get("entry", [])
        if not entry:
            return {"status": "no_entry"}

        changes = entry[0].get("changes", [])
        if not changes:
            return {"status": "no_changes"}

        value = changes[0].get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return {"status": "no_messages"}

        # Pata message ya kwanza
        message = messages[0]
        msg_type = message.get("type", "")

        # Tumia text messages tu kwa sasa
        if msg_type != "text":
            return {"status": "non_text_ignored"}

        # Taarifa za customer
        from_number = message["from"]
        msg_text = message["text"]["body"]
        msg_id = message["id"]

        # Pata jina la customer
        contacts = value.get("contacts", [])
        customer_name = "Customer"
        if contacts:
            customer_name = contacts[0].get("profile", {}).get("name", "Customer")

        print(f"📨 WhatsApp from {customer_name} ({from_number}): {msg_text[:50]}...")

        # Pata au unda ticket
        ticket = await get_or_create_ticket(
            customer_id=from_number,
            customer_name=customer_name,
            channel="whatsapp",
            message=msg_text
        )

        if not ticket:
            return {"status": "ticket_error"}

        ticket_id = ticket["id"]

        # Hifadhi message ya customer
        await save_message(ticket_id, "customer", msg_text, "whatsapp")

        # Angalia kama AI mode imewashwa kwa ticket hii
        if not ticket.get("ai_mode", True):
            # Human mode - AI inakaa kimya
            print(f"👤 Human mode active for ticket {ticket_id[:8]} - AI silent")
            return {"status": "human_mode_active"}

        # Pata jibu kutoka AI
        ai_result = get_ai_response(msg_text)

        response_text = ai_result["response"]
        should_escalate = ai_result["escalate"]
        language = ai_result["language"]

        # Hifadhi jibu la AI
        await save_message(ticket_id, "ai", response_text, "whatsapp")

        # Tuma jibu kwa customer
        await send_whatsapp_message(from_number, response_text)

        # Ukihitaji escalation → notify staff
        if should_escalate:
            await update_ticket(ticket_id, {"needs_human": True})
            await notify_staff_whatsapp(
                customer_id=from_number,
                customer_name=customer_name,
                customer_message=msg_text,
                channel="whatsapp",
                ticket_id=ticket_id,
                dashboard_url=DASHBOARD_URL
            )
            print(f"🔴 Ticket {ticket_id[:8]} escalated to staff")
        else:
            print(f"🟢 Ticket {ticket_id[:8]} answered by AI")

        return {"status": "ok", "escalated": should_escalate}

    except Exception as e:
        print(f"❌ WhatsApp webhook error: {e}")
        return {"status": "error", "detail": str(e)}


# ============================================================
# SEND MESSAGE (Bot inamjibu customer)
# ============================================================

async def send_whatsapp_message(to_number: str, message: str) -> bool:
    """Tuma ujumbe kwa customer kupitia WhatsApp API"""
    if not WHATSAPP_TOKEN or not WHATSAPP_PHONE_ID:
        print(f"📤 [DEV MODE] Would send to {to_number}: {message[:80]}...")
        return True

    try:
        url = f"https://graph.facebook.com/v18.0/{WHATSAPP_PHONE_ID}/messages"
        headers = {
            "Authorization": f"Bearer {WHATSAPP_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": to_number,
            "type": "text",
            "text": {"body": message}
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=10)

            if response.status_code == 200:
                return True
            else:
                print(f"❌ Send failed: {response.status_code} - {response.text[:200]}")
                return False

    except Exception as e:
        print(f"❌ Send error: {e}")
        return False
