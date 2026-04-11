// app/api/webhook/whatsapp/route.js
// WhatsApp Webhook Handler

import { NextResponse } from 'next/server'
import { getOrCreateTicket, saveMessage, updateTicket } from '@/lib/database.js'
import { getAIResponse } from '@/lib/ai_brain.js'
import { sendWhatsAppMessage } from '@/lib/messenger.js'

const VERIFY_TOKEN = process.env.VERIFY_TOKEN || 'fawzan_demo_2026'
const STAFF_ALERT_NUMBER = process.env.STAFF_ALERT_NUMBER || '+265894996180'
const DASHBOARD_URL = process.env.DASHBOARD_URL || ''

// ============================================================
// GET — Webhook Verification (Meta inatuma mara ya kwanza)
// ============================================================

export async function GET(request) {
  const { searchParams } = new URL(request.url)
  const mode = searchParams.get('hub.mode')
  const token = searchParams.get('hub.verify_token')
  const challenge = searchParams.get('hub.challenge')

  if (mode === 'subscribe' && token === VERIFY_TOKEN) {
    console.log('WhatsApp webhook verified!')
    return new NextResponse(challenge, { status: 200 })
  }

  return NextResponse.json({ error: 'Verification failed' }, { status: 403 })
}

// ============================================================
// POST — Receive Messages
// ============================================================

export async function POST(request) {
  try {
    const data = await request.json()

    const entry = data.entry || []
    if (!entry.length) return NextResponse.json({ status: 'no_entry' })

    const changes = entry[0].changes || []
    if (!changes.length) return NextResponse.json({ status: 'no_changes' })

    const value = changes[0].value || {}
    const messages = value.messages || []

    if (!messages.length) return NextResponse.json({ status: 'no_messages' })

    const message = messages[0]
    if (message.type !== 'text') return NextResponse.json({ status: 'non_text_ignored' })

    const fromNumber = message.from
    const msgText = message.text.body

    const contacts = value.contacts || []
    const customerName = contacts[0]?.profile?.name || 'Customer'

    console.log(`WhatsApp from ${customerName} (${fromNumber}): ${msgText.slice(0, 50)}...`)

    const ticket = await getOrCreateTicket(fromNumber, customerName, 'whatsapp', msgText)
    if (!ticket) return NextResponse.json({ status: 'ticket_error' })

    const ticketId = ticket.id

    await saveMessage(ticketId, 'customer', msgText, 'whatsapp')

    if (!ticket.ai_mode) {
      console.log(`Human mode active for ticket ${ticketId.slice(0, 8)} - AI silent`)
      return NextResponse.json({ status: 'human_mode_active' })
    }

    const aiResult = await getAIResponse(msgText)
    const { response: responseText, escalate: shouldEscalate, language } = aiResult

    await saveMessage(ticketId, 'ai', responseText, 'whatsapp')
    await sendWhatsAppMessage(fromNumber, responseText)

    if (shouldEscalate) {
      await updateTicket(ticketId, { needs_human: true })
      await notifyStaff(fromNumber, customerName, msgText, 'whatsapp', ticketId)
      console.log(`Ticket ${ticketId.slice(0, 8)} escalated to staff`)
    } else {
      console.log(`Ticket ${ticketId.slice(0, 8)} answered by AI`)
    }

    return NextResponse.json({ status: 'ok', escalated: shouldEscalate })

  } catch (err) {
    console.error('WhatsApp webhook error:', err)
    return NextResponse.json({ status: 'error', detail: err?.message || JSON.stringify(err) || String(err) })
  }
}

// sendWhatsAppMessage is imported from lib/messenger.js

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
    `📱 ${channelLabel}\n\n` +
    `💬 *Their message:*\n` +
    `_${customerMessage}_\n\n` +
    `🤖 Bot could not answer this — *please reply within 1 hour*\n\n` +
    `📊 Dashboard: ${DASHBOARD_URL || 'Check your dashboard'}`

  await sendWhatsAppMessage(STAFF_ALERT_NUMBER, alertMessage)
}
