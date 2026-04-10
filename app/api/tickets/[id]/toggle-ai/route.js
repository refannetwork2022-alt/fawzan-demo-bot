// app/api/tickets/[id]/toggle-ai/route.js
// POST /api/tickets/[id]/toggle-ai

import { NextResponse } from 'next/server'
import { updateTicket } from '@/lib/database.js'

export async function POST(request, { params }) {
  const body = await request.json()
  await updateTicket(params.id, { ai_mode: body.ai_mode })
  const status = body.ai_mode ? 'enabled' : 'disabled'
  return NextResponse.json({ success: true, message: `AI mode ${status}` })
}
