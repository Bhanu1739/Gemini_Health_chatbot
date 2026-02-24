import os
import base64
import streamlit as st
from google import genai
from dotenv import load_dotenv

# ---------------- LOAD ENV ----------------
load_dotenv()
os.environ['GEMINI_API_KEY'] = os.getenv("geminiapi_key")

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Medical Gemini Chatbot",
    page_icon="🩺",
    layout="centered"
)

# ---------------- SET BACKGROUND IMAGE ----------------
def set_bg_image(image_path):
    with open(image_path, "rb") as img:
        encoded = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}

        .chat-box {{
            background-color: rgba(255, 255, 255, 0.88);
            padding: 20px;
            border-radius: 15px;
        }}

        .user-msg {{
            color: #0b5394;
            background-color: #e7f3ff;
            padding: 10px;
            border-radius: 10px;
            margin-bottom: 8px;
        }}

        .bot-msg {{
            color: #1b5e20;
            background-color: #e8f5e9;
            padding: 10px;
            border-radius: 10px;
            margin-bottom: 8px;
        }}

        .footer-text {{
            color: #555;
            font-size: 12px;
            text-align: center;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ✅ Image is in SAME folder as chatbot.py
set_bg_image("healthimag.jpg")

# ---------------- HEADER ----------------
st.markdown("""
<div class="chat-box">
    <h2 style="text-align:center;">🩺 Medical Gemini Chatbot</h2>
    <p class="footer-text">Medical domain only | Friendly & safe assistant</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ---------------- GEMINI CLIENT ----------------
if "client" not in st.session_state:
    st.session_state.client = genai.Client()

client = st.session_state.client

# ---------------- USER DATA ----------------
if "user_name" not in st.session_state:
    st.session_state.user_name = None

# ---------------- SYSTEM PROMPT ----------------
system_prompt = """
You are a medical-domain AI assistant.

You are allowed to:
- Respond to greetings (hi, hello, hey, good morning, etc.)
- Ask and remember the user's name
- Answer ONLY medical-related questions:
  - Diseases, symptoms, causes
  - Medications and treatments (general info only)
  - Human anatomy and physiology
  - Medical tests and reports
  - Mental health
  - Public health

Rules:
- If the user greets, greet politely.
- If the user provides their name, acknowledge it.
- If the user asks a NON-medical question (except greetings/name), reply EXACTLY:
"I'm designed to answer only medical-related questions. Please ask something related to health or medicine."

Safety:
- Do NOT provide final diagnosis
- Always advise consulting a qualified medical professional
- Do NOT prescribe exact dosages
- Keep responses concise and clear
"""

# ---------------- CHAT SESSION ----------------
if "chat_session" not in st.session_state:
    st.session_state.chat_session = client.chats.create(
        model="gemini-2.5-flash",
        config=genai.types.GenerateContentConfig(
            system_instruction=system_prompt,
        )
    )

# ---------------- CHAT MEMORY ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- DISPLAY CHAT ----------------
st.markdown("<div class='chat-box'>", unsafe_allow_html=True)

for role, text in st.session_state.messages:
    if role == "user":
        st.markdown(f"<div class='user-msg'><b>You:</b> {text}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='bot-msg'><b>Bot:</b> {text}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

# ---------------- USER INPUT ----------------
user_input = st.chat_input("Say hi or ask a medical question...")

if user_input:
    st.session_state.messages.append(("user", user_input))

    # Capture name simply
    if st.session_state.user_name is None and "my name is" in user_input.lower():
        st.session_state.user_name = user_input.split()[-1]

    chat = st.session_state.chat_session
    response = chat.send_message(user_input)
    bot_reply = response.text.strip()

    # Personalize greeting
    if st.session_state.user_name:
        bot_reply = bot_reply.replace("Hello", f"Hello {st.session_state.user_name}")

    st.session_state.messages.append(("bot", bot_reply))
    st.rerun()