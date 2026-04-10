// app/api/tickets/[id]/route.js
// GET /api/tickets/[id] — Pata ticket moja na messages zake

import { NextResponse } from 'next/server'
import { getTicketById, getTicketMessages } from '@/lib/database.js'

export async function GET(request, { params }) {
  const ticket = await getTicketById(params.id)
  if (!ticket) return NextResponse.json({ error: 'Ticket not found' }, { status: 404 })

  const messages = await getTicketMessages(params.id)
  return NextResponse.json({ ticket, messages })
}
