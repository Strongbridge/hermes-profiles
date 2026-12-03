---
name: clin9-dashboard-sync
description: Use to sync CLIN9 team status and roster to the dashboard.
---

# CLIN9 Dashboard Sync Workflow

Use this skill to update the CLIN9 project dashboard, including personnel roster, task status, and candidate information.

## Procedure

1. **Update Data Sources**
   - **Personnel/Roster:** Read `dashboard/data/team_profiles.json` and `dashboard/data/team_update.json` before any edits.
   - **Targeting:** Always use the master script at `C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/dashboard/write_status.py`.

2. **Execute Update**
   - Use the command:
     `python write_status.py --portfolio clin9 --role <role> --json-file "data/team_update.json" --tasks "<task_mapping>"`
   - Always provide the `--tasks` argument mapping all 7 CLIN9 tasks (e.g., `1:pass,2:in_progress,...`).

## Pitfalls
- **Do NOT use local dashboard script copies.** Always use the master script path in the Obsidian vault.
- **Read-Before-Write:** Always read the target JSON file via `read_file` before patching; `write_file` will block otherwise.
- **Unicode:** When writing JSON, use `ensure_ascii=True` to prevent character corruption.
