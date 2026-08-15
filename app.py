import streamlit as st
import pandas as pd
import requests

st.set_page_config(page_title="Forex Fundamental Bias Calculator", layout="wide")

st.title("📊 Forex Fundamental Bias Calculator")

# Comprehensive High-Impact Event Master Library
FULL_HIGH_IMPACT_EVENTS = [
    # USD
    {"country": "USD", "title": "Non-Farm Employment Change (NFP)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Unemployment Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Consumer Price Index (CPI m/m & y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Core CPI (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Core PCE Price Index (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Federal Funds Rate / FOMC Statement", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Retail Sales (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "ISM Manufacturing PMI", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "ISM Services PMI", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "Advance GDP (q/q)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "USD", "title": "PPI (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # EUR
    {"country": "EUR", "title": "ECB Main Refinancing Rate / Press Conference", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "EUR", "title": "CPI Flash Estimate (y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "EUR", "title": "German Flash Manufacturing PMI", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "EUR", "title": "German ifo Business Climate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "EUR", "title": "German ZEW Economic Sentiment", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # GBP
    {"country": "GBP", "title": "Official Bank Rate / Monetary Policy Summary", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "GBP", "title": "CPI (y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "GBP", "title": "Employment Change / Unemployment Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "GBP", "title": "Retail Sales (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "GBP", "title": "GDP (m/m & q/q)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # CAD
    {"country": "CAD", "title": "BOC Rate Statement / Overnight Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "CAD", "title": "Employment Change & Unemployment Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "CAD", "title": "CPI (m/m & y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "CAD", "title": "Retail Sales (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "CAD", "title": "GDP (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # AUD
    {"country": "AUD", "title": "RBA Rate Statement & Cash Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "AUD", "title": "Employment Change & Unemployment Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "AUD", "title": "CPI (q/q & y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "AUD", "title": "Retail Sales (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # NZD
    {"country": "NZD", "title": "RBNZ Official Cash Rate & Statement", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "NZD", "title": "CPI (q/q)", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "NZD", "title": "Employment Change (q/q)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # JPY
    {"country": "JPY", "title": "BOJ Policy Rate & Monetary Policy Statement", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "JPY", "title": "National Core CPI (y/y)", "impact": "High", "actual": "", "forecast": "", "previous": ""},

    # CHF
    {"country": "CHF", "title": "SNB Monetary Policy Assessment & Rate", "impact": "High", "actual": "", "forecast": "", "previous": ""},
    {"country": "CHF", "title": "CPI (m/m)", "impact": "High", "actual": "", "forecast": "", "previous": ""}
]

@st.cache_data(ttl=300)
def fetch_calendar_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    # Fetch dynamic online data
    primary_url = "https://api.npoint.io/46c0d58aa35a1a1f09d8"
    try:
        res = requests.get(primary_url, headers=headers, timeout=5)
        if res.status_code == 200 and isinstance(res.json(), list):
            fetched_data = res.json()
            if len(fetched_data) > 0:
                return fetched_data
    except Exception:
        pass

    # Use comprehensive master list if live stream is quiet
    return FULL_HIGH_IMPACT_EVENTS

# ---------------------------------------------------------
# Run Mode Setup
# ---------------------------------------------------------
mode = st.radio(
    "Select Source Mode:",
    ["⚡ Live Data (Auto)", "✍️ Manual Input"],
    horizontal=True
)

actual_val, forecast_val, previous_val = None, None, None
selected_currency = "USD"

if mode == "⚡ Live Data (Auto)":
    events = fetch_calendar_data()
    df = pd.DataFrame(events)

    col_map = {'currency': 'country', "event": "title"}
    df = df.rename(columns=col_map)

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
            forecast_val = event_row.get('forecast', event_row.get('estimate'))
            previous_val = event_row.get('previous')

            col1, col2, col3 = st.columns(3)
            
            # Interactive fields if value is missing from feed
            if not actual_val or str(actual_val).strip() == "":
                actual_val = col1.text_input("Actual (Enter Value):", "")
            else:
                col1.metric("Actual", str(actual_val))

            if not forecast_val or str(forecast_val).strip() == "":
                forecast_val = col2.text_input("Forecast (Enter Value):", "")
            else:
                col2.metric("Forecast", str(forecast_val))

            if not previous_val or str(previous_val).strip() == "":
                previous_val = col3.text_input("Previous (Enter Value):", "")
            else:
                col3.metric("Previous", str(previous_val))
        else:
            st.warning(f"No events found for {selected_currency}.")

else:
    st.info("Input custom economic numbers manually below (leave blank if unavailable):")
    selected_currency = st.text_input("Currency Symbol (e.g., USD, EUR):", "USD")
    col1, col2, col3 = st.columns(3)
    actual_val = col1.text_input("Actual Value", "")
    forecast_val = col2.text_input("Forecast Value", "")
    previous_val = col3.text_input("Previous Value", "")

# ---------------------------------------------------------
# Parser & Flexible Missing-Data Bias Logic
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

    # Scenario 1: Actual and Forecast both exist (Standard)
    if act is not None and fc is not None:
        if act > fc:
            st.success(f"🟢 **BULLISH BIAS** for {selected_currency} — Actual release ({act}) came in higher than Forecast ({fc}).")
        elif act < fc:
            st.error(f"🔴 **BEARISH BIAS** for {selected_currency} — Actual release ({act}) came in lower than Forecast ({fc}).")
        else:
            st.warning(f"🟡 **NEUTRAL BIAS** for {selected_currency} — Actual release ({act}) matched Forecast ({fc}) exactly.")

    # Scenario 2: Actual is missing (Pending release), but Forecast and Previous exist
    elif act is None and fc is not None and prev is not None:
        st.info("ℹ️ **Actual value is pending release.** Calculating Market Expectation Bias (Forecast vs. Previous):")
        if fc > prev:
            st.success(f"🟢 **EXPECTED BULLISH BIAS** for {selected_currency} — Market expects growth (Forecast {fc} > Previous {prev}).")
        elif fc < prev:
            st.error(f"🔴 **EXPECTED BEARISH BIAS** for {selected_currency} — Market expects decline (Forecast {fc} < Previous {prev}).")
        else:
            st.warning(f"🟡 **EXPECTED NEUTRAL BIAS** for {selected_currency} — Forecast ({fc}) matches Previous ({prev}).")

    # Scenario 3: Forecast is missing, but Actual and Previous exist
    elif act is not None and fc is None and prev is not None:
        st.info("ℹ️ **No Forecast value provided.** Comparing Actual release against Previous data:")
        if act > prev:
            st.success(f"🟢 **BULLISH BIAS** for {selected_currency} — Actual release ({act}) improved over Previous ({prev}).")
        elif act < prev:
            st.error(f"🔴 **BEARISH BIAS** for {selected_currency} — Actual release ({act}) declined from Previous ({prev}).")
        else:
            st.warning(f"🟡 **NEUTRAL BIAS** for {selected_currency} — Actual release ({act}) matches Previous ({prev}).")

    # Scenario 4: Insufficient Data
    else:
        st.warning("⚠️ **Insufficient Data:** Please provide at least two metrics (e.g., Actual & Forecast, or Forecast & Previous) to compute a directional bias.")