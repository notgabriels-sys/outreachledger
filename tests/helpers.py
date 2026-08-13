from __future__ import annotations

from pathlib import Path


VALID_DOCUMENT = '''
[profile]
name = "Example Artist"
role = "Berlin-based electronic live performer and mixing engineer"
location = "Berlin, Germany"
reply_to = "hello@example.org"

[initiative]
title = "Autumn live and mixing outreach"
service = "Live performance and mixing"
purpose = "Introduce a focused electronic live set and studio services."
availability = "October to December 2026"

[[links]]
label = "Portfolio"
url = "https://example.org/portfolio"

[[links]]
label = "EPK"
url = "https://example.org/epk"

[[targets]]
id = "example-signal-programming"
organisation = "Example Signal"
contact_name = "Alex Example"
contact_email = "alex@example.org"
category = "venue"
approach = "cold"
research_url = "https://example.org/programming"
research_note = "Their recent programme foregrounds hypnotic, hardware-focused live electronic work."
research_checked_on = "2026-08-13"
status = "researched"
follow_ups_sent = 0
attachments = []
draft_subject = "Live performance proposal: Example Artist"
draft_body = "Hi Alex,\\n\\nI noticed your recent live programme and think this set may be a close fit.\\n\\nBest,\\nExample Artist"
next_action = "Recheck the listed programming contact before a personalised send."
next_action_on = "2026-08-20"
'''.lstrip()


def write_document(tmp_path: Path, content: str = VALID_DOCUMENT) -> Path:
    path = tmp_path / "outreach.toml"
    path.write_text(content, encoding="utf-8")
    return path
