# instagram.py
# Instagram Webhook Handler
# Same logic as WhatsApp - inapokea DMs na kujibu

import os
import httpx
from fastapi import APIRouter, Request, HTTPException
from database import get_or_create_ticket, save_message, update_ticket
from ai_brain import get_ai_response
from notifier import notify_staff_whatsapp

router = APIRouter()

INSTAGRAM_TOKEN = os.environ.get("INSTAGRAM_TOKEN", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "fawzan_demo_2026")
DASHBOARD_URL = os.environ.get("DASHBOARD_URL", "")


# ============================================================
# WEBHOOK VERIFICATION
# ============================================================

@router.get("/webhook/instagram")
async def verify_instagram_webhook(request: Request):
    """Meta inatuma GET request kuthibitisha webhook"""
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("✅ Instagram webhook verified!")
        return int(challenge)

    raise HTTPException(status_code=403, detail="Verification failed")


# ============================================================
# RECEIVE INSTAGRAM DMs
# ============================================================

@router.post("/webhook/instagram")
async def receive_instagram_dm(request: Request):
    """Pokea DM kutoka Instagram na ijibu"""
    try:
        data = await request.json()

        # Instagram message structure
        entry = data.get("entry", [])
        if not entry:
            return {"status": "no_entry"}

        for page_entry in entry:
            messaging = page_entry.get("messaging", [])

            for event in messaging:
                # Skip echo messages (messages bot yenyewe ilituma)
                if event.get("message", {}).get("is_echo"):
                    continue

                sender_id = event.get("sender", {}).get("id", "")
                message_data = event.get("message", {})
                msg_text = message_data.get("text", "")

                if not msg_text or not sender_id:
                    continue

                print(f"📸 Instagram DM from {sender_id}: {msg_text[:50]}...")

                # Pata jina la customer (Instagram API)
                customer_name = await get_instagram_username(sender_id)

                # Pata au unda ticket
                ticket = await get_or_create_ticket(
                    customer_id=f"ig_{sender_id}",
                    customer_name=customer_name,
                    channel="instagram",
                    message=msg_text
                )

                if not ticket:
                    continue

                ticket_id = ticket["id"]

                # Hifadhi message
                await save_message(ticket_id, "customer", msg_text, "instagram")

                # Angalia human mode
                if not ticket.get("ai_mode", True):
                    print(f"👤 Human mode - AI silent for Instagram ticket {ticket_id[:8]}")
                    continue

                # AI response
                ai_result = get_ai_response(msg_text)
                response_text = ai_result["response"]
                should_escalate = ai_result["escalate"]

                # Hifadhi jibu la AI
                await save_message(ticket_id, "ai", response_text, "instagram")

                # Tuma jibu kwa customer
                await send_instagram_dm(sender_id, response_text)

                # Escalation
                if should_escalate:
                    await update_ticket(ticket_id, {"needs_human": True})
                    await notify_staff_whatsapp(
                        customer_id=f"ig_{sender_id}",
                        customer_name=customer_name,
                        customer_message=msg_text,
                        channel="instagram",
                        ticket_id=ticket_id,
                        dashboard_url=DASHBOARD_URL
                    )
                    print(f"🔴 Instagram ticket {ticket_id[:8]} escalated")
                else:
                    print(f"🟢 Instagram ticket {ticket_id[:8]} answered by AI")

        return {"status": "ok"}

    except Exception as e:
        print(f"❌ Instagram webhook error: {e}")
        return {"status": "error", "detail": str(e)}


# ============================================================
# SEND INSTAGRAM DM
# ============================================================

async def send_instagram_dm(recipient_id: str, message: str) -> bool:
    """Tuma DM kwa customer kupitia Instagram API"""
    if not INSTAGRAM_TOKEN:
        print(f"📤 [DEV MODE] Would send Instagram DM to {recipient_id}: {message[:80]}...")
        return True

    try:
        url = "https://graph.facebook.com/v18.0/me/messages"
        headers = {
            "Authorization": f"Bearer {INSTAGRAM_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": message},
            "messaging_type": "RESPONSE"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers, timeout=10)

            if response.status_code == 200:
                return True
            else:
                print(f"❌ Instagram send failed: {response.status_code} - {response.text[:200]}")
                return False

    except Exception as e:
        print(f"❌ Instagram send error: {e}")
        return False


async def get_instagram_username(user_id: str) -> str:
    """Pata jina la Instagram user (optional)"""
    if not INSTAGRAM_TOKEN:
        return f"Instagram User"

    try:
        url = f"https://graph.facebook.com/v18.0/{user_id}"
        params = {
            "fields": "name",
            "access_token": INSTAGRAM_TOKEN
        }
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params, timeout=5)
            if response.status_code == 200:
                return response.json().get("name", "Instagram User")
    except:
        pass

    return "Instagram User"
