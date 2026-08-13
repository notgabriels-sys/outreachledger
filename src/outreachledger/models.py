from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DECLARED_STATUS = (
    "DECLARED OUTREACH PLAN - CONTACT, RESEARCH, DELIVERY, AND RESPONSE STATUS UNVERIFIED"
)

TARGET_CATEGORIES = frozenset({"artist", "label", "venue", "festival", "studio", "institution", "other"})
APPROACHES = frozenset({"cold", "warm"})
TARGET_STATUSES = frozenset(
    {"researched", "contacted", "replied", "proposal-sent", "won", "lost", "nurture"}
)
ACTIVE_STATUSES = frozenset({"researched", "contacted", "replied", "proposal-sent", "nurture"})


@dataclass(frozen=True)
class Profile:
    name: Any = None
    role: Any = None
    location: Any = None
    reply_to: Any = None


@dataclass(frozen=True)
class Initiative:
    title: Any = None
    service: Any = None
    purpose: Any = None
    availability: Any = None


@dataclass(frozen=True)
class Link:
    label: Any = None
    url: Any = None


@dataclass(frozen=True)
class Target:
    id: Any = None
    organisation: Any = None
    contact_name: Any = None
    contact_email: Any = None
    category: Any = None
    approach: Any = None
    warm_context: Any = None
    research_url: Any = None
    research_note: Any = None
    research_checked_on: Any = None
    status: Any = None
    last_touch_on: Any = None
    follow_ups_sent: Any = None
    attachments: Any = field(default_factory=list)
    draft_subject: Any = None
    draft_body: Any = None
    next_action: Any = None
    next_action_on: Any = None


@dataclass(frozen=True)
class OutreachDocument:
    source: Path
    profile: Profile
    initiative: Initiative
    links: tuple[Link, ...]
    targets: tuple[Target, ...]
    structure_errors: tuple[str, ...] = ()
