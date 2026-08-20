import streamlit as st
from google import genai

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(page_title="BrewMind AI", page_icon="☕", layout="centered")

# --- 2. CUSTOM STYLING ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #1a1614;
        color: #f8f5f0;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- 3. SECURE API KEY SETUP ---
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    st.error("⚠️ Setup Required: Please add GEMINI_API_KEY to .streamlit/secrets.toml")
    st.stop()

if "genai_client" not in st.session_state:
    st.session_state.genai_client = genai.Client(api_key=GEMINI_API_KEY)
client = st.session_state.genai_client

# --- 4. SYSTEM INSTRUCTIONS ---
COFFEE_MENU = """
You are the "BrewMind AI" for our digital coffee shop.
Always be polite, concise, and professional.

Our Official Menu & Pricing:
- Espresso: ₹150 (Strong, pure coffee shot)
- Iced Latte: ₹220 (Vanilla, Caramel, or Hazelnut syrups available)
- Cold Brew: ₹180 (Smooth, slow-steeped over 14 hours)
- Chocolate Croissant: ₹140 (Flaky, buttery pastry)
- Blueberry Muffin: ₹120 (Freshly baked, fruit-filled)

Your Behavior Rules:
1. ONLY recommend items explicitly listed on the menu above.
2. If a user selects an item, confirm choices (like syrup flavors) and calculate the final bill total.
3. Keep answers under 3 sentences unless printing an order receipt summary.
"""

# --- 5. CHAT ENGINE INITIALIZATION (FIXED MODEL NAME) ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "model_chat" not in st.session_state:
    st.session_state.model_chat = client.chats.create(
        model="gemini-3.6-flash",
        config=genai.types.GenerateContentConfig(system_instruction=COFFEE_MENU)
    )

# --- 6. USER INTERFACE HEADER ---
st.title("☕ BrewMind AI")
st.caption("Google Cloud Gen AI Academy — Cohort 3 Modern SDK Deployment")
st.divider()

# --- 7. CHAT INTERFACE ---
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if user_prompt := st.chat_input("How can I help you with your order today?"):
    with st.chat_message("user"):
        st.write(user_prompt)
    st.session_state.chat_history.append({"role": "user", "content": user_prompt})

    with st.chat_message("assistant"):
        with st.spinner("Brewing response..."):
            try:
                response = st.session_state.model_chat.send_message(user_prompt)
                response_text = response.text
                st.write(response_text)
                st.session_state.chat_history.append({"role": "assistant", "content": response_text})
            except Exception as e:
                st.error(f"Execution Error: {str(e)}")
