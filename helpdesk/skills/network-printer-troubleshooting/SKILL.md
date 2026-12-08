---
name: network-printer-troubleshooting
description: "Diagnose and resolve network printer and spooler issues."
version: 1.1.0
author: helpdesk
license: MIT
metadata:
  hermes:
    tags: [printer, networking, spooler, windows, vpn, canon, troubleshooting, scan-to-email, smtp]
---

# Network Printer Troubleshooting Skill

## When to Use
Use this skill when diagnosing or resolving network printer and multifunction printer (MFP) issues across local subnets or over VPN tunnels (e.g. WireGuard, IPsec), including offline printer statuses, stalled spooler queues, misconfigured TCP/IP ports, driver communication failures, and Scan-to-Email / SMTP transmission errors.

---

## Systematic Diagnostic Workflow

### Step 1: Layer 3 & Layer 4 Network Verification
Verify network reachability and standard printing port states across the subnet/tunnel:
```powershell
Test-NetConnection -ComputerName <Printer_IP> -Port 9100
```
Standard print port verification list:
* **Port `9100` (RAW / HP JetDirect):** Standard port for direct Windows printing.
* **Port `515` (LPR / LPD):** Line printer daemon protocol.
* **Port `631` (IPP / IPPS):** Internet Printing Protocol.
* **Port `80` / `443` (HTTP/HTTPS):** Embedded Web Server (Remote UI / management console).
* **Port `161` (SNMP):** Status queries (M4/MIB paper and toner levels).

*Key Decision Point*: If ping and Port 9100/80 respond, the printer hardware and network routing are healthy. Any client printing failure is located within the Windows print subsystem (port mapping, spooler, or driver).

### Step 2: Windows Print Subsystem Inspection
Inspect local printer objects, driver classes, and assigned port addresses:
```powershell
Get-Printer | Select-Object Name, DriverName, PortName, PrinterStatus, JobCount
Get-PrinterPort | Select-Object Name, PrinterHostAddress, PortNumber, Protocol
```

### Common Root Cause & Fix: Port Host Address Mismatch / Typo
A frequent cause of "Printer Offline" when the printer is reachable on the network is a typo in the assigned TCP/IP port (e.g., `192.168.100.10` instead of `192.168.100.100`).

To create the correct port and bind the printer:
```powershell
# 1. Create correct TCP/IP port if missing
if (-not (Get-PrinterPort -Name 'IP_<Correct_IP>' -ErrorAction SilentlyContinue)) {
    Add-PrinterPort -Name 'IP_<Correct_IP>' -PrinterHostAddress '<Correct_IP>' -PortNumber 9100
}

# 2. Re-assign printer to the valid port
Set-Printer -Name '<Printer_Name>' -PortName 'IP_<Correct_IP>'
```

### Step 3: Clear Jammed Print Queues & Restart Spooler
If stale jobs are queued or blocking the spooler:
```powershell
# Check queued jobs
Get-PrintJob -PrinterName '<Printer_Name>'

# Purge queue and bounce spooler if locked
Stop-Service -Name Spooler -Force
Remove-Item -Path "$env:SystemRoot\System32\spool\PRINTERS\*" -Force -ErrorAction SilentlyContinue
Start-Service -Name Spooler
```

### Step 4: Verification via Test Page
Send a hardware test print directly through WMI/CIM and verify queue clearance:
```powershell
$printer = Get-CimInstance Win32_Printer -Filter "Name = '<Printer_Name>'"
$res = Invoke-CimMethod -InputObject $printer -MethodName PrintTestPage
Write-Output "PrintTestPage Return Code: $($res.ReturnValue)"

# Verify spooler flushed
Start-Sleep -Seconds 3
Get-PrintJob -PrinterName '<Printer_Name>'
```
*Criteria*: Return Code `0` and empty queue indicates successful delivery across the network.

---

## Hardware Identification & PJL / IPP Probing

When embedded web consoles (Remote UI) require credentials or mask specific sub-models behind a series name (e.g. `MF750C Series`), query hardware-level PJL and IPP protocols directly across TCP/IP to extract the exact model, serial number, and firmware version without needing admin passwords:

### 1. PJL (Printer Job Language) Query (Port 9100)
Connect a raw TCP socket to port 9100 and send PJL commands to read hardware datecode and serial number:
```python
import socket
s = socket.socket()
s.settimeout(2.0)
s.connect(('<Printer_IP>', 9100))
s.send(b'@PJL INFO CONFIG\r\n')
response = s.recv(1024)
# Returns: SERIAL NUMBER="<serial>", FIRMWARE DATECODE=<datecode>
s.close()
```
*Serial Prefix Identification Rule (Canon imageCLASS MF750C)*:
- Prefix **`3WB`** designates the flagship **MF753Cdw** (Single-Pass Duplex ADF & Fax).
- Prefix **`3WG`** designates the **MF751Cdw** (Single-Sided ADF without Fax).

### 2. IPP (Internet Printing Protocol) Query (Port 631)
Send an IPP `Get-Printer-Attributes` binary payload to `http://<Printer_IP>:631/ipp/print` with operation tag `0x000b`. The response payload exposes:
- `printer-firmware-string-version` (e.g., `09.020`)
- `marker-names` (exact toner cartridges, e.g. `Canon Cartridge 069`)
- `urf-supported` and color capability descriptors.

### 3. Firmware Update Pathways
- **Touchscreen (OTA / Via Internet)**: Must be executed on the physical control panel via **[Update Firmware]** -> **[Via Internet]**. Modern Canon enterprise/office multifunction printers intentionally block OTA internet updates from being initiated remotely through browser Remote UI sessions.
- **Remote Flash (via Computer)**: Requires running Canon's official Windows firmware utility executable over the network/VPN in Download Mode.

---

## Scan-to-Email / SMTP Diagnostics & Transmission Error Codes

When multi-function copiers fail to send outbound scanned documents (TX Job Log shows "Error" with 0 transmitted pages), inspect the embedded web interface transmission log and cross-reference error codes:

### Canon Transmission (TX) Error Codes
* **Error `#839` (SMTP Authentication Failure / 535 5.7.8):**
  - **Mechanism:** The mail server (e.g. `smtp.office365.com` port 587) rejected the client credentials.
  - **Root Causes:**
    1. The password or App Password for the sending account (e.g. `copier@domain.com`) expired or was changed.
    2. Microsoft 365 or Google Workspace disabled basic SMTP AUTH on the sending mailbox.
  - **Resolution Steps:**
    1. In M365 Admin Center: verify **Active users -> [Account] -> Mail tab -> Manage email apps -> Authenticated SMTP** is checked.
    2. If MFA is enforced on the copier account, generate a dedicated **App Password**; basic passwords fail MFA challenges on legacy SMTP clients.
    3. Update credentials in Remote UI: **Settings/Registration -> TX Settings -> E-Mail/I-Fax Settings -> Edit... -> Set Password**.
* **Error `#753` (TCP Socket / Communication Timeout):**
  - **Mechanism:** The printer could not establish or maintain a TCP connection to the mail server.
  - **Root Causes:** Network firewall blocking outbound port 587, internal DNS resolution timeout on the printer, or gateway reachability failure.
  - **Alternative (Direct Send):** If credentials cannot be maintained, switch the printer to Microsoft 365 Direct Send by pointing the SMTP server to the tenant's MX record (`<tenant>-com.mail.protection.outlook.com`) on port 25 with TLS enabled and SMTP Authentication set to `Off` (requires whitelisting the office static IP in SPF).

### Remote UI Programmatic Navigation (Canon imageCLASS)
When programmatic access or automation is needed and credentials are in `.env` (`System_Name` and `System_Pin`):
- Login endpoint: `POST /checkLogin.cgi` with form payload `i0012=1&i0014=<System_Name>&i0016=<System_Pin>` and `Referer: http://<ip>/login.html`.
- Maintain cookies (`sessid`, `kind=standard`, `language=en`, `view=normal`).
- Key administrative paths:
  - Portal: `/portal_top.html`
  - Settings Root: `/p_paper_select.html`
  - Network Settings: `/m_network.html`
  - E-Mail/I-Fax Settings: `/tx_email_ifax.html`
  - Port Numbers: `/m_network_portnum.html`
