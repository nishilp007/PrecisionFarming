# =========================================================
# app.py — Precision Farming Chatbot + Booking Agent
# =========================================================

import streamlit as st
import asyncio
import datetime
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# ---------------------- OPTIONAL: BOOKING DB IMPORTS ---------------------- #
# Keep your existing booking DB logic as-is
from booking_db import init_db, create_booking, list_bookings

# ---------------------- PAGE CONFIG ---------------------- #
st.set_page_config(
    page_title="🌾 Precision Farming Chatbot",
    page_icon="🌱",
    layout="wide"
)

# ---------------------- CUSTOM STYLES ---------------------- #
st.markdown("""
<style>
    .main-title {
        font-size: 2rem;
        color: #2E8B57;
        font-weight: 700;
        margin-bottom: 0.6rem;
    }
    .chat-box {
        background-color: #f5fff7;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #2E8B57;
    }
    .bot-reply {
        background-color: #ecf7ec;
        border-radius: 10px;
        padding: 0.8rem;
        margin-top: 0.4rem;
        font-size: 1.05rem;
        color: #333;
    }
    .user-query {
        font-weight: 600;
        color: #2E8B57;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------- LOAD FINE-TUNED MODEL ---------------------- #
MODEL_PATH = "./precision_model"  # Path where your model was saved

@st.cache_resource
def load_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_PATH)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    return model, tokenizer, device

model, tokenizer, device = load_model()

# ---------------------- GENERATE RESPONSE FUNCTION ---------------------- #
def generate_response(prompt, max_tokens=200):
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs, 
            max_new_tokens=max_tokens,
            temperature=0.7,
            top_p=0.9,
            do_sample=True
        )
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return response

# ---------------------- SIDEBAR NAVIGATION ---------------------- #
st.sidebar.title("🌾 Navigation")
page = st.sidebar.radio("Go to:", ["Chatbot", "Bookings"])

# ---------------------- CHATBOT PAGE ---------------------- #
if page == "Chatbot":
    st.markdown("<h1 class='main-title'>🤖 Precision Farming Chatbot</h1>", unsafe_allow_html=True)
    st.write("Ask me anything about **soil types, crops, or weather conditions** — I’ll reply in both English and Hindi!")

    # Store chat history in session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    user_query = st.text_input("💬 Your Question:")
    if st.button("Ask 🌱"):
        if user_query.strip():
            with st.spinner("Thinking..."):
                answer = generate_response(user_query)

            # Split formatted answer into English/Hindi
            parts = answer.split("Hindi:")
            english_part = parts[0].replace("English:", "").strip()
            hindi_part = parts[1].strip() if len(parts) > 1 else "—"

            st.session_state.chat_history.append({
                "query": user_query,
                "english": english_part,
                "hindi": hindi_part
            })
        else:
            st.warning("Please enter a valid query.")

    # Display chat history
    for chat in reversed(st.session_state.chat_history):
        st.markdown(f"""
        <div class='chat-box'>
            <div class='user-query'>👨‍🌾 You:</div>
            {chat['query']}
            <div class='bot-reply'>
                <b>English:</b> {chat['english']}<br>
                <b>Hindi:</b> {chat['hindi']}
            </div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------- BOOKINGS PAGE ---------------------- #
elif page == "Bookings":
    st.markdown("<h1 class='main-title'>📅 Farming Service Bookings</h1>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["📝 Create Booking", "📋 View Bookings"])

    with tab1:
        name = st.text_input("👤 Your Name")
        service = st.selectbox("🛠️ Service Type", ["Irrigation", "MachineryRental", "CropSpecialistVisit"])
        date = st.date_input("📆 Date", datetime.date.today())
        time = st.time_input("⏰ Time", datetime.time(9, 0))
        notes = st.text_area("🗒️ Notes (optional)")

        if st.button("Create Booking ✅"):
            scheduled = datetime.datetime.combine(date, time)
            asyncio.run(init_db())
            booking_id = asyncio.run(create_booking(name or "Anonymous", service, scheduled, notes))
            st.success(f"Booking created successfully! (ID: {booking_id})")

    with tab2:
        if st.button("🔄 Refresh Bookings"):
            asyncio.run(init_db())
            rows = asyncio.run(list_bookings())
            if rows:
                st.dataframe(pd.DataFrame(rows, columns=["ID", "Name", "Service", "Scheduled", "Notes"]))
            else:
                st.info("No bookings available at the moment.")
