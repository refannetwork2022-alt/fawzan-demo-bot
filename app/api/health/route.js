// app/api/health/route.js
// GET /api/health — Health check

import { NextResponse } from 'next/server'

export async function GET() {
  return NextResponse.json({ status: 'healthy', service: 'Fawzan Automation Bot (Next.js)' })
}
