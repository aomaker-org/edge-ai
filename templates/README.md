# Repository Templating Architecture & Standards

This document establishes the architecture, standards, and conventions for repository templating across `fekerr-dev`, `aomaker-org`, and clouds-labs ecosystems.

---

## 1. Core Philosophy: The Living Agentic Repository

Every repository operates not only as a code store, but as an agent-interoperable workspace with:
1. **Explicit Boundary Isolation:** Deterministic split between code, configs, local caches, and raw hoard artifacts.
2. **Context Parity:** Clean handover documents (`AI.md`, `AGENTS.md`, `README.md`) readable by local models (e.g. Qwen 2.5 Coder on Ollama), terminal agents (`agy`), and cloud LLMs.
3. **Reproducible Virtual Environments:** Native support for modern dependency managers (`uv` for Python, `cargo` for Rust, PS7 modules on Windows).
4. **Telemetry & Auditability:** Built-in hooks for session traces, file manifests, and structured JSON telemetry.

---

## 2. Standard Repository Archetypes

### A. Python / Systems Tooling Archetype (`template-python-uv`)
Designed for high-performance scripting, data processing, and telemetry collectors:
* **`pyproject.toml`**: Single source of truth using `uv` packaging.
* **`config_env`**: Environment initialization and variable declarations.
* **`Makefile`**: Standard entry targets (`make test`, `make lint`, `make run`, `make clean`).
* **`AGENTS.md`**: Behavioral constraints, tool schemas, and model directives.
* **Directory Structure**:
  ```
  repo-root/
  ├── src/<package_name>/
  ├── tests/
  ├── docs/
  ├── config_env
  ├── Makefile
  ├── pyproject.toml
  ├── AGENTS.md
  └── README.md
  ```

### B. MCP Server Archetype (`template-mcp-server`)
Designed for standalone Model Context Protocol servers communicating over stdio or HTTP SSE with agent hosts:
* **Tool Contract:** Pure JSON-schema tool definitions under `schema/` or inline decorators.
* **Cross-Boundary Execution:** Explicit permission boundaries and timeouts.
* **Audit & Logging:** Writes structured operational logs to shared agent bus or IPC (`/ipc/agent_bus.db`).
* **Directory Structure**:
  ```
  mcp-server/
  ├── server.py (or src/server/)
  ├── tools/
  ├── schema/
  ├── tests/
  ├── config_env
  ├── AGENTS.md
  └── README.md
  ```

### C. Data / Hoard / Transfer Archetype (`template-hoard-xfer`)
Designed for dataset synchronization, drive manifest collection, and rate-limited cloud sync (e.g., `aom-xfer`):
* **Manifests Directory (`manifests/`):** Versioned, snapshot-based JSON inventory of drive files.
* **Catalog Database (`metadata/xfer_catalog.db`):** SQLite index mapping SHA-256, byte sizes, physical drive ID, and sync state.
* **Rate-Limiting / Pacing Controls:** Mandatory defaults for casual network operation (`--bwlimit`, `--tpslimit`, `--transfers=1`).
* **No-Git Storage Boundary:** Large binaries, VHDX, archives, and ISOs are excluded via `.gitignore` and redirected to designated download targets.

---

## 3. Filesystem-Level Best Practices for Drive Manifests & Archiving

When cataloging drives and constructing synthetic file systems:

1. **Content-Addressable Storage (CAS) Verification:**
   * Files should be indexed by canonical metadata first: `device_id`, `mount_point`, `rel_path`, `size_bytes`, `mtime_utc`.
   * Cryptographic verification (SHA-256 or MD5) performed on demand or staged via casual I/O loops to avoid storage starvation.
2. **Deterministic Partition Identifiers:**
   * Use hardware serial numbers and GPT UUIDs rather than transient Windows drive letters or Linux `/dev/sdX` mountings.
3. **Hierarchical Snapshot Trees:**
   * Manifests stored as `manifests/{hostname}_{drive_serial}_{date_slug}.json`.
   * Daily diff logs recording new, modified, or deleted blobs.
4. **Safety & Zero Disruption:**
   * Never execute deep traversals without depth limits, exclusion filters (skip `AppData/Local/Temp`, `$RECYCLE.BIN`, `pagefile.sys`, `/proc`, `/sys`), and thread throttle.
