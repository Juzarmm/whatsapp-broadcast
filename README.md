# WhatsApp Broadcast Helper

A command line tool that plans WhatsApp broadcasts from a contact list. It
checks phone numbers, fills a template for each person, spreads messages over
time, and writes an official `wa.me` link for each one. A small SQLite queue
tracks what is sent.

**It does not automate WhatsApp.** It builds the list and the links. You open
each link and press send in your own WhatsApp. This is WhatsApp's official
click-to-chat feature, so the account is not at risk.

## Install

```bash
git clone https://github.com/Juzarmm/whatsapp-broadcast
cd whatsapp-broadcast
python -m pip install -e .
```

Needs Python 3.10 or newer and no other packages.

## Tests

```bash
python -m pip install pytest
python -m pytest
```

44 tests cover phone clean-up, CSV errors, templates, timing, links, the queue
and the command line. Checks run on every push.

## Limits

- It never sends by itself. That is on purpose.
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
