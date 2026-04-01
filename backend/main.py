# main.py
# FastAPI Server - Kiini cha mfumo wote
# Inaendesha webhooks + dashboard API + static files

import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from whatsapp import router as whatsapp_router
from instagram import router as instagram_router
from database import (
    get_all_tickets, get_ticket_by_id, get_ticket_messages,
    update_ticket, close_ticket, get_analytics, save_message
)
from whatsapp import send_whatsapp_message
from instagram import send_instagram_dm

# ============================================================
# APP SETUP
# ============================================================

app = FastAPI(
    title="Fawzan Automation Agency - Support Bot",
    description="AI-powered WhatsApp & Instagram support bot",
    version="1.0.0"
)

# CORS - ruhusu dashboard kufikia API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Webhooks
app.include_router(whatsapp_router)
app.include_router(instagram_router)

# Static files (dashboard)
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=os.path.join(frontend_path, "static")), name="static")


# ============================================================
# DASHBOARD ROUTES
# ============================================================

@app.get("/")
async def serve_dashboard():
    """Toa dashboard HTML"""
    dashboard_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    return {"message": "Fawzan Bot is running! Dashboard not found."}


@app.get("/health")
async def health_check():
    """Health check - Render.com inatumia hii"""
    return {"status": "healthy", "service": "Fawzan Automation Bot"}


# ============================================================
# API ENDPOINTS (Dashboard inatumia hizi)
# ============================================================

@app.get("/api/tickets")
async def api_get_tickets():
    """Pata tickets zote"""
    tickets = await get_all_tickets(limit=100)
    return {"tickets": tickets}


@app.get("/api/tickets/{ticket_id}")
async def api_get_ticket(ticket_id: str):
    """Pata ticket moja na mazungumzo yake"""
    ticket = await get_ticket_by_id(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    messages = await get_ticket_messages(ticket_id)
    return {"ticket": ticket, "messages": messages}


class ToggleAIModeRequest(BaseModel):
    ai_mode: bool

@app.post("/api/tickets/{ticket_id}/toggle-ai")
async def api_toggle_ai_mode(ticket_id: str, body: ToggleAIModeRequest):
    """Washa/Zima AI mode kwa ticket"""
    await update_ticket(ticket_id, {"ai_mode": body.ai_mode})
    status = "enabled" if body.ai_mode else "disabled"
    return {"success": True, "message": f"AI mode {status}"}


@app.post("/api/tickets/{ticket_id}/close")
async def api_close_ticket(ticket_id: str):
    """Funga ticket"""
    await close_ticket(ticket_id)
    return {"success": True, "message": "Ticket closed"}


class HumanReplyRequest(BaseModel):
    message: str

@app.post("/api/tickets/{ticket_id}/reply")
async def api_human_reply(ticket_id: str, body: HumanReplyRequest):
    """Staff anajibu customer moja kwa moja kutoka dashboard"""
    ticket = await get_ticket_by_id(ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    message = body.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    channel = ticket.get("channel", "whatsapp")
    customer_id = ticket.get("customer_id", "")

    # Tuma message
    success = False
    if channel == "whatsapp":
        success = await send_whatsapp_message(customer_id, message)
    elif channel == "instagram":
        # Instagram customer_id ina "ig_" prefix
        ig_id = customer_id.replace("ig_", "")
        success = await send_instagram_dm(ig_id, message)

    if success:
        # Hifadhi jibu la human
        await save_message(ticket_id, "human", message, channel)
        # Mark kama haihitaji human tena (baada ya kujibu)
        await update_ticket(ticket_id, {"needs_human": False})
        return {"success": True, "message": "Reply sent successfully"}

    raise HTTPException(status_code=500, detail="Failed to send message")


@app.get("/api/analytics")
async def api_get_analytics():
    """Data kwa analytics section ya dashboard"""
    analytics = await get_analytics()
    return analytics


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
async def startup_event():
    print("🚀 Fawzan Automation Bot started!")
    print(f"📊 Dashboard: http://localhost:8000")
    print(f"📱 WhatsApp webhook: /webhook/whatsapp")
    print(f"📸 Instagram webhook: /webhook/instagram")
    print(f"🔑 Verify token: {os.environ.get('VERIFY_TOKEN', 'fawzan_demo_2026')}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
