from datetime import datetime, timedelta

import pytest

from whatsapp_broadcast.contacts import Contact
from whatsapp_broadcast.scheduler import plan_sends


def contacts(count, group="News"):
    return [Contact(f"+97150123{index:04d}", f"Person {index}", group) for index in range(count)]


def test_sends_follow_the_gap():
    start = datetime(2026, 1, 5, 9, 0)
    sends = plan_sends(contacts(3), start, gap=timedelta(minutes=1))
    assert [send.at for send in sends] == [
        datetime(2026, 1, 5, 9, 0),
        datetime(2026, 1, 5, 9, 1),
        datetime(2026, 1, 5, 9, 2),
    ]
    assert sends[1].contact.name == "Person 1"


def test_daily_cap_moves_the_rest_to_the_next_morning():
    start = datetime(2026, 1, 5, 9, 0)
    sends = plan_sends(contacts(3), start, gap=timedelta(minutes=1), daily_cap=2)
    assert sends[2].at == datetime(2026, 1, 6, 9, 0)


def test_a_long_gap_across_midnight_resets_the_daily_count():
    start = datetime(2026, 1, 5, 23, 50)
    sends = plan_sends(contacts(3), start, gap=timedelta(minutes=10), daily_cap=5)
    assert sends[1].at == datetime(2026, 1, 6, 0, 0)
    assert sends[2].at == datetime(2026, 1, 6, 0, 10)


def test_shared_start_time_is_kept():
    start = datetime(2026, 1, 5, 9, 0)
    sends = plan_sends(contacts(2), start, gap=timedelta(0))
    assert sends[0].at == sends[1].at == start


def test_empty_list_gives_empty_plan():
    assert plan_sends([], datetime(2026, 1, 5, 9, 0)) == []


def test_bad_cap_is_rejected():
    with pytest.raises(ValueError, match="cap"):
        plan_sends(contacts(1), datetime(2026, 1, 5, 9, 0), daily_cap=0)


def test_negative_gap_is_rejected():
    with pytest.raises(ValueError, match="gap"):
        plan_sends(contacts(1), datetime(2026, 1, 5, 9, 0), gap=timedelta(seconds=-1))
