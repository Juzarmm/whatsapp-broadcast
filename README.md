# WhatsApp Broadcast Helper

A command line tool that turns a contact list into a planned message list for
WhatsApp broadcasts. It checks the phone numbers, fills a message template for
each person, spreads the messages over time, and writes an official
`wa.me` link for each one. A small SQLite queue shows what is sent and what is
still waiting.

**It does not automate WhatsApp.** It builds the list and the links. You open
each link and press send in your own WhatsApp. This uses WhatsApp's official
click-to-chat feature, so the account is not at risk from unofficial tools.

## Install

```bash
git clone https://github.com/Juzarmm/whatsapp-broadcast
cd whatsapp-broadcast
python -m pip install -e .
```

It uses only the Python standard library (Python 3.10 or newer).

## Use it

Contacts go in a CSV with three columns: `phone,name,group`.

```csv
phone,name,group
0501234567,Ali Khan,News
+971509999999,Sara Ali,News
0555555555,Omar,Night shift
```

Plan a broadcast:

```bash
wb plan --contacts sample/contacts.csv \
  --template "Hello {first_name}, this is the {group} update." \
  --start "2026-01-05 09:00" --gap 45 --cap 200
```

This writes two things:

- `links.csv`: one row for each message, with time, name, group, phone and link.
- `queue.db`: the same list, with a `sent_at` field that starts empty.

Then check progress, and mark one person as sent:

```bash
wb summary --db queue.db
wb mark --db queue.db --phone 971501234567 --group News
```

Use `--campaign "week 1"` on `plan` and `mark` when you send again to the same
group. Each campaign keeps its own rows. Without the flag it is `default`.

## Tests

```bash
python -m pip install pytest
python -m pytest
```

44 tests. Checks run on every push.

## Limits

- It never sends by itself. That is on purpose.
- It does not create WhatsApp groups. There is no official API for that.
- Numbers need a country code. A leading `0` uses `--country` (default 971).
