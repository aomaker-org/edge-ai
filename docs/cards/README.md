# Path: docs/cards/README.md
# Cards Subsystem: ASCII, Telemetry, and LaTeX Generation

## Overview
The **Cards Subsystem** provides a standardized data modeling, parsing, and
rendering pipeline for operational cards across clouds-labs and fekerr-dev.
It supports:
1. **ASCII / Text Bordered Cards**: Structured 45x20 text boxes for terminal
   monitoring, task inboxes, and issue logs.
2. **Catalog & Template Registry**: Defined schemas stored in
   `card_catalog.json` with confidence-based heuristics.
3. **LaTeX / tcolorbox Presentation Sheets**: Automated generation of
   publication-grade system status sheets (`telemetry_cards_latest.tex`).

---

## Directory Contents
- [README.md](file:///C:/Users/feker/src/fekerr-dev/docs/cards/README.md):
  This architecture document and index.
- [cards_latex.py](file:///C:/Users/feker/src/fekerr-dev/docs/cards/cards_latex.py):
  CLI and parser converting Markdown/ASCII blocks to LaTeX `tcolorbox` cards.
- [telemetry_cards_latest.tex](file:///C:/Users/feker/src/fekerr-dev/docs/cards/telemetry_cards_latest.tex):
  Compiled LaTeX snapshot cards for fleet nodes (`core12`, `core11`, and `oci-gateway`).
- [card_catalog.json](file:///C:/Users/feker/src/fekerr-dev/docs/cards/card_catalog.json):
  Catalog specifications and registered templates:
  - `TPL-BOX-45X20-V1`: Standard 45x20 Bordered Box (Unicode line art).
  - `TPL-TASK-SUMMARY-V1`: Task Bus Summary Card.
  - `TPL-TELEMETRY-NODE-V1`: Node Hardware & Mesh Metric Card.

---

## Card Templates & Schemas

### 1. `TPL-BOX-45X20-V1` (Standard 45x20 Bordered Box)
```text
+-------------------------------------------+
| [Header Title / Node ID]                  |
| Metric 1: Value [TAG1] [TAG2]             |
| Metric 2: Value                           |
| ...                                       |
| Status: Nominal                           |
+-------------------------------------------+
```
- **Target Width**: 45 columns
- **Target Height**: 16-20 rows
- **Domains**: Telemetry, System Status, Task Inbox, Issues, Audit

### 2. `TPL-TASK-SUMMARY-V1` (Task Bus Card)
- **Keys**: `task_id`, `title`, `assigned_node`, `status`, `priority`
- **Use Case**: Cross-boundary agent messaging and inbox coordination.

### 3. `TPL-TELEMETRY-NODE-V1` (Node Telemetry Card)
- **Keys**: `node`, `cpu_util`, `thermal_c`, `storage_free`, `mesh_ip`, `status`
- **Use Case**: Fleet snapshot monitoring across local workstations and cloud relays.

---

## LaTeX Generation Pipeline

To generate a presentation sheet from text or markdown card input:
```powershell
python ./docs/cards/cards_latex.py ./input_cards.txt -o ./output.tex --title "Fleet Telemetry & Status"
```

The script parses blocks bounded by `+---+` or `|---+`, extracts keys,
subtitles, and status tags (e.g. `[CHILLED]`, `[NOMINAL]`), and outputs a
vector-rendered `tcbraster` layout.
