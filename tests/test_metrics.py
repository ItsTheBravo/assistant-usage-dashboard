"""The weekly measures follow the assistant's own definitions, show no login, and the app runs on the synthetic logs."""
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from usage import make_logs, metrics

ROOT = Path(__file__).resolve().parents[1]


def logs():
    asks = pd.DataFrame([
        {"Opened At": "2026-11-09T09:00:00", "Login": "a@example.com", "Source": "ask", "Resolved": "store"},
        {"Opened At": "2026-11-09T09:05:00", "Login": "a@example.com", "Source": "agent", "Resolved": "none"},
        {"Opened At": "2026-11-10T10:00:00", "Login": "B@example.com", "Source": "agent", "Resolved": "candidates"},
        {"Opened At": "2026-11-10T10:01:00", "Login": "b@example.com", "Source": "app", "Resolved": "store"},
        {"Opened At": "2026-11-17T08:00:00Z", "Login": "a@example.com", "Source": "ask", "Resolved": "route"},
    ])
    outcomes = pd.DataFrame([
        {"Logged At": "2026-11-09T09:30:00", "Login": "a@example.com", "Outcome": "Agreed"},
        {"Logged At": "2026-11-10T10:30:00", "Login": "b@example.com", "Outcome": "Looks wrong"},
        {"Logged At": "2026-11-17T08:30:00", "Login": "a@example.com", "Outcome": ""},
    ])
    return asks, outcomes


def test_the_measures_follow_the_assistants_definitions():
    table = metrics.weekly(*logs()).set_index("week")
    w46, w47 = table.loc["2026-W46"], table.loc["2026-W47"]
    assert (w46.active_users, w46.questions, w46.answered_straight_away, w46.not_understood) == (2, 3, 1, 1)
    assert (w46.briefs_opened, w46.outcomes_logged, w46.looks_wrong_reports) == (2, 1, 1)   # an app tap opens a brief
    assert (w47.questions, w47.answered_straight_away_pct, w47.outcomes_logged) == (1, 100.0, 0)
    assert w46.answered_straight_away_pct == 33.3 and w46.model_cost_eur == 0


def test_cost_comes_from_tokens_only_when_a_model_has_prices(monkeypatch):
    asks, outcomes = logs()
    asks["Input Tokens"], asks["Output Tokens"] = 1000, 200
    assert metrics.weekly(asks, outcomes).model_cost_eur.sum() == 0
    monkeypatch.setattr(metrics, "PRICE_PER_MILLION_TOKENS_EUR", {"input": 1.0, "output": 5.0})
    assert round(metrics.weekly(asks, outcomes).model_cost_eur.sum(), 6) == round(5 * (1000 * 1 + 200 * 5) / 1e6, 6)


def test_no_login_reaches_the_output():
    asks, outcomes = make_logs.make()
    table = metrics.weekly(pd.DataFrame(asks), pd.DataFrame(outcomes))
    text = table.to_csv() + metrics.totals(table).to_csv()
    assert "@" not in text and "Login" not in text


def test_the_totals_add_up_across_both_assistants():
    asks, outcomes = make_logs.make()
    table = metrics.weekly(pd.DataFrame(asks), pd.DataFrame(outcomes))
    both = metrics.totals(table)
    assert both.questions.sum() == sum(row["Source"] in ("ask", "agent") for row in asks)
    assert both.briefs_opened.sum() == sum(row["Resolved"] == "store" for row in asks)


def test_the_app_runs_on_the_synthetic_logs(tmp_path, monkeypatch):
    monkeypatch.setenv("USAGE_DATA", str(ROOT / "data"))
    make_logs.main()
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert not app.exception
    assert [m.label for m in app.metric][:3] == ["Active users", "Questions", "Answered straight away"]
