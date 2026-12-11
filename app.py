import re
import streamlit as st
import google.generativeai as genai
import streamlit.components.v1 as components

st.set_page_config(
    page_title="BachatAI - Har Deal Mein Bachat!",
    page_icon="🧠",
    layout="centered"
)

st.markdown("""
<style>
    .stApp {
        background-color: #070d19;
        color: #ffffff;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    #MainMenu, footer, header, [data-testid="stSidebar"] {display: none;}

    .hero-box {
        background: linear-gradient(145deg, #0e1d38 0%, #091326 100%);
        border: 1px solid rgba(16, 185, 129, 0.45);
        border-radius: 22px;
        padding: 24px 20px;
        text-align: center;
        margin-bottom: 16px;
    }
    .title-text {
        font-size: 2.2rem;
        font-weight: 800;
        color: #10b981;
        margin: 4px 0;
    }
    .sub-text {
        color: #cbd5e1;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    .bubble-ai {
        background: #0d2621;
        border-left: 4px solid #10b981;
        border-radius: 14px;
        padding: 12px 14px;
        margin: 8px 0;
    }
    .bubble-seller {
        background: #0f1c34;
        border-left: 4px solid #38bdf8;
        border-radius: 14px;
        padding: 12px 14px;
        margin: 8px 0;
    }
    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: #03110b;
        font-weight: 800;
        border: none;
        border-radius: 14px;
        padding: 12px 18px;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Safe Secrets Read (never crashes even if TOML has issue)
api_key = ""
try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

model = None
if api_key:
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
    except Exception:
        model = None

def speak_text(text: str, lang_choice: str):
    clean = re.sub(r"[*`#]", "", text).replace("'", "").replace('"', "").replace("\n", " ")[:450]
    lang_code = "hi-IN"
    if "Telugu" in lang_choice:
        lang_code = "te-IN"
    elif lang_choice == "English":
        lang_code = "en-IN"
    components.html(f"""
        <script>
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance("{clean}");
                u.lang = "{lang_code}";
                u.rate = 1.02;
                window.speechSynthesis.speak(u);
            }}
        </script>
    """, height=0)

def smart_fallback_thinking(seller_msg: str, state: dict) -> str:
    """Calculates a real dynamic counter-offer when API is unavailable."""
    nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", seller_msg)]
    max_b = int(state["max_budget"])
    target = min(int(state["target_price"]), max_b)
    quoted = int(state["quoted_price"])

    current_offer = nums[0] if nums else max(target, int((quoted + target) / 2))
    if current_offer <= max_b:
        counter = max(target, int(current_offer * 0.95))
        counter = min(counter, max_b)
        return (
            f"Main BachatAI hoon (customer ki permission se). Aapka ₹{current_offer:,} ka offer suna, "
            f"agar hum ₹{counter:,} mein deal kar lein toh abhi payment pakka kar sakte hain."
        )
    else:
        counter = min(max_b, max(target, int((target + max_b) / 2)))
        return (
            f"Main BachatAI hoon (customer ki permission se). ₹{current_offer:,} hamare budget se upar hai. "
            f"Hum ₹{counter:,} tak aa sakte hain—kya isme {state['product_name']} ho sakta hai?"
        )

defaults = {
    "step": "intro",  # intro -> setup -> live
    "product": "Smartphone",
    "quoted": 15000,
    "target": 11500,
    "max_budget": 12500,
    "strategy": "Strategic",
    "language": "Auto (Hindi / English / Telugu / Hinglish)",
    "chat": [],
    "last_reply": "",
    "saved_total": 0
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# --- STEP 1: INTRO SCREEN ---
if st.session_state.step == "intro":
    st.markdown(f"""
    <div class="hero-box">
        <div style="font-size:2.2rem;">🧠 ₹</div>
        <div class="title-text">BachatAI</div>
        <div style="color:#10b981; font-weight:700; margin-bottom:10px;">Har Deal Mein Bachat!</div>
        <div class="sub-text">
            Aapka personal AI bargaining agent jo dukaanwale ki baat sunta hai, samajhta hai,
            aapke <b>Strict Max Budget</b> ke andar reh kar smart counter-offer deta hai, aur bol kar bargain karta hai.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.saved_total > 0:
        st.success(f"💰 Total Bachat So Far: ₹{st.session_state.saved_total:,}")

    if st.button("🚀 Start Now"):
        st.session_state.step = "setup"
        st.rerun()

# --- STEP 2: SIMPLE DETAILS FORM ---
elif st.session_state.step == "setup":
    st.markdown("### 📝 Deal Details Enter Karein")
    st.session_state.product = st.text_input("Product Name", value=st.session_state.product)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.session_state.quoted = st.number_input("Quoted Price (₹)", min_value=1, value=int(st.session_state.quoted), step=100)
    with c2:
        st.session_state.target = st.number_input("Target Price (₹)", min_value=1, value=int(st.session_state.target), step=100)
    with c3:
        st.session_state.max_budget = st.number_input("Max Budget (₹)", min_value=1, value=int(st.session_state.max_budget), step=100)

    c4, c5 = st.columns(2)
    with c4:
        st.session_state.strategy = st.selectbox("Style", ["Strategic", "Friendly", "Professional", "Firm"])
    with c5:
        st.session_state.language = st.selectbox("Language", [
            "Auto (Hindi / English / Telugu / Hinglish)", "Hindi", "Telugu", "English", "Hinglish"
        ])

    if st.button("🤝 Start Bargaining"):
        opening = (
            f"Namaste! Main BachatAI hoon, customer ki permission se baat kar raha hoon. "
            f"Hum {st.session_state.product} ke liye ₹{st.session_state.target:,} ke aas-paas best deal chahte hain, "
            f"aur hamari strict limit ₹{st.session_state.max_budget:,} hai. Aap best final rate kya denge?"
        )
        st.session_state.chat = [{"role": "ai", "text": opening}]
        st.session_state.last_reply = opening
        st.session_state.step = "live"
        st.rerun()

# --- STEP 3: LIVE BARGAINING ---
elif st.session_state.step == "live":
    st.markdown(f"### 🎙️ Live: {st.session_state.product}")
    st.caption(f"Target: ₹{st.session_state.target:,} | Strict Max Budget: ₹{st.session_state.max_budget:,} | Style: {st.session_state.strategy}")

    for item in st.session_state.chat:
        if item["role"] == "seller":
            st.markdown(f'<div class="bubble-seller"><b>🛒 Shopkeeper:</b><br>{item["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-ai"><b>🧠 BachatAI:</b><br>{item["text"]}</div>', unsafe_allow_html=True)

    if st.session_state.last_reply:
        if st.button("🔊 Agent Ko Bolne Dein"):
            speak_text(st.session_state.last_reply, st.session_state.language)

    st.markdown("---")
    audio_in = st.audio_input("🎤 Mic se dukaanwale ki baat record karein")
    text_in = st.text_input("Ya dukaanwale ki baat yahan likhein", placeholder="e.g., ₹14,000 se kam nahi hoga")

    if st.button("⚡ Socho Aur Jawab Do"):
        if not audio_in and not text_in.strip():
            st.warning("Pehle mic record karein ya text likhein.")
        else:
            with st.spinner("BachatAI soch raha hai..."):
                hist = "\n".join([f"{m['role']}: {m['text']}" for m in st.session_state.chat[-6:]])
                prompt = f"""
You are BachatAI ("Har Deal Mein Bachat!"), an intelligent personal AI bargaining agent for a customer in India.
Product: {st.session_state.product}
Initial Quoted Price: ₹{st.session_state.quoted}
Customer Target Price: ₹{st.session_state.target}
STRICT MAXIMUM BUDGET: ₹{st.session_state.max_budget} (NEVER accept or propose accepting above ₹{st.session_state.max_budget} without explicit permission).
Strategy: {st.session_state.strategy}
Language: {st.session_state.language} (adapt naturally across Hindi, English, Telugu, Hinglish).

Think step-by-step about the shopkeeper's offer, whether they are flexible or firm, and what smart counter-offer or extra benefit makes sense.
Identify yourself briefly as BachatAI acting with customer's permission. Do not claim certainty about private thoughts. Keep response natural, concise, and ready to speak aloud.

Conversation so far:
{hist}
User note: {text_in if text_in.strip() else "Voice audio attached."}
"""
                reply = ""
                if model:
                    try:
                        if audio_in is not None:
                            parts = [prompt, {"mime_type": audio_in.type or "audio/wav", "data": audio_in.getvalue()}]
                        else:
                            parts = [prompt]
                        res = model.generate_content(parts)
                        reply = (res.text or "").strip()
                    except Exception:
                        reply = ""

                if not reply:
                    reply = smart_fallback_thinking(text_in, {
                        "product_name": st.session_state.product,
                        "quoted_price": st.session_state.quoted,
                        "target_price": st.session_state.target,
                        "max_budget": st.session_state.max_budget
                    })

                seller_display = text_in.strip() if text_in.strip() else "🎤 [Voice Recorded]"
                st.session_state.chat.append({"role": "seller", "text": seller_display})
                st.session_state.chat.append({"role": "ai", "text": reply})
                st.session_state.last_reply = reply
                st.rerun()

    st.markdown("---")
    final_deal = st.number_input("Final Deal Price (₹)", min_value=1, value=min(st.session_state.max_budget, st.session_state.quoted), step=100)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("✅ Deal Pakki"):
            if final_deal > st.session_state.max_budget:
                st.error(f"₹{final_deal:,} aapke Max Budget (₹{st.session_state.max_budget:,}) se zyada hai!")
            else:
                saved = max(0, st.session_state.quoted - final_deal)
                st.session_state.saved_total += saved
                st.success(f"Deal Done at ₹{final_deal:,}! Bachat: ₹{saved:,} (Total Saved: ₹{st.session_state.saved_total:,})")
    with col_b:
        if st.button("🔄 Nayi Deal"):
            st.session_state.chat = []
            st.session_state.last_reply = ""
            st.session_state.step = "setup"
            st.rerun()
