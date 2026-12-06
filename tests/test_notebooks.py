import json
import subprocess
import sys

import pytest

from src.config import NOTEBOOKS_DIR

NOTEBOOKS = sorted(NOTEBOOKS_DIR.rglob("*.ipynb"))
IDS = [path.parent.name + "/" + path.stem for path in NOTEBOOKS]


def test_notebooks_are_discovered():
    assert len(NOTEBOOKS) >= 16


@pytest.mark.parametrize("path", NOTEBOOKS, ids=IDS)
def test_notebook_starts_with_title_and_bootstrap(path):
    notebook = json.loads(path.read_text(encoding="utf-8"))
    first = notebook["cells"][0]
    assert first["cell_type"] == "markdown"
    assert "".join(first["source"]).startswith("# ")

    code = "\n".join(
        "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
    )
    assert "from src.db import" in code
    assert "sqlite3.connect(" not in code


@pytest.mark.slow
@pytest.mark.parametrize("path", NOTEBOOKS, ids=IDS)
def test_notebook_executes(path, tmp_path, kernel_env):
    command = [
        sys.executable,
        "-m",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        "--ExecutePreprocessor.kernel_name=local-python",
        "--ExecutePreprocessor.timeout=600",
        "--output-dir",
        str(tmp_path),
        str(path),
    ]
    result = subprocess.run(command, env=kernel_env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr[-4000:]
