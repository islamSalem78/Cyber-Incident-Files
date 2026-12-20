# Case 01 — Lab Instructions & Simulation Materials

**Lab:** MGX Cyber Range — Case MGX-IR-001: *Identity compromise & enterprise disruption*  
**Inspired by:** the publicly reported attack chain of the September 2023 MGM Resorts incident  
**Nature:** fictional, local-only, self-contained training simulation

[← Case 01 overview](../README.md) · [Technical walkthrough & solution](../Solution/README.md) · [Evidence](../Evidence/README.md)

---

## Contents of This Folder

| Path | Description |
|---|---|
| [`MGX-Cyber-Range/`](./MGX-Cyber-Range/) | Extracted lab package: FastAPI/Jinja source code, scenario brief, operator guide, tests, Docker configuration, and synthetic seed files. |
| [`MGX-Cyber-Range-v1_3_2-fixed.zip`](./MGX-Cyber-Range-v1_3_2-fixed.zip) | Original lab archive (preserved as delivered). Extracts to the `MGX-Cyber-Range/` folder above. |

### Inside `MGX-Cyber-Range/`

| Path | What it is |
|---|---|
| [`README.md`](./MGX-Cyber-Range/README.md) | Lab README — campaign order, endpoints, reset behavior, validation commands. |
| [`docs/SCENARIO.md`](./MGX-Cyber-Range/docs/SCENARIO.md) | Scenario brief — situation, Red Team & Blue Team objectives, learning outcomes. |
| [`docs/OPERATOR-GUIDE.md`](./MGX-Cyber-Range/docs/OPERATOR-GUIDE.md) | Operator guide — reconnaissance checklist, role-play branches, identity sequence, troubleshooting. |
| [`app/main.py`](./MGX-Cyber-Range/app/main.py) | Application logic: state machine, role-play, mock identity, data access, reversible impact, Blue Team actions, correlation rules, allowlisted terminal. |
| [`app/templates/page.html`](./MGX-Cyber-Range/app/templates/page.html) | Single Jinja template rendering all lab pages. |
| [`app/static/`](./MGX-Cyber-Range/app/static/) | Stylesheet, front-end script, and lab banner asset. |
| [`tests/test_lab.py`](./MGX-Cyber-Range/tests/test_lab.py) | Pytest suite for the lab. |
| [`lab_data/share/`](./MGX-Cyber-Range/lab_data/share/) | Three synthetic seed files (`employee-handbook.txt`, `finance-q4.txt`, `engineering-notes.txt`). |
| [`Dockerfile`](./MGX-Cyber-Range/Dockerfile) · [`docker-compose.yml`](./MGX-Cyber-Range/docker-compose.yml) | Hardened local container definition. |
| [`requirements.txt`](./MGX-Cyber-Range/requirements.txt) | Pinned Python dependencies. |

---

## Scope & Safety

This lab is a **fictional training range**:

- Every person, domain (`mgx.test`), network (`10.77.0.0/24`), credential, host, ticket, event, and file is **synthetic**.
- It does **not** connect to MGM, Okta, any external identity provider, real employee accounts, or public infrastructure.
- The "Attacker Terminal" is an **allowlisted string-matching lookup table** — it never invokes a host shell or any external target.
- The final "impact" step is a **harmless, reversible text marker** placed on three synthetic files, with local backups; nothing is encrypted or destroyed.
- The container binds to **localhost only** (`127.0.0.1:8080`), runs as an unprivileged user (UID 10001), uses a read-only root filesystem, drops all Linux capabilities, sets `no-new-privileges`, limits PIDs and memory, and attaches to an internal Docker network.

> Use this lab only for education in an isolated environment. The original incident is a real event; this range is a simplified simulation inspired by its reported attack chain.

---

## Quick Start

### Option A — Docker (recommended)

From this folder:

```bash
cd MGX-Cyber-Range
docker compose up --build
```

Then open <http://127.0.0.1:8080>.

To stop: `docker compose down` (add `-v` to remove the local lab data volume and start fresh).

### Option B — Local Python

Requires Python 3.12+ (the container uses `python:3.12-slim`).

```bash
cd MGX-Cyber-Range
python -m pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Then open <http://127.0.0.1:8080>.

### Validate the lab

```bash
cd MGX-Cyber-Range
python -m pip install -r requirements.txt
pytest -q
python -m compileall -q app
```

The test suite covers stage gating, role-play branching, mock authentication, event sequencing, data access, reversible impact, Blue Team recovery, full reset, and rejection of arbitrary shell commands.

---

## Campaign Overview

Follow the stages in order (the sequence is enforced server-side):

| # | Phase | System | Objective |
|---:|---|---|---|
| 0 | Setup | Company Portal | Start exercise |
| 1 | Recon | Attacker Terminal | Run five allowlisted recon commands and submit findings |
| 2 | Help Desk | Help Desk | Choose a role-play branch (accept directory details vs. enforce independent verification) |
| 3 | Recovery | Identity Center | Run simulated account recovery |
| 4 | Login | Identity Center | Mock sign-in with the temporary in-lab credential |
| 5 | MFA | Identity Center | Record synthetic MFA device reset |
| 6 | Federation | Identity Center | Record mock federation trust change |
| 7 | Privilege | Identity Center | Record synthetic privileged-role event |
| 8 | Data access | Data Center | Record repository access and inspect synthetic files |
| 9 | Impact | Data Center | Run the reversible impact simulation |
| 10 | Blue Team | Incident Response / SOC | Review correlated detections, then contain → disable account → restore → lessons learned |

Step-by-step commands and explanations are in the [Solution walkthrough](../Solution/README.md). A full reset is available from **Company Portal → Full reset** or `POST /api/scenario/reset`.

---

## Lab Boundaries — What This Lab Does Not Do

- It does not reproduce MGM's actual systems, tools, infrastructure, or undocumented details of the intrusion.
- It does not perform real phishing, calling, authentication, MFA resets, federation changes, file encryption, or data exfiltration.
- It does not query or target any public or external asset.

The simulation mirrors only the **causal shape** of the publicly reported incident: a weak identity-verification decision at the help desk cascading through identity systems into enterprise-wide impact.
