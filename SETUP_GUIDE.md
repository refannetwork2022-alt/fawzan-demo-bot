# SETUP GUIDE - Fawzan Automation Bot
## Hatua kwa Hatua (Step by Step)

---

## HATUA 1: Pata API Keys (Masaa 1-2)

### A. Gemini FREE API Key
1. Nenda: https://aistudio.google.com
2. Sign in na Google account yako
3. Bofya "Get API Key" → "Create API key"
4. Copy key → itahifadhi kwenye .env

### B. Supabase Database (FREE)
1. Nenda: https://supabase.com → Sign Up
2. New Project → jina: "fawzan-demo-bot"
3. Subiri dakika 2 kuunda
4. Settings → API → copy URL na anon key
5. Nenda SQL Editor → paste hii na run:

```sql
CREATE TABLE IF NOT EXISTS tickets (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_id TEXT NOT NULL,
    customer_name TEXT DEFAULT 'Unknown',
    channel TEXT NOT NULL,
    status TEXT DEFAULT 'open',
    ai_mode BOOLEAN DEFAULT TRUE,
    language TEXT DEFAULT 'english',
    first_message TEXT,
    needs_human BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS messages (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    ticket_id UUID REFERENCES tickets(id) ON DELETE CASCADE,
    sender TEXT NOT NULL,
    content TEXT NOT NULL,
    channel TEXT DEFAULT 'whatsapp',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tickets_customer_id ON tickets(customer_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_messages_ticket_id ON messages(ticket_id);
```

### C. Meta Developer Account (WhatsApp + Instagram)
1. Nenda: https://developers.facebook.com
2. Log in na Facebook account yako
3. My Apps → Create App → Business
4. App Name: "Fawzan Automation Demo"
5. Add Product: WhatsApp → Set Up
   - Phone Number ID: copy
   - Generate Access Token: copy
6. Add Product: Instagram → Set Up
   - Connect Instagram Business account
   - Get Page Access Token: copy

---

## HATUA 2: Configure .env File

```bash
# Copy .env.example kuwa .env
cp .env.example .env
```

Fungua .env na weka keys zako zote.

**Muhimu: Weka Google Calendar booking link yako kwenye knowledge_base.py**
```python
"booking_link": "https://calendar.google.com/calendar/appointments/YOUR_LINK",
```

---

## HATUA 3: Deploy kwa Render.com (FREE)

1. Unda GitHub account (kama huna): https://github.com
2. Unda repository mpya: "fawzan-demo-bot"
3. Upload files zote (au tumia git)
4. Nenda: https://render.com → Sign Up na GitHub
5. New → Web Service → Connect GitHub repo
6. Settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
7. Environment Variables: Weka keys zako zote
8. Deploy! (dakika 3-5)
9. Pata URL: `https://fawzan-demo-bot.onrender.com`

---

## HATUA 4: Unganisha Webhook na Meta

### WhatsApp:
1. Meta Developer → WhatsApp → Configuration
2. Webhook URL: `https://fawzan-demo-bot.onrender.com/webhook/whatsapp`
3. Verify Token: `fawzan_demo_2026`
4. Bofya "Verify and Save" ✅
5. Subscribe kwa: messages

### Instagram:
1. Meta Developer → Instagram → Webhooks
2. Webhook URL: `https://fawzan-demo-bot.onrender.com/webhook/instagram`
3. Verify Token: `fawzan_demo_2026`
4. Bofya "Verify and Save" ✅
5. Subscribe kwa: messages, messaging_postbacks

---

## HATUA 5: Test!

1. Tuma WhatsApp kwa test number yako: "What is your pricing?"
2. Subiri sekunde 10 → AI inajibu kwa Kiingereza
3. Tuma kwa Kiarabu: "ما هي أسعاركم؟"
4. Subiri → AI inajibu kwa Kiarabu ✅
5. Tuma swali lisilojulikana: "Can you do my taxes?"
6. Bot inasema "Team notified" + wewe unapata WhatsApp alert ✅
7. Fungua dashboard: `https://fawzan-demo-bot.onrender.com`
8. Angalia tickets, toggle AI mode, jibu mwenyewe ✅

---

## Tatizo Lolote?
- WhatsApp token expired → Unda permanent token (System User kwenye business.facebook.com)
- Supabase error → Angalia SQL ilifanyika vizuri
- Gemini error → Angalia API key iko sawa kwenye .env
