from html import escape

import asyncio

from app.database.crud import save_check
from app.services.monitor import check_api
from app.ai.explainer import explain
import altair as alt
import streamlit as st
from streamlit import config

from app.database.db import SessionLocal, init_db
from app.ml.anomaly_detector import MIN_SAMPLES, detect_anomalies
from app.services.analytics import failure_rates, latency_stats, load_checks

# Colours for each mode
LIGHT = {
    "page": "#faf8f1", "panel": "#eaf4e4", "card": "#fffefa", "border": "#d5e6cd",
    "ink": "#1f2a22", "muted": "#5f6b62", "grid": "#e6eee1", "primary": "#3f8f4f",
    "line": "#2e7d46", "alert": "#c2410c", "hero_from": "#dcefd3", "hero_to": "#f1f8ec",
}
DARK = {
    "page": "#121a14", "panel": "#1d2a20", "card": "#18221b", "border": "#2f4234",
    "ink": "#eef3ea", "muted": "#a7b5a9", "grid": "#2a372d", "primary": "#6fbf7f",
    "line": "#7fcf8e", "alert": "#f08a4b", "hero_from": "#21372a", "hero_to": "#18251d",
}


def set_theme(dark: bool) -> None:
    """Switch Streamlit's own theme. It applies to everyone using this server."""
    colors = DARK if dark else LIGHT
    config.set_option("theme.base", "dark" if dark else "light")
    config.set_option("theme.primaryColor", colors["primary"])
    config.set_option("theme.backgroundColor", colors["page"])
    config.set_option("theme.secondaryBackgroundColor", colors["panel"])
    config.set_option("theme.textColor", colors["ink"])
    config.set_option("theme.borderColor", colors["border"])


DARK_MODE = config.get_option("theme.base") == "dark"
C = DARK if DARK_MODE else LIGHT

STYLE = f"""
<style>
.block-container {{max-width: 1150px; padding-top: 2.5rem;}}
.hero {{background: linear-gradient(120deg, {C["hero_from"]}, {C["hero_to"]});
        border: 1px solid {C["border"]}; border-radius: 18px;
        padding: 1.6rem 1.8rem; margin-bottom: 1.2rem;}}
.hero h1 {{margin: 0; padding: 0; font-size: 2rem; color: {C["ink"]};}}
.hero p {{margin: .35rem 0 0; color: {C["muted"]};}}
[data-testid="stMetric"] {{background: {C["card"]}; border: 1px solid {C["border"]};
        border-radius: 14px; padding: 1rem 1.2rem;}}
</style>
"""


def short_name(url: str) -> str:
    return url.removeprefix("https://").removeprefix("http://")


def latency_chart(data):
    """Response time of one URL, with slowdowns marked."""
    base = alt.Chart(data).encode(
        x=alt.X("check_number:Q", title="Check number (oldest to newest)",
                axis=alt.Axis(tickMinStep=1, grid=False)),
        y=alt.Y("response_time_ms:Q", title="ms"),
        tooltip=[
            alt.Tooltip("checked_at:T", title="Checked (IST)",
                        format="%d %b %Y, %H:%M:%S"),
            alt.Tooltip("response_time_ms:Q", title="Response (ms)", format=".2f"),
            alt.Tooltip("result:N", title="Result"),
        ],
    )
    line = base.mark_line(color=C["line"], strokeWidth=2)
    # Invisible large points, so hovering is easy
    hover = base.mark_point(size=120, opacity=0, filled=True)
    slow = base.transform_filter(alt.datum.result == "Slowdown").mark_point(
        shape="diamond", size=130, filled=True, color=C["alert"],
        stroke=C["page"], strokeWidth=2, opacity=1,
    )
    return (
        (line + hover + slow)
        .properties(height=220, background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(gridColor=C["grid"], domainColor=C["grid"], tickColor=C["grid"],
                        labelColor=C["muted"], titleColor=C["muted"])
    )


st.set_page_config(page_title="API Doctor", page_icon="🩺", layout="wide")
st.markdown(STYLE, unsafe_allow_html=True)

with st.container(horizontal=True, horizontal_alignment="right"):
    if st.button("☀️ Light mode" if DARK_MODE else "🌙 Dark mode"):
        set_theme(not DARK_MODE)
        st.rerun()  # the new theme is sent at the start of the next run

init_db()
url = st.text_input("URL to check")
if st.button("Check"):
    result = asyncio.run(check_api(url))
    with SessionLocal() as session:
        save_check(session,result)
    explanation = None
    if result["status"] not in ["up", "invalid_url"]:
        explanation = explain(result)
    # session_state survives reruns; ordinary variables don't
    st.session_state["last_check"] = (result, explanation)

if "last_check" in st.session_state:
    result, explanation = st.session_state["last_check"]
    st.caption(f"Last result for {result['url']}")
    if result["status"] == "up":
        st.success("API is up")
    elif result["status"] == "invalid_url":
        st.warning(result["error"])
    else:
        st.error(result["status"])
        st.write(explanation)

with SessionLocal() as session:
    df = load_checks(session)

if df.empty:
    st.title("API Doctor")
    st.info("No checks saved yet. Run: python -m app.services.collector")
    st.stop()

latest = df["checked_at"].max()
st.markdown(
    f'<div class="hero"><h1>🩺 API Doctor</h1>'
    f"<p>Monitoring {df['url'].nunique()} URLs. "
    f"Last check: {escape(latest.strftime('%d %b %Y, %H:%M'))} IST</p></div>",
    unsafe_allow_html=True,
)

choice = st.selectbox(
    "Show", ["All URLs", *sorted(df["url"].unique())],
)
if choice != "All URLs":
    shown = df[df["url"] == choice]
else:
    shown = df

ok = shown[shown["status"] == "up"].sort_values("checked_at")
failed = shown[~shown["status"].isin(["up", "invalid_url"])]
slowdowns = detect_anomalies(shown)

# Summary numbers
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total checks", len(shown))
c2.metric("Successful", len(ok))
c3.metric("Failed", len(failed))
c4.metric("Slowdowns", len(slowdowns))
c5.metric("Median response",
          f"{ok['response_time_ms'].median():.0f} ms" if len(ok) else "–")

overview, alerts, history = st.tabs(["📈 Response times", "⚠️ Alerts", "🗂️ History"])

with overview:
    if ok.empty:
        st.info("No successful checks to chart.")
    else:
        ok = ok.assign(
            check_number=ok.groupby("url").cumcount() + 1,
            result=ok.index.isin(slowdowns.index),
        )
        ok["result"] = ok["result"].map({True: "Slowdown", False: "Normal"})

        st.caption("Green line: response time. Orange diamond: slowdown. "
                   "Each URL has its own scale.")
        stats = latency_stats(shown)
        columns = st.columns(2 if len(stats) > 1 else 1)

        for position, row in enumerate(stats.itertuples()):
            with columns[position % len(columns)], st.container(border=True):
                st.text(short_name(row.url))
                st.caption(f"Average {row.mean:.2f} ms · Median {row.median:.2f} ms "
                           f"· 95th percentile {row.p95:.2f} ms")
                st.altair_chart(latency_chart(ok[ok["url"] == row.url]),
                                theme=None, width="stretch")

with alerts:
    st.subheader("Slowdown alerts")
    st.caption(f"Found by Isolation Forest, for URLs with at least {MIN_SAMPLES} "
               "successful checks. Only values above 1.5 × the median count.")
    if slowdowns.empty:
        st.success("No slowdowns found.")
    else:
        st.dataframe(
            slowdowns.sort_values("checked_at", ascending=False),
            hide_index=True, width="stretch",
            column_config={
                "url": "URL",
                "checked_at": st.column_config.DatetimeColumn(
                    "Checked (IST)", format="DD MMM YYYY, HH:mm:ss"),
                "response_time_ms": st.column_config.NumberColumn(
                    "Response (ms)", format="%.2f"),
            },
        )

    st.subheader("Failure rate")
    rates = failure_rates(shown)
    if rates.empty:
        st.info("No requests were sent for this selection.")
    else:
        rates["failure_rate"] = rates["failure_rate"] * 100
        st.dataframe(
            rates, hide_index=True, width="stretch",
            column_config={
                "url": "URL",
                "failure_rate": st.column_config.ProgressColumn(
                    "Failed", format="%.1f%%", min_value=0, max_value=100, color=C["alert"]),
            },
        )

with history:
    st.dataframe(
        shown.sort_values("checked_at", ascending=False),
        hide_index=True, width="stretch",
        column_config={
            "id": "ID",
            "url": "URL",
            "status": "Status",
            "status_code": st.column_config.NumberColumn("Code", format="%d"),
            "response_time_ms": st.column_config.NumberColumn(
                "Response (ms)", format="%.2f"),
            "checked_at": st.column_config.DatetimeColumn(
                "Checked (IST)", format="DD MMM YYYY, HH:mm:ss"),
        },
    )
