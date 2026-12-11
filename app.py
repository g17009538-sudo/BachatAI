import re
import streamlit as st
import streamlit.components.v1 as components

# --- Safe Dual-SDK Import (Never crashes on ImportError) ---
GENAI_MODE = None
client = None
legacy_model = None

try:
    from google import genai
    from google.genai import types
    GENAI_MODE = "new"
except Exception:
    try:
        import google.generativeai as legacy_genai
        GENAI_MODE = "legacy"
    except Exception:
        GENAI_MODE = "none"

st.set_page_config(
    page_title="BachatAI - JARVIS Bargaining Agent",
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

api_key = ""
try:
    api_key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    api_key = ""

if api_key:
    try:
        if GENAI_MODE == "new":
            client = genai.Client(api_key=api_key)
        elif GENAI_MODE == "legacy":
            legacy_genai.configure(api_key=api_key)
            legacy_model = legacy_genai.GenerativeModel("gemini-2.5-flash")
    except Exception:
        client = None
        legacy_model = None


def get_lang_code(lang_choice: str) -> str:
    if "Telugu" in lang_choice:
        return "te-IN"
    if lang_choice == "English":
        return "en-IN"
    return "hi-IN"


def jarvis_live_console(ai_speak_text: str, lang_choice: str, nonce: int, auto_speak: bool):
    clean_speak = re.sub(r"[*`#]", "", ai_speak_text).replace("'", "").replace('"', "").replace("\n", " ")[:500]
    lang_code = get_lang_code(lang_choice)
    auto_flag = "true" if auto_speak else "false"

    components.html(f"""
    <div id="jarvis_box_{nonce}" style="
        background:#0b162a;
        border:1px solid rgba(16,185,129,0.5);
        border-radius:16px;
        padding:14px;
        color:#e2e8f0;
        font-family:sans-serif;
    ">
        <div style="display:flex; align-items:center; justify-content:space-between; gap:10px; margin-bottom:10px;">
            <span id="jarvis_status" style="font-size:0.9rem; font-weight:700; color:#10b981;">
                🟢 JARVIS Ready — Mic click karke seedha bolein
            </span>
            <button id="jarvis_mic_btn" type="button" style="
                background:linear-gradient(90deg,#10b981,#059669);
                color:#03110b;
                border:none;
                border-radius:10px;
                padding:8px 14px;
                font-weight:800;
                cursor:pointer;
            ">🎙️ Bolna Shuru</button>
        </div>
        <div id="jarvis_live_transcript" style="
            min-height:24px;
            font-size:0.92rem;
            color:#93c5fd;
            font-style:italic;
        "></div>
    </div>

    <script>
    (function() {{
        const statusEl = document.getElementById("jarvis_status");
        const liveEl = document.getElementById("jarvis_live_transcript");
        const btn = document.getElementById("jarvis_mic_btn");
        const lang = "{lang_code}";
        const toSpeak = "{clean_speak}";
        const autoSpeak = {auto_flag};

        function speakReply(txt) {{
            if (!txt || !('speechSynthesis' in window)) return;
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance(txt);
            u.lang = lang;
            u.rate = 1.03;
            window.speechSynthesis.speak(u);
        }}

        if (autoSpeak && toSpeak) {{
            setTimeout(() => speakReply(toSpeak), 150);
        }}

        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRec) {{
            statusEl.innerText = "⚠️ Is browser mein live mic API nahi hai—neeche text se bolein.";
            btn.disabled = true;
            return;
        }}

        const rec = new SpeechRec();
        rec.lang = lang;
        rec.interimResults = true;
        rec.maxAlternatives = 1;

        let finalTranscript = "";
        let silenceTimer = null;
        let sent = false;

        function pushToStreamlit(spokenText) {{
            if (sent || !spokenText.trim()) return;
            sent = true;
            statusEl.innerText = "⚡ JARVIS sun chuka hai, jawab soch raha hai...";
            try {{
                const inputs = window.parent.document.querySelectorAll('input[type="text"]');
                for (let inp of inputs) {{
                    const ph = inp.getAttribute("placeholder") || "";
                    if (ph.includes("JARVIS_VOICE_BRIDGE")) {{
                        const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
                        nativeSetter.call(inp, spokenText.trim());
                        inp.dispatchEvent(new Event("input", {{ bubbles: true }}));
                        inp.dispatchEvent(new Event("change", {{ bubbles: true }}));
                        break;
                    }}
                }}
                const btns = window.parent.document.querySelectorAll('button');
                for (let b of btns) {{
                    if (b.innerText && b.innerText.includes("Send to JARVIS")) {{
                        setTimeout(() => b.click(), 120);
                        break;
                    }}
                }}
            }} catch (e) {{
                liveEl.innerText = "Spoken: " + spokenText;
            }}
        }}

        btn.onclick = function() {{
            if ('speechSynthesis' in window) window.speechSynthesis.cancel();
            finalTranscript = "";
            sent = false;
            liveEl.innerText = "";
            statusEl.innerText = "👂 Sun raha hoon... seedha boliye!";
            btn.innerText = "👂 Listening...";
            try {{
                rec.start();
            }} catch (e) {{}}
        }};

        rec.onresult = function(event) {{
            let interim = "";
            for (let i = event.resultIndex; i < event.results.length; i++) {{
                const t = event.results[i][0].transcript;
                if (event.results[i].isFinal) {{
                    finalTranscript += t + " ";
                }} else {{
                    interim += t;
                }}
            }}
            const combined = (finalTranscript + interim).trim();
            liveEl.innerText = "Sunai diya: " + combined;

            clearTimeout(silenceTimer);
            silenceTimer = setTimeout(() => {{
                if (combined.length > 0) {{
                    try {{ rec.stop(); }} catch (e) {{}}
                    pushToStreamlit(combined);
                }}
            }}, 1400);
        }};

        rec.onerror = function(ev) {{
            statusEl.innerText = "⚠️ Mic error (" + ev.error + ") — dobara tap karein ya neeche likhein.";
            btn.innerText = "🎙️ Bolna Shuru";
        }};

        rec.onend = function() {{
            btn.innerText = "🎙️ Bolna Shuru";
            const textNow = finalTranscript.trim() || liveEl.innerText.replace(/^Sunai diya:\\s*/i, "").trim();
            if (textNow && !sent) {{
                pushToStreamlit(textNow);
            }}
        }};
    }})();
    </script>
    """, height=115)


def fallback_counter(seller_text: str, turn_num: int, product: str, quoted: int, target: int, max_b: int) -> str:
    nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", seller_text)]
    safe_target = min(target, max_b)
    if nums:
        offer = nums[0]
        if offer > max_b:
            step_offer = min(max_b, max(safe_target, int((safe_target + max_b) / 2)))
            return (
                f"Main BachatAI hoon, customer ki permission se baat kar raha hoon. "
                f"₹{offer:,} hamare max budget ₹{max_b:,} se upar hai. Hum {product} ke liye ₹{step_offer:,} offer kar rahe hain."
            )
        better = max(safe_target, min(max_b, int(offer * 0.94)))
        return (
            f"Main BachatAI hoon, customer ki permission se baat kar raha hoon. "
            f"Aapne ₹{offer:,} kaha—agar hum ₹{better:,} mein deal kar lein toh abhi pakka kar sakte hain."
        )
    step_val = min(max_b, safe_target + ((max_b - safe_target) // 3))
    return (
        f"Main BachatAI hoon, customer ki permission se baat kar raha hoon. "
        f"Aapne kaha: '{seller_text}'. {product} ke liye aapka best final rate kya hoga? Hum ₹{step_val:,} ke aas-paas chahte hain."
    )


def generate_jarvis_reply(state: dict, seller_text: str) -> str:
    turn_num = len([m for m in state["chat"] if m["role"] == "ai"]) + 1
    history_lines = "\n".join([f"{m['role'].upper()}: {m['text']}" for m in state["chat"][-8:]])

    prompt = f"""
You are BachatAI ("Har Deal Mein Bachat!"), acting like a sharp, natural, JARVIS-style personal AI bargaining agent in real-time voice conversation on behalf of an Indian customer.
Turn: {turn_num}
Product: {state['product']}
Quoted Price: ₹{state['quoted']}
Target Price: ₹{state['target']}
STRICT MAXIMUM BUDGET: ₹{state['max_budget']} (NEVER agree to or propose accepting above ₹{state['max_budget']} without explicit permission to increase budget).
Strategy: {state['strategy']}
Language Preference: {state['language']} (match the shopkeeper's spoken language across Hindi, Telugu, English, or Hinglish; handle language switching smoothly).

Rules:
- Respond naturally, directly, and dynamically to what the shopkeeper just said—never repeat the exact same answer.
- Briefly identify yourself as BachatAI acting with the customer's permission when negotiating directly.
- Do not claim certainty about the shopkeeper's private thoughts; estimate flexibility vs firmness naturally.
- Keep it crisp (2-3 natural spoken sentences) so it sounds great when spoken aloud by TTS.

Conversation so far:
{history_lines if history_lines else "Negotiation just started."}

Shopkeeper just said: "{seller_text}"
"""
    if GENAI_MODE == "new" and client is not None:
        try:
            res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
            out = (res.text or "").strip()
            if out:
                return out
        except Exception:
            pass
    elif GENAI_MODE == "legacy" and legacy_model is not None:
        try:
            res = legacy_model.generate_content(prompt)
            out = (res.text or "").strip()
            if out:
                return out
        except Exception:
            pass

    return fallback_counter(
        seller_text,
        turn_num,
        state["product"],
        int(state["quoted"]),
        int(state["target"]),
        int(state["max_budget"]),
    )


defaults = {
    "step": "intro",
    "product": "Smartphone",
    "quoted": 15000,
    "target": 11500,
    "max_budget": 12500,
    "strategy": "Strategic",
    "language": "Auto (Hindi / English / Telugu / Hinglish)",
    "chat": [],
    "last_handled_msg": "",
    "saved_total": 0,
    "nonce": 0,
    "auto_speak": True,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


if st.session_state.step == "intro":
    st.markdown("""
    <div class="hero-box">
        <div style="font-size:2.2rem;">🧠 ₹</div>
        <div class="title-text">BachatAI</div>
        <div style="color:#10b981; font-weight:700; margin-bottom:10px;">Har Deal Mein Bachat!</div>
        <div class="sub-text">
            Aapka JARVIS-style AI bargaining agent jo seedha boli hui baat sunta hai,
            samajhta hai, aur aapke <b>Max Budget</b> ke andar reh kar real-time bargain karta hai.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.saved_total > 0:
        st.success(f"💰 Total Bachat: ₹{st.session_state.saved_total:,}")

    if st.button("🚀 Start Now"):
        st.session_state.step = "setup"
        st.rerun()

elif st.session_state.step == "setup":
    st.markdown("### 📝 Deal Details")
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
            f"Hum {st.session_state.product} ke liye ₹{st.session_state.target:,} target aur "
            f"₹{st.session_state.max_budget:,} max budget ke saath deal chahte hain. Aap best rate kya denge?"
        )
        st.session_state.chat = [{"role": "ai", "text": opening}]
        st.session_state.last_handled_msg = ""
        st.session_state.nonce += 1
        st.session_state.step = "live"
        st.rerun()

elif st.session_state.step == "live":
    st.markdown(f"### 🧠 {st.session_state.product} — Live Agent")
    st.caption(f"Target: ₹{st.session_state.target:,} • Max Budget: ₹{st.session_state.max_budget:,} • {st.session_state.strategy}")

    for m in st.session_state.chat:
        if m["role"] == "seller":
            st.markdown(f'<div class="bubble-seller"><b>🛒 Shopkeeper:</b><br>{m["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="bubble-ai"><b>🧠 BachatAI:</b><br>{m["text"]}</div>', unsafe_allow_html=True)

    latest_ai = next((m["text"] for m in reversed(st.session_state.chat) if m["role"] == "ai"), "")
    jarvis_live_console(latest_ai, st.session_state.language, st.session_state.nonce, st.session_state.auto_speak)

    spoken_bridge = st.text_input(
        "Live Spoken / Backup Input",
        key=f"voice_bridge_{st.session_state.nonce}",
        placeholder="JARVIS_VOICE_BRIDGE — mic se bolein ya yahan likhein",
        label_visibility="collapsed"
    )
    if st.button("⚡ Send to JARVIS"):
        clean_in = (spoken_bridge or "").strip()
        if clean_in and clean_in != st.session_state.last_handled_msg:
            st.session_state.last_handled_msg = clean_in
            with st.spinner("JARVIS soch kar jawab de raha hai..."):
                reply = generate_jarvis_reply(st.session_state, clean_in)
                st.session_state.chat.append({"role": "seller", "text": clean_in})
                st.session_state.chat.append({"role": "ai", "text": reply})
                st.session_state.nonce += 1
                st.rerun()

    st.markdown("---")
    c_deal, c_ctrl = st.columns(2)
    with c_deal:
        final_p = st.number_input("Final Price (₹)", min_value=1, value=min(int(st.session_state.max_budget), int(st.session_state.quoted)), step=100)
        if st.button("✅ Deal Pakki"):
            if final_p > st.session_state.max_budget:
                st.error(f"Max budget ₹{st.session_state.max_budget:,} se zyada hai!")
            else:
                saved = max(0, int(st.session_state.quoted) - int(final_p))
                st.session_state.saved_total += saved
                st.success(f"Saved ₹{saved:,}! Total Bachat: ₹{st.session_state.saved_total:,}")
    with c_ctrl:
        st.session_state.auto_speak = st.toggle("🔊 JARVIS Voice", value=st.session_state.auto_speak)
        if st.button("🔄 Nayi Deal"):
            st.session_state.chat = []
            st.session_state.last_handled_msg = ""
            st.session_state.nonce += 1
            st.session_state.step = "setup"
            st.rerun()
