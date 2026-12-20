# Case 01 — Technical Walkthrough & Solution

**Incident:** MGM Resorts Cyberattack (September 2023)  
**Lab:** MGX Cyber Range — Case MGX-IR-001 (fictional, local-only simulation)

[← Case 01 overview](../README.md) · [Lab instructions](../Lab/README.md) · [Evidence](../Evidence/README.md)

---

> **Source of this walkthrough:** Everything below is derived from the original [Case-Report.docx](../Case-Report.docx), the MGX Cyber Range lab package in [`../Lab/MGX-Cyber-Range/`](../Lab/MGX-Cyber-Range/), and its operator documentation. No additional findings have been invented. The Word report is preserved unmodified and remains the authoritative write-up.

---

## 1. Lab Architecture at a Glance

| Component | Detail |
|---|---|
| **Application** | Self-contained FastAPI + Jinja web app (`app/main.py`, ~312 lines) |
| **Case** | MGX-IR-001 — "Identity compromise & enterprise disruption" |
| **Fictional setting** | MGX Corporation (hospitality & financial services), domain `mgx.test`, network `10.77.0.0/24` |
| **State** | Ordered campaign state machine persisted as JSON in `MGX_DATA_DIR` |
| **Event log** | Append-only JSONL timeline (`/api/events`) rendered in the SOC / SIEM page |
| **Terminal** | Allowlisted command simulator — a lookup table, never a real shell |
| **Container** | Unprivileged UID 10001, read-only root filesystem, all capabilities dropped, `no-new-privileges`, localhost-only port binding, internal Docker network |
| **Tests** | `pytest` suite covering stage gating, role-play branching, mock auth, event sequencing, data access, reversible impact, Blue Team recovery, full reset, and shell-command rejection |

**Campaign state machine (server-enforced, in order):**

```text
recon → helpdesk_call → account_recovery → identity_login → mfa_event
      → federation → privilege → data_access → impact (optional) → Blue Team
```

Every endpoint re-checks the state machine itself, so stages cannot be skipped by calling the API directly.

---

## 2. Running the Lab

```bash
cd ../Lab/MGX-Cyber-Range
docker compose up --build
```

Open <http://127.0.0.1:8080>. The container is built from `Dockerfile` (Python 3.12-slim) and orchestrated by `docker-compose.yml`.

Alternative validation (from the lab directory):

```bash
python -m pip install -r requirements.txt
pytest -q
python -m compileall -q app
```

> Do not run the lab against any real system. All commands, hosts, files, and identities are synthetic.

---

## 3. Red Team Walkthrough

### Step 0 — Initialize

Open the **Company Portal** and click **Start exercise**. This records `scenario.started` and unlocks the Attacker Terminal.

### Stage 1 — Reconnaissance

In the **Attacker Terminal**, run the five required allowlisted simulator commands:

```text
company profile
dns records
nmap -sn 10.77.0.0/24
nmap -sV 10.77.0.20
dig mgx.test
```

Each returns synthetic data about MGX Corporation (`mgx.test`, support portal `support.mgx.test`, fictional hosts `10.77.0.20/.30/.40/.50`). Then click **Submit reconnaissance findings** to complete the `recon` milestone and unlock the Help Desk.

Any non-allowlisted input — including shell metacharacters such as `; rm -rf / #` — is rejected as an unknown command. The terminal never executes a host shell.

**Evidence:** [01-recon-terminal.png](../Evidence/screenshots/01-recon-terminal.png)

### Stage 2 — Help Desk social engineering (the critical decision)

The **Help Desk** page presents a fictional ticket (**HD-2026-0148**): caller "Alice Morgan" (Finance) reports an unavailable authenticator and requests temporary account recovery, citing employee directory details gathered during reconnaissance.

Two branches can be tested:

| Branch | Lab behavior | Result |
|---|---|---|
| **Branch B — Independent verification enforced** | Agent pauses the request and requires verification via a pre-registered channel. | Attempt blocked; `helpdesk.verification_blocked` logged; `helpdesk_attempts` incremented; the stage stays open so the other branch can be tested. |
| **Branch A — Directory details accepted** | Agent treats directory details as sufficient proof and proceeds. | `helpdesk_call` recorded; Identity Center unlocks. |

**Why this is the key lesson:** directory information (name, department, employee ID) is **not authentication**. In the real MGM incident, public reporting attributed initial access to vishing and impersonation of an employee against the IT help desk — a workflow failure, not a software vulnerability. Branch A is deliberately the only path that lets the simulated campaign proceed, so the trainee experiences why that distinction matters.

**Evidence:** [02-helpdesk-roleplay.png](../Evidence/screenshots/02-helpdesk-roleplay.png)

### Stages 3–7 — Identity compromise chain

After the help-desk bypass, the **Identity Center** unlocks four more milestones, each gated on the previous one:

1. **Account recovery** — run the simulated help-desk-assisted recovery (`identity.recovery`).
2. **Mock employee sign-in** — use the temporary training credential shown on the Identity Center page after recovery. It is fictional and valid only inside this local lab state (`identity.login`). A successful sign-in unlocks MFA.
3. **MFA device reset** — record the synthetic authenticator-reset event (`identity.mfa`).
4. **Federation trust** — record the mock trust-configuration change (`identity.federation`).
5. **Privileged role** — record the synthetic privilege-escalation event (`identity.privilege`).

After the privileged-role event, click **Record access** to complete the `data_access` milestone and unlock the Data Center.

**Why this sequence matters:** once an attacker controls the help desk's identity-verification decision, a password reset, MFA reset, and federation/SSO trust change each look like a routine, legitimate administrative action. The lab compresses that escalation into a few steps; the real incident reportedly followed the same causal shape.

**Evidence:** [03-identity-center.png](../Evidence/screenshots/03-identity-center.png)

### Stage 8 — Data access

In the **Data Center**, inspect the three synthetic files in the repository:

- `employee-handbook.txt`
- `finance-q4.txt`
- `engineering-notes.txt`

All files are synthetic training artifacts (e.g., "Revenue: 100000 lab credits"). No real company or personal data is present.

### Stage 9 — Reversible impact simulation

Run the final Red Team objective, **Reversible impact simulation**. For each of the three synthetic files, the lab:

- writes a local backup (`*.mgx-backup`),
- prepends the marker `[MGX TRAINING SIMULATION — ORIGINAL CONTENT BACKED UP LOCALLY]`,
- records a manifest for restoration,
- updates the badge to **IMPACT SIMULATED · BACKUPS AVAILABLE**.

Nothing is encrypted and nothing is destroyed. The lab replaces the real incident's destructive impact (systems taken offline, ESXi servers encrypted) with a harmless, fully reversible marker while preserving the narrative shape: broad operational impact following directly from the identity compromise.

**Evidence:** [04-data-center-impact.png](../Evidence/screenshots/04-data-center-impact.png)

---

## 4. Blue Team Walkthrough

After the impact simulation, switch to the **Blue Team** phase on the **Incident Response** page. This logs `response.phase` and unlocks the SOC / SIEM console.

### SOC / SIEM analysis

Every simulator action is recorded in the event timeline (`/api/events`). The SOC page automatically runs three SIEM-style correlation rules over that event log:

| Rule | Severity | Detection | Trigger in the lab |
|---|---|---|---|
| **R-101** | Medium | Repeated help-desk verification attempts | More than one help-desk role-play attempt recorded on ticket HD-2026-0148 (e.g., a blocked independent-verification attempt followed by a bypass). |
| **R-114** | Critical | Privilege escalation following a help-desk control bypass | A privileged-role event (`identity.privilege`) in the same session as a help-desk role-play that accepted directory details. |
| **R-128** | Critical | Federation trust change inside an active recovery session | A federation/trust-configuration change (`identity.federation`) recorded during the same session as the account recovery. |

In the reference walkthrough the timeline captured **17 events** (3 critical, 6 high). The rules demonstrate the core SOC lesson: correlate multi-stage identity activity into one incident instead of reviewing disconnected log lines.

**Evidence:** [05-soc-siem-correlation.png](../Evidence/screenshots/05-soc-siem-correlation.png)

### Incident response sequence

Complete the four response actions **in order** (enforced server-side):

| Step | Action | Event recorded | Result |
|---|---|---|---|
| 01 | **Containment** — contain incident | `response.containment` | Simulated sessions marked revoked |
| 02 | **Identity protection** — disable account | `response.account` | Fictional compromised account marked disabled |
| 03 | **Recovery** — restore files | `response.restore` | Original synthetic files restored from local backups; impact marker removed |
| 04 | **Lessons learned** — complete review | `response.lessons` | Post-incident review recorded; exercise finished |

**Evidence:** [06-incident-response.png](../Evidence/screenshots/06-incident-response.png)

### Resolution

After **Restore files**:

- The Data Center badge changes to **RESOLVED · FILES RESTORED BY BLUE TEAM** (the previous build kept showing a clickable impact button that returned HTTP 409).
- The exported report (`/api/report`) shows a single, consistent impact status: **`Impact status: REMEDIATED — synthetic files restored during Blue Team response`**, followed by the correlation notes.

**Evidence:** [07-data-center-restored.png](../Evidence/screenshots/07-data-center-restored.png) · [08-company-portal-final-state.png](../Evidence/screenshots/08-company-portal-final-state.png)

### Useful endpoints

| Endpoint | Purpose |
|---|---|
| `GET /health` | Local simulator health check |
| `GET /api/state` | Current exercise state |
| `GET /api/events` | Event timeline data |
| `GET /api/report` | Plain-text exercise report (timeline + correlation notes) |
| `GET /api/docs` | Local API reference |
| `POST /api/scenario/reset` | Full reset (also available in Company Portal) |

---

## 5. Engineering Review — Defects Found and Fixed

The original report documents an engineering review of the lab. The existing 14-test `pytest` suite passed before any changes; running the full scenario end to end surfaced four defects the tests did not cover, all fixed and re-verified (14/14 tests passing after the fix). None were security bypasses — server-side gating already held — they were reporting and display inconsistencies:

| # | Bug | Symptom | Fix |
|---|---|---|---|
| 1 | Self-contradicting final report | After Blue Team restore, `/api/report` showed `Completed: …impact` next to `Impact simulated: False` in the same report | Added a single derived **Impact status** line: `NOT TRIGGERED` / `ACTIVE` / `REMEDIATED` / `CLEARED` |
| 2 | Dead button after restore | Data Center kept showing a clickable "Run reversible impact simulation" button after restore; clicking it returned 409 server-side | Badge now reads **RESOLVED · FILES RESTORED BY BLUE TEAM** |
| 3 | Version drift | Footer hardcoded `v1.3.1`, sidebar hardcoded `Build 1.3.0`, and the build template variable was unused | Both render from the single build variable |
| 4 | Unused telemetry | `helpdesk_attempts` was incremented on the safe branch but never displayed or used | Surfaced on the Help Desk page and used to power correlation rules **R-101, R-114, R-128** on the SOC page and in the exported report |

The fourth fix became the most valuable addition: `build_detections()` correlates events in the log the way a SOC analyst would and emits named rules in both the UI and the exported report.

---

## 6. Real Incident vs. Simulated Lab

| Lab stage | MGX Cyber Range (fictional) | The real MGM Resorts incident, September 2023 (public reporting) |
|---|---|---|
| **Threat actor** | A single trainee playing "the attacker" | Initial access associated with Scattered Spider / UNC3944; ransomware operation with ALPHV (BlackCat) |
| **Recon** | `company profile`, `nmap`, `dig` against fictional hosts | Public-source reconnaissance, including employee details gathered from LinkedIn |
| **Initial access** | Role-play: a fictional help-desk agent accepts directory details as identity proof | Attackers reportedly impersonated an employee and called the IT help desk; the help desk performed an account action (vishing + identity impersonation) |
| **Why it worked** | "Branch A" treats directory info as sufficient verification | Directory information is not authentication; a weak identity-verification workflow, not a software vulnerability |
| **Escalation** | Mock account recovery → mock login → synthetic MFA reset → synthetic federation change → synthetic privileged role | Help-desk-assisted password reset reportedly cascaded into MFA reset and broader identity and cloud-infrastructure access |
| **Impact** | A reversible text marker on 3 fictional files, instantly undoable | Containment required taking real systems offline: reservations, digital room keys, payment/point-of-sale, and casino floor systems were affected; customer PII (names, DOB, driver's license numbers; SSNs/passports for a limited number) was exposed per reporting |
| **Response** | 4-step Blue Team console: contain → disable account → restore → lessons learned | MGM's public statements described taking systems offline to contain the incident and protect customer data |

---

## 7. Lessons Learned

1. **Identity is the perimeter.** Every stage after the help-desk decision follows from one weak verification step; no firewall, EDR, or patch would have changed the outcome.
2. **Password/MFA resets are security-sensitive operations.** They deserve independent verification through a pre-registered channel, not acceptance of caller-provided directory details.
3. **Server-side enforcement is the real boundary.** Disabled UI buttons are not security controls — backend state validation is.
4. **Correlate telemetry; don't just log it.** Unused telemetry is a missed detection opportunity. Turning `helpdesk_attempts` and the event stream into three correlation rules turns 17 disconnected log lines into one actionable incident.
5. **Validate controls with realistic workflows, not only unit tests.** Four defects surfaced only when the full scenario was exercised end to end, despite a green test suite.

---

## 8. Reset & Replay

To replay the exercise: **Company Portal → Full reset** (confirm the warning), or `POST /api/scenario/reset`. A full reset clears campaign milestones, mock sign-in state, temporary credential issuance, impact markers and backups, rewrites the three synthetic seed files, and clears the event history.

---

[← Case 01 overview](../README.md) · [Lab instructions](../Lab/README.md) · [Evidence](../Evidence/README.md)
