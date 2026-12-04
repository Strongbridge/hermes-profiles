---
name: manageengine-apns-renewal-assistant
description: "Renew Apple APNs certificates in Endpoint Central MDM."
version: 1.0.0
author: helpdesk
license: MIT
metadata:
  hermes:
    tags: [apns, apple, mdm, manageengine, certificate-renewal, macos]
---

# ManageEngine APNs Certificate Renewal Skill

## When to Use
Use this skill when managing or renewing the Apple Push Notification service (APNs) certificate in ManageEngine Endpoint Central / MDM, or when responding to certificate expiration warnings.

---

## Critical Invariants & Warnings
* **Always RENEW, Never CREATE:** In the Apple Push Certificates Portal (`identity.apple.com/pushcert`), always select **Renew** for the existing certificate matching the MDM account (`drighter@sb-llc.com`). Clicking *Create a Certificate* changes the certificate topic UID and orphans all currently enrolled Apple devices (Macs, iPhones, iPads), requiring a full fleet re-enrollment.
* **Matching Apple ID:** Must use the exact same Apple ID used to generate the original certificate (`drighter@sb-llc.com`).
* **Expiration Date:** Jan 13, 2027 08:32 AM. Renewal window opens 60 days prior.

---

## Step-by-Step Execution Workflow

### Step 1: Download Vendor-Signed CSR from Endpoint Central
1. Navigate to Endpoint Central Cloud Console:
   `https://endpointcentral.manageengine.com`
2. Go to **Enrollment** → **APNs Certificate** (or **MDM → APNs**).
3. Click **Renew APNs**.
4. Download the Vendor-Signed CSR (`.plist` or `.csr`).
5. Save the file to:
   `C:/Users/DanRighter/OneDrive - Strongbridge/Documents/Obsidian/SB-Hermes/Security Audits/APNs_CSR_Latest.plist`

### Step 2: Apple Portal Interaction (User Step)
1. User navigates to: `https://identity.apple.com/pushcert`.
2. Signs in with `drighter@sb-llc.com` and completes Apple device 2FA.
3. Finds the certificate matching the Endpoint Central UID/expiration.
4. Clicks **Renew** (NOT Create).
5. Uploads the file from Step 1.
6. Downloads the signed certificate (`.pem`).

### Step 3: Upload Certificate to Endpoint Central & Verify
1. Return to Endpoint Central → **Enrollment** → **APNs Certificate**.
2. Upload the new `.pem` file downloaded from Apple.
3. Enter the corporate Apple ID (`drighter@sb-llc.com`).
4. Click **Upload / Save**.
5. Verify the new expiration date updates by +1 year (e.g. Jan 13, 2028).

### Step 4: Audit Logging
Log the renewal event to Obsidian at:
`Obsidian/SB-Hermes/Security Audits/APNs_Renewal_Log.md`
including serial number, new expiration date, and technician confirmation.
