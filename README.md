# Outreachledger

Outreachledger is an offline command-line tool for preparing a small,
reviewable outreach packet for booking, labels, studios, client work, or
institutions. It validates declared contact and follow-up details, then builds
plain Markdown and CSV material for manual review.

It is deliberately not a contact scraper, CRM, mail client, sender, tracking
tool, or live research verifier.

## What it does

- validates one TOML file containing an initiative, reference links, and a
  small list of outreach targets;
- asks for a concrete research note, source URL, declared review date, a draft,
  and a next action for every target;
- enforces one contact per organisation within a packet, a maximum of two
  follow-ups, warm-outreach context, and no declared file attachments for cold
  outreach;
- produces an offline review packet with an overview, pre-send checklist,
  per-target Markdown drafts, a CSV target table, and checksummed manifest.

Every generated document clearly states:

```text
DECLARED OUTREACH PLAN - CONTACT, RESEARCH, DELIVERY, AND RESPONSE STATUS UNVERIFIED
```

That is intentional. A field such as `status = "contacted"` remains a user
declaration; it is never evidence that a message was sent, delivered,
received, or answered.

## Install

Requires Python 3.11 or newer.

```bash
uv tool install .
```

For a local development checkout:

```bash
uv venv
uv pip install --python .venv/bin/python -e '.[dev]'
```

## Use

Start from the fictional example. Do not leave its placeholder names, emails,
or `example.org` links in a real packet.

```bash
cp examples/outreach-example.toml my-outreach.toml
outreachledger check my-outreach.toml
outreachledger build my-outreach.toml --output ./outreach-packet
```

For automation or inspection, `check` also offers JSON:

```bash
outreachledger check my-outreach.toml --json
```

`build` refuses to overwrite an existing output directory. Review the
generated `SEND_CHECKLIST.md` immediately before any manual send.

## Input shape

```toml
[profile]
name = "Your name"
role = "Your role"
location = "Berlin, Germany"
reply_to = "you@example.com" # optional

[initiative]
title = "A short working title"
service = "Live performance"
purpose = "Why this is a relevant, specific approach."
availability = "October to December 2026"

[[links]]
label = "Portfolio"
url = "https://example.com/portfolio"

[[targets]]
id = "organisation-contact"
organisation = "Organisation"
contact_name = "Contact name"
contact_email = "contact@example.com"
category = "venue" # artist, label, venue, festival, studio, institution, other
approach = "cold" # cold or warm
# warm_context = "How you know each other" # required when approach is warm
research_url = "https://example.com/source"
research_note = "A specific observation you will independently recheck."
research_checked_on = "2026-08-13"
status = "researched" # researched, contacted, replied, proposal-sent, won, lost, nurture
follow_ups_sent = 0
attachments = [] # cold outreach must remain empty
draft_subject = "A concise, personal subject"
draft_body = "Hi Name,\\n\\nPersonalised draft text."
next_action = "Recheck details before a personalised manual send."
next_action_on = "2026-08-20"
```

For every status other than `researched`, add `last_touch_on = "YYYY-MM-DD"`.
Active statuses (`researched`, `contacted`, `replied`, `proposal-sent`, and
`nurture`) also need a next action and date. A `won` or `lost` declaration is
still not a signed agreement or a verified result.

## Safety boundaries

- Outreachledger makes no network requests and has no browser or email
  integration.
- It does not discover or verify recipients, research claims, URL freshness,
  permission to contact, sending, delivery, responses, booking outcomes, or
  contractual status.
- Use only contacts and research information you are permitted to handle.
- Respect each recipient’s contact preferences and applicable privacy and
  marketing rules. The validation rules are operational guardrails, not legal
  advice.
- It does not attach files or send a draft. Cold targets must explicitly
  declare no attachments; share reviewed links manually where appropriate.

## Generated packet

```text
outreach-packet/
├── OUTREACH_BRIEF.md
├── SEND_CHECKLIST.md
├── targets.csv
├── drafts/
│   └── organisation-contact.md
└── manifest.json
```

The manifest hashes the generated review files, not external sites, inboxes,
or delivery records.

## Development

```bash
uv run pytest
uv build
```

The test suite uses only fictional example data. Running it neither contacts
nor represents a real person, label, venue, studio, or institution.

## Licence

[MIT](LICENSE)

---

---

---

<!-- funnel-footer -->
Part of the Gabriel Tools + Code catalog — [browse all tools, products, repositories, and services](https://gabriel-tools-and-code.notgabriels960914.chatgpt.site/).

Free and open source: [theme-contrast](https://github.com/notgabriels-sys/theme-contrast) (WCAG contrast checking for colour themes) · [htmlshot](https://github.com/notgabriels-sys/htmlshot) (HTML → exact-size PNG/PDF) · [50 dark themes for Claude Code](https://github.com/notgabriels-sys/claude-code-50-dark-themes).

Hologram People soundware and Gabriel audio/product work are linked from the master catalog above.

Mixing and mastering enquiries — [public preview](https://gabriel-mixing-and-mastering-d1dmyt.v2.appdeploy.ai/).
