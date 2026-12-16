from datetime import datetime

from whatsapp_broadcast import store
from whatsapp_broadcast.contacts import Contact

ALI = Contact("+971501234567", "Ali Khan", "News")
SARA = Contact("+971509999999", "Sara Ali", "Sales")
WHEN = datetime(2026, 1, 5, 9, 0)


def plan_rows():
    return [(WHEN, ALI, "Hello Ali"), (WHEN, SARA, "Hello Sara")]


def test_save_and_summarise(tmp_path):
    db = tmp_path / "queue.db"
    added = store.save_plan(db, plan_rows())
    assert added == 2
    data = store.summary(db)
    assert data["total"] == 2
    assert data["pending"] == 2
    assert {line["group"] for line in data["rows"]} == {"News", "Sales"}
    assert {line["campaign"] for line in data["rows"]} == {"default"}


def test_saving_the_same_plan_twice_adds_nothing(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows())
    assert store.save_plan(db, plan_rows()) == 0


def test_mark_sent_updates_counts(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows())
    assert store.mark_sent(db, ALI.phone, ALI.group) is True
    data = store.summary(db)
    assert data["sent"] == 1
    assert data["pending"] == 1


def test_mark_sent_unknown_contact_returns_false(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows())
    assert store.mark_sent(db, "+971500000000", "News") is False


def test_pending_is_sorted_by_time(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, [(datetime(2026, 1, 6, 9, 0), SARA, "Later"), (WHEN, ALI, "Now")])
    rows = store.pending(db)
    assert [row["name"] for row in rows] == ["Ali Khan", "Sara Ali"]


def test_replace_keeps_sent_rows(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows())
    store.mark_sent(db, ALI.phone, ALI.group)
    store.save_plan(db, plan_rows(), replace=True)
    data = store.summary(db)
    assert data["total"] == 2
    assert data["sent"] == 1


def test_a_second_campaign_keeps_its_own_rows(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows(), campaign="week 1")
    store.save_plan(db, plan_rows(), campaign="week 2")
    data = store.summary(db)
    assert data["total"] == 4
    assert {line["campaign"] for line in data["rows"]} == {"week 1", "week 2"}


def test_mark_sent_only_touches_one_campaign(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows(), campaign="week 1")
    store.save_plan(db, plan_rows(), campaign="week 2")
    assert store.mark_sent(db, ALI.phone, ALI.group, campaign="week 1") is True
    data = store.summary(db)
    assert data["sent"] == 1
    assert data["pending"] == 3


def test_replace_only_drops_the_given_campaign(tmp_path):
    db = tmp_path / "queue.db"
    store.save_plan(db, plan_rows(), campaign="week 1")
    store.save_plan(db, plan_rows(), campaign="week 2")
    store.save_plan(db, plan_rows(), replace=True, campaign="week 1")
    data = store.summary(db)
    assert data["total"] == 4
