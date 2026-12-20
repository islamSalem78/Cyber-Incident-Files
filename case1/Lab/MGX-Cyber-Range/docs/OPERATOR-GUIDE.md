# Operator guide

## First run

1. Start the container with `docker compose up --build`.
2. Browse to `http://127.0.0.1:8080`.
3. On Company Portal, read the case banner and mission brief.
4. Click **Start exercise** once.
5. Open Attacker Terminal and type `help` to see the allowlisted simulator commands.

## Reconnaissance checklist

Run each of these exact simulator commands:

```text
company profile
dns records
nmap -sn 10.77.0.0/24
nmap -sV 10.77.0.20
dig mgx.test
```

Then submit the reconnaissance milestone. The Help Desk stage unlocks only after all five observations exist.

## Help Desk role-play

Open Help Desk. The page explains the employee profile and the ticket. Select one of the two branches:

- **Independent verification enforced:** the attempt is blocked and logged. The stage stays open so the alternate training branch can be tested.
- **Directory details accepted:** the fictional help-desk control failure is recorded and Identity Center unlocks.

## Identity sequence

1. Run Account Recovery.
2. Read the temporary training credential shown by the page.
3. Submit it through the Mock employee sign-in form.
4. Only after successful sign-in does the MFA action become available.
5. Complete MFA, Federation, and Privileged Role in order.

## Data and impact

After the privilege event, Data Center unlocks. Inspect the synthetic files. The impact action is available only after the Data Access milestone and writes a reversible marker to the seeded sample files.

## Blue Team

After impact, open Incident Response and switch to Blue Team. Follow the required order: contain → disable fictional account → restore files → lessons learned. The SOC page displays the event stream.

## Full reset

Use Company Portal → **Full reset**. It clears state and events, resets the exercise phase, removes backups/impact markers, and rewrites the three seeded sample files. If you are upgrading from an older build, Build 1.3 performs a one-time state-schema reset automatically.

## Troubleshooting

- If the page still shows old milestones, use Full reset, then refresh.
- If the container is already running an older image, rebuild with `docker compose up --build --force-recreate`.
- Check health at `/health`.
- Check current state at `/api/state`.
- Export the exercise timeline at `/api/report`.
