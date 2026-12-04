"""Weekly usage and cost measures from the assistant's two logs, by the same definitions as the assistant's own usage
report (config/kpi_dictionary.csv in rep-brief-agent): questions asked (ask box and agent), answered straight away
(resolved to one store, the calls, a scorecard, the next store, gaps or help), not understood, briefs opened, outcomes
logged and "looks wrong" reports.

Aggregates only: logins are counted, never returned. Model cost is computed from token columns when a log has them;
the deterministic assistant calls no model, so its cost is zero by construction, not by estimate.
"""
from __future__ import annotations

import pandas as pd

QUESTION_SOURCES = {"ask", "agent"}
STRAIGHT = {"store", "route", "scorecard", "next", "gaps", "help"}
PRICE_PER_MILLION_TOKENS_EUR = {"input": 0.0, "output": 0.0}   # set to a model's real prices if one is ever called


def _week(stamps: pd.Series) -> pd.Series:
    when = pd.to_datetime(stamps.str.replace("Z", "", regex=False).str[:19], errors="coerce")
    iso = when.dt.isocalendar()
    return iso["year"].astype(str) + "-W" + iso["week"].astype(int).map("{:02d}".format)


def weekly(asks: pd.DataFrame, outcomes: pd.DataFrame) -> pd.DataFrame:
    """One row per ISO week and assistant (logs without an Assistant column count as one assistant, "All")."""
    asks, outcomes = asks.copy(), outcomes.copy()
    for frame in (asks, outcomes):
        if "Assistant" not in frame.columns:
            frame["Assistant"] = "All"
    asks = asks.assign(week=_week(asks["Opened At"]), source=asks["Source"].str.strip().str.lower(),
                       resolved=asks["Resolved"].str.strip().str.lower(), login=asks["Login"].str.strip().str.lower())
    outcomes = outcomes.assign(week=_week(outcomes["Logged At"]), outcome=outcomes["Outcome"].str.strip().str.lower())
    for frame in (asks, outcomes):
        for column in ("Input Tokens", "Output Tokens"):
            frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0) if column in frame.columns else 0.0
    asks["question"] = asks.source.isin(QUESTION_SOURCES)
    asks["straight"] = asks.question & asks.resolved.isin(STRAIGHT)
    asks["lost"] = asks.question & (asks.resolved == "none")
    asks["brief"] = asks.resolved == "store"
    asks["cost"] = (asks["Input Tokens"] * PRICE_PER_MILLION_TOKENS_EUR["input"]
                    + asks["Output Tokens"] * PRICE_PER_MILLION_TOKENS_EUR["output"]) / 1_000_000
    by = ["week", "Assistant"]
    table = asks.groupby(by).agg(active_users=("login", "nunique"), questions=("question", "sum"),
                                 answered_straight_away=("straight", "sum"), not_understood=("lost", "sum"),
                                 briefs_opened=("brief", "sum"), model_cost_eur=("cost", "sum"))
    logged = outcomes[~outcomes.outcome.isin(["", "looks wrong"])].groupby(by).size().rename("outcomes_logged")
    wrong = outcomes[outcomes.outcome == "looks wrong"].groupby(by).size().rename("looks_wrong_reports")
    table = table.join(logged, how="outer").join(wrong, how="outer").fillna(0).reset_index()
    counts = [c for c in table.columns if c not in ("week", "Assistant", "model_cost_eur")]
    table[counts] = table[counts].astype(int)
    table["answered_straight_away_pct"] = (100 * table.answered_straight_away / table.questions.where(table.questions > 0)).round(1)
    table["not_understood_pct"] = (100 * table.not_understood / table.questions.where(table.questions > 0)).round(1)
    return table.sort_values(by).reset_index(drop=True)


def totals(table: pd.DataFrame) -> pd.DataFrame:
    """Both assistants together, per week (users are summed: the two teams are separate people)."""
    summed = table.drop(columns=["Assistant"]).groupby("week").sum(numeric_only=True).reset_index()
    for share, part in (("answered_straight_away_pct", "answered_straight_away"), ("not_understood_pct", "not_understood")):
        summed[share] = (100 * summed[part] / summed.questions.where(summed.questions > 0)).round(1)
    return summed
