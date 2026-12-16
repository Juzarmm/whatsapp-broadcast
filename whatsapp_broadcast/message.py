"""Fill one message template for each contact."""

from __future__ import annotations

import string

from .contacts import Contact

ALLOWED = ("name", "first_name", "group")


class MessageError(ValueError):
    """The template has a problem."""


def check_template(template: str) -> None:
    text = (template or "").strip()
    if not text:
        raise MessageError("The template is empty.")
    try:
        parsed = list(string.Formatter().parse(text))
    except ValueError as exc:
        raise MessageError(f"The template has a bad brace: {exc}") from exc
    for _literal, field_name, _spec, _conversion in parsed:
        if field_name is None:
            continue
        if field_name not in ALLOWED:
            raise MessageError(
                f"Unknown placeholder {{{field_name}}}. Use {', '.join(ALLOWED)}."
            )


def render(template: str, contact: Contact) -> str:
    check_template(template)
    values = {
        "name": contact.name,
        "first_name": contact.first_name,
        "group": contact.group,
    }
    return template.format(**values)
