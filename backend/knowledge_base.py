# knowledge_base.py
# Fawzan Automation Agency - Business Knowledge Base

AGENCY_INFO = {
    "name": "Fawzan Automation Agency",
    "tagline": "We help Dubai aesthetic clinics book 30% more from Instagram & WhatsApp",
    "email": "abdulshakurfawzan9@gmail.com",
    "whatsapp": "+265980614351",
    "instagram": "@fawzanautomation",
    "booking_link": "GOOGLE_CALENDAR_LINK_HERE",  # Weka link yako hapa baadaye
    "hours": "9 AM - 8 PM GST (Dubai time), Monday - Saturday",
    "response_time": "Within 4 hours",

    "what_we_do": {
        "en": "We build AI-powered chatbots that automatically respond to WhatsApp and Instagram messages for Dubai aesthetic clinics. Our bots answer customer questions, book appointments, and send reminders — 24/7, in under 30 seconds.",
        "ar": "نقوم ببناء روبوتات ذكاء اصطناعي تجيب تلقائيًا على رسائل واتساب وإنستغرام لعيادات التجميل في دبي. تجيب روبوتاتنا على أسئلة العملاء وتحجز المواعيد وترسل التذكيرات — على مدار الساعة، في أقل من 30 ثانية."
    },

    "problem_we_solve": {
        "en": "Dubai aesthetic clinics receive 50-200 DMs per day. Staff takes 2-4 hours to respond, and 40% of messages never get answered. That means missed bookings and lost revenue.",
        "ar": "تستقبل عيادات التجميل في دبي 50-200 رسالة يوميًا. يستغرق الموظفون 2-4 ساعات للرد، و40% من الرسائل لا تُجاب أبدًا. هذا يعني ضياع الحجوزات والإيرادات."
    },

    "results": {
        "en": [
            "20-30% increase in bookings",
            "Response in under 30 seconds, 24/7",
            "30% reduction in no-shows (automated reminders)",
            "Staff saves 10-15 hours per week",
            "100% of messages answered"
        ],
        "ar": [
            "زيادة 20-30% في الحجوزات",
            "رد في أقل من 30 ثانية، على مدار الساعة",
            "تخفيض 30% في حالات عدم الحضور (تذكيرات تلقائية)",
            "توفير 10-15 ساعة أسبوعيًا للموظفين",
            "الرد على 100% من الرسائل"
        ]
    },

    "packages": {
        "basic": {
            "name": "Basic",
            "setup": 1500,
            "monthly": 400,
            "currency": "USD",
            "includes": {
                "en": ["WhatsApp automation only", "Basic FAQ responses", "Simple appointment booking", "Email support"],
                "ar": ["أتمتة واتساب فقط", "ردود على الأسئلة الشائعة", "حجز مواعيد بسيط", "دعم عبر البريد الإلكتروني"]
            },
            "best_for": {
                "en": "Small clinics testing automation",
                "ar": "العيادات الصغيرة التي تجرب الأتمتة"
            }
        },
        "premium": {
            "name": "Premium ⭐",
            "setup": 2000,
            "monthly": 500,
            "currency": "USD",
            "most_popular": True,
            "includes": {
                "en": [
                    "WhatsApp + Instagram automation",
                    "Advanced FAQ system",
                    "Smart appointment booking",
                    "Google Calendar integration",
                    "Automated reminders",
                    "DM Funnel — comment triggers auto-DM campaigns (1/month)",
                    "Weekly performance reports",
                    "Priority email support (4-hour response)",
                    "Monthly optimization check (30-min call)"
                ],
                "ar": [
                    "أتمتة واتساب + إنستغرام",
                    "نظام أسئلة شائعة متقدم",
                    "حجز مواعيد ذكي",
                    "تكامل مع Google Calendar",
                    "تذكيرات تلقائية",
                    "DM Funnel — حملات رسائل تلقائية عبر التعليقات (مرة/شهر)",
                    "تقارير أداء أسبوعية",
                    "دعم بريد إلكتروني ذو أولوية (رد في 4 ساعات)",
                    "مراجعة تحسين شهرية (مكالمة 30 دقيقة)"
                ]
            },
            "best_for": {
                "en": "Most Dubai aesthetic clinics",
                "ar": "معظم عيادات التجميل في دبي"
            }
        },
        "ultimate": {
            "name": "Ultimate",
            "setup": 3000,
            "monthly": 900,
            "currency": "USD",
            "includes": {
                "en": [
                    "Everything in Premium, PLUS:",
                    "Unlimited DM Funnel campaigns",
                    "Email automation (follow-ups, post-visit messages)",
                    "Bi-weekly optimization calls",
                    "Phone support",
                    "Dedicated account manager",
                    "Multi-location support"
                ],
                "ar": [
                    "كل شيء في Premium، بالإضافة إلى:",
                    "حملات DM Funnel غير محدودة",
                    "أتمتة البريد الإلكتروني (متابعة، رسائل ما بعد الزيارة)",
                    "مكالمات تحسين كل أسبوعين",
                    "دعم هاتفي",
                    "مدير حساب مخصص",
                    "دعم متعدد المواقع"
                ]
            },
            "best_for": {
                "en": "Multi-location clinics, high-volume practices",
                "ar": "العيادات متعددة المواقع والممارسات عالية الحجم"
            }
        }
    },

    "aed_equivalent": {
        "1500": 5505,
        "2000": 7340,
        "3000": 11010,
        "400": 1468,
        "500": 1835,
        "900": 3303
    },

    "process": {
        "en": [
            "Day 1: Kickoff call (30 min) — we learn about your clinic",
            "Day 2-3: Build your custom bot",
            "Day 4-5: Test with your team",
            "Day 6: Train your staff (30 min)",
            "Day 7: Go live! 🚀"
        ],
        "ar": [
            "اليوم 1: مكالمة انطلاق (30 دقيقة) — نتعرف على عيادتك",
            "اليوم 2-3: بناء الروبوت المخصص لك",
            "اليوم 4-5: الاختبار مع فريقك",
            "اليوم 6: تدريب موظفيك (30 دقيقة)",
            "اليوم 7: الانطلاق! 🚀"
        ]
    },

    "guarantee": {
        "en": "10% booking improvement within 60 days — or we refund 1 month fee. No risk.",
        "ar": "تحسين 10% في الحجوزات خلال 60 يومًا — أو نسترد رسوم شهر واحد. بدون مخاطرة."
    },

    "payment": {
        "setup_terms": {
            "en": "50% upfront to start, 50% before going live",
            "ar": "50% مقدمًا للبدء، 50% قبل الإطلاق"
        },
        "monthly_terms": {
            "en": "Monthly billing, starts after Month 1",
            "ar": "فواتير شهرية، تبدأ بعد الشهر الأول"
        },
        "methods": {
            "en": ["Bank wire transfer (USD) — Preferred", "PayPal (+5% fee) — abdulshakurfawzan9@gmail.com"],
            "ar": ["تحويل بنكي (دولار أمريكي) — مفضل", "PayPal (+5% رسوم) — abdulshakurfawzan9@gmail.com"]
        },
        "contract": {
            "en": "Month-to-month, no long-term lock-in",
            "ar": "شهرًا بشهر، بدون التزام طويل الأمد"
        }
    },

    "target_clients": {
        "en": "Dubai aesthetic clinics offering Botox, dermal fillers, laser treatments. Clinics with 5K+ Instagram followers that receive 20+ DMs per day.",
        "ar": "عيادات التجميل في دبي التي تقدم البوتوكس وحشو الجلد وعلاجات الليزر. العيادات التي لديها 5 آلاف متابع أو أكثر على إنستغرام وتستقبل 20+ رسالة يوميًا."
    },

    "faqs": {
        "how_long_setup": {
            "q": {"en": "How long does setup take?", "ar": "كم يستغرق الإعداد؟"},
            "a": {"en": "7 days from kickoff call to go-live.", "ar": "7 أيام من مكالمة الانطلاق حتى الإطلاق."}
        },
        "which_platform": {
            "q": {"en": "Which platforms does the bot work on?", "ar": "على أي منصات يعمل الروبوت؟"},
            "a": {"en": "WhatsApp and Instagram (Premium & Ultimate packages). Basic is WhatsApp only.", "ar": "واتساب وإنستغرام (باقات Premium و Ultimate). Basic على واتساب فقط."}
        },
        "arabic_support": {
            "q": {"en": "Does the bot support Arabic?", "ar": "هل يدعم الروبوت اللغة العربية؟"},
            "a": {"en": "Yes! The bot responds in Arabic, English, or any language the customer uses.", "ar": "نعم! يرد الروبوت باللغة العربية أو الإنجليزية أو أي لغة يستخدمها العميل."}
        },
        "can_it_book": {
            "q": {"en": "Can the bot actually book appointments?", "ar": "هل يستطيع الروبوت حجز المواعيد فعلاً؟"},
            "a": {"en": "Yes! It connects to Google Calendar and books appointments automatically. It also sends reminders to reduce no-shows.", "ar": "نعم! يتصل بـ Google Calendar ويحجز المواعيد تلقائيًا. كما يرسل تذكيرات لتقليل حالات عدم الحضور."}
        },
        "what_if_complex": {
            "q": {"en": "What happens when a customer asks something the bot doesn't know?", "ar": "ماذا يحدث عندما يسأل العميل شيئًا لا يعرفه الروبوت؟"},
            "a": {"en": "The bot tells the customer 'Our team has been notified and will respond within 1 hour' — and immediately alerts your staff on WhatsApp.", "ar": "يخبر الروبوت العميل 'تم إخطار فريقنا وسيرد في غضون ساعة واحدة' — ويُنبّه فريقك فورًا على واتساب."}
        },
        "monthly_fee": {
            "q": {"en": "What does the monthly fee cover?", "ar": "ماذا يشمل الرسم الشهري؟"},
            "a": {"en": "Hosting, maintenance, updates, weekly reports, and ongoing support — everything to keep your bot running perfectly.", "ar": "الاستضافة والصيانة والتحديثات والتقارير الأسبوعية والدعم المستمر — كل شيء لإبقاء الروبوت يعمل بشكل مثالي."}
        }
    }
}
