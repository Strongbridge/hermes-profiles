# Change Request Filing

Use when a task manager or stakeholder says "file this under <project>" for a change request, ticket, or other external record.

## Procedure

1. **Find the project's home first.** Search the vault for an existing project folder and status file before creating a new one. If a status file exists (`<Project> - Status - YYYY-MM-DD.md`), update that record; do not create a parallel project home.
2. **Check for an existing record.** Search the vault and, when available, the ticket export for the change/ticket ID. If it exists, link or update that record instead of duplicating it. If it is absent, create a filing record and state the status exactly as the source gave it — "Submitted" or "not yet verified" — without inventing approval, assignment, or closure.
3. **Create one filing note per external record.** Use `YYYY-MM-DD-HHMMSS-<slug>.md` in the project's working folder, not the vault root. When the project has an existing filing note, copy its frontmatter/body pattern rather than inventing a new one. Include `created`, `source: slack`, `triggered_by` with the exact request, `author`, and `content_summary`; add body fields for the ID, project, request type, stated status, date, filer, details, related work, and next steps.
4. **Update the project status log.** Add a dated entry or a "Change Requests" section with the ID, subject, stated status, date, and a link to the filing note. Preserve the status file's own date and header; do not rewrite its stamp to reflect a later event.
5. **Log in a ticket export only when that export is the project's working tracker.** Append a complete row using the export's existing schema and tags; do not invent columns or IDs. Say in the confirmation that the record was added to the export, not necessarily the live system.
6. **Keep it out of the 7-task roll-up unless the PM confirms a mapping.** A change request or project-specific workstream is not a `task_health` key by default. Track it in the project folder/status log and flag the mapping question to the PM.
7. **Verify before replying.** Read back the filing note and status-log entry; confirm the ID, project, stated status, and link are consistent. If a ticket export was appended, confirm the row count and the new row's key fields.

## When a change is rejected

1. **Read the change ticket's note or description before replying.** The reason is usually recorded there and is often a required follow-up action (additional scans, missing evidence, a corrected request) rather than a policy denial.
2. **Extract the gating action, its owner, and a target date.** Name who must complete the remaining action and when it must land; if no date exists, ask for one before the next checkpoint.
3. **Record it in the filing note and status log** with the stated status, reason, gating action, owner, and date — not just the word "rejected."
4. **Keep restricted detail out of the record when the source marks it confidential.** Note that a dependency exists without repeating scope or identifiers marked not disclosed; share detail only with people who need it.

## Pitfalls

- **Do not file at the vault root when the project has a working folder** — root notes are easy to miss and create a second home.
- **Do not treat "file this under X" as a plain "save this" to the vault root** — X is a routing destination, usually an existing project record; a root note becomes an orphan.
- **Do not claim a change request is submitted, approved, or closed based only on the request** — workflow state is not in the request itself; record the stated status and what remains unverified.
- **Do not treat a downloaded ticket export as the live system without saying so** — exports can be snapshots and may lag the current state.
- **Do not treat a rejection as a dead end or as a policy denial.** The ticket note commonly states the remaining action (e.g., additional security scans for a site); replying without reading it turns a recoverable follow-up into a stalled change.
- **Do not echo restricted detail from a ticket note.** If the source says the scope is not disclosed, record that a dependency exists without naming the sites or identifiers; repeating the detail spreads it beyond who needs it.
- **Do not log a bare "rejected" status.** A rejection with no reason, owner, or date rots; the record must show what has to happen next and by when.

## Filing note skeleton

```yaml
---
created: YYYY-MM-DDTHH:MM:SS-05:00
source: slack
triggered_by: "<exact request>"
author: "<sender name>"
content_summary: "<one-line summary>"
---
```

# <ID> — <Subject> (<Project>)

**Change Request/Ticket:** <ID>
**Project:** <Project>
**Request Type:** <type>
**Status:** <stated status>
**Rejection Reason:** <reason, or n/a>
**Date:** YYYY-MM-DD
**Filed by:** <name>

## Details

<What the source said, plus any verified context.>

## Related Work

- <Related environment, process, or project item>

## Next Steps

- <Action> — <owner> — <dependency>
