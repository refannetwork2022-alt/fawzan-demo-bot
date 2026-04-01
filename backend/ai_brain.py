# ai_brain.py
# Gemini AI Brain - Smart Escalation System
# Logic: Jibu kutoka knowledge base AU notify staff ukikosa jibu

import os
import json
import google.generativeai as genai
from knowledge_base import AGENCY_INFO

# Sanidi Gemini
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

# Tumia gemini-1.5-flash-8b = FREE tier (1,500 req/day)
# Badilisha kuwa "gemini-1.5-flash" kwa production clients
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash-8b")

# ============================================================
# SYSTEM PROMPT - Kiini cha Bot
# ============================================================

SYSTEM_PROMPT = """You are the AI assistant for Fawzan Automation Agency.

CRITICAL RULES:
1. Answer ONLY using the information provided in the KNOWLEDGE BASE below
2. If the question cannot be answered from the knowledge base, respond with exactly: ESCALATE
3. Always respond in the SAME LANGUAGE the customer used (Arabic → Arabic, English → English)
4. Keep responses SHORT and friendly (under 120 words)
5. Always end responses with a call to action when relevant
6. For booking/pricing questions, always mention the booking link

KNOWLEDGE BASE:
{knowledge_base}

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
- Any question you are not 100% sure about"""


def build_knowledge_context() -> str:
    """Jenga muhtasari wa knowledge base kwa Gemini"""
    info = AGENCY_INFO
    packages_text = ""
    for key, pkg in info["packages"].items():
        packages_text += f"""
  {pkg['name']} Package:
  - Setup: ${pkg['setup']} USD (≈ AED {info['aed_equivalent'][str(pkg['setup'])]})
  - Monthly: ${pkg['monthly']} USD (≈ AED {info['aed_equivalent'][str(pkg['monthly'])]}/month)
  - Includes (EN): {', '.join(pkg['includes']['en'])}
  - Includes (AR): {', '.join(pkg['includes']['ar'])}
  - Best for (EN): {pkg['best_for']['en']}
  - Best for (AR): {pkg['best_for']['ar']}
"""

    faqs_text = ""
    for faq_key, faq in info["faqs"].items():
        faqs_text += f"""
  Q (EN): {faq['q']['en']}
  A (EN): {faq['a']['en']}
  Q (AR): {faq['q']['ar']}
  A (AR): {faq['a']['ar']}
"""

    return f"""
AGENCY: {info['name']}
TAGLINE (EN): {info['tagline']}
EMAIL: {info['email']}
WHATSAPP: {info['whatsapp']}
INSTAGRAM: {info['instagram']}
BOOKING LINK: {info['booking_link']}
HOURS: {info['hours']}

WHAT WE DO (EN): {info['what_we_do']['en']}
WHAT WE DO (AR): {info['what_we_do']['ar']}

PROBLEM WE SOLVE (EN): {info['problem_we_solve']['en']}
PROBLEM WE SOLVE (AR): {info['problem_we_solve']['ar']}

RESULTS (EN): {', '.join(info['results']['en'])}
RESULTS (AR): {', '.join(info['results']['ar'])}

PACKAGES:
{packages_text}

GUARANTEE (EN): {info['guarantee']['en']}
GUARANTEE (AR): {info['guarantee']['ar']}

PAYMENT (EN): {info['payment']['setup_terms']['en']} | {info['payment']['monthly_terms']['en']}
PAYMENT (AR): {info['payment']['setup_terms']['ar']} | {info['payment']['monthly_terms']['ar']}

CONTRACT (EN): {info['payment']['contract']['en']}
CONTRACT (AR): {info['payment']['contract']['ar']}

PROCESS (EN): {' → '.join(info['process']['en'])}
PROCESS (AR): {' → '.join(info['process']['ar'])}

FREQUENTLY ASKED QUESTIONS:
{faqs_text}
"""


# Cache knowledge context (inabadilika tu ukibadilisha knowledge_base.py)
_knowledge_context = build_knowledge_context()


def detect_language(text: str) -> str:
    """Tambua lugha - Arabic, English, au other"""
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    if arabic_chars > len(text) * 0.2:
        return "arabic"
    return "english"


def get_ai_response(
    customer_message: str,
    conversation_history: list = None
) -> dict:
    """
    Jibu swali la customer kutoka knowledge base.

    Returns:
        {
            "response": str,       # Jibu la kutuma kwa customer
            "escalate": bool,      # True = notify staff
            "language": str,       # "arabic" au "english"
            "confidence": str      # "answered" au "escalated"
        }
    """
    if conversation_history is None:
        conversation_history = []

    language = detect_language(customer_message)

    try:
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=SYSTEM_PROMPT.format(
                knowledge_base=_knowledge_context
            )
        )

        # Jenga conversation history kwa Gemini
        chat_history = []
        for msg in conversation_history[-6:]:  # Last 6 messages tu
            chat_history.append({
                "role": msg["role"],
                "parts": [msg["content"]]
            })

        chat = model.start_chat(history=chat_history)
        response = chat.send_message(customer_message)
        response_text = response.text.strip()

        # Angalia kama inahitaji escalation
        if "ESCALATE" in response_text.upper():
            return {
                "response": _get_escalation_message(language),
                "escalate": True,
                "language": language,
                "confidence": "escalated"
            }

        return {
            "response": response_text,
            "escalate": False,
            "language": language,
            "confidence": "answered"
        }

    except Exception as e:
        print(f"Gemini error: {e}")
        return {
            "response": _get_error_message(language),
            "escalate": True,
            "language": language,
            "confidence": "error"
        }


def _get_escalation_message(language: str) -> str:
    """Ujumbe wa escalation - lugha sahihi"""
    if language == "arabic":
        return (
            "شكرًا على تواصلك مع Fawzan Automation Agency! 🙏\n\n"
            "سؤالك يحتاج إلى اهتمام خاص من فريقنا. "
            "لقد أبلغنا فريقنا وسيردون عليك خلال ساعة واحدة ✅\n\n"
            "يمكنك أيضًا حجز مكالمة مجانية مدتها 15 دقيقة مباشرةً:\n"
            f"📅 {AGENCY_INFO['booking_link']}"
        )
    return (
        "Thank you for reaching out to Fawzan Automation Agency! 🙏\n\n"
        "Your question needs special attention from our team. "
        "We've notified them and they'll respond within 1 hour ✅\n\n"
        "You can also book a free 15-min call directly:\n"
        f"📅 {AGENCY_INFO['booking_link']}"
    )


def _get_error_message(language: str) -> str:
    """Ujumbe wa hitilafu ya mfumo"""
    if language == "arabic":
        return (
            "عذرًا على الإزعاج! 🙏 "
            "نواجه مشكلة تقنية مؤقتة. "
            "سيتواصل معك فريقنا قريبًا. "
            f"أو تواصل معنا مباشرةً: {AGENCY_INFO['email']}"
        )
    return (
        "Sorry for the inconvenience! 🙏 "
        "We're experiencing a brief technical issue. "
        "Our team will reach out to you shortly. "
        f"Or contact us directly: {AGENCY_INFO['email']}"
    )
