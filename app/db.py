from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "arete.db"

STARTER_VIRTUES = [
    "Temperance",
    "Discipline",
    "Patience",
    "Honesty",
    "Courage",
    "Humility",
    "Diligence",
    "Gratitude",
    "Justice",
    "Wisdom",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS entries (
    entry_date  TEXT NOT NULL,
    session     TEXT NOT NULL CHECK(session IN ('morning', 'evening')),
    data        TEXT NOT NULL,
    updated_at  TEXT NOT NULL,
    PRIMARY KEY (entry_date, session)
);

CREATE TABLE IF NOT EXISTS virtues (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL,
    archived    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS goals (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    deadline_date   TEXT,
    timeframe_label TEXT,
    status          TEXT NOT NULL DEFAULT 'not_started'
                        CHECK(status IN ('not_started', 'in_progress', 'done')),
    created_at      TEXT NOT NULL,
    completed_at    TEXT
);
"""


@contextmanager
def get_conn():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA)
        count = conn.execute("SELECT COUNT(*) AS c FROM virtues").fetchone()["c"]
        if count == 0:
            conn.executemany(
                "INSERT INTO virtues (name, sort_order, archived) VALUES (?, ?, 0)",
                [(name, i) for i, name in enumerate(STARTER_VIRTUES)],
            )


def save_entry(entry_date: str, session: str, data: dict) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO entries (entry_date, session, data, updated_at)
            VALUES (?, ?, ?, datetime('now'))
            ON CONFLICT(entry_date, session)
            DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at
            """,
            (entry_date, session, json.dumps(data)),
        )


def get_entry(entry_date: str, session: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT data FROM entries WHERE entry_date = ? AND session = ?",
            (entry_date, session),
        ).fetchone()
    return json.loads(row["data"]) if row else None


def get_day(entry_date: str) -> dict:
    """Return {'morning': dict|None, 'evening': dict|None} for a date."""
    return {
        "morning": get_entry(entry_date, "morning"),
        "evening": get_entry(entry_date, "evening"),
    }


def list_days(limit: int = 60) -> list[dict]:
    """
    Return the most recent days that have at least one entry, newest first.
    Each item: {'date': 'YYYY-MM-DD', 'morning': dict|None, 'evening': dict|None}
    """
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT DISTINCT entry_date FROM entries ORDER BY entry_date DESC LIMIT ?",
            (limit,),
        ).fetchall()
    days = []
    for row in rows:
        d = row["entry_date"]
        day = get_day(d)
        days.append({"date": d, "morning": day["morning"], "evening": day["evening"]})
    return days


def week_strip(today: date, span: int = 7) -> list[dict]:
    """Last `span` days ending today, oldest first, with completion flags."""
    out = []
    for i in range(span - 1, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.isoformat()
        day = get_day(d_str)
        out.append(
            {
                "date": d_str,
                "am": day["morning"] is not None,
                "pm": day["evening"] is not None,
            }
        )
    return out


def compute_streak(today: date) -> int:
    """
    Count consecutive completed day-pairs (both morning and evening present).
    Today only counts if both sessions are already done; otherwise we count
    back from yesterday so an in-progress today never breaks the streak.
    """
    today_day = get_day(today.isoformat())
    start = today if (today_day["morning"] and today_day["evening"]) else today - timedelta(days=1)

    streak = 0
    cursor = start
    while True:
        day = get_day(cursor.isoformat())
        if day["morning"] and day["evening"]:
            streak += 1
            cursor -= timedelta(days=1)
        else:
            break
    return streak


# --- Virtues ---


def list_virtues(include_archived: bool = False) -> list[dict]:
    query = "SELECT id, name, sort_order, archived FROM virtues"
    if not include_archived:
        query += " WHERE archived = 0"
    query += " ORDER BY sort_order, id"
    with get_conn() as conn:
        rows = conn.execute(query).fetchall()
    return [dict(r) for r in rows]


def list_active_virtue_names() -> list[str]:
    return [v["name"] for v in list_virtues()]


def add_virtue(name: str) -> None:
    name = name.strip()
    if not name:
        return
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM virtues WHERE name = ? COLLATE NOCASE", (name,)
        ).fetchone()
        if existing:
            conn.execute("UPDATE virtues SET archived = 0 WHERE id = ?", (existing["id"],))
            return
        max_order = conn.execute("SELECT COALESCE(MAX(sort_order), -1) AS m FROM virtues").fetchone()["m"]
        conn.execute(
            "INSERT INTO virtues (name, sort_order, archived) VALUES (?, ?, 0)",
            (name, max_order + 1),
        )


def archive_virtue(virtue_id: int) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE virtues SET archived = 1 WHERE id = ?", (virtue_id,))


# --- Goals ---


def list_goals() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM goals ORDER BY "
            "CASE status WHEN 'done' THEN 1 ELSE 0 END, "
            "CASE WHEN deadline_date IS NULL THEN 1 ELSE 0 END, "
            "deadline_date, created_at"
        ).fetchall()
    return [dict(r) for r in rows]


def create_goal(title: str, deadline_date: str | None, timeframe_label: str | None) -> None:
    title = title.strip()
    if not title:
        return
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO goals (title, deadline_date, timeframe_label, status, created_at)
            VALUES (?, ?, ?, 'not_started', datetime('now'))
            """,
            (title, deadline_date or None, timeframe_label or None),
        )


def update_goal_status(goal_id: int, status: str) -> None:
    if status not in ("not_started", "in_progress", "done"):
        return
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE goals SET status = ?,
                completed_at = CASE WHEN ? = 'done' THEN datetime('now') ELSE NULL END
            WHERE id = ?
            """,
            (status, status, goal_id),
        )


def delete_goal(goal_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
