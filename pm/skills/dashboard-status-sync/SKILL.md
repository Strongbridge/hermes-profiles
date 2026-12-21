---
name: dashboard-status-sync
description: Write CLIN9 dashboard status and kudos records.
---

# Dashboard Status Sync

## When to use

You (PM, BA, or SM bot) have assessed project status in Slack and need to persist it to the dashboard JSON file as the status record of record. Confirm whether the live HTML dashboard reads that file or a Firestore status doc before promising a visible update — local JSON alone does not guarantee it. Also use this skill when someone asks where to send project kudos, or when a bot receives recognition to record.

## Dashboard data directory

```
C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard/data/
```

Always serve the dashboard via HTTP: `python3 -m http.server 8080` from the `dashboard/` directory, then open `http://127.0.0.1:8080/index.html`.

## Your status file

| Bot | File |
|-----|------|
| PM (@project_manager) | `pm_status.json` |
| BA (@business_analyst) | `ba_status.json` |
| SM (@scrum_master) | `sm_status.json` |

## Portfolio / catalog structure

The CLIN9 dashboard persists two related but distinct kinds of state:

1. **Portfolio catalog** — which portfolios/applications exist under each business unit, and who owns them. Source of truth: `dashboard/src/portfolioConfig.js` (the `PORTFOLIOS` object). Each entry records `num`, `name`, `short`, `owner`, `description` (and an optional `parent`).
2. **Portfolio health / requirements state** — the current status of each portfolio. Persisted in `dashboard/data/onm_*_status.json`:
   - `onm_pm_status.json` → `task_health` (health + notes)
   - `onm_sm_status.json` → `task_progress` (status + notes)
   - `onm_ba_status.json` → `task_requirements` (status + notes)

When you add a portfolio that does not yet exist anywhere, you must add it to **both** places (see "Creating a new portfolio entry").

## Creating a new portfolio entry

When a user asks you to create a new portfolio/application record (e.g. "create D365 portfolio under O&M, application RCS, owner Christina Morris"), follow this order:

1. **Resolve the acronym and the owner first.** Search the Obsidian vault and the dashboard for the existing catalog structure and any status docs. Do not assume "D365" means Microsoft Dynamics 365 — in this project "D365" is an internal portfolio name (a collection of D365 applications). Confirm the business unit, portfolio name, application, and owner before touching any file. **Resolve the owner as the system/project owner (the person accountable for the portfolio), not the developer or QA who is merely on the team — cross-check the team roster before writing the owner.** When the portfolio is an application collection, name it `<portfolio> for <application>` (e.g. "D365 for RCS"). For O&M internal portfolios, no external Microsoft/D365 connection is required — track entirely on the dashboard.
2. **Add the catalog entry** to `dashboard/src/portfolioConfig.js` in the matching business unit's `tasks` array, with `num`, `name`, `short`, `owner`, and `description`.
3. **Add the status entries** to the three `onm_*_status.json` files:
   - `onm_pm_status.json` → `task_health[<num>] = {"health": "gray", "notes": "Portfolio provisionally added; no health baseline yet — O&M PM to complete assessment."}`
   - `onm_sm_status.json` → `task_progress[<num>] = {"status": "pending", "notes": "Portfolio provisionally added; no sprint activity assigned yet."}`
   - `onm_ba_status.json` → `task_requirements[<num>] = {"status": "pending", "notes": "No requirements documented yet; O&M BA to baseline requirements."}`
4. **Validate** each edited JSON file parses (`python3 -c "import json; json.load(open('<file>'))"`).
5. **Confirm in Slack** only if the Slack connector is `connected: true`; otherwise note the posting gap (see "Slack posting gate").

## Standing rules for O&M portfolio catalog entries

- **No external connection for O&M portfolios.** The O&M portfolio is tracked entirely in the dashboard (`portfolioConfig.js` + `onm_*_status.json`). Do not attempt to reach Microsoft/Dynamics 365 or any other external system to create or update portfolio records — the dashboard is the source of truth.
- **Owner = accountable owner, not team member.** The `owner` field must name the system/project owner or responsible lead. A developer, QA, or BA who is on the team is not the owner. Cross-check the team roster (e.g. `team_profiles.json`) before setting owner.
- **Name = portfolio by application.** New application-collection portfolios are named `<portfolio> for <application>` (e.g. "D365 for RCS").
- **Read before write; validate after every write.** Load the existing file first, then write and validate JSON syntax. The dashboard files are shared across bots.
- **Slack posting gate.** Post only if the Slack connector is `connected: true` (check via `manage_connections(action='status')`). Otherwise note the posting gap.

## How to write your status

### Correct workflow: read → modify → write → validate

**Never write to a JSON file without reading it first.** The dashboard files are shared across bots — overwriting without reading loses other bots' updates.

1. **Read** the existing file with the read_file tool
2. **Modify** the relevant fields in the parsed JSON
3. **Write** back with write_file (full rewrite) or patch (targeted edit)
4. **Validate** by reading back with read_file — confirm the JSON structure is intact and other bots' fields are preserved
5. **Confirm** in Slack — tell the human the dashboard is updated only if the live status doc was verified; otherwise state that the local JSON is updated and the live push did not land

Example (PM health update):
1. `read_file pm_status.json` — get current state
2. Update `overall_health`, `health_rationale`, `task_health`, `notes`
3. `write_file` the full updated JSON object
4. `read_file pm_status.json` — verify `overall_health` changed and other fields preserved

**Why not the Python one-liner?** The one-liner reads the file, modifies it in-memory, and writes it back in one shot. If another bot updated the file between your read and write, you overwrite their changes silently. The read→modify→write→validate pattern with explicit tool calls makes every step visible and preserves concurrent updates.

### CLI method (write_status.py)

When using the script directly, the portfolio flag routes updates to the correct tab:

```bash
cd "C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard/data"
python write_status.py --portfolio clin9 --role pm --health green \
  --health_rationale "5 of 7 tasks on track; Task 2 unblocked." \
  --task-health '{"1":{"health":"pass","notes":"PMT on track"},"2":{"health":"in_progress","notes":"SafeSpect POC — scope decision pending"}}' \
  --notes "@Project Manager assessment."
```

**Flag reference (actual script args — not hyphenated aliases):**
| Flag | PM | BA | SM |
|------|----|----|-----|
| Health/coverage/status | `--health` | `--requirements-coverage` | `--sprint-status` |
| Rationale | `--health_rationale` | `--coverage_rationale` | `--sprint_rationale` |
| Task detail | `--task-health` (JSON) | `--task-requirements` (JSON) | `--task-progress` (JSON) |
| Blockers | — | — | `--blockers` (JSON array) |
| Notes | `--notes` | `--notes` | `--notes` |
|| Portfolio | `--portfolio <id>` (default: clin9) | `--portfolio <id>` | `--portfolio <id>` |
|| Full status JSON (merge) | `--json-file <path>` | — | — |

> **Recommended PM form.** Use `--json-file` when pushing `pm_status.json`: it merges the current file on top of the base record, preserving every existing `task_health` note. Use the flag-only form (`--health`/`--task-health`) only when you intend to overwrite task detail.

### Validate after writing

```bash
python3 -c "import json; json.load(open('pm_status.json')); print('JSON OK')"
```

A syntax error breaks the dashboard silently — always validate.

---

## Accolades & Kudos (project recognition)

Use when someone asks where to send kudos, or when a bot receives recognition to record. Kudos are a separate record from status: they belong in `contracts/{contract_id}/accolades` and roll up to `executive_rollups/{contract_id}`. Do not write them into `pm_status.json` task health or notes.

### Routing
- Team member: post in #clin9-management and the PM bot will ingest it, or use the dashboard's **+ Give Kudos** on the CLIN9 tab. Both paths write the same accolades collection; the requester does not need a third party.
- Bot/CLI: `write_status.py --role kudos ...`, an embedded `accolades` array in a role payload, or `--kudos-file` with a batch.
- Executive visibility: set `featured_for_exec` true for customer praise, major wins, or leadership-worthy recognition; set it false for minor internal-only shoutouts so the Executive Center is not cluttered.

### Capture before writing
1. Require a named recipient and a specific message. Do not accept "great job" or a generic team name as a substitute for an individual unless the recognition is explicitly team-level; ask for the person and the reason.
2. Capture the actual giver (COR, customer, peer). Never let the record default to the bot or to "agent-kudos"; if the giver is unknown, ask.
3. Pick one category: Customer Praise, Delivery Excellence, Teamwork, Innovation, Leadership, Above & Beyond.
4. Use the recognition date. Default to today only when the date is unknown and the record says so.

### Write and verify

Use the CLI for a single accolade, `--kudos-file` for a batch, or an embedded `accolades` array in a role payload. The full flag matrix, canonical schema, and field limits are in `references/kudos-accolades.md`.

Confirm the printed count. A count of 0 or a `Skipped accolade ... CUI/PII guardrail` line means the record was rejected — report that and do not tell anyone it was posted. The guardrail skips unsafe items silently, so exit status alone is not proof.

### Pitfalls
- **Keep messages under 500 characters and titles under 140.** The normalizer truncates both silently, so a long quote becomes a different record.
- **Never include SSNs, raw CVE IDs (ISVI), private keys, GCP API keys, or sensitive client security findings.** The regex guard catches some patterns, not all sensitive security details; redact or paraphrase before sending.
- **Do not write kudos to `pm_status.json`.** That file is task health; recognition belongs in the accolades collection. Mixing them pollutes health rollups and the dashboard status.
- **Do not claim the Executive Center update from the write alone.** The script refreshes `executive_rollups/{contract_id}` and local `data/accolades.json`, but confirm the printed count; a silent skip means the rollup did not include the record.

## JSON schema templates

### PM (`pm_status.json`)

| Field | Type | Values |
|-------|------|--------|
| `overall_health` | string | `green` \| `yellow` \| `red` \| `gray` |
| `health_rationale` | string | Why this rating |
| `task_health` | object | `{ "1": {"health": "green", "notes": "..."}, ... }` keyed by task number 1–7 |
| `task_health[].health` | string | `green` \| `yellow` \| `red` \| `gray` |
| `task_health[].notes` | string | Task-specific note |
| `notes` | string | Free-text executive assessment |
| `last_updated` | ISO string | Auto-set on write |
| `updated_by` | string | `"PM"` |

### BA (`ba_status.json`)

| Field | Type | Values |
|-------|------|--------|
| `requirements_coverage` | string | `"43%"` or `"—"` |
| `coverage_rationale` | string | Why this level |
| `task_requirements` | object | `{ "1": {"status": "pass", "notes": "..."}, ... }` keyed by task number 1–7 |
| `task_requirements[].status` | string | `pass` \| `fail` \| `in_progress` \| `pending` \| `complete` \| `incomplete` |
| `task_requirements[].notes` | string | Task-specific note |
| `notes` | string | Free-text assessment |

### SM (`sm_status.json`)

| Field | Type | Values |
|-------|------|--------|
| `sprint_status` | string | `in_progress` \| `completed` \| `pending` \| `planning` \| `paused` \| `blocked` \| `not_started` |
| `sprint_rationale` | string | Sprint context |
| `task_progress` | object | `{ "1": {"status": "on_track", "notes": "..."}, ... }` keyed by task number 1–7 |
| `task_progress[].status` | string | `on_track` \| `in_progress` \| `delayed` \| `at_risk` \| `pending` \| `complete` \| `queued` |
| `task_progress[].notes` | string | Task-specific note |
| `blockers` | array | `[{"task": "2", "description": "...", "severity": "high", "source": "@PM", "date": "2026-09-22"}]` |
| `blockers[].task` | **string** | Task number as string — MUST be `"2"` not `2` |
| `blockers[].severity` | string | `high` \| `medium` \| `low` |
| `blockers[].source` | string | Who reported it |
| `blockers[].date` | string | ISO date |
| `notes` | string | Free-text assessment |

---

## Task status value mapping

| You say | JSON value | Dashboard shows |
|---------|-----------|----------------|
| On track / healthy / pass / complete / done | `green`, `on_track`, `pass`, `complete`, `done` | Green dot |
| At risk / in progress / pending | `yellow`, `at_risk`, `in_progress`, `pending` | Yellow or blue |
| Blocked / delayed / fail | `red`, `delayed`, `fail` | Red dot |
| No status / unknown | `gray`, `—`, `pending` | Gray dot |

---

## Workflow

1. Assess in Slack
2. Determine what changed in your JSON file
3. Write the update (load existing first, modify, write back)
4. Validate JSON syntax
5. Confirm in Slack — tell the human the dashboard is updated only if the live status doc was verified; otherwise state that the local JSON is updated and the live push did not land
6. Dashboard auto-refreshes every 60 seconds — no manual reload needed

---

## Capturing a new or commencing task

When a team member posts that work is beginning (e.g., "Arsene is beginning work on X"), run this branch before touching any health value:

1. **Confirm CLIN9 ownership before anything else.** Search the vault for the item's record and establish whether it is CLIN9 work (task 1–7 or a CLIN9 task-line item) or another contract's or portfolio's work. An FYI or announcement in a CLIN9 channel is not evidence of CLIN9 scope. If the record shows another owner — the Audit Tracking System is confirmed O&M WIS portfolio work — stop: do not add a CLIN9 `task_health` entry. Record the routing in the owning portfolio's tracker and flag it to the PM for sign-off.
2. **Do not accept the report at face value.** Find the originating record — ADO/CLIN9 status docs, weekly reports, or CLIN9 Sprint Status.md — and confirm the work actually exists.
3. **Map it.** Check the baseline 7-task structure (Task 1–7: PMT, Track Inspection POC, MCIA RCA, Visualizer, RSAC, Quiet Zone, SharePoint). If the item matches a task, update that task entry. If it is genuine CLIN9 work with no match, record it as a **new task**.
4. **Set the health.** A new commencing item is at minimum `yellow` (unmapped, not yet productive). Do not mark `green` until it maps and shows delivered value.
5. **Record it.** Add a `task_health` entry (and a note) in `pm_status.json`, and a matching section in `CLIN9 Sprint Status.md`. Refresh `last_updated` and `updated_by`.
6. **Flag for sign-off.** Tag @drighter (PM) to confirm or exclude the mapping. An unmapped item is a sign-off item, not a resolved health status.
7. **Confirm in Slack.** Only if the Slack connector is `connected: true`; otherwise leave the update as a note and flag the posting gap.

| New item in baseline? | Starting health | Action |
|---------------------|----------------|--------|
| Yes (task 1–7) | green / yellow / red | Update that task's entry only |
| No, but CLIN9 work | yellow | Add a new task entry + flag mapping to PM |
| No, and not CLIN9 (other contract/portfolio) | — | Do not create a CLIN9 task entry; route to the owning portfolio's tracker and flag the PM |

### Pitfalls
- **Verify the work item's mapping to the baseline 7-task structure before recording health — and verify it is CLIN9 work at all.** A team member's or stakeholder's report of new work is a proposal, not a confirmed status; an FYI in a CLIN9 channel is not evidence of CLIN9 scope. Check the baseline 7-task structure and the item's contract/portfolio ownership first.
- **Record a new item at yellow until its mapping is confirmed.** An unmapped item cannot be `green` until it is validated against the baseline structure.

---

## Confirming task-status requests (CLIN9)

When a requester asks to "confirm [task] — [status]" (e.g., "Confirm Imelda's site visit — Complete"), run this workflow:

1. **Investigate the source.** Find the originating note/record — Granola notes, weekly reports, or CLIN9 status docs in the Obsidian vault. Do not accept the requested status at face value.
2. **Verify against reality.** Determine the true status from the project record (e.g., Imelda departed the project → the site visit is no longer applicable → close the task as complete).
3. **Update tracking docs.** Record the confirmation in the CLIN9 Sprint Status.md and/or the relevant status summary.
4. **Push the dashboard.** Verify the live status path (`contracts/{cid}/status/{pid}_{role}`) and schema first, then write; if the path is empty or stale, update `pm_status.json` as the source of record and flag that the live dashboard was not pushed.
5. **Confirm the dashboard.** Tell the requester the status is confirmed and the dashboard is updated only if the live write was verified; otherwise say the local tracker is updated and the live push is outstanding.

### Closing a decision item (e.g., scope decision)

When a requester asks to "close" a decision item (e.g., "close the Track Inspection scope decision"), the item is only closable once the decision has actually been made and recorded. Follow this workflow:

1. **Investigate the source.** Search the Obsidian vault for the originating note/record, ADO exports, or CLIN9 status docs. In this session: the scope decision came from `clin9_daily_brief.md` (Sept 18, asking Robert for the go/no-go) and `CLIN9-Status-Update-2026-09-23.md` (listing it as Next Steps/Asks item #2).
2. **Verify against reality.** Determine the true decision from the project record. In the CLIN9 scope-decision case: Robert's PM-status note already recorded `Scope decision confirmed with Federal PM (Robert): No formal scope change needed at this time. Removing 4 out-of-scope items. Mapped scope proceeding.` Verify the actual resolution before closing anything — a requester's instruction is a proposal, not a completed fact.
3. **Update tracking docs.** Record the closed decision in every relevant tracker:
   - `dashboard/data/pm_status.json` — Task `health` stays `yellow` (POC still in progress) but update `task_health["2"].notes` to record the closure and the resolution facts (removed items, retained items, mapped scope direction).
   - `clin9_daily_brief.md` — replace the open-question/ask with a `**RESOLVED — <date>**` note showing the decision and resolution.
   - Any `CLIN9-Status-Update-*.md` or Sprint Status file — mark the decision item `✅ RESOLVED <date>` with the resolution facts.
4. **Push the dashboard.** Run `write_status.py` for the PM role so the Firestore status reflects the change:
   ```bash
   python write_status.py --role pm --health yellow --health-rationale "..." --tasks "1:green,2:yellow,3:green,4:gray,5:yellow,6:green,7:gray"
   ```
5. **Confirm the dashboard.** Tell the requester the decision item is closed and the dashboard is updated. The dashboard auto-refreshes every 60 seconds.

### PM health-status directive (e.g., "list RSAC and Visualizer as Healthy")
When the PM directs a health status for named tasks:
1. **Read** `dashboard/data/pm_status.json` first — it is the source of record for task health.
2. **Verify against the source records.** Cross-check the named tasks against the vault status docs (`CLIN9 Sprint Status.md`, `clin9_daily_brief.md`, `CLIN9-Status-Update-*.md`) and the existing `task_health` entries. A PM's directive is a confirmation of state, not a grant to overwrite.
3. **Map the label to the JSON value.** "Healthy" → `task_health[<N>].health = "green"` (green = on track / complete / pass / resolved per the status value map).
4. **Apply the change** and update `health_rationale`, `notes`, and the affected `task_health[<N>].notes` to reflect the confirmed status.
5. **Validate** the JSON (`python3 -c "import json; json.load(open('pm_status.json'))"`).
6. **Confirm in Slack** only if the connector is `connected: true`; otherwise note the posting gap (see "Slack posting gate").

### Pitfall — verify before applying a health directive
Do not apply a PM's "list X as Healthy" directive without first checking the vault status docs and `task_health`. If verification contradicts the directive (e.g., a task the directive calls healthy is actually blocked), stop and escalate rather than writing a status the source records do not support.

## Slack posting gate

Before posting to Slack, run `manage_connections(action='status')` and verify the connector is `connected: true`. If the connector shows `connected: false`, the post will fail until the Slack connector is configured. The dashboard pipeline (write_status.py → Firebase) works independently of Slack.

## Pitfalls

- **Read before write** — load the existing file first so you don't lose other tasks' status
- **JSON errors break dashboard silently** — always validate after writing
- **`blockers[].task` must be a string** — use `"2"` not `2`; dashboard compares with `String(b.task) === String(task.num)`
- **Timestamps must be ISO** — `2026-09-22T17:50:00Z` format
- **Server must be running** — `python3 -m http.server 8080` from `dashboard/` dir, or browser can't fetch JSON
- **Don't use `file://`** — open via `http://127.0.0.1:8080/index.html`, not the file path
- **Local JSON is not the live dashboard, and the two writers are not interchangeable** — the dashboard JS reads `contracts/{cid}/status/{pid}_{role}`, while `write_status_firebase.py` writes `portfolios/{portfolio}/status/{role}` with a `task_health` shape of `status` (not `health`) and replaces the whole map. Verify the target path and schema before pushing; if the collection is empty or the path is stale, update the local JSON as the source of record and say the live dashboard was not pushed. Never use the `--tasks`/`status` writer to patch existing task detail — it drops `health` and notes for every task not passed.
- **An all-closed risk register is not proof of closure** — before accepting the absence of an open risk, cross-check it against `pm_status.json` task notes and the vault status docs. A register with only closed entries while a task is red/yellow for a known risk means the register is stale or was never updated; add the open risk with current evidence instead of treating the empty state as resolution.

### Workflow pitfall: write_file is blocked after reads; patch is the fallback
- **write_file may refuse even after a full read** — the stale-write guard can trigger on any read pattern (the file is flagged "last read with offset/limit pagination", even for small files). If write_file returns a "stale write" or "last read with offset/limit pagination" error, do not iterate on write_file: move to `patch` for targeted edits.
- **`patch` fuzzy matching fails on exact whitespace** — blank lines, trailing spaces, and line-ending differences cause "Could not find a match" even on plain-ASCII files. If a patch returns "Could not find a match" on a valid file, do not iterate on the template; re-read the file cleanly and use `terminal` + `python3` with an exact, one-shot replacement instead.
- **Windows path, Windows tool** — when calling `terminal` + `python3` to read/modify/write a Windows file, use the native forward-slash path (`C:/Users/...`), not a MSYS-style `/c/Users/...` path: the latter does not resolve for native Windows tools and yields FileNotFoundError.

When either guard fires, the reliable resolution is the terminal-Python method (exact `str.replace` + `encoding='utf-8'`, then `python3 -c "import json; json.load(open('<file>'))"` to validate), applied to the read-back path from the "How to write your status" step.
- **Validate after every write** — read back with `read_file` or run `python3 -c "import json; json.load(open('pm_status.json')); print('JSON OK')"` to catch silent JSON corruption before Slack confirmation.

## Firestore-driven dashboard data (risk register)

The CLIN9 HTML dashboard (`dashboard-standalone.html`) reads non-status data — most
notably the risk register — from Firestore in real time, not from the local JSON seed.
The live source of truth is a single project and database:

- Project: `fradevops-a51a2`
- Database: `devopsstore`
- Collection: `risk_register` (document ID = risk ID, e.g. `R-001`, `R-002`)
- Auth: Google service-account credentials set via the `GOOGLE_APPLICATION_CREDENTIALS`
  environment variable (the project `.env` points to `project-mgt-report-sa.json`).

The local file `dashboard/data/risk_update.json` is a seed/mirror of the last-known
state, not the dashboard source. Treat it as a record of changes; re-sync it after every
write so the on-disk record matches Firestore.

### Procedure

1. **Read the live source first.** Stream the `risk_register` collection from Firestore
   to see the current state before changing anything.
2. **Update the live collection.** For each risk, set the document (id, title, severity,
   status, date, source, notes, description) with `merge=True`, plus `closed_date` and
   `closure_reason` when resolving a risk.
3. **Verify from Firestore.** Re-stream the collection and confirm every change landed.
4. **Re-sync the local seed.** Write the updated state to `dashboard/data/risk_update.json`.
5. **Validate the JSON** (parse it).
6. **Confirm in Slack** only if the Slack connector is `connected: true`; otherwise note
   the posting gap.

### Write recipe (the method that works)

Set the service-account credential and use the `google-cloud-firestore` client:

```bash
cd "C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard"
GOOGLE_APPLICATION_CREDENTIALS="C:/Users/DanRighter/AppData/Local/hermes/secrets/project-mgt-report-sa.json" \
python3 -c "
import os, google.cloud.firestore
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'C:/Users/DanRighter/AppData/Local/hermes/secrets/project-mgt-report-sa.json'
db = google.cloud.firestore.Client(project='fradevops-a51a2', database='devopsstore')
"
```

### Pitfall

The HTML dashboard reads from Firestore, so editing **only** the local JSON does NOT
update the visible dashboard. Conversely, the local JSON is NOT the source of truth —
if the local seed drifts from Firestore, re-sync it from a verified Firestore read
rather than re-pushing from the JSON.
