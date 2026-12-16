"""Command line interface: plan, links, summary, mark."""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

from . import links, message, scheduler, store
from .contacts import ContactError, load_contacts


def _parse_start(text: str) -> datetime:
    for pattern in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, pattern)
        except ValueError:
            continue
    raise ValueError("Use a start time like '2026-01-05 09:00'.")


def _cmd_plan(args: argparse.Namespace) -> int:
    start = _parse_start(args.start)
    contacts = load_contacts(args.contacts, args.country)
    message.check_template(args.template)
    sends = scheduler.plan_sends(
        contacts,
        start,
        gap=timedelta(seconds=args.gap),
        daily_cap=args.cap,
    )
    rows = [(send.at, send.contact, message.render(args.template, send.contact)) for send in sends]
    added = store.save_plan(args.db, rows, replace=args.replace, campaign=args.campaign)

    with Path(args.links).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["send_at", "name", "group", "phone", "link"])
        for when, contact, text in rows:
            writer.writerow(
                [
                    when.isoformat(timespec="minutes"),
                    contact.name,
                    contact.group,
                    contact.phone,
                    links.chat_link(contact.phone, text),
                ]
            )

    print(f"Planned {len(rows)} messages in {len({c.group for c in contacts})} group(s).")
    print(f"Campaign: {args.campaign}")
    print(f"New rows in the queue: {added}.")
    print(f"Links written to {args.links}.")
    print(f"Queue: {args.db}")
    return 0


def _cmd_summary(args: argparse.Namespace) -> int:
    data = store.summary(args.db)
    if not data["total"]:
        print("The queue is empty.")
        return 0
    print(f"{'Campaign':16} {'Group':20} {'Sent':>6} {'Total':>6}")
    for line in data["rows"]:
        print(
            f"{line['campaign']:16} {line['group']:20} {line['sent']:>6} {line['total']:>6}"
        )
    print(f"{'All':16} {'':20} {data['sent']:>6} {data['total']:>6}")
    return 0


def _cmd_mark(args: argparse.Namespace) -> int:
    changed = store.mark_sent(args.db, args.phone, args.group, campaign=args.campaign)
    if not changed:
        print("No match in the queue. Check the phone number, group and campaign.", file=sys.stderr)
        return 1
    print(f"Marked {args.phone} in {args.group} (campaign {args.campaign}) as sent.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wb",
        description="Plan WhatsApp broadcast messages and build official chat links.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    plan = sub.add_parser("plan", help="read contacts, build the schedule and the links file")
    plan.add_argument("--contacts", required=True, help="CSV with phone,name,group")
    plan.add_argument("--template", required=True, help="message text with {first_name} etc.")
    plan.add_argument("--start", default=datetime.now().strftime("%Y-%m-%d %H:%M"))
    plan.add_argument("--gap", type=int, default=45, help="seconds between messages")
    plan.add_argument("--cap", type=int, default=200, help="messages for each day")
    plan.add_argument("--country", default="971", help="country code for local numbers")
    plan.add_argument("--db", default="queue.db")
    plan.add_argument("--links", default="links.csv")
    plan.add_argument("--campaign", default="default", help="name for this broadcast")
    plan.add_argument("--replace", action="store_true", help="drop unsent rows first")
    plan.set_defaults(func=_cmd_plan)

    summary = sub.add_parser("summary", help="show counts for each group")
    summary.add_argument("--db", default="queue.db")
    summary.set_defaults(func=_cmd_summary)

    mark = sub.add_parser("mark", help="mark one contact as sent")
    mark.add_argument("--phone", required=True)
    mark.add_argument("--group", required=True)
    mark.add_argument("--campaign", default="default")
    mark.add_argument("--db", default="queue.db")
    mark.set_defaults(func=_cmd_mark)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ContactError, message.MessageError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
