"""Synthetic logs in the assistant's real log format, seeded: two assistants (Team A and Team B), eight weeks. Every
login is invented (user01@example.com ...) and every number comes from a random generator.

    python -m usage.make_logs            # writes data/OpenLog.csv and data/OutcomeLog.csv
"""
from __future__ import annotations

import csv
import datetime as dt
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = dt.date(2026, 10, 12)
WEEKS = 8
RESOLVED = ["store"] * 50 + ["route"] * 12 + ["help"] * 5 + ["scorecard"] * 4 + ["next"] * 3 + ["gaps"] * 2 \
    + ["candidates"] * 10 + ["none"] * 9
OUTCOMES = ["Agreed"] * 5 + ["Done"] * 4 + ["Not today"] * 2 + ["Looks wrong"]


def make(seed: int = 5) -> tuple[list[dict], list[dict]]:
    rng = random.Random(seed)
    users = {"Team A": [f"user{n:02d}@example.com" for n in range(1, 13)],
             "Team B": [f"user{n:02d}@example.com" for n in range(13, 21)]}
    asks, outcomes = [], []
    for week in range(WEEKS):
        for assistant, logins in users.items():
            active = rng.sample(logins, k=max(1, round(len(logins) * min(0.95, 0.35 + 0.08 * week))))
            for login in active:
                for _ in range(rng.randint(2, 9)):
                    when = dt.datetime.combine(START + dt.timedelta(weeks=week, days=rng.randint(0, 4)),
                                               dt.time(rng.randint(7, 17), rng.randint(0, 59)))
                    source = rng.choice(["ask", "agent", "app", "app"])
                    resolved = "store" if source == "app" else rng.choice(RESOLVED)
                    asks.append({"Opened At": when.isoformat(), "Login": login, "Assistant": assistant,
                                 "Source": source, "Resolved": resolved})
                    if resolved == "store" and rng.random() < 0.35:
                        outcomes.append({"Logged At": (when + dt.timedelta(minutes=20)).isoformat(), "Login": login,
                                         "Assistant": assistant, "Outcome": rng.choice(OUTCOMES)})
    return asks, outcomes


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    asks, outcomes = make()
    write(ROOT / "data" / "OpenLog.csv", asks)
    write(ROOT / "data" / "OutcomeLog.csv", outcomes)
    print(f"wrote {len(asks)} asks and {len(outcomes)} outcomes to data/")


if __name__ == "__main__":
    main()
