"""One-command setup: virtual environment, dependencies, environment check, Jupyter.

Usage:
    python scripts/bootstrap.py                 # install everything and open JupyterLab
    python scripts/bootstrap.py --no-launch     # only prepare the environment
    python scripts/bootstrap.py --reinstall     # recreate the virtual environment
"""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
MIN_PYTHON = (3, 10)


def venv_bin(name: str) -> Path:
    """Path to a console script inside the virtual environment."""
    if sys.platform == "win32":
        return VENV / "Scripts" / f"{name}.exe"
    return VENV / "bin" / name


def run(cmd: list[str | Path]) -> None:
    printable = " ".join(str(part) for part in cmd)
    print(f"  $ {printable}")
    subprocess.run([str(part) for part in cmd], cwd=ROOT, check=True)


def create_venv(reinstall: bool) -> None:
    if reinstall and VENV.exists():
        import shutil

        print("->  Removing the existing virtual environment...")
        shutil.rmtree(VENV)

    if VENV.exists():
        print("->  Virtual environment already exists, reusing it.")
        return

    print("->  Creating virtual environment...")
    run([sys.executable, "-m", "venv", VENV])


def install_dependencies() -> None:
    print("->  Installing dependencies...")
    python = venv_bin("python")
    run([python, "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
    run([python, "-m", "pip", "install", "-r", ROOT / "requirements.txt", "--quiet"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Prepare the analysis environment.")
    parser.add_argument(
        "--no-launch",
        action="store_true",
        help="do not open JupyterLab after the setup",
    )
    parser.add_argument(
        "--reinstall",
        action="store_true",
        help="recreate the virtual environment from scratch",
    )
    args = parser.parse_args()

    print()
    print("=" * 44)
    print("  Pandas / SQL / Visualization portfolio")
    print("=" * 44)

    if sys.version_info < MIN_PYTHON:
        print(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+ is required.")
        print(f"Your version: {sys.version.split()[0]}")
        return 1

    print(f"\u2705  Python: {sys.version.split()[0]}")

    create_venv(args.reinstall)
    install_dependencies()

    print()
    print("->  Checking the environment...")
    run([venv_bin("python"), ROOT / "scripts" / "check_environment.py"])

    if args.no_launch:
        print("\nDone. Activate the environment and run JupyterLab when ready.")
        return 0

    print()
    print("->  Starting JupyterLab...")
    return subprocess.run(
        [str(venv_bin("jupyter")), "lab", str(ROOT / "notebooks")], cwd=ROOT
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
