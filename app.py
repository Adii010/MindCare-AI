import os
import re
import streamlit as st
from groq import Groq

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="MindCare AI",
    page_icon="💙",
    layout="centered"
)

st.markdown("""
<style>
.main {max-width: 900px;}
.block-container {padding-top: 2rem; padding-bottom: 2rem;}
[data-testid="stChatMessage"] {border-radius: 14px;}
.mc-header {text-align:center; padding: 1.2rem 0 0.6rem;}
.mc-sub {text-align:center; color:#8b95a5; margin-bottom:1.4rem;}
</style>
<div class="mc-header"><h1>💙 MindCare AI</h1></div>
<div class="mc-sub">A supportive space to express how you feel.</div>
""", unsafe_allow_html=True)

# ---------------- LANGUAGE DETECTION ----------------
ROMAN_URDU_WORDS = {
    "mujhe", "mujh", "main", "mein", "mera", "meri", "mere",
    "hai", "hain", "hoon", "hun", "bohat", "bahut", "nahi",
    "nahin", "kyun", "kya", "kaise", "kaisa", "kaisi", "acha",
    "achha", "pareshan", "preshaan", "tension", "ghabrahat",
    "udaas", "khush", "dil", "lagta", "raha", "rahi", "karna",
    "karo", "sakta", "sakti", "tha", "thi", "zindagi", "dost",
    "yaar", "neend", "thak", "thaka", "thaki", "masla", "maslay",
    "madad", "meri", "apna", "apni", "tum", "aap", "kuch",
    "nhi", "hn", "han", "kr", "raha", "rhi", "acha"
}

def detect_language(text):
    if re.search(r"[\u0600-\u06FF]", text):
        return "urdu"

    words = set(re.findall(r"[a-zA-Z']+", text.lower()))
    if len(words.intersection(ROMAN_URDU_WORDS)) >= 1:
        return "roman_urdu"

    return "english"

# ---------------- EMOTION / SENTIMENT ----------------
EMOTION_WORDS = {
    "Stress": [
        "stress", "stressed", "stressful", "overwhelmed", "pressure",
        "burden", "exhausted", "burnt out", "burnout", "tension",
        "pareshan", "preshaan", "thak gaya", "thak gayi",
        "ذہنی دباؤ", "دباؤ", "پریشان", "تھکا ہوا", "تھک گئی", "بوجھ"
    ],
    "Anxiety": [
        "anxiety", "anxious", "nervous", "worried", "worry", "panic",
        "scared", "fear", "ghabrahat", "fikar", "bechain",
        "گھبراہٹ", "بے چینی", "خوف", "فکر", "ڈر"
    ],
    "Sadness": [
        "sad", "sadness", "unhappy", "depressed", "lonely", "hopeless",
        "crying", "upset", "udaas", "dukhi", "akela", "akeli",
        "ghamgeen", "مایوس", "اداس", "دکھی", "تنہا", "غمگین"
    ],
    "Anger": [
        "angry", "anger", "furious", "irritated", "annoyed",
        "frustrated", "gussa", "naraz", "غصہ", "ناراض", "چڑچڑا"
    ],
    "Positive": [
        "happy", "happiness", "joy", "excited", "great", "wonderful",
        "relaxed", "peaceful", "hopeful", "confident", "khush",
        "acha", "mazay", "sukoon", "پرسکون", "خوش", "بہترین", "اچھا", "خوشی"
    ]
}

NEGATIVE_WORDS = [
    "bad", "terrible", "awful", "hate", "miserable", "worst",
    "not good", "bura", "buri", "kharab", "برا", "بری", "خراب"
]

def analyze_sentiment(text):
    normalized = text.lower()
    scores = {}

    for emotion, keywords in EMOTION_WORDS.items():
        score = 0
        for keyword in keywords:
            # Phrase matching is more reliable than matching arbitrary substrings.
            if keyword in normalized:
                score += 1
        scores[emotion] = score

    strongest = max(scores, key=scores.get)
    if scores[strongest] > 0:
        return strongest

    if any(word in normalized for word in NEGATIVE_WORDS):
        return "Negative"

    return "Neutral"

# ---------------- CRISIS SAFETY CHECK ----------------
CRISIS_TERMS = [
    "kill myself", "i wanna die", "i want to die", "want to die",
    "wanna die", "wish i was dead", "wish i were dead",
    "end my life", "suicide", "hurt myself", "self harm",
    "self-harm", "take my life", "don't want to live",
    "dont want to live", "do not want to live",
    "mujhe marna hai", "main marna chahta", "main marna chahti",
    "khud ko nuqsan", "khud ko nuksan", "zindagi khatam",
    "jeena nahi chahta", "jeena nahi chahti",
    "خودکشی", "میں مرنا چاہتا ہوں", "میں مرنا چاہتی ہوں",
    "مجھے مرنا ہے", "خود کو نقصان", "زندگی ختم کرنا",
    "جینا نہیں چاہتا", "جینا نہیں چاہتی"
]

def check_crisis(text):
    normalized = re.sub(r"\s+", " ", text.lower()).strip()
    return any(term in normalized for term in CRISIS_TERMS)

# ---------------- LANGUAGE RESPONSES ----------------
def crisis_response(language):
    if language == "urdu":
        return (
            "مجھے افسوس ہے کہ آپ اس قدر تکلیف سے گزر رہے ہیں۔ "
            "آپ کی حفاظت بہت اہم ہے۔ براہِ کرم ابھی کسی قابلِ اعتماد شخص "
            "کو اپنے پاس بلائیں اور اکیلے نہ رہیں۔ اگر آپ کو لگتا ہے کہ "
            "آپ خود کو نقصان پہنچا سکتے ہیں، تو فوراً مقامی ایمرجنسی سروس "
            "یا قریبی ہسپتال کے ایمرجنسی شعبے سے رابطہ کریں۔ "
            "کیا آپ اس وقت فوری خطرے میں ہیں؟"
        )
    if language == "roman_urdu":
        return (
            "Mujhe afsos hai ke aap itni takleef se guzar rahe hain. "
            "Aapki safety bohat zaroori hai. Barah-e-karam abhi kisi "
            "bharosemand shakhs ko apne paas bulayein aur akele na rahen. "
            "Agar aapko lagta hai ke aap khud ko nuqsan pohncha sakte hain, "
            "to foran local emergency service ya qareebi hospital se rabta "
            "karein. Kya aap is waqt foran khatre mein hain?"
        )
    return (
        "I'm really sorry you're going through this. Your safety matters. "
        "Please contact someone you trust and ask them to stay with you. "
        "If you might act on these thoughts or are in immediate danger, "
        "contact local emergency services or go to the nearest hospital "
        "emergency department now. Are you in immediate danger right now?"
    )

# ---------------- SYSTEM PROMPT ----------------
def get_system_prompt(language, mood):
    if language == "urdu":
        language_instruction = "Reply only in natural, simple Urdu script."
    elif language == "roman_urdu":
        language_instruction = "Reply only in natural Roman Urdu. Do not use Urdu script."
    else:
        language_instruction = "Reply in clear, simple English."

    return f"""
You are MindCare AI, a supportive emotional wellness chatbot for university students.
{language_instruction}
The estimated emotion detected by the app is: {mood}.
Be warm, empathetic, respectful, and non-judgmental.
Offer small, practical coping suggestions and ask gentle follow-up questions when useful.
Do not diagnose conditions, claim to be a therapist or doctor, or prescribe medication.
If the user may be in danger, prioritize immediate safety and encourage contacting a trusted person and local emergency services.
Keep replies concise and natural.
"""

# ---------------- SESSION MANAGEMENT ----------------
WELCOME_MESSAGE = {
    "role": "assistant",
    "content": (
        "Hello! How are you feeling today? You can share whatever is on your mind. "
        "You may write in English, Roman Urdu, or Urdu."
    )
}

if "messages" not in st.session_state:
    st.session_state.messages = [WELCOME_MESSAGE.copy()]

if "quick_reply" not in st.session_state:
    st.session_state.quick_reply = None

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.title("💙 MindCare AI")
    st.caption("Your feelings matter. You can talk here without judgment.")
    st.info(
        "This chatbot offers general emotional support. "
        "It is not a medical or emergency service."
    )

    if st.button("🧹 Clear conversation", use_container_width=True):
        st.session_state.messages = [WELCOME_MESSAGE.copy()]
        st.session_state.quick_reply = None
        st.rerun()

    st.divider()
    st.subheader("Quick Support")

    if st.button("🌿 Breathing Exercise", use_container_width=True):
        st.session_state.quick_reply = (
            "Let's try a gentle breathing exercise: breathe in slowly for 4 seconds, "
            "hold gently for 2 seconds, then breathe out for 6 seconds. "
            "Repeat a few times without forcing your breath."
        )
        st.rerun()

    if st.button("☀️ Self-care Suggestion", use_container_width=True):
        st.session_state.quick_reply = (
            "Take one small step: drink some water, relax your shoulders, "
            "and choose one manageable task. If possible, connect with someone you trust."
        )
        st.rerun()

# ---------------- QUICK REPLY ----------------
if st.session_state.quick_reply:
    reply = st.session_state.quick_reply
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.quick_reply = None
    st.rerun()

# ---------------- CHAT HISTORY ----------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------- USER INPUT ----------------
prompt = st.chat_input("Write what is on your mind... / Apne dil ki baat likhein...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    language = detect_language(prompt)
    is_crisis = check_crisis(prompt)

    # A crisis phrase must never be labelled Neutral.
    mood = "Crisis Concern" if is_crisis else analyze_sentiment(prompt)

    language_names = {
        "english": "English",
        "roman_urdu": "Roman Urdu",
        "urdu": "Urdu"
    }
    st.caption(
        f"Detected language: {language_names[language]} | "
        f"Estimated emotion: {mood}"
    )

    if is_crisis:
        answer = crisis_response(language)
        with st.chat_message("assistant"):
            st.warning(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

    else:
        api_key = st.secrets.get(
            "GROQ_API_KEY",
            os.getenv("GROQ_API_KEY", "")
        )

        if not api_key:
            answer = (
                "Groq API key is missing. Please add GROQ_API_KEY "
                "to .streamlit/secrets.toml."
            )
            with st.chat_message("assistant"):
                st.error(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

        else:
            try:
                client = Groq(api_key=api_key)

                # Include recent conversation context, excluding no messages.
                history = [
                    {"role": "system", "content": get_system_prompt(language, mood)}
                ]
                history.extend(st.session_state.messages[-13:])

                with st.chat_message("assistant"):
                    with st.spinner("MindCare AI is thinking... 💙"):
                        response = client.chat.completions.create(
                            model="openai/gpt-oss-20b",
                            messages=history,
                            temperature=0.7,
                            max_completion_tokens=700,
                            timeout=45
                        )
                        answer = (
                            response.choices[0].message.content
                            or "I'm here with you. Could you tell me a little more?"
                        )
                    st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as exc:
                error_text = str(exc).lower()

                if "401" in error_text or "authentication" in error_text or "invalid api key" in error_text:
                    answer = "Groq API authentication failed. Please check the API key in secrets.toml."
                elif "429" in error_text or "rate_limit" in error_text:
                    answer = "Groq rate limit reached. Please wait a little and try again."
                elif "timeout" in error_text:
                    answer = "The request took too long. Please check your internet connection and try again."
                else:
                    answer = "MindCare AI could not reach the Groq service. Please check your connection and app settings."

                with st.chat_message("assistant"):
                    st.error(answer)
                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
