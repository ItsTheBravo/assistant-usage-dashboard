"""Weekly usage and cost of the field-rep assistant, from its logs. Synthetic logs unless you point it at real exports.

    streamlit run app.py
"""
from __future__ import annotations

import os
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from usage import make_logs, metrics

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("USAGE_DATA", ROOT / "data"))

st.set_page_config(page_title="Assistant usage", layout="wide")


@st.cache_data
def load(folder: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    path = Path(folder)
    if not (path / "OpenLog.csv").exists():
        make_logs.main()
    read = dict(dtype=str, keep_default_na=False)
    return pd.read_csv(path / "OpenLog.csv", **read), pd.read_csv(path / "OutcomeLog.csv", **read)


asks, outcomes = load(str(DATA))
table = metrics.weekly(asks, outcomes)
choice = st.sidebar.radio("Assistant", ["Both", *sorted(table.Assistant.unique())])
view = metrics.totals(table) if choice == "Both" else table[table.Assistant == choice].drop(columns=["Assistant"])
weeks = list(view.week)
week = st.sidebar.selectbox("Week", weeks, index=len(weeks) - 1)
now = view[view.week == week].iloc[0]
before = view[view.week < week].iloc[-1] if (view.week < week).any() else None

st.title("Field-rep assistant: usage and cost")
st.caption(f"{choice} · week {week} · synthetic logs in the real log format · aggregates only, no logins shown")


def delta(column: str, points: bool = False):
    if before is None:
        return None
    change = now[column] - before[column]
    return f"{change:+.1f} pts" if points else f"{change:+,.0f}"


tiles = st.columns(6)
tiles[0].metric("Active users", f"{now.active_users:,}", delta("active_users"))
tiles[1].metric("Questions", f"{now.questions:,}", delta("questions"))
tiles[2].metric("Answered straight away", f"{now.answered_straight_away_pct:.1f}%", delta("answered_straight_away_pct", True))
tiles[3].metric("Not understood", f"{now.not_understood_pct:.1f}%", delta("not_understood_pct", True), delta_color="inverse")
tiles[4].metric("Briefs opened", f"{now.briefs_opened:,}", delta("briefs_opened"))
tiles[5].metric("Model cost", f"€{now.model_cost_eur:,.2f}", help="No model is called, so the cost is zero by design")

left, right = st.columns(2)
USE = {"active_users": "Active users", "briefs_opened": "Briefs opened", "questions": "Questions"}
QUALITY = {"answered_straight_away_pct": "Answered straight away", "not_understood_pct": "Not understood"}
long = view.melt("week", list(USE), var_name="measure", value_name="count").replace({"measure": USE})
left.subheader("Use per week")
left.altair_chart(alt.Chart(long).mark_line(point=True).encode(
    x=alt.X("week:N", title=None), y=alt.Y("count:Q", title=None), color=alt.Color("measure:N", title=None)),
    use_container_width=True)
right.subheader("Answer quality per week")
quality = view.melt("week", list(QUALITY), var_name="measure", value_name="pct").replace({"measure": QUALITY})
right.altair_chart(alt.Chart(quality).mark_line(point=True).encode(
    x=alt.X("week:N", title=None), y=alt.Y("pct:Q", title="% of questions", scale=alt.Scale(domain=[0, 100])),
    color=alt.Color("measure:N", title=None)), use_container_width=True)

st.subheader("Weekly figures")
shown = view.rename(columns=lambda c: c.replace("_", " ").replace("pct", "%").capitalize())
st.dataframe(shown, hide_index=True, use_container_width=True)
st.caption("Definitions: docs/log-schema.md. Outcomes logged and 'looks wrong' reports come from the outcome log.")
