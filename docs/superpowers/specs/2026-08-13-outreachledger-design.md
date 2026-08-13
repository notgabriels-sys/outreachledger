# Outreachledger design

**Date:** 2026-08-13  
**Status:** Approved implementation plan

## Purpose

Outreachledger is a local, offline command-line tool for preparing a small,
personalised outreach packet for a service, live booking, label, studio, or
institutional opportunity. A single TOML file describes an initiative and its
targets. The tool validates the declared record and produces reviewable drafts
and checklists.

It is intentionally a preparation tool, not a CRM, a contact scraper, a mail
client, or a delivery tracker.

## User workflow

1. Copy `examples/outreach-example.toml` and replace all example-only details
   with real, authorised information.
2. For each target, record one contact, a specific research note, a source URL,
   a declared research date, a draft subject/body, and the planned next action.
3. Run `outreachledger check outreach.toml` before reviewing or sending.
4. Run `outreachledger build outreach.toml --output packet/` to create the
   review packet.
5. Reconfirm contact details, research, permission, links, and timing manually
   immediately before any send.

## Explicit boundaries

- No network calls, browser automation, contact discovery, CRM integration,
  sending, tracking pixels, email delivery, or email-open tracking.
- A status such as `contacted` is a user declaration. It is never proof that a
  message was sent, delivered, received, or replied to.
- A research URL and note are supplied by the user. The tool does not fetch or
  verify them.
- The builder never generates a claim of permission, commercial agreement,
  confirmed booking, live date, or response.
- Example data uses fictional organisations and `example.org` URLs only.

## CLI

```text
outreachledger check OUTREACH_TOML [--json]
outreachledger build OUTREACH_TOML --output OUTPUT_DIR
```

`check` exits zero only when the declared document is internally consistent.
`build` first checks and then writes a new output directory atomically. It
refuses to overwrite an existing output directory.

## Input model

```toml
[profile]
name = "..."
role = "..."
location = "..."
reply_to = "optional@address.example"

[initiative]
title = "..."
service = "..."
purpose = "..."
availability = "..."

[[links]]
label = "Portfolio"
url = "https://..."

[[targets]]
id = "unique-kebab-id"
organisation = "..."
contact_name = "..."
contact_email = "..."
category = "artist | label | venue | festival | studio | institution | other"
approach = "cold | warm"
warm_context = "required only for warm outreach"
research_url = "https://..."
research_note = "A concrete, personally authored observation to verify."
research_checked_on = "YYYY-MM-DD"
status = "researched | contacted | replied | proposal-sent | won | lost | nurture"
last_touch_on = "required for status other than researched"
follow_ups_sent = 0
attachments = []
draft_subject = "..."
draft_body = "..."
next_action = "..."
next_action_on = "YYYY-MM-DD"
```

## Validation rules

- Required profile/initiative strings must be non-empty.
- Optional reply and target addresses must be structurally valid email
  addresses; URLs must be HTTP(S) and contain no whitespace or markup
  delimiters.
- At least one portfolio/reference link and one target are required.
- Target ids and normalised organisation names are unique: one active contact
  per organisation in a packet.
- Category, approach, and status are closed sets.
- A warm approach needs a non-empty `warm_context`; a cold approach must
  declare no attachments.
- `research_note` must be specific enough to review (at least 20 characters),
  while remaining a user declaration rather than a verified fact.
- Dates must be ISO calendar dates.
- `follow_ups_sent` is an integer from 0 through 2.
- Any status other than `researched` requires `last_touch_on`.
- `next_action` and `next_action_on` are required while a target remains in
  `researched`, `contacted`, `replied`, `proposal-sent`, or `nurture`.

## Outputs

On a successful build, the new output directory contains:

```text
OUTREACH_BRIEF.md
SEND_CHECKLIST.md
targets.csv
drafts/<target-id>.md
manifest.json
```

Every human-readable output begins with the following clear boundary:

```text
DECLARED OUTREACH PLAN - CONTACT, RESEARCH, DELIVERY, AND RESPONSE STATUS UNVERIFIED
```

The send checklist prompts a manual pre-send confirmation for consent,
recipient detail, research currency, link accessibility, personalisation, and
follow-up limit. Draft files are plain Markdown, not messages transmitted by
the tool.

## Test plan

- valid profile parsing and normalisation;
- required-field, date, URL, email, enum, and duplicate-organisation errors;
- warm/cold and follow-up-limit rules;
- human and JSON command output;
- deterministic packet contents, CSV quoting, text escaping, and manifest;
- no output when validation fails and no overwrite of an existing output;
- installed CLI smoke test and source/wheel builds before publishing.
