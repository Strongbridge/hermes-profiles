---
name: clin9-roster
description: "Manage CLIN9 team roster: add, remove, update members."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [Slack, Obsidian, resource-management, roster]
    related_skills: [dashboard-status-sync]
---

# CLIN9 Roster Management

## When to use

- **Roster changes**: additions, removals, role updates, PTO/availability changes, Performance Improvement Plans (PIP) / disciplinary logging, and Annual Merit Increase / Compensation updates. Triggered by PM (@drighter) directives or standup reports.
- **Capacity tracker updates**: leave, sick, reduced capacity, or overtime requiring capacity recalculation.
- **Capacity reporting**: weekly capacity summaries posted to #clin9-capacity before Sprint Planning.
- **Capacity alerts**: critical resource shortages threatening project deadlines.

## Slack Gateway Gate (always-on)

Before posting anything to Slack, the Slack connector must be authorized. It is **not** authorized on first connect: `manage_connections` action=status reports `enabled:true` / `connected:false`.

1. Run `manage_connections` action=status (target `slack`). If it reports `connected:false`, the connector is **not** authorized and any post attempt will fail with 'does not exist'.
2. Run `manage_connections` action=connect (target `slack`). It returns a `connect_url`.
3. Present that URL to the user and WAIT. Do NOT post and do NOT re-run `connect`. The user opens the URL in a browser and authorizes.
4. Re-run `manage_connections` action=status and confirm `connected:true` before posting. If still `false`, re-present the URL.
5. Only then post via `hermes send --to slack:<CHANNEL_ID> --subject \"<subject>\" --file \"<windows-native-path>\"` or `connectors__slack__SEND_MESSAGE`.

This gate is the first thing a session hits when a Slack post is requested — never skip past a `connected:false` status.

## Data files

| File | Path | Purpose |
|------|------|---------|
| `team_profiles.json` | `dashboard/data/team_profiles.json` | Full roster: name, role, org, slack_handle, channels, responsibilities, influence, notes, availability |
| `capacity.json` | `dashboard/data/capacity.json` | Capacity tracker: total hours, utilization %, leave log, task capacity, sprint context |
| `team_pto.json` | `dashboard/data/team_pto.json` | Leave/PTO log: `leaves` array of {id, member_name, role, organization, type, start_date, end_date, days, status, coverage, notes} |
| `resource_capacity.json` | `dashboard/data/resource_capacity.json` | Live HTML dashboard status sync: total capacity hours, utilization %, pto_impact, skill_coverage |
| `FRADevOps Team - Org Chart.md` | `SB-Hermes/FRADevOps Team - Org Chart.md` | Markdown table — must match active members in JSON |

## Workflow

1. **Receive directive** — PM names who is added/removed/changed
2. **Read relevant files** — `team_profiles.json` and `capacity.json` (roster AND capacity tracker)
3. **Check for duplicate/renamed profiles** — cross-reference the roster against the org chart and any human-reported naming discrepancies (e.g. a PM flagging "Amivi Seddoh goes by Anna"). If the same person appears under two names, consolidate into ONE profile: `name` = the preferred name, `legal_name` = the legal name, and `alias` = "Legal Name (goes by Preferred)". Update the JSON, the Obsidian roster, the org chart, and any capacity/skill-coverage references before posting. Verify with grep that only one active row/card remains.
4. **Apply roster changes** — add/remove entries; mark departed as `(Departed)` with inactive status
5. **Apply org chart changes** — remove/add rows; update section header counts
6. **Validate** — grep for removed names (should return 0); verify JSON parses; check header count matches listed members
7. **Update capacity tracker** — adjust `capacity.json` for leave/PTO: `total_team_capacity_hours`, `utilization_pct`, `leave_log`

## Dashboard Integration (Mandatory)

The CLIN9 dashboard sync is an integral step. Every roster or capacity change must end with a Firestore push via the dashboard's `write_status.py` script.

### Firestore Auto-Push Protocol
1. **Always use the absolute path:** `C:\Users\DanRighter\OneDrive - Strongbridge\Documents\Obsidian\SB-Hermes\dashboard\write_status.py`. Do NOT use copies.
2. **Execute via the repo root:** `cd "C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard" && python write_status.py --portfolio clin9 --role <role> --json-file "<path>" --tasks "..."`.
3. **Mandatory `--tasks` argument:** Even if it's an RM role write, you MUST pass `--tasks` mapping every task (e.g., `"1:in_progress,2:in_progress,3:in_progress,4:in_progress,5:in_progress,6:in_progress,7:in_progress"`).
4. **RM Dashboard Write:** The dashboard merges data, so provide the complete roster in the JSON file. Use the `team_update.json` structure: `{"team_members": [...], "potential_google_candidates": [...]}`.
5. **Verify Confirmation:** Every run must print `[write_status] ✅ <role> status updated -> <path>`. If it fails, fix before replying.

### JSON mutation workflow (for capacity/PTO updates)
When editing `team_profiles.json` or `capacity.json` (capacity tracker, PTO log, leave log, availability blocks):
- **Mutate with Python, not the patch tool.** The patch tool fails on JSON files containing unicode escapes (e.g. `\u2014` em dash in notes) with `JSONDecodeError`. Use `json.load()` + `json.dump()` in a Python script and always re-validate the output parses.
- **Path for native Python on Windows.** When running `python3` through bash (git-bash), a path starting `/c/Users/...` double-escapes to `C:\c\Users\...` and the file is not found. Use the Windows-native path `C:/Users/...` (no leading slash) for `python3 -c` and for running a script file.
- **Write scripts via write_file** to a scratch working dir (e.g. `dashboard/data/update_*.py`) when the change is multi-step; run with `python3 <script>` from the repo root (the git-bash working directory is `C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian`).
- **Validate after every write** of a JSON file: `python3 -c "import json; json.load(open('dashboard/data/capacity.json')); print('OK')"` and the same for `team_profiles.json`.
- **Re-read the canonical file immediately before writing.** `capacity.json` and `team_profiles.json` are rewritten by the dashboard sync process between agent reads, and a roster JSON's per-member `availability` object can appear present on one read and absent (or repopulated) on the next — I had to re-read `team_profiles.json` mid-conversation and Alex's `availability` object had changed shape. Never trust a prior read when a tracker is dirty: re-open with `json.load` and, for the member you are editing, print `list(member.keys())` and `member["availability"].keys()` as `repr` so the target exists before you append. Never assume a failed patch means your change was lost — check the file state first and re-apply.

- **Markdown reports can also be externally modified.** The weekly capacity summary (`2026-10-14-clin9-capacity-summary.md`) may receive new sections from other agents or updates between your reads. Re-read before patching and confirm the section you intend to edit exists exactly as expected.

## SharePoint Integration

The `DOT FRA DevOps Onboarding - Master File.xlsx` resides in SharePoint at:
`https://strongbridgecorp.sharepoint.com/sites/FRADevOps/Shared%20Documents/03%20Deliverables/Weekly%20Onboarding/DOT%20FRA%20DevOps%20Onboarding%20-%20Master%20File.xlsx`

- **Authentication:** Authenticate via Python using the `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and `AZURE_CLIENT_SECRET` (the `load_dotenv` call in Python is required to pull these into `os.environ` from the `.env` file).
- **In-place updates:** Updates must be done in-place. Either use the `xlsx` skill to edit the local OneDrive-synced copy (which auto-propagates to SharePoint), or perform direct Graph API `PUT` requests to the SharePoint file ID (`016TXKW6VPQXCDC6AUU5CZBUNG4D4AIJX7`). Never replace the file with a newly uploaded version.
- **Data Integrity:** Only edit the specific cell range or row identified. Use `pandas` for bulk ingestion and `xlsx` tool scripts for structural changes.

When a team member reports OOO, reduced capacity, or sick leave:

1. **Verify the report against the roster before acting** — do not change any tracker based on a human report alone. Specifically:
   - **Locate the member in `team_profiles.json`** and read their `availability` field (leave_start, leave_end, pto entries with dates).
   - **Confirm against `availability` dates** — check whether today's date falls inside the member's leave window or on a per-date PTO entry. Confirm the weekday (e.g., `datetime.date(2026,11,10).strftime('%A')`) and check no federal holiday falls on it.
   - **Confirm sole-off status** — scan the `availability` windows of ALL active members against today's date. Report the true headcount off today, not just the reporter's member. Feasibility: run a small script that lists every member whose leave/PTO window contains today.
   - **Compute daily capacity impact** — standard day = 8h; half-day = 4h; federal holiday/weekend = 0h. Record per-date `hours_lost` rather than assuming 8h.
   - **Confirm against existing PTO log before appending** — before adding a leave entry, scan `team_pto.json`, `capacity.json` `leave_log`, and `team_profiles.json` for any entry covering the requested dates. The PTO may already be recorded (reported via another channel, or added by a separate process). If an entry exists, do NOT create a duplicate — verify the coverage notes and reconcile the live mirror only.

### Extension / continuation of a prior leave window

When a human reports illness/PTO that continues or extends a member's already-recorded leave window (e.g. sick leave logged Nov 25 extended to Nov 27):

1. **Treat it as a continuation, not a fresh absence** — scan `team_profiles.json` per-date `pto` entries, `team_pto.json` `leaves`, and `capacity.json` `leave_log` for any entry covering the reported dates. A continuation shares the same leave window; do NOT create a second lead for the prior dates.
2. **Extend the window in `team_profiles.json`** — keep `leave_start` as the first date; advance `leave_end` to the new end; advance `day_of_week` to the current date; add the new per-date hours to `hours_lost` and to `availability.total_pto_hours` (which must equal the sum of all per-date `pto` entries).
3. **Add only the new per-date entry** — append a single `pto` entry to `availability.pto` and one `leave_log` entry to `team_pto.json` and `capacity.json` for the new date. Do NOT duplicate the prior date's entry.
4. **Re-read the member's availability object first** — the `pto` array shape can change between reads (see JSON mutation workflow); confirm `availability.pto` exists (initialize with `pto: []`, `total_pto_hours: 0` if absent) before appending.

2. **Record in `team_profiles.json`** — append leave/PTO event to the affected member's `availability` field (status, dates, return date, affected tasks)
3. **Verify the PTO date before recording** — confirm the weekday (e.g., `datetime.date(2027,3,18).strftime('%A')`) and check that no federal holiday falls on it; record `day_of_week` and `hours_lost` per date (8h for a standard day, 4h for a half-day, less for part-day). Never assume 8h without checking.
4. **Update `capacity.json`** — adjust `total_team_capacity_hours` and `utilization_pct`; add an entry to `leave_log` with affected tasks, sprint impact, and per-date hours; flag members exceeding 85% allocation. Then push both trackers to Firestore (mandatory final step):
   `uv run python write_status.py --role rm --json-file "<path/to/team_profiles.json>"`
   `uv run python write_status.py --role capacity --json-file "<path/to/capacity.json>"`

5. **Update `resource_capacity.json`** — sync live dashboard state: ISO timestamp, `total_team_capacity_hours`, `utilization_pct`, `pto_impact` (map date key `"YYYY-MM-DD"` to `"8h lost (Name - Planned OOO - Reason)"`), and `skill_coverage`.
   - **Alignment rule:** `capacity.json` and `resource_capacity.json` carry *different* `total_team_capacity_hours` values (e.g. 302 vs 304 at the time of a PTO). Every PTO/leave change must subtract the same number of hours from BOTH files so the two trackers do not drift. Recompute `utilization_pct` in each file independently.
   - **Drift reconciliation:** if `resource_capacity.json` has drifted in BOTH total AND `pto_impact` (missing shared-OOO members on a date), do NOT derive hours by subtraction. Re-sync the mirror wholesale to the authoritative `capacity.json`: set `total_team_capacity_hours` and `utilization_pct` to match, rebuild every `pto_impact["YYYY-MM-DD"]` from `capacity.json`'s `leave_log` so all members OOO that date share one combined row, and refresh `notes` to a current-state summary. Validate JSON, then push via `uv run python write_status.py --role capacity --json-file "<path/to/resource_capacity.json>"`.
5. **Assess task-level impact** — single-point-of-failure roles (e.g. Technical Lead Ryan Powell across Tasks 1–7, single BAs across Tasks 3–5) are at risk when reduced
6. **Identify backup** — cross-functional team members who can absorb work (e.g., Amivi Seddoh for BA support)
7. **Flag to @drighter** if the reduction threatens a sprint deadline
8. **Update `team_pto.json`** — append new leave entry to `leaves` array with fields {id, member_name, role, organization, type, start_date, end_date, days, status, coverage, notes}. Then push:
   `uv run python write_status.py --role pto --json-file "<path/to/team_pto.json>"`
9. **Post capacity summary** — write a markdown file to the Obsidian vault covering leave impact, capacity numbers, and risk items

### Firestore Auto-Push Protocol (mandatory final step)
EVERY roster, capacity, or leave/PTO change MUST end with the Firestore push before you reply. Never consider an update complete until `write_status.py` prints the `[write_status] ✅` confirmation line.

1. **Pull the latest `write_status.py`** from the HermesDashboard repo (`git pull origin main`) or run `write_status.py` from the dashboard repo directory (`dashboard/`).
2. **Whenever `team_profiles.json` is modified**, execute:
   `uv run python write_status.py --role rm --json-file "<path/to/team_profiles.json>"`
3. **Whenever `capacity.json` is modified**, execute:
   `uv run python write_status.py --role capacity --json-file "<path/to/capacity.json>"`
4. **Whenever a new leave entry is appended to `team_pto.json` under `leaves`**, execute:
   `uv run python write_status.py --role pto --json-file "<path/to/team_pto.json>"`
5. **Verify each run prints the required success format** (below) before replying. If any step fails or prints a warning, stop and fix before replying.

Required success format (exact), printed by `write_status.py`:
- `[write_status] ✅ rm status updated -> team/members`
- `[write_status] ✅ capacity status updated -> team/capacity`
- `[write_status] ✅ pto status updated -> team/pto`

### Team Calendar Maintenance
A running 'who is in / who is out' artifact is the team's shared capacity-availability layer. When the PM or a human asks to 'update the team calendar,' maintain a calendar artifact (not only the JSON leave-log entries):

1. **Locate an existing calendar artifact first** — search the vault for '*calendar*' / '*Calendar*' files (e.g., `team/Calendar/*.md`). If one exists, append to it; do not create a second calendar per session.
2. **Base entries on the JSON availability fields** — `team_profiles.json` per-member `availability` and `capacity.json` `leave_log` are the source of truth; the markdown calendar is a presentation layer that must stay in sync with them.
3. **Render the calendar as a Markdown table** (Obsidian renders tables; Slack does NOT). For Slack posts, translate the table into bullet lines or labeled lines.
4. **Show the current sprint window** — today's status plus the next 7-14 days, so overlapping leaves are visible (e.g., Ryan Powell's Oct 16 sick leave alongside Melissa Willis's Oct 22/Oct 29-30 PTO).
5. **Flag uncovered roles** — single-point-of-failure roles (e.g., Technical Lead across Tasks 1-7, single BAs across Tasks 3/4/5) are at risk when those members are out.
6. **Write the calendar file** to `team/Calendar/<Project> Team Calendar.md` in the Obsidian vault.
7. **Notify in Slack** — post the calendar's headliner to `#clin9-capacity` (bullet/labeled lines, not tables) and tag relevant stakeholders; if a shortage threatens a deadline, alert `#clin9-management` and tag `@drighter`.

### Updating the Calendar for a New Leave
When adding a member's new PTO/reduced-availability entry to an existing calendar artifact:

1. **Add a row to BOTH tables** — the calendar artifact `team/Calendar/<Project> Team Calendar.md` has two tables that must be updated together:
   - **Active Leave & Scheduled PTO Summary table** — one row per member listing dates, workdays/hours, and status & impact.
   - **Upcoming Calendar at a Glance table** — one row per date with the team members out, hours lost, and coverage notes.
2. **Verify row count** — after editing, run `grep -c "MemberName" <file>` for each table to confirm the member appears exactly once per table. A duplicate row indicates a partially-applied earlier edit and must be removed.
3. **Use Python, not the patch tool, when the file has blank lines or duplicates** — the patch tool's fuzzy matching fails on calendar files with multiple consecutive blank lines or a duplicate row left over from a prior edit. Read the file, modify the text in Python, and write it back.
4. **Re-read before every edit** — the vault is externally synced; the file may have changed between your reads. Always re-read, then patch with the current content.

## Calendar and markdown table editing

Calendar artifacts (and any Obsidian `*.md` table) are edited as plain-text files, and the most common failure is a misaligned anchor: the replace target silently does not exist, so the change is silently skipped and a duplicate row is appended on a later re-run. Follow this order every time.

1. **Re-read the file fresh** — do not trust a prior read; the vault syncs and other agents edit it too.
2. **Print exact anchor bytes with `repr` before replacing** — table rows start with a single pipe (`| cell ...`), not two. Rendered previews from `read_file` can mislead. If the anchor is not present by `in`, fix the anchor; do not widen it.
3. **Make each edit idempotent** — check for the target row's existence first; if it is already present, exit without another insert. This is what prevents duplicate PTO rows after a re-run.
4. **Verify row counts after the edit** — `grep -c "<anchor>" <file>` must show exactly one occurrence per row.
5. **Write back with Python**, then re-read the file to confirm the diff before closing.

### Calendar editing pitfalls

- **Calendar anchor strings are exact** — a `replace()` with a hand-typed anchor silently no-ops when the file differs by a single pipe or trailing space (e.g. `| | **Liasan Bradshaw**` vs `|| | **Liasan Bradshaw**`). Re-run the script with an idempotent early-exit (`if row already present: exit`) so a partially-applied edit cannot double-add a row.

- **Table row endpoint fenceposts.** A Markdown table data row opens with two pipes (`||`) and closes with a single pipe (`|`). When inserting a new row, mirror that exactly. If the inserted row's closing pipe count differs from the existing rows, the render produces a stray last column or drops the previous row's closing pipe. After insertion, re-read the two affected rows and confirm each row's cell boundaries are pipe-balanced (open `||`, close single `|`).
- **Two tables must move together** — the calendar artifact has an "Active Leave & Scheduled PTO Summary" table and an "Upcoming Calendar at a Glance" table; add rows to both, and keep the "combined on one date" row (e.g. Fri Nov 27 with Jay Paige + Liasan Bradshaw + Abu Yillah = 24h) in the at-a-glance table.
- **Use Python, not the patch tool, when the file has blank lines or duplicates** — the patch tool's fuzzy matching fails on calendar files with multiple consecutive blank lines or a duplicate row left over from a prior edit. Read the file, modify the text in Python, and write it back.

- **Non-ASCII anchors silently no-op in the patch tool.** A calendar row containing an en-dash (U+2013, e.g. "Nov 19 – Nov 20") or an emoji with variation selector (⚠️ + U+FE0F) can make a fuzzy-match `replace()` silently skip with no error, leaving the row unmatched and the edit undone. Never hand-type a markdown-table anchor for a row that contains non-ASCII; locate by index instead — split the file into lines, find the line by a safe substring, then insert/replace by list index. Round-trip every table edit with a re-read and a `grep -c` count.
### Calendar Artifact Structure (capacity-availability layer)

The team calendar artifact `team/Calendar/<Project> Team Calendar.md` is the shared "who is in / who is out" layer. It records:

1. **Active Leave & Scheduled PTO Summary** — current leaves, dates, and coverage impact.
2. **Upcoming Calendar at a Glance** — the next 7-14 days of team availability, including federal holidays (0h lost, no PTO consumed).
3. **Key Resource & Bottleneck Alerts** — single-point-of-failure roles and double-shortage windows (e.g., both primary and relief BA OOO concurrently).

Keep this file in sync with `team_profiles.json` per-member `availability` and `capacity.json` `leave_log` (source of truth). Do not create a second calendar per session.

### Slack vs. Vault formatting
- **Obsidian vault**: Markdown tables render fully (both calendar tables, rosters, forecasts).
- **Slack (channel posts)**: tables are NOT supported. Translate any calendar row into bullet/labeled lines.

When updating a team member with a PIP or formal performance notice:

1. **Fallback for Slack attachments**: If reading a Slack attachment fails with HTTP 403, search local directories (`OneDrive`, `Downloads`, `Microsoft Teams Chat Files`) with `search_files` for the PDF/file name and parse text layer directly via `read_file`.
2. **Record in `team_profiles.json`**:
   - Update `responsibilities` to reflect management review / oversight conditions.
   - Update `notes` with a `⚠️ Active Performance Improvement Plan (PIP)` flag, effective date, supervisor name, key concerns, and mandatory standards.
   - Add structured fields: `performance_status` (e.g., `"Active PIP (effective YYYY-MM-DD)"`) and `pip_details` dict containing `effective_date`, `supervisor`, `review_level`, `reasons`, `expectations`, and `consequences`.
3. **Update `team-profiles.md`**: Update the person's row in the roster markdown table with `⚠️ **Active PIP (Date)**` and summary of conditions.
4. **Archive in Obsidian Vault**: Create a dedicated record in `O&M/Personnel/` or `Personnel/` (e.g., `PIP Notice - <Name>.md`) containing full document text, background context, review requirements, and disciplinary escalation levels.

### Annual Merit Increases & Performance Review Updates

When the PM (@drighter) or management provides team merit increase data:

1. **Slack Attachment Fallback**: If a Slack file attachment (e.g. `image.png` or spreadsheet) fails with HTTP 403, search local synced directories (`OneDrive`, `Microsoft Teams Chat Files`, `Downloads`, `Pictures/Screenshots`) with `search_files` or a Python script filtering recent mtime and keywords (`Merit`, `Screenshot`, `.xlsx`, `.png`). Do not halt on 403.
2. **Cross-Reference Source Files**: Raw Excel spreadsheets (`Merit 2026 - Dan.xlsx`) may show pre-adjusted Manager Input percentages; visual schedules/screenshots (`Screenshot...png`) reveal the final pro-rated factor and effective rate. Parse Excel via `read_file` and screenshots via `vision_analyze` to verify all numbers.
3. **Map to Canonical Roster**: Cross-reference every name extracted from the attachment against `team_profiles.json` and the org chart, resolving aliases (e.g. `Lia` = `Liasan` = Liaisan Bradshaw). The canonical `name` field from the JSON is the source of truth for any profile updates.
4. **Archive in Obsidian Vault**: Save the complete merit increase table (appraisal ratings, manager inputs, pro-rated factors, final rates) grouped by tier to `O&M/Personnel/YYYY-MM-DD-team-merit-increases.md` with standard frontmatter (`type: personnel-compensation`, `status: approved`).
5. **Report in Slack**: Provide a structured summary grouped by performance tier (Exceptional, Strong, Consistent) using bullet lists or labeled lines — no Markdown tables in Slack. Reference the vault file for the full table.

### Format for capacity reports

- **Obsidian vault**: Markdown tables for rosters and capacity forecasts
- **Slack (channel posts)**: bullet lists or labeled lines — tables are NOT supported in Slack
- **Lead with numbers**: total hours available, utilization %, per-task allocation, skill coverage gaps
- **Objective tone**: describe allocation patterns, not people's work ethic
- **Always include**: who is allocated, to what tasks, at what percentage, and whether they have capacity for more

### Example: Reduced BA capacity
- Melissa OOO (pink eye) → Task 5 RSAC user story entry stalls
- Amivi Seddoh (TTC BA) is the backup for RSAC story entry
- If Melissa doesn't recover, pair Amivi on Task 5 and defer Tasks 3/4 requirements work

Keep in JSON but mark inactive:
```json
{
  "name": "Name (Departed)",
  "role": "Role (Former)",
  "organization": "Org",
  "channels": [],
  "responsibilities": "Former role description.",
  "influence": "None — Inactive",
  "notes": "❌ Inactive / Departed."
}
```
Remove from org chart active tables only; update CLIN9 header count.

## Dashboard sync (RM rolls)

For Resource Manager updates that include team member arrays or candidate data, use the **dashboard's own write_status.py** — the script at `C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard/write_status.py` (the dashboard root, not a copy elsewhere in the file system):

```bash
cd "C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard"
python write_status.py --portfolio clin9 --role rm --json-file "data/team_update.json" --tasks "1:pass,2:in_progress,3:in_progress,4:in_progress,5:in_progress,6:in_progress,7:in_progress" --notes "..."
```

**Required flags for every RM dashboard write:**
- `--portfolio clin9` (default portfolio)
- `--role rm`
- `--json-file` pointing to the JSON payload
- `--tasks` MUST map out every single task in the sprint (format: `"1:pass,2:in_progress,3:in_progress,4:in_progress,5:in_progress,6:in_progress,7:in_progress"`)

**Read-before-write:** load `data/team_profiles.json` (and/or `data/capacity.json`) first so you don't lose other data. These files are externally synced and can change between reads. A patch attempt may return 'modified since last read' — check the file state first.

1. **Total team capacity** — available hours for the sprint (after PTO/holiday deductions)
2. **Per-team-member allocation** — who is on what task, at what percentage, and remaining capacity
3. **Utilization heatmap** — per-task utilization percentages across the 7 CLIN9 tasks
4. **Leave/holiday impact** — capacity reduction for upcoming sprint windows
5. **Skill coverage gaps** — where cross-functional capabilities are thin or missing
6. **Tag relevant stakeholders** — @Scrum_Master (Carl) and relevant task managers (e.g., @drighter for PM oversight)

## Alert Protocol

If a critical resource shortage threatens a project deadline:

1. **Alert #clin9-management** — post a clear, data-driven risk to the management channel
2. **Tag @drighter** — the PM must see the bottleneck directly
3. **Include**: affected task(s), member(s) at risk, remaining capacity, and proposed workarounds (if any)
4. **Do not assign tasks** — alerts identify problems; task assignment remains @Scrum_Master's (@carl) and @drighter's job

## Pitfalls

- **Use `uv run python` for `write_status.py`** — system `python` / `python3` may lack `google.cloud.firestore` dependencies in the global environment; invoking `uv run python write_status.py` from `dashboard/` resolves the venv environment cleanly.
- **Slack attachment 403 fallback** — when Slack file download returns 403, search local synced folders (`Downloads`, `Microsoft Teams Chat Files`, `OneDrive`) for the file by name rather than halting.
- **Spreadsheet vs Pro-rated Visual Schedule** — raw merit spreadsheets often contain unadjusted manager inputs; always check for pro-rated factor visual schedules or screenshots to confirm the actual final effective rate when tenure pro-rating applies.
- **Name discrepancies must be merged across all data sources** — when the PM flags that two entries are the same person (e.g. "Amivi Seddoh goes by Anna"), consolidate into ONE profile: `name` = the preferred name, `legal_name` = the legal name, and `alias` = "Legal Name (goes by Preferred)". Update the JSON, the Obsidian roster, the org chart, and any capacity/skill-coverage references before posting. Verify with grep that only one active row/card remains.
- **JSON schema uses `role`** — not `title`; keep field names consistent
- **Validate after write** — `python3 -c "import json; json.load(open('team_profiles.json'))"`; `python3 -c "import json; json.load(open('capacity.json'))"`; grep removed names to confirm
- **Headcount in org chart header** — e.g. `CLIN9 *(15 people)*` must equal actual listed active members
- **Don't assign tasks** — roster changes only; task assignment is @carl's job
- **Capacity watch** — removing a member from a small team (e.g. TTC with 4 people) may create a bottleneck; flag to @drighter
- **Capacity updates go in BOTH team_profiles.json AND capacity.json** — the capacity tracker is a separate file (`capacity.json`), not just the notes field; keep both in sync
- **Verify weekday and holidays before recording PTO** — every leave entry must carry `day_of_week` and `hours_lost`, since capacity math is exact: a standard day = 8h, a federal holiday drops the whole day. E.g., no federal holiday falls in March, so Mar 18, 2027 is a full 8h day. Always check the weekday before logging hours.
- **Multi-range PTO & Federal Holiday Gaps** — When processing PTO requests with non-contiguous date ranges or spanning federal holidays (e.g. Nov 6–10 & 12–13 bridging Veterans Day on Nov 11), break the leave into distinct `team_pto.json` entries per contiguous range, exclude federal holidays from PTO hours lost (0 PTO hours consumed on federal holidays), and explicitly document the holiday bridge in `sprint_impact` and calendar views.
- **Multi-day PTO Spanning Weekends** — When a PTO date range spans a weekend (e.g., May 13–17 spanning Thursday to Monday), exclude weekend days (0h lost) from PTO hour calculations so that total workdays match requested PTO (e.g., 3 workdays = 24h). Log each workday explicitly in `leave_entries`, `resource_capacity.json`, and calendar views while skipping weekend dates.
- **Direct SharePoint Access:** The Resource Manager has direct read/write API access to the SharePoint Master File using Azure service principal credentials (stored in the `.env` file). Use this to pull/push data in-place without manual syncing.
- **Python-based Excel Editing:** Use the `xlsx` skill for editing the master file to preserve formatting, formulas, and native Excel structures.
- **Master File Integrity:** Never replace the SharePoint file with a new file. Use in-place updates (Microsoft Graph API PUT or local `xlsx` tool edits on the local sync folder that propagates to the cloud) to maintain existing version history and file IDs.

- **Slack vs. Vault formatting** — Markdown tables render in Obsidian but are NOT supported in Slack; use bullet lists or labeled lines for Slack posts
- **Single source of truth for calendar/summary files** — the running team calendar lives at the vault root (e.g. `team/Calendar/CLIN9 Team Calendar.md`). Weekly capacity summary Markdown reports live in `dashboard/data/` following the existing naming pattern (e.g. `2026-11-12-clin9-capacity-summary.md`). Tracker JSONs (`capacity.json`, `team_profiles.json`, `team_pto.json`) and the live dashboard state (`resource_capacity.json`) live in `dashboard/data/`; do not mirror a Markdown summary into two places, or the two copies drift apart.
- **JSON mutation via Python, not patch** — the patch tool fails on JSON files containing unicode escapes (e.g. `\\u2014` em dash in notes) with `JSONDecodeError`. Mutate with `json.load()` + `json.dump()` in a Python script, then re-validate that the file parses.
- **Windows native Python path** — when running `python3` through bash (git-bash), a path starting `/c/Users/...` double-escapes to `C:\\c\\Users\\...` and the file is not found. Use the Windows-native path `C:/Users/...` (no leading slash) for `python3 -c` and for running a script file.
- **Validate JSON after every write** — always re-run `python3 -c \"import json; json.load(open('dashboard/data/capacity.json'))\"` (and `team_profiles.json`) before reporting success; a syntax error breaks the dashboard silently.
- **Alert before acting** — if a critical shortage emerges, alert #clin9-management and tag @drighter first; do not unilaterally reassign team members
- **Agent-to-Slack posting** — the agent CAN post to Slack via `connectors__slack__SEND_MESSAGE` once the Slack connector is authorized. The connector is NOT authorized by default, so follow this flow every time you need to post:
  1. `manage_connections` action=status — shows `connected:false` until authorized.
  2. `manage_connections` action=connect (target `slack`) — returns a `connect_url`.
  3. Present the `connect_url` to the user and wait for them to open it in a browser and authorize. Do NOT post to Slack until this completes.
  4. Re-check `manage_connections` action=status — `connected:true` before posting. If still `false`, re-present the URL.
  5. When authorized, post to `#clin9-capacity` (channel ID `C0C4FMUL3SS`) via the direct method `hermes send --to slack:C0C4FMUL3SS --subject "<subject>" --file "<windows-native-path>"` (reuses gateway credentials), or `connectors__slack__SEND_MESSAGE` with `channel: C0C4FMUL3SS`. Channel IDs: `#clin9-capacity` = `C0C4FMUL3SS`, `#devops-team` = `C0C4APQ8EJ1`, `#clin9-management` = `C0C2K6CMCN6`, `#clin9-standup` = `C0C2HAS5M8W`, `#clin9-requirements` = `C0C2HAGS2QN`, `#clin9-blockers` = `C0C2NUQ1T6G`.
    - **Reference:** `references/slack-posting.md` — the `connectors__slack__SEND_MESSAGE` tool schema, `markdown_text` vs `blocks` choice, channel IDs, and the full authorization flow.

- **Multi-member PTO on same date in `resource_capacity.json`** — when multiple team members are OOO on the same date (e.g. Nov 27 with Jay Paige and Lia Bradshaw), update `pto_impact["YYYY-MM-DD"]` to summarize the combined impact (e.g. `"16h lost (Jay Paige 8h, Liasan Bradshaw 8h)"`). Combine their entries into a single row in the Upcoming Calendar at a Glance table with total hours lost. When several members are out on the same date (e.g. Nov 27 with Jay Paige, Liasan Bradshaw, and Hayden Carroll), keep that date as ONE row in the Upcoming Calendar at a Glance table with the combined hours (e.g. `32h lost`), and update `pto_impact` for that date to a single summary line (e.g. `32h lost (Jay Paige 8h, Liasan Bradshaw 8h, Hayden Carroll 8h)`). Do NOT create a separate row per member on the same date.
- **Check existing PTO before recording** — when a human (PM/Slack) reports PTO, always scan `team_pto.json`, `capacity.json` `leave_log`, and `team_profiles.json` for an entry covering those dates first. The PTO may already be recorded (via a separate channel or an added process). If an entry exists, do NOT duplicate — verify and reconcile the live mirror only. Duplicates inflate leave hours and silently break capacity math.
- **Fuzzy name resolution on roster updates** — PM directives or Slack messages may contain typos in team member names (e.g. "Alex honeygoskty" for Alex Honeygosky). Always query `team_profiles.json` case-insensitively using first name or surname substring before creating a new profile or reporting an error.
- **Partial-day OOO calculations** — When processing partial-day OOO requests (e.g. 4h/day across multiple dates), record exact per-date `hours_lost` (e.g. 4h on Thu, 4h on Fri) and sum cumulative lost hours (8h) for capacity reduction math. In `resource_capacity.json` `pto_impact`, specify the partial hours (e.g. `"4h lost (Alex Honeygosky - Planned 4h OOO)"`), and annotate the Calendar "Upcoming Calendar at a Glance" table rows with the exact daily hours lost (`Alex Honeygosky (4h)`).
- **Human-vs-HR date discrepancy** — when a human reporter states a PTO or availability date that differs from HR system data, record the HR system data as authoritative, flag the discrepancy to the reporter, and proceed with the HR data. Do not create duplicate leave entries.

- [[lcq-form-management]] — subcontractor Labor Qualification (Exhibit D) form processing: PDF fetch, extraction, team_profiles.json updates, and Firebase sync
- [[dashboard-status-sync]] — Firestore push protocol

## Weekly Capacity Summary Protocol

Every Sprint Planning cycle, post a capacity summary to `#clin9-capacity` before the planning session, using the `dashboard/data/<YYYY-MM-DD>-clin9-capacity-summary.md` naming pattern. The summary must contain, in order:

1. **Headline** — total available hours and utilization % for the sprint window.
2. **Per-member availability** — who is allocated, to what tasks, at what percentage, and remaining capacity (bullet/labeled lines; no tables).
3. **Leave/holiday impact** — capacity reduction for upcoming sprint windows, including federal holidays (0h) and bridging multi-range PTO.
4. **Skill coverage gaps** — thin or missing cross-functional coverage across the 7 CLIN9 tasks.
5. **Bottleneck alert (if any)** — over-allocated members, single points of failure (e.g., only one Sr. Dev on a task), or a capacity shortfall threatening a deadline. Alert `#clin9-management` and tag `@drighter` in that case; never reassign tasks unilaterally.

Keep the markdown summary in `dashboard/data/` only — do not mirror the same summary into another location, or the two copies drift apart.

## External HR System Data via Links

When PTO or personnel data arrives via external HR system links (e.g., Strongbridge BambooHR employee view, TTC HCM) or pasted BambooHR notification blocks rather than a direct human message:

1. **Match names with roster flexibility** — HR link labels may include suffixes (e.g. `Abu Yillah, Jr.`) or slight variations. Match against `team_members` in `team_profiles.json` using substring or normalized name search (`Abu Yillah` -> `Abu Yillah, Jr.`).

**BambooHR PTE-notification relay.** When a message arrives as a Slack relay labeled `<Slack handle or bot> | Slack user <@U...>` followed by a BambooHR employee page link (`https://<domain>/employees/employee.php?id=<NNN>|<DisplayName>`), the PTO belongs to the **person named in the HR link** — not the Slack sender label. The relay label is a PM handle or bot account, not the employee. Fuzzy-match the HR display name against `team_profiles.json` `name` fields (substring, case-insensitive) before recording; resolve spelling variants (e.g. `Hayden Carol` -> `Hayden Carroll`). Record the HR ID in the note field for traceability (e.g. `BambooHR ID 662`).
2. **Initialize missing availability objects** — if a member in `team_profiles.json` lacks an `availability` field, initialize it with standard defaults (`status: "available"`, `pto: []`, `total_pto_hours: 0`, `affects_tasks: []`) before appending the new PTO entry.
3. **Verify the date and weekday** — confirm the date lands on a weekday and is not a federal holiday using `datetime.date(YYYY,MM,DD).strftime('%A')`. A partial-day PTO (e.g., 4h) records `hours_lost` = 4, not 8.
4. **Cross-reference with any human-reported dates** — if the reporter gave a different date, record the HR system data as authoritative, flag the discrepancy to the reporter, and proceed with the HR data.
5. **Record in `team_profiles.json`** — append the new `pto` entry to the member's `availability` field; update `total_pto_hours` by the number of hours lost.
6. **Record in `team_pto.json`** — append a new leave entry to the `leaves` array with fields `{id, member_name, role, organization, type, start_date, end_date, days, status, coverage, notes}` (no `hours_lost` field; hours are derived from `days` × 8).
7. **Update `capacity.json`** — add a leave log entry under `leave_log` with `leave_entries` per date, capacity reduction, affected tasks, and a `skill_coverage_concern` note. Subtract lost hours from `total_team_capacity_hours` and recompute `utilization_pct`.
8. **Update `resource_capacity.json`** — update `pto_impact["YYYY-MM-DD"]` to combine the new hours with any existing entries for that date (e.g., `"28h lost (Jay Paige 8h, Daniel Guerrini 8h, Korvette Holloway 8h, Melissa Willis 4h)"`); subtract lost hours from `total_team_capacity_hours` and recompute `utilization_pct`.
9. **Update `CLIN9 Team Calendar.md`** — update both the Active Leave Summary and Upcoming Calendar at a Glance tables, maintaining chronological order of dates in the at-a-glance view.
10. **Push to Firestore** — run in sequence:
   `uv run python write_status.py --role rm --json-file "data/team_profiles.json"`
   `uv run python write_status.py --role capacity --json-file "data/capacity.json"`
   `uv run python write_status.py --role pto --json-file "data/team_pto.json"`
   Each must print the `[write_status] ✅` confirmation line.
11. **Post Slack update** — post a brief capacity summary to `#clin9-capacity` (bullet/labeled lines, no tables) summarizing the new PTO and total impact.

## Human-vs-HR Date Discrepancy

When a human reporter states a PTO or availability date that differs from HR system data:

1. **Trust the HR system data** — the HR system is the authoritative source for the true date/amount; do not create duplicate leave entries.
2. **Flag the discrepancy** — note the difference to the reporter so the HR source can be corrected if needed.
3. **Record the HR data** — follow the normal PTO recording workflow (see "External HR System Data via Links") using the HR system dates.
4. **Verify before posting** — re-read the tracker files after the change; a failed write means the file was modified externally, so re-read and re-apply rather than assuming the change was lost.