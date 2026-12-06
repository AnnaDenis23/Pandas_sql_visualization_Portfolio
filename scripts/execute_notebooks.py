"""Execute every notebook in place so that outputs (tables, charts) are committed.

The notebook is executed with a kernelspec registered for the current interpreter,
so it works even when the default ``python3`` kernel is missing.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import NOTEBOOKS_DIR  # noqa: E402


def kernel_environment() -> dict[str, str]:
    spec_root = Path(tempfile.mkdtemp(prefix="portfolio-kernels-"))
    spec_dir = spec_root / "kernels" / "local-python"
    spec_dir.mkdir(parents=True)
    spec = {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Local Python",
        "language": "python",
    }
    (spec_dir / "kernel.json").write_text(json.dumps(spec), encoding="utf-8")
    return dict(os.environ, JUPYTER_PATH=str(spec_root))


def execute(path: Path, env: dict[str, str]) -> bool:
    command = [
        sys.executable,
        "-m",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        "--inplace",
        "--ExecutePreprocessor.kernel_name=local-python",
        "--ExecutePreprocessor.timeout=600",
        str(path),
    ]
    result = subprocess.run(command, env=env, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"FAILED  {path.relative_to(ROOT)}")
        print(result.stderr.strip()[-2000:])
        return False
    print(f"ok      {path.relative_to(ROOT)}")
    return True


def main() -> int:
    notebooks = sorted(NOTEBOOKS_DIR.rglob("*.ipynb"))
    if not notebooks:
        print("No notebooks found.")
        return 1

    env = kernel_environment()
    failed = [path for path in notebooks if not execute(path, env)]

    print()
    print(f"{len(notebooks) - len(failed)}/{len(notebooks)} notebooks executed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    raise SystemExit(main())
