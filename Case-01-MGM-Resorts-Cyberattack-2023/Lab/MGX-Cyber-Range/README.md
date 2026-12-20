# MGX Cyber Range — Case MGX-IR-001

**Build:** 1.3.1  
**Mode:** local-only fictional enterprise simulation  
**Purpose:** guided Red Team → Blue Team training inspired by the broad attack chain discussed in the MGM Resorts 2023 incident.

> This is not a replica of MGM's internal systems and does not connect to MGM, Okta, an external identity provider, real employee accounts, or public infrastructure. All people, domains, credentials, hosts, tickets, events, and files are synthetic.

## Start

```bash
docker compose up --build
```

Open <http://127.0.0.1:8080>.

The web service is bound to localhost, runs as an unprivileged container, has a read-only root filesystem, drops Linux capabilities, and uses an internal Docker network. The terminal is an allowlisted command simulator; it never invokes a host shell.

## The campaign — follow this order

1. **Initialize** — Company Portal → Start exercise.
2. **Reconnaissance** — Attacker Terminal. Collect the five required synthetic observations, then submit the Recon milestone.
3. **Help Desk role-play** — Help Desk. Review the fictional employee clues and choose a branching outcome. Independent verification blocks the attempt; accepting directory details unlocks the next stage.
4. **Account recovery** — Identity Center. Run the simulated recovery action.
5. **Mock sign-in** — Use the temporary fictional credential shown only after recovery. A successful local sign-in unlocks MFA.
6. **MFA reset event** — Record the synthetic authenticator reset.
7. **Federation trust event** — Record a mock trust-configuration change.
8. **Privileged role event** — Record a synthetic role-escalation event.
9. **Data access** — Open the synthetic repository and inspect the sample files.
10. **Impact simulation** — Apply reversible training markers to the sample files. Original contents are backed up locally.
11. **Blue Team** — Switch to Incident Response, investigate the event timeline, contain, disable the fictional account, restore files, and complete lessons learned.

The sidebar shows locked systems, but direct navigation and API requests are also checked server-side. A disabled button is not the security boundary; server-side state validation is.

## Full reset

Company Portal → **Full reset**. Confirm the warning.

A full reset:
- clears every campaign milestone and the current phase;
- removes the mock sign-in state and temporary credential issuance;
- removes impact markers and backup files;
- rewrites all synthetic seed files to their original contents;
- clears the event history.

Build 1.3 automatically performs a clean reset when it detects an older state schema, preventing stale progress from previous builds from carrying over.

## Useful endpoints

- `/health` — local simulator health
- `/api/state` — current exercise state
- `/api/events` — event timeline data
- `/api/report` — plain-text exercise report
- `/api/docs` — local API reference

## Validation

```bash
python -m pip install -r requirements.txt
pytest -q
python -m compileall -q app
```

The test suite covers stage gating, role-play branching, mock authentication, event sequencing, data access, reversible impact, Blue Team recovery, full reset, and rejection of arbitrary shell commands.
