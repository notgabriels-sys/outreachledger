from __future__ import annotations

from pathlib import Path

import pytest

from outreachledger.parser import DocumentParseError, load_document

from .helpers import write_document


def test_load_document_parses_declared_profile_and_target(tmp_path):
    path = write_document(tmp_path)

    document = load_document(path)

    assert document.profile.name == "Example Artist"
    assert document.profile.reply_to == "hello@example.org"
    assert document.initiative.title == "Autumn live and mixing outreach"
    assert [link.label for link in document.links] == ["Portfolio", "EPK"]
    assert document.targets[0].id == "example-signal-programming"
    assert document.targets[0].attachments == []


def test_load_document_explains_invalid_toml(tmp_path):
    path = write_document(tmp_path, "[profile\nname = \"Broken\"\n")

    with pytest.raises(DocumentParseError, match="could not parse TOML"):
        load_document(path)


def test_load_document_explains_a_missing_file(tmp_path):
    path = Path(tmp_path) / "missing.toml"

    with pytest.raises(DocumentParseError, match="does not exist"):
        load_document(path)
