import streamlit as st
import datetime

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
        padding: 20px;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 20px rgba(16, 185, 129, 0.15);
    }
    .brand-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #10b981;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .brand-tagline {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-top: 4px;
    }

    .stat-card {
        background-color: #0f1c34;
        border: 1px solid #1e293b;
        border-radius: 16px;
        padding: 16px;
        text-align: center;
        margin-bottom: 12px;
    }
    .stat-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #10b981;
    }
    .stat-label {
        font-size: 0.8rem;
        color: #94a3b8;
    }

    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: #04100b;
        font-weight: 700;
        border: none;
        border-radius: 14px;
        padding: 12px 18px;
        width: 100%;
        transition: 0.2s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- 2. SESSION STATE INITIALIZATION ---
defaults = {
    "page": "Dashboard",
    "total_saved": 0,
    "deals_count": 0,
    "history": [],
    "product_name": "Smartphone",
    "category": "Electronics & Smartphones",
    "quoted_price": 15000,
    "target_price": 11500,
    "max_budget": 12500,
    "condition": "New",
    "strategy": "Strategic",
    "language": "Auto (Hindi / English / Telugu / Hinglish)",
    "mode": "Live AI Agent (Direct Bargain)"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# --- 3. BRAND HEADER ---
st.markdown("""
<div class="brand-header">
    <div style="font-size: 2rem;">🧠 ₹</div>
    <div class="brand-title">BachatAI</div>
    <div class="brand-tagline">Har Deal Mein Bachat! • Personal AI Bargaining Agent</div>
</div>
""", unsafe_allow_html=True)

# --- 4. TOP NAVIGATION PILLS ---
nav1, nav2, nav3 = st.columns(3)
with nav1:
    if st.button("🏠 Dashboard"):
        st.session_state.page = "Dashboard"
        st.rerun()
with nav2:
    if st.button("🤝 Start Deal"):
        st.session_state.page = "Setup"
        st.rerun()
with nav3:
    if st.button("📊 Savings"):
        st.session_state.page = "Savings"
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ==========================================
# PAGE 1: MAIN DASHBOARD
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
            <div class="stat-label">Deals Negotiated</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="stat-card" style="text-align: left; border-left: 4px solid #10b981;">
        <h4 style="margin:0 0 8px 0; color:#ffffff;">Ready to bargain at any local shop?</h4>
        <p style="margin:0; color:#94a3b8; font-size:0.9rem;">
            BachatAI listens to the shopkeeper in Hindi, Telugu, English, or Hinglish, calculates fair counter-offers, and protects your maximum budget.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚀 Start New Negotiation"):
        st.session_state.page = "Setup"
        st.rerun()

# ==========================================
# PAGE 2: NEGOTIATION SETUP
# ==========================================
elif st.session_state.page == "Setup":
    st.markdown("### ⚙️ Configure Your Deal")
    
    st.session_state.mode = st.radio(
        "Select Assistant Mode:",
        ["Live AI Agent (Direct Bargain)", "Personal Bargaining Coach (Private Tips)"]
    )

    col_a, col_b = st.columns(2)
    with col_a:
        st.session_state.product_name = st.text_input("Product Name", value=st.session_state.product_name)
        st.session_state.category = st.selectbox("Shop Category", [
            "Electronics & Smartphones", "Clothing & Fashion", "Shoes & Footwear",
            "Furniture", "Home Appliances", "Grocery & General Store", "Accessories"
        ])
        st.session_state.condition = st.selectbox("Product Condition", ["New", "Used / Refurbished"])

    with col_b:
        st.session_state.quoted_price = st.number_input("Shopkeeper's Quoted Price (₹)", min_value=1, value=st.session_state.quoted_price, step=100)
        st.session_state.target_price = st.number_input("Your Target Price (₹)", min_value=1, value=st.session_state.target_price, step=100)
        st.session_state.max_budget = st.number_input("Strict Maximum Budget (₹)", min_value=1, value=st.session_state.max_budget, step=100)

    extras = st.multiselect("Desired Extra Benefits:", [
        "Free Accessories (Cover/Tempered Glass)", "Extended Warranty", "Free Home Delivery", "Extra Cash Discount"
    ])

    col_c, col_d = st.columns(2)
    with col_c:
        st.session_state.strategy = st.selectbox("Negotiation Style", ["Strategic", "Friendly", "Professional", "Firm"])
    with col_d:
        st.session_state.language = st.selectbox("Voice & Language", [
            "Auto (Hindi / English / Telugu / Hinglish)", "Hindi", "Telugu", "English", "Hinglish"
        ])

    if st.session_state.target_price > st.session_state.max_budget:
        st.warning("⚠️ Note: Target price is higher than your Maximum Budget!")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("✅ Lock Settings & Proceed to Arena"):
        st.success(f"Settings locked for **{st.session_state.product_name}**! Strict Max Limit: **₹{st.session_state.max_budget}**.")
        st.info("Next Step: We will connect the Real Gemini AI Brain + Live Voice here!")

# ==========================================
# PAGE 3: SAVINGS TRACKER
# ==========================================
elif st.session_state.page == "Savings":
    st.markdown("### 📊 Verified Savings Tracker")
    if not st.session_state.history:
        st.info("No completed deals yet. Complete a negotiation to see verified savings here!")
    else:
        for item in st.session_state.history:
            st.markdown(f"- **{item['product']}**: Quoted ₹{item['quoted']} → Final ₹{item['final']} (**Saved ₹{item['saved']}**)")
  
