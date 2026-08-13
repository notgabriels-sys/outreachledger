from __future__ import annotations

from datetime import date
import re
from typing import Any
from urllib.parse import urlparse

from .models import (
    ACTIVE_STATUSES,
    APPROACHES,
    TARGET_CATEGORIES,
    TARGET_STATUSES,
    Link,
    OutreachDocument,
    Target,
)


_EMAIL_PATTERN = re.compile(r"^[^\s@<>\"']+@[^\s@<>\"']+\.[^\s@<>\"']+$")
_ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_URL_FORBIDDEN = frozenset("<>\"'")


def validate_document(document: OutreachDocument) -> list[str]:
    """Return all internal-consistency errors for a declared outreach document."""

    errors = list(document.structure_errors)
    _validate_required_strings(
        document.profile,
        "profile",
        ("name", "role", "location"),
        errors,
    )
    if document.profile.reply_to is not None and not _is_email(document.profile.reply_to):
        errors.append("profile.reply_to must be a valid email address")

    _validate_required_strings(
        document.initiative,
        "initiative",
        ("title", "service", "purpose", "availability"),
        errors,
    )

    if not document.links:
        errors.append("at least one links entry is required")
    for index, link in enumerate(document.links):
        _validate_link(link, f"links[{index}]", errors)

    if not document.targets:
        errors.append("at least one targets entry is required")

    seen_ids: dict[str, int] = {}
    seen_organisations: dict[str, tuple[int, str]] = {}
    for index, target in enumerate(document.targets):
        prefix = _target_prefix(index, target)
        _validate_target(target, prefix, errors)

        if _is_nonempty_string(target.id):
            existing_id = seen_ids.get(target.id)
            if existing_id is not None:
                errors.append(f"{prefix}.id duplicates target {existing_id + 1}")
            else:
                seen_ids[target.id] = index

        if _is_nonempty_string(target.organisation):
            normalised = " ".join(target.organisation.split()).casefold()
            existing_organisation = seen_organisations.get(normalised)
            if existing_organisation is not None:
                errors.append(
                    f"{prefix}.organisation duplicates target {existing_organisation[0] + 1} "
                    f"({existing_organisation[1]})"
                )
            else:
                seen_organisations[normalised] = (index, target.organisation)

    return errors


def _validate_required_strings(value: Any, prefix: str, fields: tuple[str, ...], errors: list[str]) -> None:
    for field in fields:
        if not _is_nonempty_string(getattr(value, field)):
            errors.append(f"{prefix}.{field} is required")


def _validate_link(link: Link, prefix: str, errors: list[str]) -> None:
    if not _is_nonempty_string(link.label):
        errors.append(f"{prefix}.label is required")
    if not _is_http_url(link.url):
        errors.append(f"{prefix}.url must be an HTTP(S) URL")


def _validate_target(target: Target, prefix: str, errors: list[str]) -> None:
    for field in (
        "id",
        "organisation",
        "contact_name",
        "contact_email",
        "category",
        "approach",
        "research_url",
        "research_note",
        "research_checked_on",
        "status",
        "draft_subject",
        "draft_body",
    ):
        if not _is_nonempty_string(getattr(target, field)):
            errors.append(f"{prefix}.{field} is required")

    if _is_nonempty_string(target.id) and not _ID_PATTERN.fullmatch(target.id):
        errors.append(f"{prefix}.id must be lowercase kebab-case")
    if not _is_email(target.contact_email):
        errors.append(f"{prefix}.contact_email must be a valid email address")
    if target.category not in TARGET_CATEGORIES:
        choices = ", ".join(sorted(TARGET_CATEGORIES))
        errors.append(f"{prefix}.category must be one of: {choices}")
    if target.approach not in APPROACHES:
        errors.append(f"{prefix}.approach must be cold or warm")
    if target.approach == "warm" and not _is_nonempty_string(target.warm_context):
        errors.append(f"{prefix}.warm_context is required for warm outreach")
    if not _is_http_url(target.research_url):
        errors.append(f"{prefix}.research_url must be an HTTP(S) URL")
    if _is_nonempty_string(target.research_note) and len(target.research_note.strip()) < 20:
        errors.append(f"{prefix}.research_note must be at least 20 characters")
    if not _is_iso_date(target.research_checked_on):
        errors.append(f"{prefix}.research_checked_on must be an ISO date (YYYY-MM-DD)")
    if target.status not in TARGET_STATUSES:
        choices = ", ".join(sorted(TARGET_STATUSES))
        errors.append(f"{prefix}.status must be one of: {choices}")

    if target.last_touch_on is not None and not _is_iso_date(target.last_touch_on):
        errors.append(f"{prefix}.last_touch_on must be an ISO date (YYYY-MM-DD)")
    if target.status in TARGET_STATUSES and target.status != "researched" and not _is_iso_date(target.last_touch_on):
        errors.append(f"{prefix}.last_touch_on is required when status is {target.status}")

    if not _is_follow_up_count(target.follow_ups_sent):
        errors.append(f"{prefix}.follow_ups_sent must be between 0 and 2")
    if not _is_string_list(target.attachments):
        errors.append(f"{prefix}.attachments must be a list of file names")
    elif target.approach == "cold" and target.attachments:
        errors.append(f"{prefix}.cold outreach must declare no attachments")

    if target.status in ACTIVE_STATUSES:
        if not _is_nonempty_string(target.next_action):
            errors.append(f"{prefix}.next_action is required while target remains active")
        if not _is_iso_date(target.next_action_on):
            errors.append(f"{prefix}.next_action_on is required while target remains active")
    elif target.next_action_on is not None and not _is_iso_date(target.next_action_on):
        errors.append(f"{prefix}.next_action_on must be an ISO date (YYYY-MM-DD)")


def _target_prefix(index: int, target: Target) -> str:
    if _is_nonempty_string(target.id):
        return f"targets[{index}] ({target.id})"
    return f"targets[{index}]"


def _is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_email(value: Any) -> bool:
    return isinstance(value, str) and bool(_EMAIL_PATTERN.fullmatch(value))


def _is_http_url(value: Any) -> bool:
    if not isinstance(value, str) or not value or value != value.strip():
        return False
    if any(character.isspace() or character in _URL_FORBIDDEN for character in value):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _is_iso_date(value: Any) -> bool:
    if not _is_nonempty_string(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _is_follow_up_count(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 2


def _is_string_list(value: Any) -> bool:
    return isinstance(value, list) and all(_is_nonempty_string(item) for item in value)
