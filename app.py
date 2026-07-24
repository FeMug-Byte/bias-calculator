import streamlit as st
st.set_page_config(
    page_title="Forex Fundamental Analysis & Market Bias Calculator",
    page_icon="📈",
    layout="centered"
)
import os
from google import genai

# Streamlit Page Config
st.set_page_config(page_title="Forex & Commodity Bias Calculator", page_icon="📈", layout="centered")

st.title("📈 Fundamental Analysis & Bias Engine")
st.caption("Calculate market bias based on economic data deviations (Actual vs Forecast vs Previous).")

st.divider()

# --- INPUT FORM ---
with st.form("news_input_form"):
    col1, col2 = st.columns(2)
    with col1:
        event_name = st.text_input("Event Name", value="Non-Farm Payrolls (NFP)")
        asset_class = st.selectbox("Asset / Market", ["Currency (e.g., USD, EUR)", "Crude Oil / Energy"])
    with col2:
        indicator_type = st.selectbox(
            "Indicator Metric Type", 
            ["Standard (Higher is Bullish - GDP, NFP, CPI)", "Inverted (Lower is Bullish - Unemployment, Oil Inventories)"]
        )
        currency_pair = st.text_input("Target Pair/Asset", value="GBP/USD")

    st.subheader("Numerical Data")
    c1, c2, c3 = st.columns(3)
    with c1:
        previous = st.number_input("Previous", value=150.0)
    with c2:
        forecast = st.number_input("Forecast", value=180.0)
    with c3:
        actual = st.number_input("Actual", value=260.0)

    submit_button = st.form_submit_button("Calculate Market Bias")

# --- CALCULATION LOGIC ---
if submit_button:
    st.divider()
    st.subheader("📊 Fundamental Calculation Results")

    # 1. Calculate Deviation Percentage
    if forecast != 0:
        deviation_pct = ((actual - forecast) / abs(forecast)) * 100
    else:
        deviation_pct = 0.0

    is_inverted = "Inverted" in indicator_type

    # 2. Determine Raw Bias Direction
    if actual == forecast:
        bias = "NEUTRAL / PRICED IN"
        color = "orange"
    elif (actual > forecast and not is_inverted) or (actual < forecast and is_inverted):
        bias = "BULLISH"
        color = "green"
    else:
        bias = "BEARISH"
        color = "red"

    # Display Metrics on Screen
    m1, m2, m3 = st.columns(3)
    m1.metric("Calculated Bias", bias)
    m2.metric("Forecast Deviation", f"{deviation_pct:+.2f}%")
    
    # Warning Check for "Sell the News"
    if (forecast > previous and actual > forecast) or (forecast < previous and actual < forecast):
        st.warning("⚠️ **Context Warning:** Data beat expectations, but the forecast was already higher than previous. Watch for 'Sell the News' profit-taking reversals!")

    # --- AI COMMENTARY GENERATION (GOOGLE GEMINI) ---
    st.subheader("🤖 AI Trade Analysis & Execution Plan")

    # Access Gemini API Key securely from environment
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key:
        st.info("💡 Note: Set your `GEMINI_API_KEY` environment variable to enable AI trade commentary summaries.")
    else:
        try:
            client = genai.Client(api_key=api_key)
            prompt = f"""
            You are an expert Forex and Commodities Fundamental Analyst. 
            Summarize the following economic release into a 3-bullet-point actionable trader commentary:
            
            - Event: {event_name}
            - Asset Class: {asset_class}
            - Target Pair: {currency_pair}
            - Previous: {previous} | Forecast: {forecast} | Actual: {actual}
            - Calculated Bias: {bias} (Deviation: {deviation_pct:.2f}%)
            
            Provide:
            1. Brief economic context on why this actual figure creates a {bias} bias.
            2. Recommended technical execution advice (mentioning the 15-30 minute rule).
            3. Risk management warning.
            """

            with st.spinner("Generating AI Analysis..."):
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt
                )
                st.markdown(response.text)

        except Exception as e:
            st.error(f"Error connecting to Gemini API: {e}")