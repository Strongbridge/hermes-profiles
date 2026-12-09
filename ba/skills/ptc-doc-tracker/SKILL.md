---
name: ptc-doc-tracker
description: "Use to manage PTC Document Review Tracker requirements."
---

# PTC Document Review Tracker

Use this to track requirements, process issues, and resolutions for the PTC Document Review Tracker (Power Apps + SharePoint).

## Process: Adding a New Railroad
1. Navigate to **Admin** > **Manage Resources** > **Add New**.
2. **Crucial:** Leave the **Archive** field **blank** when submitting.
3. Submit.

## Known Issues
- **Archive Field Constraint:** The field historically required a Yes/No selection, causing submission errors. Fix: Austin to disable/hide this field from the form to prevent prompts.
- **Archive/Active Toggle:** Default view is Active. Clicking "Archive" switches to historical records; do not interact with this unless reviewing history.
- **Misclassification:** Ensure tickets are not incorrectly categorized as "new SharePoint request" when the issue is a Power Apps configuration.
