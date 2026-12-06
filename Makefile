# Convenience targets. Linux/macOS: `make install`, Windows: `make install`
# (Git Bash) or run `python scripts/bootstrap.py` directly.

PYTHON := python
VENV_PY := $(shell $(PYTHON) -c "import sys;from pathlib import Path;v=Path('.venv');print(v/'Scripts'/'python.exe' if sys.platform=='win32' else v/'bin'/'python')")
JUPYTER := $(shell $(PYTHON) -c "import sys;from pathlib import Path;v=Path('.venv');print(v/'Scripts'/'jupyter.exe' if sys.platform=='win32' else v/'bin'/'jupyter')")

.PHONY: help install run check test lint format reports notebooks clean

help:
	@echo "install    create .venv and install dependencies"
	@echo "run        open JupyterLab in notebooks/"
	@echo "check      verify packages, src package and the database"
	@echo "test       run pytest"
	@echo "lint       ruff + black in check mode"
	@echo "format     ruff --fix + black"
	@echo "reports    rebuild reports/ (dashboard + figures)"
	@echo "notebooks  execute every notebook in place and save outputs"

install:
	$(PYTHON) scripts/bootstrap.py --no-launch

run:
	$(JUPYTER) lab notebooks

check:
	$(VENV_PY) scripts/check_environment.py

test:
	$(VENV_PY) -m pytest

lint:
	$(VENV_PY) -m ruff check .
	$(VENV_PY) -m black --check .

format:
	$(VENV_PY) -m ruff check --fix .
	$(VENV_PY) -m black .

reports:
	$(VENV_PY) scripts/build_reports.py

notebooks:
	$(VENV_PY) scripts/execute_notebooks.py

clean:
	$(VENV_PY) -c "import shutil,pathlib;[shutil.rmtree(p, ignore_errors=True) for p in map(pathlib.Path, ['.pytest_cache','.ruff_cache','reports/figures'])]"
