# Kudos & Accolades — Canonical Record

Use this reference for the full schema, CLI flags, batch patterns, and field limits when writing kudos to the CLIN9 dashboard. The always-on routing, capture, and guardrail rules live in the parent SKILL.md.

## Canonical record (CUI-safe)

```json
{
  "id": "kudos-YYYYMMDD-recipient-slug",
  "title": "Short headline (<=140 chars)",
  "recipient": "Person or team (<=100 chars)",
  "recipient_role": "Role (<=80 chars)",
  "given_by": "Actual giver — COR, customer, or peer (<=100 chars)",
  "given_by_org": "Giver organization (<=80 chars)",
  "category": "One of: Customer Praise, Delivery Excellence, Teamwork, Innovation, Leadership, Above & Beyond",
  "portfolio": "clin9 (or all for contract-wide)",
  "message": "CUI-safe recognition or quote (<=500 chars)",
  "date": "YYYY-MM-DD",
  "source": "agent-kudos or the actual giver identifier",
  "featured_for_exec": true,
  "contract_id": "fra-devops",
  "last_updated": "ISO timestamp",
  "updated_by": "agent-kudos"
}
```

`featured_for_exec` defaults to true. Set false for minor internal-only shoutouts so they do not clutter the Executive Center.

## CLI

Single accolade:

```bash
cd "C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard"
python write_status.py --role kudos --contract-id fra-devops --portfolio clin9 \
  --recipient "<name>" --recipient-role "<role>" \
  --given-by "<giver>" --given-by-org "<org>" \
  --category "Delivery Excellence" \
  --title "<headline>" \
  --message "<CUI-safe message>" \
  --date "<YYYY-MM-DD>"
```

Add `--no-featured` for a non-exec shoutout. Omit `--date` to default to today; the record should still state the actual recognition date when known.

Batch:

```bash
python write_status.py --role kudos --contract-id fra-devops --portfolio clin9 \
  --kudos-file data/kudos_batch.json
```

`--kudos-file` accepts a JSON object with an `accolades` or `kudos` array, or a bare array.

Embedded in any role payload:

```json
{"accolades": [ { ... }, { ... } ]}
```

or `"kudos": [ ... ]`. `write_status.py` extracts, validates, writes each item to `contracts/{contract_id}/accolades/{id}`, refreshes `executive_rollups/{contract_id}`, and syncs local `data/accolades.json`.

## Verification

- The CLI prints `✅ N accolade(s) processed...` or `Ingested N accolade(s)...`.
- A count of 0 or a `Skipped accolade ... CUI/PII guardrail` line means rejection. The guardrail skips silently; exit status is not proof.
- The script refreshes the executive rollup only when at least one item is written. A skipped item does not appear in `recent_accolades` or increment `accolades_count`.

## Field limits and behavior

| Field | Limit / default |
|---|---|
| recipient | 100 chars; defaults to "Project Team" if blank |
| message | 500 chars; truncation is silent |
| title | 140 chars; defaults to "<category> — <recipient>" |
| recipient_role | 80 chars |
| given_by | 100 chars; defaults to `agent-kudos` |
| given_by_org | 80 chars |
| category | 50 chars; defaults to "Teamwork" |
| portfolio | 40 chars; defaults to the CLI portfolio or `all` |
| date | first 10 chars of the supplied date, else today |

Do not rely on defaults for recognition records: a blank recipient becomes a team entry, and a blank giver becomes the bot. Require both.

## CUI/PII guardrail

The ingestion rejects payloads containing SSNs (`NNN-NN-NNNN`), CVE IDs (`CVE-YYYY-NNNN...`), private key headers, or GCP API keys (`AIza...`). It also skips records with these patterns. Sensitive client security findings that do not match a regex can still be unsafe; redact or paraphrase before sending. The guardrail is a filter, not a review.

## Executive rollup

`executive_rollups/{contract_id}` keeps `recent_accolades` (top 10 featured, newest first) and `accolades_count` (all items). The dashboard's Executive Center reads this rollup. The project tab reads the `accolades` subcollection.
