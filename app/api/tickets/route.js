// app/api/tickets/route.js
// GET /api/tickets — Pata tickets zote

import { NextResponse } from 'next/server'
import { getAllTickets } from '@/lib/database.js'

export async function GET() {
  const tickets = await getAllTickets(100)
  return NextResponse.json({ tickets })
}
