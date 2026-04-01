# database.py
# Supabase Database Connection + Table Operations

import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

# Supabase connection
SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
SUPABASE_KEY = os.environ.get("SUPABASE_ANON_KEY", "")

_client: Client = None

def get_db() -> Client:
    global _client
    if _client is None:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


# ============================================================
# TICKET OPERATIONS
# ============================================================

async def create_ticket(
    customer_id: str,
    customer_name: str,
    channel: str,          # "whatsapp" au "instagram"
    first_message: str,
    language: str = "english"
) -> dict:
    """Unda ticket mpya ukipata message ya kwanza"""
    db = get_db()
    ticket = {
        "customer_id": customer_id,
        "customer_name": customer_name,
        "channel": channel,
        "status": "open",
        "ai_mode": True,           # AI inajibu kwa default
        "language": language,
        "first_message": first_message,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "needs_human": False,      # True = nyekundu kwenye dashboard
        "resolved_at": None
    }
    result = db.table("tickets").insert(ticket).execute()
    return result.data[0] if result.data else None


async def get_or_create_ticket(
    customer_id: str,
    customer_name: str,
    channel: str,
    message: str,
    language: str = "english"
) -> dict:
    """Pata ticket iliyopo au unda mpya"""
    db = get_db()

    # Tafuta ticket iliyo wazi kwa customer huyu
    result = db.table("tickets")\
        .select("*")\
        .eq("customer_id", customer_id)\
        .eq("status", "open")\
        .order("created_at", desc=True)\
        .limit(1)\
        .execute()

    if result.data:
        return result.data[0]

    # Unda ticket mpya
    return await create_ticket(customer_id, customer_name, channel, message, language)


async def update_ticket(ticket_id: str, updates: dict):
    """Update ticket (status, ai_mode, needs_human, n.k.)"""
    db = get_db()
    updates["updated_at"] = datetime.utcnow().isoformat()
    db.table("tickets").update(updates).eq("id", ticket_id).execute()


async def close_ticket(ticket_id: str):
    """Funga ticket"""
    await update_ticket(ticket_id, {
        "status": "resolved",
        "resolved_at": datetime.utcnow().isoformat()
    })


async def get_all_tickets(limit: int = 50) -> list:
    """Pata tickets zote kwa dashboard"""
    db = get_db()
    result = db.table("tickets")\
        .select("*")\
        .order("updated_at", desc=True)\
        .limit(limit)\
        .execute()
    return result.data or []


async def get_ticket_by_id(ticket_id: str) -> dict:
    db = get_db()
    result = db.table("tickets").select("*").eq("id", ticket_id).single().execute()
    return result.data


# ============================================================
# MESSAGE OPERATIONS
# ============================================================

async def save_message(
    ticket_id: str,
    sender: str,           # "customer", "ai", "human"
    content: str,
    channel: str = "whatsapp"
) -> dict:
    """Hifadhi ujumbe kwenye database"""
    db = get_db()
    message = {
        "ticket_id": ticket_id,
        "sender": sender,
        "content": content,
        "channel": channel,
        "created_at": datetime.utcnow().isoformat()
    }
    result = db.table("messages").insert(message).execute()

    # Update ticket updated_at
    await update_ticket(ticket_id, {})

    return result.data[0] if result.data else None


async def get_ticket_messages(ticket_id: str, limit: int = 20) -> list:
    """Pata mazungumzo ya ticket"""
    db = get_db()
    result = db.table("messages")\
        .select("*")\
        .eq("ticket_id", ticket_id)\
        .order("created_at", asc=True)\
        .limit(limit)\
        .execute()
    return result.data or []


# ============================================================
# ANALYTICS
# ============================================================

async def get_analytics() -> dict:
    """Data kwa dashboard analytics"""
    db = get_db()

    # Jumla ya tickets
    total = db.table("tickets").select("id", count="exact").execute()
    open_tickets = db.table("tickets").select("id", count="exact").eq("status", "open").execute()
    resolved = db.table("tickets").select("id", count="exact").eq("status", "resolved").execute()
    needs_human = db.table("tickets").select("id", count="exact").eq("needs_human", True).eq("status", "open").execute()

    # Chanzo cha tickets
    whatsapp = db.table("tickets").select("id", count="exact").eq("channel", "whatsapp").execute()
    instagram = db.table("tickets").select("id", count="exact").eq("channel", "instagram").execute()

    return {
        "total_tickets": total.count or 0,
        "open_tickets": open_tickets.count or 0,
        "resolved_tickets": resolved.count or 0,
        "needs_human": needs_human.count or 0,
        "whatsapp_tickets": whatsapp.count or 0,
        "instagram_tickets": instagram.count or 0,
    }


# ============================================================
# SQL YA KUUNDA TABLES (Run mara moja kwenye Supabase SQL Editor)
# ============================================================

CREATE_TABLES_SQL = """
-- Tickets table
CREATE TABLE IF NOT EXISTS tickets (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id TEXT NOT NULL,
    customer_name TEXT DEFAULT 'Unknown',
    channel TEXT NOT NULL CHECK (channel IN ('whatsapp', 'instagram')),
    status TEXT DEFAULT 'open' CHECK (status IN ('open', 'resolved')),
    ai_mode BOOLEAN DEFAULT TRUE,
    language TEXT DEFAULT 'english',
    first_message TEXT,
    needs_human BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

-- Messages table
CREATE TABLE IF NOT EXISTS messages (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
    sender TEXT NOT NULL CHECK (sender IN ('customer', 'ai', 'human')),
    content TEXT NOT NULL,
    channel TEXT DEFAULT 'whatsapp',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes kwa speed
CREATE INDEX IF NOT EXISTS idx_tickets_customer_id ON tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_messages_ticket_id ON messages(ticket_id);
"""
