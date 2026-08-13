from __future__ import annotations

import json

from outreachledger.cli import main

from .helpers import VALID_DOCUMENT, write_document


def test_check_command_prints_human_and_json_reports(tmp_path, capsys):
    source = write_document(tmp_path)

    assert main(["check", str(source)]) == 0
    human = capsys.readouterr().out
    assert "OK: declared outreach packet" in human
    assert "STATUS UNVERIFIED" in human

    assert main(["check", str(source), "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["ok"] is True
    assert report["profile"]["name"] == "Example Artist"
    assert report["targets"][0]["id"] == "example-signal-programming"


def test_check_command_returns_nonzero_for_invalid_document(tmp_path, capsys):
    source = write_document(tmp_path, VALID_DOCUMENT.replace('follow_ups_sent = 0', 'follow_ups_sent = 9'))

    assert main(["check", str(source)]) == 1
    output = capsys.readouterr().out
    assert "ERROR:" in output
    assert "follow_ups_sent must be between 0 and 2" in output


def test_build_command_creates_packet(tmp_path, capsys):
    source = write_document(tmp_path)
    output = tmp_path / "packet"

    assert main(["build", str(source), "--output", str(output)]) == 0
    message = capsys.readouterr().out
    assert "Built Outreachledger packet" in message
    assert (output / "manifest.json").is_file()
