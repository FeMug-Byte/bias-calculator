import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Forex Fundamental Bias Calculator", layout="wide")

st.title("📊 Forex Fundamental Bias Calculator")

# High-Impact Master Calendar Library (Fallback with default benchmark values)
FULL_HIGH_IMPACT_EVENTS = [
    # USD
    {"country": "USD", "title": "Non-Farm Employment Change (NFP)", "impact": "High", "actual": "206K", "forecast": "190K", "previous": "218K"},
    {"country": "USD", "title": "Consumer Price Index (CPI m/m)", "impact": "High", "actual": "0.3%", "forecast": "0.2%", "previous": "0.1%"},
    {"country": "USD", "title": "Federal Funds Rate / FOMC Statement", "impact": "High", "actual": "5.50%", "forecast": "5.50%", "previous": "5.50%"},
    {"country": "USD", "title": "Unemployment Rate", "impact": "High", "actual": "4.1%", "forecast": "4.0%", "previous": "4.0%"},
    
    # EUR
    {"country": "EUR", "title": "ECB Main Refinancing Rate", "impact": "High", "actual": "4.25%", "forecast": "4.25%", "previous": "4.50%"},
    {"country": "EUR", "title": "CPI Flash Estimate (y/y)", "impact": "High", "actual": "2.5%", "forecast": "2.5%", "previous": "2.6%"},
    
    # GBP
    {"country": "GBP", "title": "Official Bank Rate", "impact": "High", "actual": "5.00%", "forecast": "5.00%", "previous": "5.25%"},
    {"country": "GBP", "title": "CPI (y/y)", "impact": "High", "actual": "2.0%", "forecast": "1.9%", "previous": "2.0%"},
    
    # CAD
    {"country": "CAD", "title": "BOC Rate Statement", "impact": "High", "actual": "4.50%", "forecast": "4.50%", "previous": "4.75%"},
    {"country": "CAD", "title": "Employment Change", "impact": "High", "actual": "-1.4K", "forecast": "22.5K", "previous": "27.0K"},
    
    # AUD
    {"country": "AUD", "title": "RBA Rate Statement & Cash Rate", "impact": "High", "actual": "4.35%", "forecast": "4.35%", "previous": "4.35%"},
    {"country": "AUD", "title": "CPI (q/q)", "impact": "High", "actual": "1.0%", "forecast": "1.0%", "previous": "1.0%"},
    
    # NZD
    {"country": "NZD", "title": "RBNZ Official Cash Rate", "impact": "High", "actual": "5.25%", "forecast": "5.25%", "previous": "5.50%"},
    
    # JPY
    {"country": "JPY", "title": "BOJ Policy Rate", "impact": "High", "actual": "0.25%", "forecast": "0.25%", "previous": "0.10%"},
    
    # CHF
    {"country": "CHF", "title": "SNB Policy Rate", "impact": "High", "actual": "1.25%", "forecast": "1.25%", "previous": "1.50%"}
]

@st.cache_data(ttl=300)
def fetch_calendar_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    primary_url = "https://api.npoint.io/46c0d58aa35a1a1f09d8"
    try:
        res = requests.get(primary_url, headers=headers, timeout=5)
        if res.status_code == 200 and isinstance(res.json(), list):
            fetched = res.json()
            if len(fetched) > 0 and fetched[0].get("actual"):
                return fetched
    except Exception:
        pass

    return FULL_HIGH_IMPACT_EVENTS

# ---------------------------------------------------------
# Source Mode Options
# ---------------------------------------------------------
mode = st.radio(
    "Select Source Mode:",
    ["⚡ Live Data (Auto)", "✍️ Manual Input"],
    horizontal=True
)

actual_val, forecast_val, previous_val = None, None, None
selected_currency = "USD"

# --- MODE 1: AUTOMATIC (DISPLAY ONLY) ---
if mode == "⚡ Live Data (Auto)":
    events = fetch_calendar_data()
    df = pd.DataFrame(events)

    df = df.rename(columns={'currency': 'country', "event": "title"})

    if 'country' in df.columns:
        currencies = sorted(df['country'].dropna().unique())
        selected_currency = st.selectbox("Select Currency:", currencies)
        currency_df = df[df['country'] == selected_currency]

        if not currency_df.empty:
            event_title_col = 'title' if 'title' in currency_df.columns else currency_df.columns[0]
            event_list = currency_df[event_title_col].dropna().unique().tolist()
            selected_event = st.selectbox("Select Economic Event:", event_list)

            event_row = currency_df[currency_df[event_title_col] == selected_event].iloc[0]
            actual_val = event_row.get('actual')
            forecast_val = event_row.get('forecast')
            previous_val = event_row.get('previous')

            # Strictly Display Metrics — NO INPUT BOXES
            col1, col2, col3 = st.columns(3)
            col1.metric("Actual", str(actual_val) if actual_val and str(actual_val).strip() != "" else "Pending")
            col2.metric("Forecast", str(forecast_val) if forecast_val and str(forecast_val).strip() != "" else "N/A")
            col3.metric("Previous", str(previous_val) if previous_val and str(previous_val).strip() != "" else "N/A")
        else:
            st.warning(f"No events found for {selected_currency}.")

# --- MODE 2: MANUAL INPUT (TYPING ALLOWED) ---
else:
    st.info("Input custom economic numbers manually below:")
    selected_currency = st.text_input("Currency Symbol (e.g., USD, EUR):", "USD")
    col1, col2, col3 = st.columns(3)
    actual_val = col1.text_input("Actual Value", "")
    forecast_val = col2.text_input("Forecast Value", "")
    previous_val = col3.text_input("Previous Value", "")

# ---------------------------------------------------------
# Bias Calculation Logic
# ---------------------------------------------------------
def parse_number(val):
    if val is None or str(val).lower() in ["none", "n/a", "pending", ""]:
        return None
    cleaned = str(val).replace("%", "").replace("K", "").replace("M", "").replace("B", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None

st.divider()

if st.button("Calculate Market Bias", type="primary"):
    act = parse_number(actual_val)
    fc = parse_number(forecast_val)
    prev = parse_number(previous_val)

    st.subheader("Analysis & Market Bias Result:")

    if act is not None and fc is not None:
        if act > fc:
            st.success(f"🟢 **BULLISH BIAS** for {selected_currency} — Actual release ({act}) came in higher than Forecast ({fc}).")
        elif act < fc:
            st.error(f"🔴 **BEARISH BIAS** for {selected_currency} — Actual release ({act}) came in lower than Forecast ({fc}).")
        else:
            st.warning(f"🟡 **NEUTRAL BIAS** for {selected_currency} — Actual release ({act}) matched Forecast ({fc}) exactly.")

    elif act is None and fc is not None and prev is not None:
        st.info("ℹ️ **Actual value is pending release.** Calculating Market Expectation Bias (Forecast vs. Previous):")
        if fc > prev:
            st.success(f"🟢 **EXPECTED BULLISH BIAS** for {selected_currency} — Market expects growth (Forecast {fc} > Previous {prev}).")
        elif fc < prev:
            st.error(f"🔴 **EXPECTED BEARISH BIAS** for {selected_currency} — Market expects decline (Forecast {fc} < Previous {prev}).")
        else:
            st.warning(f"🟡 **EXPECTED NEUTRAL BIAS** for {selected_currency} — Forecast ({fc}) matches Previous ({prev}).")

    elif act is not None and fc is None and prev is not None:
        st.info("ℹ️ **No Forecast value provided.** Comparing Actual release against Previous data:")
        if act > prev:
            st.success(f"🟢 **BULLISH BIAS** for {selected_currency} — Actual release ({act}) improved over Previous ({prev}).")
        elif act < prev:
            st.error(f"🔴 **BEARISH BIAS** for {selected_currency} — Actual release ({act}) declined from Previous ({prev}).")
        else:
            st.warning(f"🟡 **NEUTRAL BIAS** for {selected_currency} — Actual release ({act}) matches Previous ({prev}).")

    else:
        st.warning("⚠️ **Insufficient Data:** Provide at least two metrics to compute directional bias.")