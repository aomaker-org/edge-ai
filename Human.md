# Human Maintainer Guidelines & System Context (`Human.md`)

> **Notice to All Maintainers & AI Agents:** This document defines the human maintainer profile, dual-environment workspace layout (Windows host vs. WSL2 Ubuntu), GitHub repository visibility settings for Google Jules (`jules.google.com`), and operational guidelines for human-agent collaboration.

---

## 👤 1. Maintainer Profile & Environment Mapping

- **Maintainer Handle:** `fekerr`
- **Primary Org / Repositories:**
  - GitHub: `fekerr/fekerr-dev`
  - GitHub Org: `aomaker-org/edge-ai`
- **Integrations:**
  - **Google Jules Agent:** Enabled via `jules.google.com` (requires repository visibility / access for agent indexing and PR workflows).
  - **Antigravity CLI (`agy`):** Active in Windows PS7 and WSL Ubuntu.
  - **GitHub Copilot:** Active in VS Code / GitHub Web.

### Multi-OS Workspace Mapping

| Surface / OS | Local Path | Purpose |
| :--- | :--- | :--- |
| **Windows Host** | `C:\Users\feker\src\fekerr-dev` | Native Windows builds, PowerShell 7, Win11 toolchain, AGY CLI |
| **WSL2 (Ubuntu 26 LTS)** | `/home/fekerr/src/fekerr-dev` (or `/home/fekerr/src/edge-ai`) | Native Linux GNU builds, C++ engine validation, bash runners |

---

## 🤖 2. Multi-Agent Interop Matrix (`Jules` + `Copilot` + `AGY`)

| Agent System | Interface / Access | Configuration Document | Governance Rule |
| :--- | :--- | :--- | :--- |
| **Google Jules** | [jules.google.com](https://jules.google.com) | [.jules/config.yaml](file:///C:/Users/feker/src/fekerr-dev/.jules/config.yaml) | Reads `Human.md` & `AI.md`; appends task progress to `TODO.md` |
| **GitHub Copilot** | VS Code & GitHub Web | [.github/copilot-instructions.md](file:///C:/Users/feker/src/fekerr-dev/.github/copilot-instructions.md) | Inline coding & pull request suggestions |
| **AGY Assistant** | `agy` CLI (Admin PS7 / Bash) | [AI.md](file:///C:/Users/feker/src/fekerr-dev/AI.md) & [settings.json](file:///C:/Users/feker/.gemini/antigravity-cli/settings.json) | Local execution, build/test validation, `make agy-sync` |

---

## 🔐 3. Security & Permission Guardrails

1. **Elevated Privilege Caution (Admin PS7):**
   - Running `agy` inside an elevated Administrator PowerShell session grants full administrative permissions to executed tools and scripts.
   - Restrict broad unsandboxed permissions in `settings.json` (e.g. remove generic `"unsandboxed(pwsh)"` rules) and avoid trusting system folders like `C:\Windows\System32`.
2. **Repository Visibility for Google Jules:**
   - Jules agent integration (`jules.google.com`) requires explicit repository authorization or public/organization access to scan, suggest, and open pull requests against `fekerr/fekerr-dev` and `aomaker-org/edge-ai`.
3. **Append-Only Ledger Policy:**
   - AI agents are restricted to append-only edits in `TODO.md` and telemetry streams (`agy/prompts.jsonl`).
   - Human maintainers hold exclusive authority to prune, re-organize, or purge historical tasks.

---

## 📜 4. Revision History

- **2026-08-02:** Initialized `Human.md` detailing maintainer profile (`fekerr`), dual-environment mapping (Windows `C:\Users\feker\src\fekerr-dev` vs. WSL Ubuntu 26), Google Jules integration (`jules.google.com`), and security guardrails.
