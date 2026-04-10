// lib/messenger.js
// Shared send functions for WhatsApp and Instagram

const WHATSAPP_TOKEN = process.env.WHATSAPP_TOKEN || ''
const WHATSAPP_PHONE_ID = process.env.WHATSAPP_PHONE_ID || ''
const INSTAGRAM_TOKEN = process.env.INSTAGRAM_TOKEN || ''

export async function sendWhatsAppMessage(toNumber, message) {
  if (!WHATSAPP_TOKEN || !WHATSAPP_PHONE_ID) {
    console.log(`[DEV MODE] Would send WhatsApp to ${toNumber}: ${message.slice(0, 80)}...`)
    return true
  }

  try {
    const url = `https://graph.facebook.com/v20.0/${WHATSAPP_PHONE_ID}/messages`
    const res = await fetch(url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${WHATSAPP_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        messaging_product: 'whatsapp',
        to: toNumber,
        type: 'text',
        text: { body: message }
      })
    })

    if (res.ok) return true
    console.error('WhatsApp send failed:', res.status, await res.text())
    return false
  } catch (err) {
    console.error('WhatsApp send error:', err)
    return false
  }
}

export async function sendInstagramDM(recipientId, message) {
  if (!INSTAGRAM_TOKEN) {
    console.log(`[DEV MODE] Would send Instagram DM to ${recipientId}: ${message.slice(0, 80)}...`)
    return true
  }

  try {
    const url = 'https://graph.facebook.com/v20.0/me/messages'
    const res = await fetch(url, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${INSTAGRAM_TOKEN}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        recipient: { id: recipientId },
        message: { text: message },
        messaging_type: 'RESPONSE'
      })
    })

    if (res.ok) return true
    console.error('Instagram send failed:', res.status, await res.text())
    return false
  } catch (err) {
    console.error('Instagram send error:', err)
    return false
  }
}
