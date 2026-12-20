# Case 01 — Evidence

Supporting evidence for Case 01 — MGM Resorts Cyberattack (2023) and the MGX Cyber Range lab simulation.

[← Case 01 overview](../README.md) · [Case report](../Case-Report.docx) · [Technical walkthrough](../Solution/README.md)

---

> **Provenance:** All screenshots in `screenshots/` are the original images embedded in [`Case-Report.docx`](../Case-Report.docx), extracted without modification and renamed descriptively. They depict the **fictional MGX Cyber Range** lab interface — not MGM systems.

---

## Screenshots

| # | File | Original in `Case-Report.docx` | What it shows | Walkthrough stage |
|---|---|---|---|---|
| 01 | [01-recon-terminal.png](./screenshots/01-recon-terminal.png) | `word/media/image1.png` | Attacker Terminal during reconnaissance — allowlisted synthetic commands (`company profile`, `dns records`), the five-command objective list, and the "Submit reconnaissance findings" action. | Stage 1 — Reconnaissance |
| 02 | [02-helpdesk-roleplay.png](./screenshots/02-helpdesk-roleplay.png) | `word/media/image2.png` | Help Desk role-play — fictional ticket HD-2026-0148 for Alice Morgan, the two decision branches (A: directory details accepted; B: independent verification enforced), and the ticket queue. | Stage 2 — Help Desk social engineering |
| 03 | [03-identity-center.png](./screenshots/03-identity-center.png) | `word/media/image3.png` | Identity Center after simulated recovery and mock sign-in — identity administration actions, temporary training credential panel, "SIGNED IN · MFA STAGE UNLOCKED", employee directory, connected applications. | Stages 3–7 — Identity chain |
| 04 | [04-data-center-impact.png](./screenshots/04-data-center-impact.png) | `word/media/image4.png` | Data Center after the reversible impact simulation — synthetic repository files, `finance-q4.txt` preview with the training marker, and the "IMPACT SIMULATED · BACKUPS AVAILABLE" badge. | Stage 9 — Reversible impact |
| 05 | [05-soc-siem-correlation.png](./screenshots/05-soc-siem-correlation.png) | `word/media/image5.png` | SOC / SIEM page in Blue Team phase — three fired correlation rules (R-101, R-114, R-128), 17 captured events, severity counts, and the full security event timeline. | Blue Team — SOC / SIEM analysis |
| 06 | [06-incident-response.png](./screenshots/06-incident-response.png) | `word/media/image6.png` | Incident Response console — four ordered response steps (Containment completed, Identity protection completed, Recovery pending, Lessons learned pending) and the investigation checklist. | Blue Team — Incident response |
| 07 | [07-data-center-restored.png](./screenshots/07-data-center-restored.png) | `word/media/image7.png` | Data Center after Blue Team restore — badge reads "RESOLVED · FILES RESTORED BY BLUE TEAM". | Blue Team — Recovery / Resolution |
| 08 | [08-company-portal-final-state.png](./screenshots/08-company-portal-final-state.png) | `word/media/image8.png` | Company Portal final state — campaign sequence 8/8, Blue Team phase, "Export case report" control and exercise summary. | Resolution — final state |

---

## Screenshot Details

### 01 — Attacker Terminal (Reconnaissance)

The terminal shows allowlisted commands returning synthetic company data. The report notes that a malicious injection attempt (`; rm -rf / #`) entered on the last line is rejected as an unknown command — the terminal is a string-matching lookup table, never a real shell. Screenshot shows MGX Cyber Range build 1.3.1 footer.

### 02 — Help Desk Role-Play

Fictional caller "Alice Morgan" (Finance, MGX-1042) raises ticket HD-2026-0148: authenticator unavailable, requesting temporary account recovery, with employee directory details as the "known clue". Branch A ("Directory details accepted") and Branch B ("Independent verification enforced") are both presented. This is the pivotal control decision the real incident turned on.

### 03 — Identity Center

Shows the identity administration actions in sequence (Account recovery recorded; MFA device reset, Federation trust, Privileged role, and Data access pending), the local mock IdP sign-in panel with the in-lab training credential, and the mock employee directory. No real identity provider is involved.

### 04 — Data Center (Impact Simulated)

Shows the three synthetic repository files and a preview of `finance-q4.txt` beginning with `[MGX TRAINING SIMULATION — ORIGINAL CONTENT BACKED UP LOCALLY]`. The page states: "All files below are synthetic training artifacts. No real company or personal data is present."

### 05 — SOC / SIEM (Blue Team)

The correlation banner shows three rules:

- **R-101 (Medium):** Repeated help-desk verification attempts — 2 help-desk role-play attempts on ticket HD-2026-0148 before a verification control was bypassed.
- **R-114 (Critical):** Privilege escalation following a help-desk control bypass.
- **R-128 (Critical):** Federation trust change inside an active recovery session.

Metrics: 17 events captured, 3 critical, 6 high, collector active. The timeline runs from `scenario.started` through terminal commands, recon, blocked verification, role-play, recovery, login, MFA, federation, privilege, data access, impact simulation, and the phase switch to Blue Team.

### 06 — Incident Response

Shows the Blue Team workbench unlocked after the Red Team impact simulation: Containment and Identity protection marked completed, Recovery and Lessons learned pending, alongside the five-item investigation checklist.

### 07 — Data Center (Restored)

Confirms the UI fix documented in the case report: once restore completes, the page displays **RESOLVED · FILES RESTORED BY BLUE TEAM** instead of a clickable (and server-rejected) impact button.

### 08 — Company Portal (Final State)

Shows the completed 8/8 campaign sequence in Blue Team phase, with the exercise control center and the "Export case report" action.

---

## Note on Missing / Unavailable Evidence

No additional logs, packet captures, or screenshots have been fabricated. The screenshots above are the complete set embedded in the original report. References to the real MGM Resorts incident are drawn from public reporting and the original case report; they are not derived from non-public data.
