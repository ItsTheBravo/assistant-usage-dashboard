# Assistant usage dashboard

[![ci](https://github.com/ItsTheBravo/assistant-usage-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/ItsTheBravo/assistant-usage-dashboard/actions/workflows/ci.yml) [![Runs from a clean clone](https://github.com/ItsTheBravo/assistant-usage-dashboard/actions/workflows/run-from-clone.yml/badge.svg)](https://github.com/ItsTheBravo/assistant-usage-dashboard/actions/workflows/run-from-clone.yml)

The owner of an assistant needs to know each week whether people use it, whether it answers them and what it costs,
without exposing who asked what. This small Streamlit dashboard reads the assistant's two logs and shows exactly that.
It uses the same definitions as the assistant's own usage report. All data here is synthetic: the numbers in the picture are not real usage, and the assistant itself is still in testing.

![The dashboard on synthetic logs: weekly users, questions, answer quality and model cost](docs/img/dashboard.png)

*What it shows: one week's figures for both client teams' assistants, with the change on the week before, and the
trend in use and answer quality. All from synthetic logs in the real log format.*

## Approach

- [usage/metrics.py](usage/metrics.py): the weekly measures. They follow the same rules as the assistant's own usage
  report (`tools/usage_report.py` in [rep-brief-agent](https://github.com/ItsTheBravo/rep-brief-agent)): questions,
  answered straight away, not understood, briefs opened, outcomes and "looks wrong" reports.
- [usage/make_logs.py](usage/make_logs.py): seeded synthetic logs with the real columns. Two teams, eight weeks,
  invented logins.
- [app.py](app.py): the dashboard. You can filter by assistant and week; each tile shows the change on the week before.
- [docs/log-schema.md](docs/log-schema.md): every column read, every measure's definition, and the privacy rules.

**Model cost.** The assistant this tracks calls no model, so its cost is €0 by construction, not an estimate. The token
columns and a price table are there so a model-backed assistant can be tracked the same way.

**Real figures.** This repository runs only on synthetic logs. The live assistant's weekly figures come from its own
scheduled summary (switched on 1 Dec 2026), and each one is published only after the owner approves it.

## How it was tested

5 tests, all run in CI:

- the measures on hand-made logs, including that a phone-app tap opens a brief but isn't a question;
- model cost only from tokens, and only when a price is set;
- no login in any output;
- the totals across both assistants add up;
- the app runs end to end on the synthetic logs (Streamlit's AppTest).

## How to run it

You need Git and Python 3.12.

**Windows (PowerShell)**
```powershell
git clone https://github.com/ItsTheBravo/assistant-usage-dashboard.git
cd assistant-usage-dashboard
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt pytest
python -m usage.make_logs
python -m pytest -q
streamlit run app.py
```
If PowerShell blocks `Activate.ps1`, skip it and type `.venv\Scripts\python` in place of `python`.

**macOS**
```bash
git clone https://github.com/ItsTheBravo/assistant-usage-dashboard.git
cd assistant-usage-dashboard
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest
python -m usage.make_logs
python -m pytest -q
streamlit run app.py
```

To use real exports, set `USAGE_DATA` to a folder holding `OpenLog.csv` and `OutcomeLog.csv`. The `run-from-clone`
workflow runs the steps above, all except starting the app, on Windows and macOS whenever this section or the
requirements change.

## What this proves

- Observability for an AI assistant: adoption, answer quality and cost per week, from the logs it already writes.
- Privacy by design: aggregates only, and logins are counted, never shown, with a test to prove it.
- One set of definitions: the same rules as the assistant's own usage report, so the dashboard and the report can't
  disagree.

Built with GitHub Copilot.
