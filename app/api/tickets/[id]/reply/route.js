// app/api/tickets/[id]/reply/route.js
// POST /api/tickets/[id]/reply — Staff anajibu customer kutoka dashboard

import { NextResponse } from 'next/server'
import { getTicketById, saveMessage, updateTicket } from '@/lib/database.js'
import { sendWhatsAppMessage, sendInstagramDM } from '@/lib/messenger.js'

export async function POST(request, { params }) {
  const ticket = await getTicketById(params.id)
  if (!ticket) return NextResponse.json({ error: 'Ticket not found' }, { status: 404 })

  const body = await request.json()
  const message = body.message?.trim()
  if (!message) return NextResponse.json({ error: 'Message cannot be empty' }, { status: 400 })

  const channel = ticket.channel
  const customerId = ticket.customer_id

  let success = false
  if (channel === 'whatsapp') {
    success = await sendWhatsAppMessage(customerId, message)
  } else if (channel === 'instagram') {
    const igId = customerId.replace('ig_', '')
    success = await sendInstagramDM(igId, message)
  }

  if (success) {
    await saveMessage(params.id, 'human', message, channel)
    await updateTicket(params.id, { needs_human: false })
    return NextResponse.json({ success: true, message: 'Reply sent successfully' })
  }

  return NextResponse.json({ error: 'Failed to send message' }, { status: 500 })
}
