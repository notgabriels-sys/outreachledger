from __future__ import annotations

import csv
import json

import pytest

from outreachledger.build import BuildError, build_packet

from .helpers import VALID_DOCUMENT, write_document


def test_build_creates_reviewable_declared_packet(tmp_path):
    source = write_document(
        tmp_path,
        VALID_DOCUMENT.replace('draft_subject = "Live performance proposal: Example Artist"', 'draft_subject = "Proposal <&>"'),
    )
    output = tmp_path / "outreach-packet"

    result = build_packet(source, output)

    assert result.output_dir == output
    assert (output / "OUTREACH_BRIEF.md").is_file()
    assert (output / "SEND_CHECKLIST.md").is_file()
    assert (output / "targets.csv").is_file()
    assert (output / "drafts" / "example-signal-programming.md").is_file()
    brief = (output / "OUTREACH_BRIEF.md").read_text(encoding="utf-8")
    draft = (output / "drafts" / "example-signal-programming.md").read_text(encoding="utf-8")
    assert "DECLARED OUTREACH PLAN" in brief
    assert "does not prove research accuracy, permission to contact, sending, delivery, or a reply" in brief
    assert "Proposal <&>" in draft
    assert "## Manual review before sending" in draft

    with (output / "targets.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert rows == [
        {
            "id": "example-signal-programming",
            "organisation": "Example Signal",
            "contact_name": "Alex Example",
            "contact_email": "alex@example.org",
            "category": "venue",
            "approach": "cold",
            "status": "researched",
            "research_checked_on": "2026-08-13",
            "last_touch_on": "",
            "follow_ups_sent": "0",
            "next_action_on": "2026-08-20",
        }
    ]

    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["format"] == "outreachledger-manifest/v1"
    assert manifest["public_status"].startswith("DECLARED OUTREACH PLAN")
    assert [entry["path"] for entry in manifest["files"]] == [
        "OUTREACH_BRIEF.md",
        "SEND_CHECKLIST.md",
        "drafts/example-signal-programming.md",
        "targets.csv",
    ]


def test_build_does_not_write_when_validation_fails(tmp_path):
    source = write_document(tmp_path, VALID_DOCUMENT.replace('contact_email = "alex@example.org"', 'contact_email = "bad"'))
    output = tmp_path / "outreach-packet"

    with pytest.raises(BuildError, match="contact_email"):
        build_packet(source, output)

    assert not output.exists()


def test_build_refuses_to_overwrite_existing_output(tmp_path):
    source = write_document(tmp_path)
    output = tmp_path / "outreach-packet"
    output.mkdir()
    (output / "keep.txt").write_text("keep", encoding="utf-8")

    with pytest.raises(BuildError, match="already exists"):
        build_packet(source, output)

    assert (output / "keep.txt").read_text(encoding="utf-8") == "keep"
