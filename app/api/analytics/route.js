// app/api/analytics/route.js
// GET /api/analytics — Dashboard analytics data

import { NextResponse } from 'next/server'
import { getAnalytics } from '@/lib/database.js'

export async function GET() {
  const analytics = await getAnalytics()
  return NextResponse.json(analytics)
}
