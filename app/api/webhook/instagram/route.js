// app/api/webhook/instagram/route.js
// Instagram Webhook Handler

import { NextResponse } from 'next/server'
import { getOrCreateTicket, saveMessage, updateTicket } from '@/lib/database.js'
import { getAIResponse } from '@/lib/ai_brain.js'
import { sendWhatsAppMessage, sendInstagramDM } from '@/lib/messenger.js'

const INSTAGRAM_TOKEN = process.env.INSTAGRAM_TOKEN || ''
const VERIFY_TOKEN = process.env.VERIFY_TOKEN || 'fawzan_demo_2026'
const STAFF_ALERT_NUMBER = process.env.STAFF_ALERT_NUMBER || '+265894996180'
const DASHBOARD_URL = process.env.DASHBOARD_URL || ''

// ============================================================
// GET — Webhook Verification
// ============================================================

export async function GET(request) {
  const { searchParams } = new URL(request.url)
  const mode = searchParams.get('hub.mode')
  const token = searchParams.get('hub.verify_token')
  const challenge = searchParams.get('hub.challenge')

  if (mode === 'subscribe' && token === VERIFY_TOKEN) {
    console.log('Instagram webhook verified!')
    return new NextResponse(challenge, { status: 200 })
  }

  return NextResponse.json({ error: 'Verification failed' }, { status: 403 })
}

// ============================================================
// POST — Receive Instagram DMs
// ============================================================

export async function POST(request) {
  try {
    const data = await request.json()

    const entry = data.entry || []
    if (!entry.length) return NextResponse.json({ status: 'no_entry' })

    for (const pageEntry of entry) {
      const messaging = pageEntry.messaging || []

      for (const event of messaging) {
        if (event.message?.is_echo) continue

        const senderId = event.sender?.id || ''
        const msgText = event.message?.text || ''

        if (!msgText || !senderId) continue

        console.log(`Instagram DM from ${senderId}: ${msgText.slice(0, 50)}...`)

        const customerName = await getInstagramUsername(senderId)

        const ticket = await getOrCreateTicket(`ig_${senderId}`, customerName, 'instagram', msgText)
        if (!ticket) continue

        const ticketId = ticket.id

        await saveMessage(ticketId, 'customer', msgText, 'instagram')

        if (!ticket.ai_mode) {
          console.log(`Human mode - AI silent for Instagram ticket ${ticketId.slice(0, 8)}`)
          continue
        }

        const aiResult = await getAIResponse(msgText)
        const { response: responseText, escalate: shouldEscalate } = aiResult

        await saveMessage(ticketId, 'ai', responseText, 'instagram')
        await sendInstagramDM(senderId, responseText)

        if (shouldEscalate) {
          await updateTicket(ticketId, { needs_human: true })
          await notifyStaff(`ig_${senderId}`, customerName, msgText, 'instagram', ticketId)
          console.log(`Instagram ticket ${ticketId.slice(0, 8)} escalated`)
        } else {
          console.log(`Instagram ticket ${ticketId.slice(0, 8)} answered by AI`)
        }
      }
    }

    return NextResponse.json({ status: 'ok' })

  } catch (err) {
    console.error('Instagram webhook error:', err)
    return NextResponse.json({ status: 'error', detail: String(err) })
  }
}

// ============================================================
// GET INSTAGRAM USERNAME
// ============================================================

async function getInstagramUsername(userId) {
  if (!INSTAGRAM_TOKEN) return 'Instagram User'

  try {
    const url = `https://graph.facebook.com/v20.0/${userId}?fields=name&access_token=${INSTAGRAM_TOKEN}`
    const res = await fetch(url)
    if (res.ok) {
      const json = await res.json()
      return json.name || 'Instagram User'
    }
  } catch {}

  return 'Instagram User'
}

// ============================================================
// NOTIFY STAFF
// ============================================================

async function notifyStaff(customerId, customerName, customerMessage, channel, ticketId) {
  const channelLabel = channel === 'whatsapp' ? 'WhatsApp' : 'Instagram'
  const alertMessage =
    `⚠️ *NEW UNRESOLVED QUERY* ⚠️\n\n` +
    `📋 *Ticket:* ${ticketId.slice(0, 8)}...\n` +
    `👤 *Customer:* ${customerName}\n` +
    `🆔 *ID:* ${customerId}\n` +
    `📸 ${channelLabel}\n\n` +
    `💬 *Their message:*\n` +
    `_${customerMessage}_\n\n` +
    `🤖 Bot could not answer this — *please reply within 1 hour*\n\n` +
    `📊 Dashboard: ${DASHBOARD_URL || 'Check your dashboard'}`

  await sendWhatsAppMessage(STAFF_ALERT_NUMBER, alertMessage)
}
