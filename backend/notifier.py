# notifier.py
# Staff Notification System
# Ukipata swali ambalo AI haijui → notify staff kwenye WhatsApp

import os
import httpx

# Nambari ya staff kupokea alerts (Fawzan's number)
STAFF_WHATSAPP = os.environ.get("STAFF_ALERT_NUMBER", "+265894996180")

# WhatsApp API credentials (same as bot)
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
WHATSAPP_PHONE_ID = os.environ.get("WHATSAPP_PHONE_ID", "")


async def notify_staff_whatsapp(
    customer_id: str,
    customer_name: str,
    customer_message: str,
    channel: str,
    ticket_id: str,
    dashboard_url: str = ""
) -> bool:
    """
    Tuma alert kwa staff kwenye WhatsApp wakati AI haijui jibu.
    Returns True ukifanikiwa, False ukishindwa.
    """
    channel_emoji = "📱 WhatsApp" if channel == "whatsapp" else "📸 Instagram"

    alert_message = (
        f"⚠️ *NEW UNRESOLVED QUERY* ⚠️\n\n"
        f"📋 *Ticket:* {ticket_id[:8]}...\n"
        f"👤 *Customer:* {customer_name}\n"
        f"🆔 *ID:* {customer_id}\n"
        f"{channel_emoji}\n\n"
        f"💬 *Their message:*\n"
        f"_{customer_message}_\n\n"
        f"🤖 Bot could not answer this — *please reply within 1 hour*\n\n"
        f"📊 Dashboard: {dashboard_url or 'Check your dashboard'}"
    )

    if not WHATSAPP_TOKEN or not WHATSAPP_PHONE_ID:
        # Development mode - print tu
        print(f"\n{'='*50}")
        print("STAFF ALERT (WhatsApp not configured yet):")
        print(alert_message)
        print(f"{'='*50}\n")
        return True

    try:
        url = f"https://graph.facebook.com/v18.0/{WHATSAPP_PHONE_ID}/messages"
        headers = {
            "Authorization": f"Bearer {WHATSAPP_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "to": STAFF_WHATSAPP,
            "type": "text",
            "text": {"body": alert_message}
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, headers=headers)
            if response.status_code == 200:
                print(f"✅ Staff notified on WhatsApp about ticket {ticket_id[:8]}")
                return True
            else:
                print(f"❌ WhatsApp notification failed: {response.text}")
                return False

    except Exception as e:
        print(f"❌ Notification error: {e}")
        return False


async def notify_staff_email_fallback(
    customer_message: str,
    ticket_id: str
):
    """
    Backup: Print alert kwenye logs ukishindwa kutuma WhatsApp.
    (Unaweza kuongeza email baadaye kama unataka)
    """
    print(f"\n🚨 ESCALATION ALERT - Ticket {ticket_id[:8]}")
    print(f"Customer asked: {customer_message}")
    print(f"Action needed: Reply within 1 hour\n")
