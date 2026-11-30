COPILOT Backlog and TODO

Created: 2026-08-25
Status: **ON 7-DAY HOLD** (Effective: 2026-11-27 to 2026-12-04 per maintainer directive)

> [!WARNING]
> All tasks, scans, and integrations involving Copilot are frozen until 2026-12-04. Do not execute or trigger Copilot ingestion or config modifications during this window.

Purpose: central copilot-focused backlog for tasks, ingestion, and local config housekeeping.

- Ingest repository Copilot/AI docs: AI.md, .github/copilot-instructions.md, AGENTS.md (if added), user.md/USER.md, docs/*, learning/*; produce an ingestion report.
- Add repo-level Copilot config checklist: identify .copilot settings, copilot-*.yml, devcontainer, and workflows referencing Copilot.
- Create a private "copilot" repo plan and a local core12/ folder mapping for machine-specific Copilot artifacts (per-user). (User suggested — saved to memory.)
- Scan local user Copilot settings (C:\Users\feker\.copilot\settings.json) and note unknown keys (e.g., "session") in the ingestion report.
- Decide whether to keep or remove unrecognized keys; record rationale in the backlog.

Next action: run an automated ingestion report and link findings here. (Assign to @fekerr)
- Latest ingestion report: logs/ingestion_reports/ingestion_report_260825_0734_001.md (tag: 260825_0734_001, branch: feature/win11-native-build-config)

Note: AGY quota exhausted — `make agy-sync` deferred until quota is restored.