import streamlit as st
import google.generativeai as genai
import streamlit.components.v1 as components

# --- 1. PAGE CONFIG & BRANDING (Dark Navy + Emerald Green) ---
st.set_page_config(
    page_title="BachatAI - Har Deal Mein Bachat!",
    page_icon="💰",
    layout="centered"
)

st.markdown("""
<style>
    .stApp {
        background-color: #070d19;
        color: #ffffff;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    [data-testid="stSidebar"] {display: none;}

    .brand-header {
        background: linear-gradient(135deg, #0f1c34 0%, #091326 100%);
        border: 1px solid #10b981;
        border-radius: 20px;
        padding: 18px;
        text-align: center;
        margin-bottom: 16px;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.15);
    }
    .brand-title {
        font-size: 2.1rem;
        font-weight: 800;
        color: #10b981;
        margin: 0;
    }
    .brand-tagline {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-top: 4px;
    }
    .stat-card {
        background-color: #0f1c34;
        border: 1px solid #1e293b;
        border-radius: 16px;
        padding: 14px;
        text-align: center;
        margin-bottom: 12px;
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #10b981;
    }
    .stat-label {
        font-size: 0.8rem;
        color: #94a3b8;
    }
    .chat-ai {
        background: #0f2922;
        border-left: 4px solid #10b981;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }
    .chat-seller {
        background: #0f1c34;
        border-left: 4px solid #38bdf8;
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }
    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: #04100b;
        font-weight: 700;
        border: none;
        border-radius: 12px;
        padding: 10px 16px;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# --- 2. GEMINI AI SETUP ---
api_key = st.secrets.get("GEMINI_API_KEY", "")
model = None
if api_key:
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
    except Exception:
        model = None

# --- 3. VOICE OUTPUT HELPER (Browser Speech Synthesis) ---
def speak_text(text: str, lang_choice: str):
    clean_text = text.replace("'", "").replace('"', "").replace("\n", " ")[:450]
    voice_lang = "hi-IN"
    if "Telugu" in lang_choice:
        voice_lang = "te-IN"
    elif lang_choice == "English":
        voice_lang = "en-IN"

    components.html(f"""
        <script>
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                var msg = new SpeechSynthesisUtterance("{clean_text}");
                msg.lang = "{voice_lang}";
                msg.rate = 1.0;
                window.speechSynthesis.speak(msg);
            }}
        </script>
    """, height=0)

# --- 4. SESSION STATE ---
defaults = {
    "page": "Dashboard",
    "total_saved": 0,
    "deals_count": 0,
    "history": [],
    "product_name": "Smartphone",
    "category": "Electronics & Smartphones",
    "quoted_price": 15000,
    "current_seller_price": 15000,
    "target_price": 11500,
    "max_budget": 12500,
    "condition": "New",
    "extras": ["Free Accessories (Cover/Tempered Glass)"],
    "strategy": "Strategic",
    "language": "Auto (Hindi / English / Telugu / Hinglish)",
    "mode": "Live AI Agent (Direct Bargain)",
    "messages": [],
    "last_ai_reply": ""
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# --- 5. BRAND HEADER ---
st.markdown("""
<div class="brand-header">
    <div style="font-size: 1.9rem;">🧠 ₹</div>
    <div class="brand-title">BachatAI</div>
    <div class="brand-tagline">Har Deal Mein Bachat! • Voice + AI Bargaining Agent</div>
</div>
""", unsafe_allow_html=True)

# --- 6. NAVIGATION ---
n1, n2, n3, n4 = st.columns(4)
with n1:
    if st.button("🏠 Home"):
        st.session_state.page = "Dashboard"
        st.rerun()
with n2:
    if st.button("⚙️ Setup"):
        st.session_state.page = "Setup"
        st.rerun()
with n3:
    if st.button("🎙️ Arena"):
        st.session_state.page = "Arena"
        st.rerun()
with n4:
    if st.button("💰 Savings"):
        st.session_state.page = "Savings"
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ==========================================
# PAGE 1: DASHBOARD
# ==========================================
if st.session_state.page == "Dashboard":
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">₹{st.session_state.total_saved:,}</div>
            <div class="stat-label">Verified Total Savings</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{st.session_state.deals_count}</div>
            <div class="stat-label">Completed Deals</div>
        </div>
        """, unsafe_allow_html=True)

    if not api_key:
        st.warning("⚠️ GEMINI_API_KEY Streamlit Secrets mein add nahi mili. Settings → Secrets mein key daal kar app reboot karo.")

    st.markdown("""
    <div class="stat-card" style="text-align: left; border-left: 4px solid #10b981;">
        <h4 style="margin:0 0 6px 0;">🎙️ Live Voice Bargaining Ready</h4>
        <p style="margin:0; color:#94a3b8; font-size:0.9rem;">
            1. <b>Setup</b> mein product, target price, aur strict max budget set karo.<br>
            2. <b>Arena</b> mein mic se voice record karo ya dukaanwale ki baat daalo.<br>
            3. BachatAI smart counter-offer bolega aur budget ke bahar jaane se rokega!
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚀 Start Bargaining Now"):
        st.session_state.page = "Setup"
        st.rerun()

# ==========================================
# PAGE 2: NEGOTIATION SETUP
# ==========================================
elif st.session_state.page == "Setup":
    st.markdown("### ⚙️ Deal & Budget Settings")

    st.session_state.mode = st.radio(
        "Assistant Mode:",
        ["Live AI Agent (Direct Bargain)", "Personal Bargaining Coach (Private Tips)"]
    )

    col1, col2 = st.columns(2)
    with col1:
        st.session_state.product_name = st.text_input("Product Name", value=st.session_state.product_name)
        st.session_state.category = st.selectbox("Shop Category", [
            "Electronics & Smartphones", "Clothing & Fashion", "Shoes & Footwear",
            "Furniture", "Home Appliances", "Grocery & General Store", "Accessories"
        ])
        st.session_state.condition = st.selectbox("Condition", ["New", "Used / Refurbished"])

    with col2:
        st.session_state.quoted_price = st.number_input("Shopkeeper Quoted Price (₹)", min_value=1, value=int(st.session_state.quoted_price), step=100)
        st.session_state.target_price = st.number_input("Target Price (₹)", min_value=1, value=int(st.session_state.target_price), step=100)
        st.session_state.max_budget = st.number_input("Strict Max Budget (₹)", min_value=1, value=int(st.session_state.max_budget), step=100)

    st.session_state.extras = st.multiselect(
        "Desired Extra Benefits:",
        ["Free Accessories (Cover/Tempered Glass)", "Extended Warranty", "Free Home Delivery", "Extra Cash Discount"],
        default=st.session_state.extras
    )

    c3, c4 = st.columns(2)
    with c3:
        st.session_state.strategy = st.selectbox("Negotiation Strategy", ["Strategic", "Friendly", "Professional", "Firm"])
    with c4:
        st.session_state.language = st.selectbox("Language", [
            "Auto (Hindi / English / Telugu / Hinglish)", "Hindi", "Telugu", "English", "Hinglish"
        ])

    if st.session_state.target_price > st.session_state.max_budget:
        st.warning("⚠️ Target price Strict Max Budget se zyada hai. Behtar bargaining ke liye target kam rakho.")

    if st.button("✅ Lock Settings & Open Voice Arena"):
        st.session_state.current_seller_price = st.session_state.quoted_price
        st.session_state.messages = [{
            "role": "assistant",
            "text": f"Namaste! Main BachatAI hoon (acting with customer permission). Hum {st.session_state.product_name} ke liye ₹{st.session_state.target_price:,} target aur ₹{st.session_state.max_budget:,} strict max budget ke saath {st.session_state.strategy} style mein deal karenge."
        }]
        st.session_state.last_ai_reply = st.session_state.messages[0]["text"]
        st.session_state.page = "Arena"
        st.rerun()

# ==========================================
# PAGE 3: LIVE VOICE & AI NEGOTIATION ARENA
# ==========================================
elif st.session_state.page == "Arena":
    st.markdown("### 🎙️ Live Bargaining Arena")
    st.caption(f"Product: **{st.session_state.product_name}** | Target: **₹{st.session_state.target_price:,}** | Strict Max Budget: **₹{st.session_state.max_budget:,}** | Style: **{st.session_state.strategy}**")

    # Conversation History
    for m in st.session_state.messages:
        if m["role"] == "seller":
            st.markdown(f'<div class="chat-seller"><b>🛒 Shopkeeper / Input:</b><br>{m["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-ai"><b>🧠 BachatAI:</b><br>{m["text"]}</div>', unsafe_allow_html=True)

    # Speak last AI reply button
    if st.session_state.last_ai_reply:
        if st.button("🔊 Bolkar Sunao (Voice Output)"):
            speak_text(st.session_state.last_ai_reply, st.session_state.language)

    st.markdown("---")
    st.markdown("#### 🎤 Voice Input (Mic Record) ya Text Input")
    audio_val = st.audio_input("Dukaanwale ki awaaz ya apni baat record karein")
    text_val = st.text_input("Ya dukaanwale ka offer / baat yahan likhein", placeholder="e.g., ₹14,000 final hai, isse kam nahi hoga")

    if st.button("⚡ Analyze & Respond"):
        if not model:
            st.error("Gemini model ready nahi hai. Streamlit Secrets mein GEMINI_API_KEY check karein.")
        elif not audio_val and not text_val.strip():
            st.warning("Pehle mic se voice record karein ya text likhein.")
        else:
            with st.spinner("BachatAI sun raha hai aur best counter-offer calculate kar raha hai..."):
                history_text = "\n".join([f"{x['role']}: {x['text']}" for x in st.session_state.messages[-6:]])
                system_prompt = f"""
You are BachatAI ("Har Deal Mein Bachat!"), a smart personal AI bargaining assistant for a customer in India.
Mode: {st.session_state.mode}
Product: {st.session_state.product_name} ({st.session_state.condition}) in category {st.session_state.category}
Initial Quoted Price: ₹{st.session_state.quoted_price}
Customer Target Price: ₹{st.session_state.target_price}
STRICT MAXIMUM BUDGET: ₹{st.session_state.max_budget} (NEVER accept or advise accepting above ₹{st.session_state.max_budget} without explicit user permission to increase budget).
Desired Extras: {", ".join(st.session_state.extras) if st.session_state.extras else "None"}
Negotiation Strategy: {st.session_state.strategy}
Language Preference: {st.session_state.language} (detect and match shopkeeper's language switching across Hindi, English, Telugu, Hinglish).

Rules:
- Identify yourself briefly as BachatAI acting with customer's permission when negotiating directly.
- Never claim certainty about a seller's private thoughts; estimate signals (firm vs flexible) carefully.
- If in 'Personal Bargaining Coach' mode, give private tips, suggested exact lines, and counter-offer numbers for the customer to speak.
- If in 'Live AI Agent' mode, speak directly and politely as a smart buyer proposing a clear counter-offer or asking for extras.
- Keep response crisp, natural, and easy to speak aloud.

Recent conversation:
{history_text}
User text note: {text_val if text_val.strip() else "See attached voice audio."}
"""
                try:
                    if audio_val is not None:
                        audio_bytes = audio_val.getvalue()
                        mime_type = audio_val.type or "audio/wav"
                        content_parts = [
                            system_prompt,
                            {"mime_type": mime_type, "data": audio_bytes}
                        ]
                        user_label = text_val.strip() if text_val.strip() else "[Voice Audio Recorded]"
                    else:
                        content_parts = [system_prompt]
                        user_label = text_val.strip()

                    response = model.generate_content(content_parts)
                    ai_reply = response.text.strip()

                    st.session_state.messages.append({"role": "seller", "text": user_label})
                    st.session_state.messages.append({"role": "assistant", "text": ai_reply})
                    st.session_state.last_ai_reply = ai_reply
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    # Final Deal Approval & Savings Lock
    st.markdown("---")
    st.markdown("#### 🤝 Final Deal Approval (Customer Control)")
    final_price = st.number_input("Agreed / Final Deal Price (₹)", min_value=1, value=min(st.session_state.max_budget, st.session_state.quoted_price), step=100)

    if st.button("✅ Approve & Lock Final Deal"):
        if final_price > st.session_state.max_budget:
            st.error(f"🛑 Budget Alert! ₹{final_price:,} aapke Strict Max Budget (₹{st.session_state.max_budget:,}) se zyada hai. Pehle Setup mein budget badhayein.")
        else:
            verified_saving = max(0, st.session_state.quoted_price - final_price)
            st.session_state.total_saved += verified_saving
            st.session_state.deals_count += 1
            st.session_state.history.append({
                "product": st.session_state.product_name,
                "quoted": st.session_state.quoted_price,
                "final": final_price,
                "saved": verified_saving
            })
            st.success(f"🎉 Deal Approved at ₹{final_price:,}! Verified Savings: ₹{verified_saving:,} added to Savings Tracker.")

# ==========================================
# PAGE 4: SAVINGS TRACKER
# ==========================================
elif st.session_state.page == "Savings":
    st.markdown("### 💰 Verified Savings Tracker")
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-value">₹{st.session_state.total_saved:,}</div>
        <div class="stat-label">Total Verified Money Saved Across {st.session_state.deals_count} Deal(s)</div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.history:
        st.info("Abhi koi deal lock nahi hui hai. Arena mein deal approve karte hi yahan savings dikhengi.")
    else:
        for idx, item in enumerate(reversed(st.session_state.history), 1):
            st.markdown(
                f"**{idx}. {item['product']}** — Quoted: ₹{item['quoted']:,} → Final: ₹{item['final']:,} | **Saved: ₹{item['saved']:,}**"
            )
            
