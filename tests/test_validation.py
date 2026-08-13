from __future__ import annotations

from outreachledger.check import check_document

from .helpers import VALID_DOCUMENT, write_document


def error_text(path) -> str:
    return "\n".join(check_document(path).errors)


def test_check_accepts_a_valid_declared_outreach_document(tmp_path):
    report = check_document(write_document(tmp_path))

    assert report.ok
    assert report.document is not None
    assert report.public_status == (
        "DECLARED OUTREACH PLAN - CONTACT, RESEARCH, DELIVERY, AND RESPONSE STATUS UNVERIFIED"
    )


def test_check_rejects_duplicate_organisation_contacts(tmp_path):
    duplicate = VALID_DOCUMENT + "[[targets]]" + VALID_DOCUMENT.split("[[targets]]", 1)[1].replace(
        'id = "example-signal-programming"', 'id = "example-signal-a-and-r"'
    ).replace('contact_name = "Alex Example"', 'contact_name = "Sam Example"')
    path = write_document(tmp_path, duplicate)

    assert "organisation duplicates target" in error_text(path)


def test_check_rejects_bad_contact_url_date_and_shallow_research(tmp_path):
    content = (
        VALID_DOCUMENT.replace('contact_email = "alex@example.org"', 'contact_email = "not-an-email"')
        .replace('research_url = "https://example.org/programming"', 'research_url = "ftp://example.org"')
        .replace('research_checked_on = "2026-08-13"', 'research_checked_on = "13-08-2026"')
        .replace(
            'research_note = "Their recent programme foregrounds hypnotic, hardware-focused live electronic work."',
            'research_note = "Nice work."',
        )
    )

    errors = error_text(write_document(tmp_path, content))

    assert "contact_email must be a valid email address" in errors
    assert "research_url must be an HTTP(S) URL" in errors
    assert "research_checked_on must be an ISO date" in errors
    assert "research_note must be at least 20 characters" in errors


def test_check_requires_warm_context_and_disallows_cold_attachments(tmp_path):
    cold = VALID_DOCUMENT.replace("attachments = []", 'attachments = ["presskit.pdf"]')
    cold_errors = error_text(write_document(tmp_path, cold))
    assert "cold outreach must declare no attachments" in cold_errors

    warm = (
        VALID_DOCUMENT.replace('approach = "cold"', 'approach = "warm"')
        .replace("attachments = []", 'attachments = ["presskit.pdf"]')
    )
    warm_errors = error_text(write_document(tmp_path, warm))
    assert "warm_context is required for warm outreach" in warm_errors


def test_check_enforces_follow_up_ceiling_and_status_fields(tmp_path):
    invalid = (
        VALID_DOCUMENT.replace('status = "researched"', 'status = "contacted"')
        .replace("follow_ups_sent = 0", "follow_ups_sent = 3")
        .replace('next_action = "Recheck the listed programming contact before a personalised send."\n', "")
        .replace('next_action_on = "2026-08-20"\n', "")
    )
    errors = error_text(write_document(tmp_path, invalid))

    assert "follow_ups_sent must be between 0 and 2" in errors
    assert "last_touch_on is required when status is contacted" in errors
    assert "next_action is required while target remains active" in errors
    assert "next_action_on is required while target remains active" in errors


def test_check_rejects_markup_delimiters_in_urls(tmp_path):
    content = VALID_DOCUMENT.replace(
        'url = "https://example.org/portfolio"', 'url = "https://example.org/<unsafe>"'
    )

    assert "links[0].url must be an HTTP(S) URL" in error_text(write_document(tmp_path, content))
