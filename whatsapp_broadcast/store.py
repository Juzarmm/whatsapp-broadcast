"""Keep the send list in one SQLite file so nothing is sent twice."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from .contacts import Contact

SCHEMA = """
CREATE TABLE IF NOT EXISTS sends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone TEXT NOT NULL,
    name TEXT NOT NULL,
    grp TEXT NOT NULL,
    campaign TEXT NOT NULL,
    send_at TEXT NOT NULL,
    message TEXT NOT NULL,
    sent_at TEXT,
    UNIQUE (phone, grp, campaign)
);
"""


def _connect(path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(str(path))
    connection.row_factory = sqlite3.Row
    return connection


def init(path: str | Path) -> None:
    with closing(_connect(path)) as connection:
        connection.executescript(SCHEMA)
        connection.commit()


def save_plan(
    path: str | Path,
    rows: list[tuple[datetime, Contact, str]],
    replace: bool = False,
    campaign: str = "default",
) -> int:
    """Store the plan. Returns the number of new rows.

    A campaign name keeps a second broadcast to the same group separate from
    the first one.
    """
    init(path)
    added = 0
    with closing(_connect(path)) as connection:
        if replace:
            connection.execute(
                "DELETE FROM sends WHERE sent_at IS NULL AND campaign = ?", (campaign,)
            )
        for when, contact, message in rows:
            cursor = connection.execute(
                "INSERT OR IGNORE INTO sends (phone, name, grp, campaign, send_at, message) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    contact.phone,
                    contact.name,
                    contact.group,
                    campaign,
                    when.isoformat(timespec="minutes"),
                    message,
                ),
            )
            added += cursor.rowcount
        connection.commit()
    return added


def mark_sent(
    path: str | Path,
    phone: str,
    group: str,
    when: datetime | None = None,
    campaign: str = "default",
) -> bool:
    init(path)
    stamp = (when or datetime.now()).isoformat(timespec="seconds")
    with closing(_connect(path)) as connection:
        cursor = connection.execute(
            "UPDATE sends SET sent_at = ? WHERE phone = ? AND grp = ? AND campaign = ?",
            (stamp, phone, group, campaign),
        )
        connection.commit()
    return cursor.rowcount > 0


def summary(path: str | Path) -> dict:
    init(path)
    with closing(_connect(path)) as connection:
        rows = connection.execute(
            "SELECT campaign, grp, COUNT(*) AS total, "
            "SUM(CASE WHEN sent_at IS NULL THEN 0 ELSE 1 END) AS sent "
            "FROM sends GROUP BY campaign, grp ORDER BY campaign, grp"
        ).fetchall()
    lines = [
        {
            "campaign": row["campaign"],
            "group": row["grp"],
            "total": row["total"],
            "sent": row["sent"] or 0,
        }
        for row in rows
    ]
    total = sum(item["total"] for item in lines)
    sent = sum(item["sent"] for item in lines)
    return {"rows": lines, "total": total, "sent": sent, "pending": total - sent}


def pending(path: str | Path) -> list[sqlite3.Row]:
    init(path)
    with closing(_connect(path)) as connection:
        return connection.execute(
            "SELECT phone, name, grp, campaign, send_at, message FROM sends "
            "WHERE sent_at IS NULL ORDER BY send_at, id"
        ).fetchall()
