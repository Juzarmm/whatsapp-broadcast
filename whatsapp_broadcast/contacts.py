"""Read contacts from a CSV file and keep phone numbers in one clean form."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

REQUIRED_COLUMNS = ("phone", "name", "group")
_DIGITS = re.compile(r"\D")


class ContactError(ValueError):
    """A contact line is not valid."""


@dataclass(frozen=True)
class Contact:
    phone: str
    name: str
    group: str

    @property
    def first_name(self) -> str:
        return self.name.split()[0] if self.name.strip() else "friend"


def normalise_phone(raw: str, country_code: str = "971") -> str:
    """Return a number in +<country><number> form.

    Accepts +971501234567, 00971501234567, 0501234567 and 050 123 4567.
    """
    text = (raw or "").strip()
    if not text:
        raise ContactError("Empty phone number.")
    digits = _DIGITS.sub("", text)
    if text.startswith("+"):
        pass
    elif digits.startswith("00"):
        digits = digits[2:]
    elif digits.startswith("0"):
        digits = country_code + digits[1:]
    if not 8 <= len(digits) <= 15:
        raise ContactError(f"Bad phone number: {raw!r}.")
    return "+" + digits


def load_contacts(path: str | Path, country_code: str = "971") -> list[Contact]:
    file_path = Path(path)
    if not file_path.exists():
        raise ContactError(f"File not found: {file_path}")
    contacts: list[Contact] = []
    seen: set[tuple[str, str]] = set()
    with file_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [name for name in REQUIRED_COLUMNS if name not in (reader.fieldnames or [])]
        if missing:
            raise ContactError(
                f"The CSV needs the columns {', '.join(REQUIRED_COLUMNS)}. "
                f"Missing: {', '.join(missing)}."
            )
        for line_number, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            group = (row.get("group") or "").strip()
            if not name or not group:
                raise ContactError(f"Line {line_number}: name and group are required.")
            try:
                phone = normalise_phone(row.get("phone") or "", country_code)
            except ContactError as exc:
                raise ContactError(f"Line {line_number}: {exc}") from exc
            key = (phone, group)
            if key in seen:
                continue
            seen.add(key)
            contacts.append(Contact(phone=phone, name=name, group=group))
    if not contacts:
        raise ContactError("The file has no contacts.")
    return contacts


def group_names(contacts: list[Contact]) -> list[str]:
    return sorted({contact.group for contact in contacts})


def by_group(contacts: list[Contact]) -> dict[str, list[Contact]]:
    result: dict[str, list[Contact]] = {}
    for contact in contacts:
        result.setdefault(contact.group, []).append(contact)
    return result
