# Case 01 — MGM Resorts Cyberattack (2023)

![MGM Attack Flow — September 2023](attack-flow.png)

> **Case status:** Available  
> **Real-world incident:** MGM Resorts International — September 2023  
> **Lab simulation:** MGX Cyber Range — Case MGX-IR-001 (fictional, local-only)  
> **Author:** Isv0x1  
> **Published article:** [Medium — Cyber Incident Files #001: MGM Resorts Cyberattack (2023)](https://medium.com/@isv0x1/cyber-incident-files-001-mgm-resorts-cyberattack-2023-from-help-desk-social-engineering-to-da5fcc0f0234)

[← Back to the Case Directory](../README.md)

---

## Case Overview

In **September 2023**, MGM Resorts International — a global hospitality and entertainment company — suffered a major cyberattack that disrupted operations across its properties for days.

According to public reporting summarized in the case report, attackers associated with **Scattered Spider / UNC3944** gained initial access through **social engineering of the IT help desk**, not through a software exploit. The attackers reportedly gathered employee details from public sources such as LinkedIn, impersonated an employee over the phone, and convinced support staff to perform an account action. That single identity-verification failure reportedly cascaded into password and MFA resets and broader access to identity and cloud infrastructure. A ransomware operation linked to **ALPHV (BlackCat)** was associated with the extortion and encryption activity.

MGM took parts of its own infrastructure offline to contain the incident. Public reporting described disruption to hotel reservations, digital room keys, payment and point-of-sale systems, and casino floor systems, as well as exposure of customer personal data.

### Attack Flow (as summarized in the case materials)

The `attack-flow.png` diagram above outlines the publicly reported chain:

1. **Intelligence gathering** — collect information about MGM and its employees from public sources.
2. **Target selection** — identify employees with high privilege in Okta's systems via LinkedIn.
3. **Vishing (voice phishing)** — contact the IT help desk, impersonate a privileged victim, and persuade support to reset the victim's MFA.
4. **Identity escalation** — compromise an Okta super administrator and then further administrators (domain admins, Okta sync-server admins, Azure global administrator).
5. **Data exfiltration** — access and exfiltrate sensitive data from the network.
6. **Operational impact** — encrypt ESXi servers and disrupt the virtual machines and services running on them.

> **Note:** Real-world details above are drawn from public reporting and the case's original report (`Case-Report.docx`). They describe the *real incident*; the lab in this folder is a fictional simulation inspired by that chain and is not a replica of MGM's systems.

---

## What's in This Case

| Path | Contents |
|---|---|
| [Case-Report.docx](./Case-Report.docx) | **Original Word report**, preserved unmodified: lab overview, engineering review, stage-by-stage walkthrough, embedded screenshots, and the real-incident vs. simulation comparison. |
| [Lab/](./Lab/) | Lab instructions and simulation materials: the `MGX-Cyber-Range` source tree, scenario brief, operator guide, tests, Docker configuration, and the original lab archive. |
| [Solution/](./Solution/README.md) | Technical walkthrough of the simulated attack chain, Blue Team response, engineering review findings, and lessons learned. |
| [Evidence/](./Evidence/README.md) | Screenshots and supporting evidence extracted from the original report. |

---

## Lab Simulation — MGX Cyber Range

The lab for this case is **MGX Cyber Range (Case MGX-IR-001: Identity compromise & enterprise disruption)** — a self-contained **FastAPI + Jinja** web application that simulates the reported attack chain inside a fictional company, **MGX Corporation**.

**It is entirely fictional and local-only.** Every host, domain (`mgx.test`), employee, credential, ticket, file, and event is synthetic. The "attacker terminal" is an allowlisted command simulator backed by a lookup table — never a real shell. Nothing in the lab contacts MGM, Okta, or any external service.

### Simulated campaign (Red Team → Blue Team)

1. **Reconnaissance** — run allowlisted commands against a fictional corporate footprint and submit the milestone.
2. **Help Desk role-play** — choose between accepting directory details as identity proof or enforcing independent verification.
3. **Account recovery** — simulate a help-desk-assisted recovery.
4. **Mock sign-in** — authenticate to the local mock IdP with the temporary in-lab credential.
5. **MFA reset event** — record a synthetic authenticator reset.
6. **Federation trust change** — record a mock SSO/federation configuration change.
7. **Privileged role** — record a synthetic privilege-escalation event.
8. **Data access** — inspect the synthetic file repository.
9. **Reversible impact simulation** — apply a harmless training marker to three synthetic files (originals are backed up locally).
10. **Blue Team response** — investigate the correlated event timeline, then **contain → disable account → restore files → lessons learned**.

All stages are gated **server-side** by an ordered state machine. A disabled button in the UI is not the security boundary.

### Lab quick start

```bash
cd Case-01-MGM-Resorts-Cyberattack-2023/Lab/MGX-Cyber-Range
docker compose up --build
```

Then open <http://127.0.0.1:8080>. The container binds to localhost only, runs as an unprivileged user with a read-only root filesystem, drops all Linux capabilities, and uses an internal Docker network.

See [Lab/README.md](./Lab/README.md) for full instructions and [Solution/README.md](./Solution/README.md) for the walkthrough.

---

## Real Incident vs. Simulated Lab

| Aspect | MGX Cyber Range (fictional lab) | Real MGM Resorts incident, Sept. 2023 (public reporting) |
|---|---|---|
| **Threat actor** | A trainee playing "the attacker" | Initial access associated with Scattered Spider / UNC3944; ransomware operation with ALPHV (BlackCat) |
| **Reconnaissance** | Allowlisted commands against fictional hosts | Public-source reconnaissance, including employee details from LinkedIn |
| **Initial access** | Role-play: a fictional help-desk agent accepts directory details as identity proof | Attackers reportedly impersonated an employee by phone; the help desk performed an account action (vishing + impersonation) |
| **Why it worked** | Lab "Branch A" treats directory information as sufficient verification | Directory information is not authentication; a weak identity-verification workflow, not a software vulnerability |
| **Escalation** | Mock recovery → mock login → synthetic MFA reset → mock federation change → synthetic privileged role | Help-desk-assisted reset reportedly cascaded into MFA reset and broader identity and cloud-infrastructure access |
| **Impact** | Reversible text marker on 3 fictional files, instantly undoable | Systems taken offline (reservations, digital room keys, payment/POS, casino floor); customer PII exposed per reporting |
| **Response** | 4-step Blue Team console: contain → disable account → restore → lessons learned | MGM publicly described taking systems offline to contain the incident and protect customer data |

---

## Key Takeaways

- **Identity is the perimeter.** Every stage after the help-desk decision follows from one weak identity-verification step — no firewall, EDR, or patch would have changed the outcome.
- **Password and MFA resets are security-sensitive operations**, not routine support tickets. Independent verification through a pre-registered channel is essential.
- **Server-side enforcement matters more than UI.** Backend state gating — not disabled buttons — is the real security boundary.
- **Correlate telemetry, don't just log it.** The lab's SOC rules (R-101, R-114, R-128) show how repeated help-desk attempts, post-bypass privilege escalation, and federation changes during a recovery session become one incident instead of disconnected events.

---

## References & Further Reading

- **Published article (Medium):** [Cyber Incident Files #001 — MGM Resorts Cyberattack (2023): From Help Desk Social Engineering to Enterprise-Wide Disruption](https://medium.com/@isv0x1/cyber-incident-files-001-mgm-resorts-cyberattack-2023-from-help-desk-social-engineering-to-da5fcc0f0234)
- **Original case report:** [Case-Report.docx](./Case-Report.docx) (this repository)
- **Lab source & docs:** [Lab/MGX-Cyber-Range/](./Lab/MGX-Cyber-Range/)
- **CISA / FBI advisory on Scattered Spider (AA23-320A):** <https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-320a>

---

[← Back to the Case Directory](../README.md)
