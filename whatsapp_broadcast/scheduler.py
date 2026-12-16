"""Spread the messages over time so the account does not send too fast."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta

from .contacts import Contact


@dataclass(frozen=True)
class Send:
    at: datetime
    contact: Contact


def plan_sends(
    contacts: list[Contact],
    start: datetime,
    gap: timedelta = timedelta(seconds=45),
    daily_cap: int = 200,
) -> list[Send]:
    """Place each contact at start + n*gap, with a cap for each day.

    When the day cap is reached, the rest moves to 09:00 on the next day.
    """
    if daily_cap < 1:
        raise ValueError("The daily cap must be at least 1.")
    if gap < timedelta(0):
        raise ValueError("The gap cannot be negative.")

    sends: list[Send] = []
    current = start
    day = current.date()
    sent_today = 0

    for contact in contacts:
        if current.date() != day:
            day = current.date()
            sent_today = 0
        if sent_today >= daily_cap:
            day = day + timedelta(days=1)
            current = datetime.combine(day, time(9, 0))
            sent_today = 0
        sends.append(Send(at=current, contact=contact))
        sent_today += 1
        current = current + gap

    return sends
