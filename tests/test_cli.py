import csv

from whatsapp_broadcast.cli import main


def make_contacts(path):
    path.write_text(
        "phone,name,group\n"
        "0501234567,Ali Khan,News\n"
        "+971509999999,Sara Ali,News\n"
        "0555555555,Omar,Night shift\n",
        encoding="utf-8",
    )
    return path


def test_plan_writes_links_and_queue(tmp_path):
    contacts = make_contacts(tmp_path / "contacts.csv")
    db = tmp_path / "queue.db"
    links_file = tmp_path / "links.csv"

    code = main(
        [
            "plan",
            "--contacts",
            str(contacts),
            "--template",
            "Hi {first_name}, this is the {group} update.",
            "--start",
            "2026-01-05 09:00",
            "--gap",
            "30",
            "--db",
            str(db),
            "--links",
            str(links_file),
        ]
    )

    assert code == 0
    rows = list(csv.DictReader(links_file.open(encoding="utf-8")))
    assert len(rows) == 3
    assert rows[0]["phone"] == "+971501234567"
    assert rows[0]["link"].startswith("https://wa.me/971501234567?text=")
    assert "Ali" in rows[0]["link"]
    assert rows[1]["send_at"] == "2026-01-05T09:00"
    assert rows[2]["send_at"] == "2026-01-05T09:01"

    assert main(["summary", "--db", str(db)]) == 0
    assert main(["mark", "--db", str(db), "--phone", "+971501234567", "--group", "News"]) == 0
    assert main(["mark", "--db", str(db), "--phone", "+971500000000", "--group", "News"]) == 1


def test_bad_template_stops_the_plan(tmp_path):
    contacts = make_contacts(tmp_path / "contacts.csv")
    code = main(
        [
            "plan",
            "--contacts",
            str(contacts),
            "--template",
            "Hi {phone}",
            "--db",
            str(tmp_path / "queue.db"),
            "--links",
            str(tmp_path / "links.csv"),
        ]
    )
    assert code == 2


def test_two_campaigns_do_not_overwrite_each_other(tmp_path):
    contacts = make_contacts(tmp_path / "contacts.csv")
    db = tmp_path / "queue.db"
    base = [
        "plan",
        "--contacts",
        str(contacts),
        "--template",
        "Hi {first_name}",
        "--db",
        str(db),
        "--links",
        str(tmp_path / "links.csv"),
    ]
    assert main(base + ["--campaign", "week 1"]) == 0
    assert main(base + ["--campaign", "week 2"]) == 0
    links = list(csv.DictReader((tmp_path / "links.csv").open(encoding="utf-8")))
    assert len(links) == 3


def test_bad_start_time_stops_the_plan(tmp_path):
    contacts = make_contacts(tmp_path / "contacts.csv")
    code = main(
        [
            "plan",
            "--contacts",
            str(contacts),
            "--template",
            "Hi {name}",
            "--start",
            "tomorrow",
            "--db",
            str(tmp_path / "queue.db"),
            "--links",
            str(tmp_path / "links.csv"),
        ]
    )
    assert code == 2
