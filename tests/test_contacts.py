import pytest

from whatsapp_broadcast.contacts import (
    Contact,
    ContactError,
    by_group,
    group_names,
    load_contacts,
    normalise_phone,
)


def write_csv(path, rows, header="phone,name,group"):
    path.write_text(header + "\n" + "\n".join(rows) + "\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("+971 50 123 4567", "+971501234567"),
        ("00971501234567", "+971501234567"),
        ("0501234567", "+971501234567"),
        ("050 123 4567", "+971501234567"),
        ("+44 20 7946 0018", "+442079460018"),
    ],
)
def test_normalise_phone_forms(raw, expected):
    assert normalise_phone(raw) == expected


@pytest.mark.parametrize("raw", ["", "   ", "123", "phone"])
def test_normalise_phone_rejects_bad_values(raw):
    with pytest.raises(ContactError):
        normalise_phone(raw)


def test_local_number_uses_given_country():
    assert normalise_phone("0501234567", country_code="44") == "+44501234567"


def test_load_contacts_reads_rows(tmp_path):
    path = write_csv(
        tmp_path / "c.csv",
        ["0501234567,Ali Khan,News", "+971509999999,Sara Ali,News"],
    )
    contacts = load_contacts(path)
    assert [contact.name for contact in contacts] == ["Ali Khan", "Sara Ali"]
    assert contacts[0].phone == "+971501234567"


def test_duplicate_contact_in_one_group_is_skipped(tmp_path):
    path = write_csv(
        tmp_path / "c.csv",
        ["0501234567,Ali,News", "+971 50 123 4567,Ali again,News", "0501234567,Ali,Sales"],
    )
    contacts = load_contacts(path)
    assert len(contacts) == 2


def test_missing_column_is_reported(tmp_path):
    path = write_csv(tmp_path / "c.csv", ["0501234567,Ali"], header="phone,name")
    with pytest.raises(ContactError, match="group"):
        load_contacts(path)


def test_bad_line_reports_the_line_number(tmp_path):
    path = write_csv(tmp_path / "c.csv", ["0501234567,Ali,News", ",Sara,News"])
    with pytest.raises(ContactError, match="Line 3"):
        load_contacts(path)


def test_empty_file_is_rejected(tmp_path):
    path = write_csv(tmp_path / "c.csv", [])
    with pytest.raises(ContactError, match="no contacts"):
        load_contacts(path)


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(ContactError, match="not found"):
        load_contacts(tmp_path / "missing.csv")


def test_group_helpers():
    contacts = [Contact("+971501234567", "Ali Khan", "News"), Contact("+971509999999", "Sara", "Sales")]
    assert group_names(contacts) == ["News", "Sales"]
    assert list(by_group(contacts)) == ["News", "Sales"]
    assert contacts[0].first_name == "Ali"
