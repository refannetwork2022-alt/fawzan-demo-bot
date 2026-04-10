// app/api/tickets/[id]/close/route.js
// POST /api/tickets/[id]/close

import { NextResponse } from 'next/server'
import { closeTicket } from '@/lib/database.js'

export async function POST(request, { params }) {
  await closeTicket(params.id)
  return NextResponse.json({ success: true, message: 'Ticket closed' })
}
