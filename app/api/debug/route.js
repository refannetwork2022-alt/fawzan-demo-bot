import { NextResponse } from 'next/server'
import { createClient } from '@supabase/supabase-js'

export async function GET() {
  const url = process.env.SUPABASE_URL || 'NOT SET'
  const key = process.env.SUPABASE_ANON_KEY ? 'SET' : 'NOT SET'
  const gemini = process.env.GEMINI_API_KEY ? 'SET' : 'NOT SET'
  const waToken = process.env.WHATSAPP_TOKEN ? 'SET' : 'NOT SET'

  let insertResult = 'not tested'
  try {
    const db = createClient(process.env.SUPABASE_URL || '', process.env.SUPABASE_ANON_KEY || '')
    const { data, error } = await db.from('tickets').insert({
      customer_id: 'debug_test_delete_me',
      customer_name: 'Debug Test',
      channel: 'whatsapp',
      status: 'open',
      ai_mode: true,
      language: 'english',
      first_message: 'debug test',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      needs_human: false,
      resolved_at: null
    }).select()

    if (error) {
      insertResult = `ERROR: ${error.message} (code: ${error.code}, details: ${error.details})`
    } else {
      await db.from('tickets').delete().eq('customer_id', 'debug_test_delete_me')
      insertResult = 'SUCCESS - insert works!'
    }
  } catch (e) {
    insertResult = `EXCEPTION: ${e.message}`
  }

  return NextResponse.json({
    env: { supabase_url: url, supabase_key: key, gemini_key: gemini, whatsapp_token: waToken },
    insert_test: insertResult
  })
}
