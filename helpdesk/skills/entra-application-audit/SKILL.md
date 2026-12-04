---
name: entra-application-audit
description: "Audit connected Entra applications, consent, and usage."
version: 1.0.0
author: helpdesk
license: MIT
metadata:
  hermes:
    tags: [entra-id, azure-ad, audit, app-registrations, service-principals, security, identity]
---

# Entra ID Connected Applications & Agents Audit Skill

## When to Use
Use this skill when auditing connected enterprise applications, third-party integrations, service principals, or AI agents in Microsoft Entra ID (Azure AD), reviewing who granted consent, when they were connected, and tracking recent sign-in / usage activity.

---

## Authentication & Permissions

* **Configuration**: In `helpdesk/.env` (`AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET`).
* **Required Graph Application Permissions (with Admin Consent)**:
  * `AuditLog.Read.All` (Directory audit logs and sign-in activity)
* **Token Endpoint**: `POST https://login.microsoftonline.com/{AZURE_TENANT_ID}/oauth2/v2.0/token` with `scope=https://graph.microsoft.com/.default` and `grant_type=client_credentials`.

---

## Audit Workflow

### 1. Identify Connected Apps & Lifecycle Events
Query Graph Directory Audits to discover application registration and consent events:
```http
GET https://graph.microsoft.com/v1.0/auditLogs/directoryAudits?$filter=category eq 'ApplicationManagement'&$top=100
```
Key activities to capture:
* `Add application` / `Add service principal`
* `Consent to application` / `Add delegated permission grant` / `Add app role assignment to service principal`
* `Update application – Certificates and secrets management`

Extract:
* **Target Application Display Name**: `targetResources[].displayName`
* **Initiating Administrator / User**: `initiatedBy.user.userPrincipalName` or `initiatedBy.app.displayName`
* **Connection / Event Timestamp**: `activityDateTime`

### 2. Correlate Active Usage
Cross-reference discovered applications against tenant sign-in logs:
```http
GET https://graph.microsoft.com/v1.0/auditLogs/signIns?$top=500&$select=appDisplayName,createdDateTime,userPrincipalName
```
* Match `appDisplayName` against active authentication events.
* Record the latest `createdDateTime` and the active user account.
* Note: Pure background daemons (client credentials) without interactive sign-in events should be categorized as `Active (Background Daemon)`.

### 3. Generate Audit Report
Save the formatted audit table directly to the user's Obsidian vault:
`{OBSIDIAN_VAULT_PATH}/SB-Hermes/Security Audits/Entra_Connected_Agents_Report_YYYYMMDD.md`

### Standard Output Schema:
| Application / Agent Name | App Type / Function | Connected / Consented By | Date Connected | Last Observed Usage | Status & Risk Assessment |
|---|---|---|:---:|:---:|---|
