# Python UV Starter Template (`template-python-uv`)

A reproducible starting template for Python-based toolsets and automation within the clouds-labs / fekerr fleet.

## Included Files

* `pyproject.toml`: Modern packaging with `hatchling` or `flit`, pinned Python version (>=3.11).
* `config_env`: Shell configuration defining paths, virtual environment activation, and environment variables.
* `Makefile`: Standard developer ergonomics.
* `AGENTS.md`: Agent directives and safe operational bounds.
* `src/main.py`: Entrypoint skeleton with argument parsing and structured logging.
* `tests/test_main.py`: Unit test starter with pytest.

## Usage

```bash
# Initialize using uv
uv venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
uv pip install -e ".[dev]"
pytest
```
