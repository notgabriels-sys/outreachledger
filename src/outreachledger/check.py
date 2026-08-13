from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .models import DECLARED_STATUS, OutreachDocument
from .parser import DocumentParseError, load_document
from .validation import validate_document


@dataclass(frozen=True)
class CheckReport:
    ok: bool
    errors: tuple[str, ...]
    document: OutreachDocument | None
    public_status: str = DECLARED_STATUS

    def as_dict(self) -> dict[str, Any]:
        document = self.document
        return {
            "ok": self.ok,
            "errors": list(self.errors),
            "public_status": self.public_status,
            "profile": None
            if document is None
            else {
                "name": document.profile.name,
                "role": document.profile.role,
                "location": document.profile.location,
                "reply_to": document.profile.reply_to,
            },
            "initiative": None
            if document is None
            else {
                "title": document.initiative.title,
                "service": document.initiative.service,
                "availability": document.initiative.availability,
            },
            "targets": []
            if document is None
            else [
                {
                    "id": target.id,
                    "organisation": target.organisation,
                    "status": target.status,
                    "research_checked_on": target.research_checked_on,
                }
                for target in document.targets
            ],
        }


def check_document(source: str | Path) -> CheckReport:
    """Check a local TOML file without contacting external services."""

    try:
        document = load_document(source)
    except DocumentParseError as error:
        return CheckReport(ok=False, errors=(str(error),), document=None)

    errors = tuple(validate_document(document))
    return CheckReport(ok=not errors, errors=errors, document=document)
