---
name: canon-copier-smtp-management
description: "Manage and rotate Canon copier Scan-to-Email passwords."
version: 1.0.0
author: helpdesk
license: MIT
metadata:
  hermes:
    tags: [canon, printer, smtp, password-rotation, copier, mfp, remote-ui]
---

# Canon Copier SMTP & Scan-to-Email Password Management

## When to Use
Use this skill when managing, troubleshooting, or rotating the Scan-to-Email (SMTP/POP) password on the HQ Canon Color imageCLASS MF753Cdw printer (`192.168.100.100`), or when resolving Canon error `#839` (SMTP auth failure).

---

## Device & Credential Invariants
* **Target Device:** Canon Color imageCLASS MF753Cdw (`MF750C Series`, Serial `3WB75790`)
* **Network Address:** `192.168.100.100` (Port 80/443 HTTP/HTTPS Remote UI)
* **Admin Login Mode:** System Manager Mode (`i0012=1`)
* **Admin Credentials:** Saved in `helpdesk/.env` (`System_Name`, `System_Pin`)
* **Copier Mailbox:** `copier@sb-llc.com`

---

## Automation Capabilities

### 1. In Microsoft 365 / Entra ID
* Reset password or generate app-password for `copier@sb-llc.com` via Microsoft Graph `PATCH /v1.0/users/copier@sb-llc.com` (requires `User.ReadWrite.All`).
* Set `passwordPolicies: "DisablePasswordExpiration"` on the `copier@sb-llc.com` service account so passwords do not expire periodically:
  ```powershell
  Set-MgUser -UserId "copier@sb-llc.com" -PasswordPolicies "DisablePasswordExpiration"
  ```

### 2. In Canon Remote UI (Automated via CGI POST)
* Form endpoint: `POST http://192.168.100.100/cgi/tx_email_ifax_edit.cgi`
* Edit page URL: `http://192.168.100.100/tx_email_ifax_edit.html`
* Requires logging in via `/checkLogin.cgi` with `System_Name` and `System_Pin` to acquire session cookie (`sessid`) and form token (`iToken`).
* **Field Mapping for Password Update:**
  * `i2152`: SMTP Username (`copier@sb-llc.com`)
  * `i2160`: Checkbox to Set Password (`1`)
  * `i2172`: SMTP Password (new password string)
  * `i2070`: Checkbox for POP password update if POP is enabled
  * `i2082`: POP Password
* Click **Check SMTP Connection** (`smtpButton`) via form submit to verify credentials before exiting.

---

## Troubleshooting POP Errors
* Microsoft 365 has permanently disabled Basic Authentication for POP3 across all tenants.
* In Canon Remote UI (`/tx_email_ifax_edit.html`):
  * Uncheck `i2090` (POP RX = `Off`).
  * Disabling POP RX stops the printer from polling `outlook.office365.com` and eliminates POP authentication errors while keeping SMTP Scan-to-Email working.
