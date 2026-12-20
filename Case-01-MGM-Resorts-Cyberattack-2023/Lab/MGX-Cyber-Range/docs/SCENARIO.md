# Case MGX-IR-001 — Scenario brief

## Situation

MGX Corporation is a fictional hospitality and financial-services enterprise. A fictional Finance employee, Alice Morgan, reports losing access to her authenticator. The training objective is to understand how a help-desk identity-verification failure can become an identity compromise and then create downstream enterprise risk.

This scenario borrows the high-level narrative theme of help-desk social engineering followed by identity-system abuse. It does not claim to reproduce the actual MGM intrusion chain, tools, infrastructure, or undocumented details.

## Red Team objectives

| Order | System | Objective | Evidence created |
|---:|---|---|---|
| 1 | Attacker Terminal | Reconnaissance | Synthetic company, DNS, host and service observations |
| 2 | Help Desk | Role-play | Blocked or accepted fictional support request |
| 3 | Identity Center | Account recovery | Recovery event and fictional temporary credential |
| 4 | Mock sign-in | Authentication | Successful local training sign-in event |
| 5 | Identity Center | MFA | Synthetic authenticator-reset event |
| 6 | Identity Center | Federation | Mock trust-change event |
| 7 | Identity Center | Privilege | Synthetic privileged-role event |
| 8 | Data Center | Data access | Repository-access event and synthetic file preview |
| 9 | Data Center | Impact | Reversible marker on seeded sample files |

## Blue Team objectives

1. Review SOC event timeline and establish the sequence.
2. Contain the incident by marking simulated sessions revoked.
3. Disable the fictional compromised identity.
4. Restore the original synthetic repository from local backups.
5. Complete the post-incident review.

## Learning outcomes

- Understand why directory information is not proof of identity.
- Identify the value of independent callback and approval verification.
- Follow the relationship between help-desk recovery, identity sessions, MFA, federation, privilege, and data access.
- Correlate simulator events in a basic incident timeline.
- Practice containment and recovery sequencing.
