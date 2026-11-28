# Timeline Intelligence Workbench

Local-first Python application that transforms unstructured text into publication-ready, timeline-based visualizations, structured models, and pattern intelligence (lifespan overlap, family dynamics, and prime-age alignment).

---

## Architecture Overview

```
Layer 1: Extraction  --->  Layer 2: Review (Terminal)  --->  Layer 3: Timeline Engine  --->  Layer 4: Render & Overlays
(Regex / Rule-based        ([Y] Accept, [E] Edit,            (Structured Models:             (History-Book SVG, HTML,
 or Local Ollama LLM)       [A] Add, [P] Prime Analysis)      TimelineItem, Events, Rels)     Prime Age, Family Analytics)
```

- **Local-First & Offline**: 100% operational using Python's standard library. Zero external mandatory runtime dependencies.
- **LLM-Assisted, Not Dependent**: Deterministic rule extractor works immediately out-of-the-box. Local LLM (Ollama / `llama.cpp` / OpenAI compatible endpoints) acts as an optional plug-in.
- **Human-In-The-Loop**: User inspects, edits, adds, or re-extracts entities in the terminal review loop before rendering.
- **Generic Data Model**: Canonical `TimelineItem`, `EventMarker`, and `Relationship` entities exported/imported via JSON.
- **High-Quality History-Book Aesthetic**: Clean, responsive vector SVG and interactive HTML output with warm parchment background, grid lines, ongoing arrowheads, and category palette.
- **Knowledge Discovery Overlays**: Plug-in architecture featuring `FamilyAgeOverlay` and `PrimeAgeOverlay` (computes simultaneous prime ages, peak alignments, and pairwise overlaps).

---

## Directory Structure

```
timeline_workbench/
├── README.md
├── timeline_workbench/
│   ├── __init__.py
│   ├── cli.py                     # Interactive terminal review workflow & CLI
│   ├── core/                      # Layer 3: Timeline Engine & Data Models
│   │   ├── __init__.py
│   │   └── models.py              # TimelineItem, EventMarker, Relationship, Timeline
│   ├── extractors/                # Layer 1: Replaceable Extraction Providers
│   │   ├── __init__.py
│   │   └── regex_extractor.py     # Deterministic Regex & Local LLM (Ollama) extractors
│   ├── renderers/                 # Layer 4: Visualization System
│   │   ├── __init__.py
│   │   └── svg_renderer.py        # Publication-grade SVG and HTML renderers
│   └── overlays/                  # Layer 4: Knowledge Discovery Plugins
│       ├── __init__.py
│       └── prime_age.py           # PrimeAgeOverlay & FamilyAgeOverlay
├── samples/
│   ├── family_history.json        # Canonical 3-generation family dataset
│   ├── apollo_space_program.txt   # Historical NASA aerospace timeline
│   └── operating_systems.txt      # Computing platform lifespans
├── tests/
│   └── test_workbench.py          # Pure standard library unittest suite
└── output/                        # Generated SVG, HTML, and JSON exports
```

---

## Quickstart & Usage

### 1. Interactive Terminal Review (Human-in-the-Loop)
Paste unstructured text directly or run in interactive mode:
```powershell
python -m timeline_workbench.cli
```

### 2. Built-in Demonstration Run
```powershell
python -m timeline_workbench.cli --demo
```
During the review prompt:
- Press `Enter` or `Y` to accept and generate `output/timeline.svg`, `output/timeline.html`, and `output/timeline.json`.
- Press `P` to run the Prime-Age Intelligence & Family Overlap analyzer.
- Press `A` or `E` to manually add or edit items.

### 3. Non-Interactive Batch Export
Extract and render from a raw text file or JSON:
```powershell
python -m timeline_workbench.cli --file samples/apollo_space_program.txt --non-interactive --output apollo_demo
```

### 4. Running With Local LLM (Ollama)
If Ollama is running locally with e.g. `llama3` or `qwen2.5`:
```powershell
python -m timeline_workbench.cli --file notes.txt --llm
```

---

## Prime-Age Intelligence

The `PrimeAgeOverlay` evaluates:
$$\text{age} = \text{target\_date} - \text{birth\_date}, \quad \text{is\_prime}(\text{age})$$

For the canonical family dataset:
- On `2025-06-05`:
  - **Son**: Age 11 (Prime)
  - **Wife**: Age 53 (Prime)
  - **Fred**: Age 61 (Prime)
  - Simultaneous Prime Count: **3**

---

## Verification & Tests

Run the test suite:
```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```
All 8 test suites pass with 100% standard library compliance.
