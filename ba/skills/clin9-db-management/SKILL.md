---
name: clin9-db-management
description: Use for CLIN9 DB change requests and OSD process guidance.
---
# CLIN9 Database Change Management

## Overview
This skill defines the requirements and process for managing production database changes under the CLIN9 contract, specifically regarding the new OSD (Database Team) workflow.

## Rules
- All production DB changes (Azure SQL MI or OSD-managed) must route through OSD via ServiceNow.
- Standard changes: 3-4 days lead time.
- Emergency changes: Expedited hours (true production-down only).
- Diagnostic read-only stored procedures: Allowed as emergency changes (same-day).
- OSD Focus: Data operations (INSERT/UPDATE/DELETE/MODIFY), backups, timing.
- Excluded from OSD Review: Application business logic (team retains ownership).

## Procedures
1. **Initial Submission**: Coordinate with Maha (OSD POC) for initial requests to refine templates.
2. **Environment Sync**: Prioritize the RSIS sync project to eliminate the need for production-side diagnostic workarounds.
3. **Escalation**: Fed lead (primary), Al Stewart (backup).
