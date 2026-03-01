import datetime as dt
import os

import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="NAWIA Dashboard", layout="wide")
st.title("NAWIA Public Dashboard")
st.caption("Aggregated public metrics only. No PII, no exact GPS.")

city = st.text_input("City", value="Dharamshala")
col1, col2 = st.columns(2)
with col1:
    from_date = st.date_input("From", value=dt.date.today() - dt.timedelta(days=30))
with col2:
    to_date = st.date_input("To", value=dt.date.today())

if from_date > to_date:
    st.error("From date must be before To date")
    st.stop()

params = {"from": from_date.isoformat(), "to": to_date.isoformat()}

overview_url = f"{API_BASE_URL}/v1/public/cities/{city}/overview"
zones_url = f"{API_BASE_URL}/v1/public/cities/{city}/zones"

try:
    overview = requests.get(overview_url, params=params, timeout=15).json()
    zones = requests.get(zones_url, params=params, timeout=15).json()
except Exception as exc:
    st.error(f"Failed to fetch API data: {exc}")
    st.stop()

m1, m2, m3 = st.columns(3)
m1.metric("Rescues", overview.get("rescue_count", 0))
m2.metric("Sterilizations", overview.get("sterilizations_total", 0))
m3.metric("Vaccinations", overview.get("rabies_vaccinations_total", 0))

st.subheader("Overview")
st.json(overview)

if zones:
    df = pd.DataFrame(zones)
    st.subheader("Zone metrics")
    st.bar_chart(df.set_index("zone_name")[["rescue_count", "sterilizations_total", "rabies_vaccinations_total"]])
    st.dataframe(df, use_container_width=True)
else:
    st.info("No zone data yet")
