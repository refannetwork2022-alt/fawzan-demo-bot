// ai_brain.js
// Groq AI Brain - Smart Escalation System

import Groq from 'groq-sdk'
import { AGENCY_INFO } from './knowledge_base.js'

const groq = new Groq({ apiKey: process.env.GROQ_API_KEY || '' })
const MODEL_NAME = process.env.GROQ_MODEL || 'llama-3.3-70b-versatile'

// ============================================================
// KNOWLEDGE CONTEXT BUILDER
// ============================================================

function buildKnowledgeContext() {
  const info = AGENCY_INFO
  let packagesText = ''
  for (const [key, pkg] of Object.entries(info.packages)) {
    packagesText += `
  ${pkg.name} Package:
  - Setup: $${pkg.setup} USD (≈ AED ${info.aed_equivalent[String(pkg.setup)]})
  - Monthly: $${pkg.monthly} USD (≈ AED ${info.aed_equivalent[String(pkg.monthly)]}/month)
  - Includes (EN): ${pkg.includes.en.join(', ')}
  - Includes (AR): ${pkg.includes.ar.join(', ')}
  - Best for (EN): ${pkg.best_for.en}
  - Best for (AR): ${pkg.best_for.ar}
`
  }

  let faqsText = ''
  for (const [key, faq] of Object.entries(info.faqs)) {
    faqsText += `
  Q (EN): ${faq.q.en}
  A (EN): ${faq.a.en}
  Q (AR): ${faq.q.ar}
  A (AR): ${faq.a.ar}
`
  }

  return `
AGENCY: ${info.name}
TAGLINE (EN): ${info.tagline}
EMAIL: ${info.email}
WHATSAPP: ${info.whatsapp}
INSTAGRAM: ${info.instagram}
BOOKING LINK: ${info.booking_link}
HOURS: ${info.hours}

WHAT WE DO (EN): ${info.what_we_do.en}
WHAT WE DO (AR): ${info.what_we_do.ar}

PROBLEM WE SOLVE (EN): ${info.problem_we_solve.en}
PROBLEM WE SOLVE (AR): ${info.problem_we_solve.ar}

RESULTS (EN): ${info.results.en.join(', ')}
RESULTS (AR): ${info.results.ar.join(', ')}

PACKAGES:
${packagesText}

GUARANTEE (EN): ${info.guarantee.en}
GUARANTEE (AR): ${info.guarantee.ar}

PAYMENT (EN): ${info.payment.setup_terms.en} | ${info.payment.monthly_terms.en}
PAYMENT (AR): ${info.payment.setup_terms.ar} | ${info.payment.monthly_terms.ar}

CONTRACT (EN): ${info.payment.contract.en}
CONTRACT (AR): ${info.payment.contract.ar}

PROCESS (EN): ${info.process.en.join(' → ')}
PROCESS (AR): ${info.process.ar.join(' → ')}

FREQUENTLY ASKED QUESTIONS:
${faqsText}
`
}

const KNOWLEDGE_CONTEXT = buildKnowledgeContext()

// ============================================================
// SYSTEM PROMPT
// ============================================================

function getSystemPrompt() {
  return `You are the AI assistant for Fawzan Automation Agency.

CRITICAL RULES:
1. Answer ONLY using the information provided in the KNOWLEDGE BASE below
2. If the question cannot be answered from the knowledge base, respond with exactly: ESCALATE
3. Always respond in the SAME LANGUAGE the customer used (Arabic → Arabic, English → English)
4. Keep responses SHORT and friendly (under 120 words)
5. Always end responses with a call to action when relevant
6. For booking/pricing questions, always mention the booking link

KNOWLEDGE BASE:
${KNOWLEDGE_CONTEXT}

RESPONSE GUIDELINES:
- Arabic customers: Use formal but warm Arabic (أنت/حضرتك)
- English customers: Use professional but friendly English
- Mixed language: Match the dominant language
- Never make up prices, features, or guarantees not in the knowledge base
- For "I want to start" or booking intent → share booking link immediately

ESCALATE if:
- Question is about something not in the knowledge base
- Customer has a complaint requiring human judgment
- Technical question about their specific setup
- Negotiation on price beyond what's documented
- Any question you are not 100% sure about`
}

// ============================================================
// LANGUAGE DETECTION
// ============================================================

export function detectLanguage(text) {
  const arabicChars = Array.from(text).filter(c => c >= '\u0600' && c <= '\u06FF').length
  if (arabicChars > text.length * 0.2) return 'arabic'
  return 'english'
}

// ============================================================
// ESCALATION MESSAGES
// ============================================================

function getEscalationMessage(language) {
  if (language === 'arabic') {
    return (
      'شكرًا على تواصلك مع Fawzan Automation Agency! 🙏\n\n' +
      'سؤالك يحتاج إلى اهتمام خاص من فريقنا. ' +
      'لقد أبلغنا فريقنا وسيردون عليك خلال ساعة واحدة ✅\n\n' +
      'يمكنك أيضًا حجز مكالمة مجانية مدتها 15 دقيقة مباشرةً:\n' +
      `📅 ${AGENCY_INFO.booking_link}`
    )
  }
  return (
    'Thank you for reaching out to Fawzan Automation Agency! 🙏\n\n' +
    'Your question needs special attention from our team. ' +
    "We've notified them and they'll respond within 1 hour ✅\n\n" +
    'You can also book a free 15-min call directly:\n' +
    `📅 ${AGENCY_INFO.booking_link}`
  )
}

function getErrorMessage(language) {
  if (language === 'arabic') {
    return (
      'عذرًا على الإزعاج! 🙏 ' +
      'نواجه مشكلة تقنية مؤقتة. ' +
      'سيتواصل معك فريقنا قريبًا. ' +
      `أو تواصل معنا مباشرةً: ${AGENCY_INFO.email}`
    )
  }
  return (
    'Sorry for the inconvenience! 🙏 ' +
    "We're experiencing a brief technical issue. " +
    'Our team will reach out to you shortly. ' +
    `Or contact us directly: ${AGENCY_INFO.email}`
  )
}

// ============================================================
// MAIN AI RESPONSE FUNCTION
// ============================================================

export async function getAIResponse(customerMessage, conversationHistory = []) {
  const language = detectLanguage(customerMessage)

  try {
    // Last 6 messages for context
    const history = conversationHistory.slice(-6).map(msg => ({
      role: msg.sender === 'customer' ? 'user' : 'assistant',
      content: msg.content
    }))

    const messages = [
      { role: 'system', content: getSystemPrompt() },
      ...history,
      { role: 'user', content: customerMessage }
    ]

    const completion = await groq.chat.completions.create({
      model: MODEL_NAME,
      messages,
      max_tokens: 300,
      temperature: 0.3
    })

    const responseText = completion.choices[0]?.message?.content?.trim() || ''

    if (responseText.toUpperCase().includes('ESCALATE')) {
      return {
        response: getEscalationMessage(language),
        escalate: true,
        language,
        confidence: 'escalated'
      }
    }

    return {
      response: responseText,
      escalate: false,
      language,
      confidence: 'answered'
    }

  } catch (err) {
    console.error('Groq error:', err)
    return {
      response: getErrorMessage(language),
      escalate: true,
      language,
      confidence: 'error'
    }
  }
}
