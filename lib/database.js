// database.js
// Supabase Database Connection + Table Operations

import { createClient } from '@supabase/supabase-js'

const SUPABASE_URL = process.env.SUPABASE_URL || ''
const SUPABASE_KEY = process.env.SUPABASE_ANON_KEY || ''

let _client = null

function getDb() {
  if (!_client) {
    _client = createClient(SUPABASE_URL, SUPABASE_KEY)
  }
  return _client
}

// ============================================================
// TICKET OPERATIONS
// ============================================================

export async function createTicket(customerId, customerName, channel, firstMessage, language = 'english') {
  const db = getDb()
  const now = new Date().toISOString()
  const ticket = {
    customer_id: customerId,
    customer_name: customerName,
    channel,
    status: 'open',
    ai_mode: true,
    language,
    first_message: firstMessage,
    created_at: now,
    updated_at: now,
    needs_human: false,
    resolved_at: null
  }
  const { data, error } = await db.from('tickets').insert(ticket).select()
  if (error) throw new Error(`Supabase insert error: ${error.message || JSON.stringify(error)}`)
  return data[0]
}

export async function getOrCreateTicket(customerId, customerName, channel, message, language = 'english') {
  const db = getDb()

  const { data } = await db
    .from('tickets')
    .select('*')
    .eq('customer_id', customerId)
    .eq('status', 'open')
    .order('created_at', { ascending: false })
    .limit(1)

  if (data && data.length > 0) return data[0]

  return createTicket(customerId, customerName, channel, message, language)
}

export async function updateTicket(ticketId, updates) {
  const db = getDb()
  updates.updated_at = new Date().toISOString()
  const { error } = await db.from('tickets').update(updates).eq('id', ticketId)
  if (error) throw error
}

export async function closeTicket(ticketId) {
  await updateTicket(ticketId, {
    status: 'resolved',
    resolved_at: new Date().toISOString()
  })
}

export async function getAllTickets(limit = 50) {
  const db = getDb()
  const { data } = await db
    .from('tickets')
    .select('*')
    .order('updated_at', { ascending: false })
    .limit(limit)
  return data || []
}

export async function getTicketById(ticketId) {
  const db = getDb()
  const { data } = await db.from('tickets').select('*').eq('id', ticketId).single()
  return data
}

// ============================================================
// MESSAGE OPERATIONS
// ============================================================

export async function saveMessage(ticketId, sender, content, channel = 'whatsapp') {
  const db = getDb()
  const message = {
    ticket_id: ticketId,
    sender,
    content,
    channel,
    created_at: new Date().toISOString()
  }
  const { data, error } = await db.from('messages').insert(message).select()
  if (error) throw error

  await updateTicket(ticketId, {})
  return data[0]
}

export async function getTicketMessages(ticketId, limit = 20) {
  const db = getDb()
  const { data } = await db
    .from('messages')
    .select('*')
    .eq('ticket_id', ticketId)
    .order('created_at', { ascending: true })
    .limit(limit)
  return data || []
}

// ============================================================
// ANALYTICS
// ============================================================

export async function getAnalytics() {
  const db = getDb()

  const [total, open, resolved, needsHuman, whatsapp, instagram] = await Promise.all([
    db.from('tickets').select('id', { count: 'exact', head: true }),
    db.from('tickets').select('id', { count: 'exact', head: true }).eq('status', 'open'),
    db.from('tickets').select('id', { count: 'exact', head: true }).eq('status', 'resolved'),
    db.from('tickets').select('id', { count: 'exact', head: true }).eq('needs_human', true).eq('status', 'open'),
    db.from('tickets').select('id', { count: 'exact', head: true }).eq('channel', 'whatsapp'),
    db.from('tickets').select('id', { count: 'exact', head: true }).eq('channel', 'instagram'),
  ])

  return {
    total_tickets: total.count || 0,
    open_tickets: open.count || 0,
    resolved_tickets: resolved.count || 0,
    needs_human: needsHuman.count || 0,
    whatsapp_tickets: whatsapp.count || 0,
    instagram_tickets: instagram.count || 0,
  }
}
