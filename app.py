import streamlit as st
import pandas as pd
import requests
import xml.etree.ElementTree as ET

st.set_page_config(page_title="Forex Fundamental Bias Calculator", layout="wide")

st.title("📊 Forex Fundamental Bias Calculator")

# ---------------------------------------------------------
# Helper: Fetch Calendar Data via Forex Factory XML Feed
# ---------------------------------------------------------
@st.cache_data(ttl=300)
def fetch_xml_calendar():
    """
    Fetches and parses Forex Factory's official weekly XML feed.
    """
    url = "https://www.forexfactory.com/ffcal_week_this.xml"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            events = []
            for item in root.findall('event'):
                events.append({
                    'title': item.findtext('title', ''),
                    'country': item.findtext('country', ''),
                    'date': item.findtext('date', ''),
                    'time': item.findtext('time', ''),
                    'impact': item.findtext('impact', ''),
                    'forecast': item.findtext('forecast', ''),
                    'previous': item.findtext('previous', ''),
                    'actual': item.findtext('actual', '')
                })
            return events
    except Exception as e:
        pass
    return None

# ---------------------------------------------------------
# Run Mode Setup
# ---------------------------------------------------------
mode = st.radio(
    "Select Source Mode:",
    ["⚡ Live Data (Auto - Forex Factory)", "✍️ Manual Input"],
    horizontal=True
)

actual_val, forecast_val, previous_val = None, None, None
selected_currency = "USD"

if mode == "⚡ Live Data (Auto - Forex Factory)":
    events = fetch_xml_calendar()
    
    if events:
        df = pd.DataFrame(events)
        
        # High Impact Filter
        only_high_impact = st.checkbox("🔴 Show High-Impact (Red Folder) Events Only", value=True)
        if only_high_impact and 'impact' in df.columns:
            df = df[df['impact'].astype(str).str.lower() == 'high']
            
        # Currency Selector
        currencies = sorted(df['country'].dropna().unique()) if 'country' in df.columns else []
        if currencies:
            selected_currency = st.selectbox("Select Currency:", currencies)
            currency_df = df[df['country'] == selected_currency]
            
            if not currency_df.empty:
                event_list = currency_df['title'].dropna().unique().tolist()
                selected_event = st.selectbox("Select Economic Event:", event_list)
                
                event_row = currency_df[currency_df['title'] == selected_event].iloc[0]
                actual_val = event_row.get('actual')
                forecast_val = event_row.get('forecast')
                previous_val = event_row.get('previous')
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Actual", str(actual_val) if actual_val else "Pending")
                col2.metric("Forecast", str(forecast_val) if forecast_val else "N/A")
                col3.metric("Previous", str(previous_val) if previous_val else "N/A")
            else:
                st.warning(f"No high-impact events found for {selected_currency} this week.")
        else:
            st.warning("No currency data extracted from live feed.")
    else:
        st.warning("⚠️ Could not reach Forex Factory XML feed. Please switch to **Manual Input** mode below.")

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