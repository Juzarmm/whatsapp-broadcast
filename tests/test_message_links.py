import pytest

from whatsapp_broadcast.contacts import Contact, ContactError
from whatsapp_broadcast.links import chat_link
from whatsapp_broadcast.message import MessageError, check_template, render

CONTACT = Contact("+971501234567", "Ali Khan", "News")


def test_render_fills_placeholders():
    text = render("Hi {first_name}, news for {group}: welcome {name}.", CONTACT)
    assert text == "Hi Ali, news for News: welcome Ali Khan."


def test_same_template_can_be_checked_alone():
    check_template("Hello {name}")


def test_unknown_placeholder_is_rejected():
    with pytest.raises(MessageError, match="Unknown placeholder"):
        render("Hi {phone}", CONTACT)


def test_empty_template_is_rejected():
    with pytest.raises(MessageError, match="empty"):
        check_template("   ")


def test_broken_brace_is_rejected():
    with pytest.raises(MessageError, match="brace"):
        check_template("Hi {name")


def test_link_encodes_the_message():
    url = chat_link("+971501234567", "Hi Ali & Sara")
    assert url.startswith("https://wa.me/971501234567?text=")
    assert "%26" in url
    assert " " not in url


def test_link_needs_country_code():
    with pytest.raises(ContactError, match="country code"):
        chat_link("0501234567", "Hi")
