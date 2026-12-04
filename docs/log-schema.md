# Log schema

The assistant writes two logs: SharePoint lists in the live system, exported as CSV. The dashboard reads only the
columns below and shows aggregates only.

## Open log (`OpenLog.csv`): one row per brief opened or question asked

| Column | Type | Example | Used for |
|---|---|---|---|
| Opened At | ISO date and time | 2026-11-09T09:00:00 | The ISO week |
| Login | Text | user01@example.com | Active users per week: counted, never shown or exported |
| Source | `ask`, `agent` or `app` | agent | Questions are `ask` (the app's ask box) and `agent` (the Teams agent); `app` is a tap in the phone app |
| Resolved | `store`, `route`, `scorecard`, `next`, `gaps`, `help`, `candidates`, `otherchain`, `nochain`, `none` or `viewas` | store | Answered straight away, not understood and briefs opened (below) |
| Assistant | Text, optional | Team A | Splits the two client teams' assistants. Logs without it count as one |
| Input Tokens, Output Tokens | Numbers, optional | | Model cost, if a model is ever called |

## Outcome log (`OutcomeLog.csv`): one row per outcome a rep records

| Column | Type | Example | Used for |
|---|---|---|---|
| Logged At | ISO date and time | 2026-11-09T09:30:00 | The ISO week |
| Login | Text | | Not used beyond the week's rows |
| Outcome | Text | Agreed, Done, Not today, Looks wrong | Outcomes logged, and "looks wrong" reports |
| Assistant | Text, optional | Team A | As above |

## Measures

The same definitions as the assistant's own usage report (`config/kpi_dictionary.csv` and `tools/usage_report.py` in
rep-brief-agent), so the dashboard and the report can't disagree.

| Measure | Definition |
|---|---|
| Active users | Distinct logins in the open log that week |
| Questions | Rows with Source `ask` or `agent` |
| Answered straight away | Questions resolved to one store, the calls, a scorecard, the next store, gaps or help. The % is of questions |
| Not understood | Questions resolved to `none` (the fixed "not understood" reply). The % is of questions |
| Briefs opened | Rows resolved to `store`, from any source |
| Outcomes logged | Outcome rows that aren't blank or "Looks wrong" |
| Looks wrong reports | Outcome rows that say "Looks wrong" |
| Model cost | Tokens times the model's price. The deterministic assistant calls no model, so it's €0 by construction |

## Privacy

- Logins are counted, never displayed or exported, and a test checks that no login reaches the output.
- The dashboard reads no question text.
