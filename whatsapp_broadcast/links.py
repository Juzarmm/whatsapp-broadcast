"""Build official click-to-chat links. No unofficial automation is used."""

from __future__ import annotations

from urllib.parse import quote

from .contacts import ContactError


def chat_link(phone: str, message: str) -> str:
    """Return a https://wa.me link that opens the chat with the text ready."""
    if not phone.startswith("+"):
        raise ContactError(f"Phone number needs a country code: {phone!r}.")
    number = phone.lstrip("+")
    if not number.isdigit():
        raise ContactError(f"Phone number is not all digits: {phone!r}.")
    return f"https://wa.me/{number}?text={quote(message, safe='')}"
