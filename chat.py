import os
import time
import threading
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from utils import save_chat_history, load_history, clear_history
import schedule
import re
import textwrap  

st.set_page_config(
    page_title="HealthCare AI Assistant",
    layout="wide",
    page_icon="🩺"
)

load_dotenv()
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("❌ GEMINI_API_KEY غير موجود في متغيرات البيئة")
else:
    genai.configure(api_key=API_KEY)

SYSTEM_PROMPT = """
You are a medical assistant specialized in diabetes and hypertension.
Your tasks:
1. Provide safe medical guidance.
2. Interpret symptoms.
3. Offer lifestyle & nutrition tips.
4. Remind medication schedules.
Respond in the user's language automatically.
"""

MODEL_NAME = "models/gemini-2.0-flash" 

def chat_with_gemini(prompt: str) -> str:
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(f"{SYSTEM_PROMPT}\nUser: {prompt}")
    return response.text

def clean_html(text):
    return re.sub("<.*?>", "", text)

def detect_dir(text):
    return "rtl" if any("\u0600" <= c <= "\u06FF" for c in text) else "ltr"

def remind_medication():
    st.toast("⏰ Reminder: Time to take your medication!", icon="💊")

def start_reminders():
    schedule.every(60).minutes.do(remind_medication)
    while True:
        schedule.run_pending()
        time.sleep(5)

st.markdown(
    """
    <div style='text-align:center; margin-top:-20px'>
        <img src="https://img.icons8.com/?size=200&id=59817&format=png" width="110">
        <h1 style='color:#e74c3c;'>HealthCare AI Assistant</h1>
        <p style='font-size:18px; color:#ddd'>Smart assistant for diabetes & hypertension</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

col1, col2 = st.columns([2, 3])
with col1:
    st.subheader("🧾 Recent Conversations")

    if st.button("🗑️ مسح كل المحادثات"):
        clear_history()
        st.success("تم مسح المحادثات بنجاح")
        time.sleep(1)
        st.rerun()

    history = load_history()

    if history:
        for h in reversed(history[-10:]): 
            
            st.markdown(f"""
            <div style="direction:rtl; text-align:right; background:#2c2c2c; padding:12px; border-radius:10px; margin-bottom:5px;">
                <b style="color:#4da8da; font-size:14px;">👤 أنت:</b>
                <div style="margin-top:5px; font-size:14px; color:#ffffff;">
                    {h['user']}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div style="direction:rtl; text-align:right; background:#1f1f1f; padding:12px; border-radius:10px; margin-bottom:20px; border: 1px solid #333;">
                <b style="color:#e67e22; font-size:14px;">🤖 المساعد:</b>
                <div style="margin-top:5px; font-size:14px; color:#dddddd; line-height:1.6;">
                    {h['bot']}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div style='margin-bottom:15px; border-bottom:1px solid #444;'></div>", unsafe_allow_html=True)

    else:
        st.info("لا توجد محادثات محفوظة.")
with col2:
    st.subheader("💬 Chat with Assistant")

    user_input = st.text_input("اكتب سؤالك هنا…", placeholder="Symptoms, medication, diet...")

    if user_input:
        direction = detect_dir(user_input)

        try:
            with st.spinner("جاري التحليل..."):
                bot_reply = chat_with_gemini(user_input)

            st.markdown(
                textwrap.dedent(f"""
                <div style="direction:{direction}; background:#2c2c2c; padding:15px;
                border-radius:10px; margin-top:15px;">
                    <b style="color:#4da8da;">👤 You:</b><br>{user_input}
                </div>
                """),
                unsafe_allow_html=True
            )

            st.markdown(
                textwrap.dedent(f"""
                <div style="direction:{direction}; background:#1f1f1f; padding:15px;
                border-radius:10px; margin-top:10px;">
                    <b style="color:#e67e22;">🤖 Assistant:</b><br>{bot_reply}
                </div>
                """),
                unsafe_allow_html=True
            )

            save_chat_history(clean_html(user_input), clean_html(bot_reply))

        except Exception as e:
            st.error(f"حدث خطأ: {e}")
if 'reminder_thread_started' not in st.session_state:
    threading.Thread(target=start_reminders, daemon=True).start()
    st.session_state['reminder_thread_started'] = True