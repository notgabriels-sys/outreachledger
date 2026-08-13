from __future__ import annotations

from pathlib import Path
from typing import Any
import tomllib

from .models import Initiative, Link, OutreachDocument, Profile, Target


class DocumentParseError(ValueError):
    """A source document cannot be read as an Outreachledger TOML document."""


def load_document(source: str | Path) -> OutreachDocument:
    """Load TOML without performing business-rule validation."""

    path = Path(source)
    if not path.is_file():
        raise DocumentParseError(f"source file does not exist or is not a file: {path}")

    try:
        raw = tomllib.loads(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as error:
        raise DocumentParseError(f"source file is not UTF-8: {path}") from error
    except tomllib.TOMLDecodeError as error:
        raise DocumentParseError(f"could not parse TOML: {error}") from error

    if not isinstance(raw, dict):
        raise DocumentParseError("top level must be a TOML table")

    structure_errors: list[str] = []
    profile_data = _table(raw.get("profile"), "profile", structure_errors)
    initiative_data = _table(raw.get("initiative"), "initiative", structure_errors)
    link_data = _array_of_tables(raw.get("links"), "links", structure_errors)
    target_data = _array_of_tables(raw.get("targets"), "targets", structure_errors)

    return OutreachDocument(
        source=path,
        profile=Profile(
            name=profile_data.get("name"),
            role=profile_data.get("role"),
            location=profile_data.get("location"),
            reply_to=profile_data.get("reply_to"),
        ),
        initiative=Initiative(
            title=initiative_data.get("title"),
            service=initiative_data.get("service"),
            purpose=initiative_data.get("purpose"),
            availability=initiative_data.get("availability"),
        ),
        links=tuple(Link(label=item.get("label"), url=item.get("url")) for item in link_data),
        targets=tuple(
            Target(
                id=item.get("id"),
                organisation=item.get("organisation"),
                contact_name=item.get("contact_name"),
                contact_email=item.get("contact_email"),
                category=item.get("category"),
                approach=item.get("approach"),
                warm_context=item.get("warm_context"),
                research_url=item.get("research_url"),
                research_note=item.get("research_note"),
                research_checked_on=item.get("research_checked_on"),
                status=item.get("status"),
                last_touch_on=item.get("last_touch_on"),
                follow_ups_sent=item.get("follow_ups_sent"),
                attachments=item.get("attachments", []),
                draft_subject=item.get("draft_subject"),
                draft_body=item.get("draft_body"),
                next_action=item.get("next_action"),
                next_action_on=item.get("next_action_on"),
            )
            for item in target_data
        ),
        structure_errors=tuple(structure_errors),
    )


def _table(value: Any, name: str, errors: list[str]) -> dict[str, Any]:
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    errors.append(f"{name} must be a TOML table")
    return {}


def _array_of_tables(value: Any, name: str, errors: list[str]) -> list[dict[str, Any]]:
    if value is None:
        return []
    if not isinstance(value, list):
        errors.append(f"{name} must be an array of TOML tables")
        return []

    tables: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        if isinstance(item, dict):
            tables.append(item)
        else:
            errors.append(f"{name}[{index}] must be a TOML table")
    return tables
