import streamlit as st
from app.database.db import SessionLocal
from app.services.analytics import load_checks
from app.ml.anomaly_detector import detect_anomalies

with SessionLocal() as session:
    df = load_checks(session)

st.title("API Doctor")
st.write("Monitoring dashboard")

total = len(df)
st.metric("Total checks", total)

st.subheader("Check History")
st.dataframe(df.sort_values("checked_at", ascending=False))
successful = len(df[df["status"] == "up"])
failed = len(df[~df["status"].isin([ "up" , "invalid_url" ])])

left, right = st.columns(2)
left.metric("Successful", successful)
right.metric("Failed", failed)

st.line_chart(df[df["status"]=="up"], x="checked_at", y="response_time_ms", color="url")

st.subheader("Average response time")
ok = df[df["status"] == "up"]
url = st.selectbox("Choose a URL", ok["url"].unique())
average = ok[ok["url"] == url]["response_time_ms"].mean()
st.metric("Average response (ms)", round(average, 2))

st.subheader("Slowdown alerts")
anomalies = detect_anomalies(df)
if anomalies.empty:
    st.success("No slowdowns detected")
else:
    st.warning(f"{len(anomalies)} slowdowns detected")
    st.dataframe(anomalies.sort_values("checked_at", ascending=False))