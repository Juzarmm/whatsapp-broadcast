# WhatsApp Broadcast Helper

A command line tool that plans WhatsApp broadcasts from a contact list. It
checks phone numbers, fills a template for each person, spreads messages over
time, and writes an official `wa.me` link for each one.

**It does not automate WhatsApp.** It builds the list and the links. You open
each link and press send in your own WhatsApp. This uses WhatsApp's official
click-to-chat, so the account is safe.

## Install

```bash
git clone https://github.com/Juzarmm/whatsapp-broadcast
cd whatsapp-broadcast
python -m pip install -e .
```

Python 3.10 or newer; no other packages.

## Use it

CSV: `phone,name,group`. A leading `0` takes `--country` (default 971).

```bash
wb plan --contacts sample/contacts.csv --start '2026-01-05 09:00' --gap 45 --cap 200 --template 'Hello {first_name}, here is the {group} update.'
wb summary --db queue.db
wb mark --db queue.db --phone +971501234567 --group News
```

`plan` writes `links.csv` and `queue.db`. Options: `--gap` (seconds between
messages), `--cap` (daily limit; the rest moves to 09:00 next day),
`--template` (`{first_name}`, `{name}`, `{group}`), `--campaign` (keeps
broadcasts apart), `--replace` (drops unsent rows first).

## Tests

```bash
python -m pip install pytest
python -m pytest
```

44 tests cover phone clean-up, CSV errors, templates, timing, links, the queue
and the command line. Checks run on every push.

## Limits

- It does not create WhatsApp groups. There is no official API for that.

## Structure

```
whatsapp_broadcast/
  contacts.py   CSV reading, phone clean-up
  message.py    template checks and filling
  scheduler.py  gap and daily cap rules
  links.py      official wa.me links
  store.py      SQLite queue and counts
  cli.py        wb plan / summary / mark
tests/
```
