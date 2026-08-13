from __future__ import annotations

import csv
from io import StringIO

from .models import DECLARED_STATUS, Link, OutreachDocument, Target


_DISCLAIMER = (
    "This file is a planning draft. It does not prove research accuracy, permission to contact, "
    "sending, delivery, or a reply. Reconfirm all recipient details, personalisation, links, "
    "timing, and consent manually before any send."
)


def render_brief(document: OutreachDocument) -> str:
    lines = [
        f"# Outreach brief: {_text(document.initiative.title)}",
        "",
        f"**{DECLARED_STATUS}**",
        "",
        _DISCLAIMER,
        "",
        "## Sender",
        "",
        f"- **Name:** {_text(document.profile.name)}",
        f"- **Role:** {_text(document.profile.role)}",
        f"- **Location:** {_text(document.profile.location)}",
    ]
    if document.profile.reply_to:
        lines.append(f"- **Reply address (declared):** {_text(document.profile.reply_to)}")

    lines.extend(
        [
            "",
            "## Initiative",
            "",
            f"- **Service:** {_text(document.initiative.service)}",
            f"- **Purpose:** {_text(document.initiative.purpose)}",
            f"- **Availability:** {_text(document.initiative.availability)}",
            "",
            "## Reference links",
            "",
        ]
    )
    lines.extend(f"- {_markdown_link(link)}" for link in document.links)
    lines.extend(["", "## Target snapshot", ""])

    for target in document.targets:
        lines.extend(
            [
                f"### {_text(target.organisation)} - {_text(target.contact_name)}",
                "",
                f"- **Declared status:** {_text(target.status)}",
                f"- **Category / approach:** {_text(target.category)} / {_text(target.approach)}",
                f"- **Research checked (declared):** {_text(target.research_checked_on)}",
                f"- **Next action:** {_text_or_dash(target.next_action)}",
                f"- **Next action date:** {_text_or_dash(target.next_action_on)}",
                f"- **Follow-ups already declared:** {_text(target.follow_ups_sent)} of 2 maximum",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def render_send_checklist(document: OutreachDocument) -> str:
    lines = [
        "# Manual send checklist",
        "",
        f"**{DECLARED_STATUS}**",
        "",
        _DISCLAIMER,
        "",
        "Complete these checks manually for each individual send. Outreachledger does not perform "
        "any of them and does not send a message.",
        "",
    ]
    for target in document.targets:
        lines.extend(
            [
                f"## {_text(target.organisation)} - {_text(target.contact_name)}",
                "",
                f"- [ ] I independently confirmed the recipient and address: {_text(target.contact_email)}",
                f"- [ ] I rechecked this research source and note: {_text(target.research_url)}",
                f"- [ ] I personalised the draft beyond the declared research note.",
                f"- [ ] I confirmed the recipient can appropriately be contacted for this purpose.",
                f"- [ ] I tested every reference link and checked the current availability/timing.",
                f"- [ ] I confirmed this remains one active contact for {_text(target.organisation)}.",
                f"- [ ] I confirmed the declared follow-up count is within the 2-follow-up ceiling "
                f"({_text(target.follow_ups_sent)} already declared).",
                f"- [ ] I will record the real outcome separately after any manual action; this packet does not do so.",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def render_draft(document: OutreachDocument, target: Target) -> str:
    lines = [
        f"# Draft: {_text(target.draft_subject)}",
        "",
        f"**{DECLARED_STATUS}**",
        "",
        _DISCLAIMER,
        "",
        "## Declared recipient",
        "",
        f"- **Organisation:** {_text(target.organisation)}",
        f"- **Contact:** {_text(target.contact_name)} <{_text(target.contact_email)}>",
        f"- **Approach:** {_text(target.approach)}",
        f"- **Status:** {_text(target.status)}",
        f"- **Research source (not fetched):** {_text(target.research_url)}",
        f"- **Research note (user-declared):** {_text(target.research_note)}",
    ]
    if target.warm_context:
        lines.append(f"- **Warm context (user-declared):** {_text(target.warm_context)}")

    lines.extend(
        [
            "",
            "## Subject",
            "",
            _text(target.draft_subject),
            "",
            "## Draft body",
            "",
            _text(target.draft_body),
            "",
            "## Reference links to review manually",
            "",
        ]
    )
    lines.extend(f"- {_markdown_link(link)}" for link in document.links)
    lines.extend(
        [
            "",
            "## Manual review before sending",
            "",
            "- Confirm the recipient, address, source, personalisation, links, consent, and timing.",
            "- Do not treat this draft as sent, delivered, read, replied to, or accepted.",
            "- Do not exceed two follow-ups; this target declares "
            f"{_text(target.follow_ups_sent)} already sent follow-ups.",
            "",
        ]
    )
    return "\n".join(lines)


def render_targets_csv(document: OutreachDocument) -> str:
    fieldnames = [
        "id",
        "organisation",
        "contact_name",
        "contact_email",
        "category",
        "approach",
        "status",
        "research_checked_on",
        "last_touch_on",
        "follow_ups_sent",
        "next_action_on",
    ]
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for target in document.targets:
        writer.writerow(
            {
                "id": _text(target.id),
                "organisation": _text(target.organisation),
                "contact_name": _text(target.contact_name),
                "contact_email": _text(target.contact_email),
                "category": _text(target.category),
                "approach": _text(target.approach),
                "status": _text(target.status),
                "research_checked_on": _text(target.research_checked_on),
                "last_touch_on": _text(target.last_touch_on),
                "follow_ups_sent": _text(target.follow_ups_sent),
                "next_action_on": _text(target.next_action_on),
            }
        )
    return output.getvalue()


def _markdown_link(link: Link) -> str:
    label = _text(link.label).replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
    return f"[{label}](<{_text(link.url)}>)"


def _text(value: object) -> str:
    if value is None:
        return ""
    return str(value).replace("\r\n", "\n").replace("\r", "\n")


def _text_or_dash(value: object) -> str:
    return _text(value) if value else "-"
