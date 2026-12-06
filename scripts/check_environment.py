"""Check that every package the notebooks import is available."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PACKAGES = {
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "plotly": "plotly",
    "sqlalchemy": "sqlalchemy",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
    "jupyter": "jupyter_core",
    "ipykernel": "ipykernel",
}


def check_packages() -> bool:
    all_ok = True
    for display_name, import_name in PACKAGES.items():
        try:
            module = __import__(import_name)
            version = getattr(module, "__version__", "installed")
            print(f"  \u2705  {display_name:<15} {version}")
        except ImportError:
            print(f"  \u274c  {display_name:<15} NOT FOUND")
            all_ok = False
    return all_ok


def check_project_modules() -> bool:
    try:
        from src.config import DATA_DIR, DB_PATH

        print(f"  \u2705  src.config       data: {DATA_DIR.name}/{DB_PATH.name}")
        return DB_PATH.exists()
    except ImportError as error:
        print(f"  \u274c  src package      {error}")
        return False


def check_data() -> bool:
    from src.config import DB_PATH

    if not DB_PATH.exists():
        print(f"  \u274c  database         missing: {DB_PATH}")
        return False

    import sqlite3

    try:
        with sqlite3.connect(DB_PATH) as connection:
            tables = connection.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table'"
            ).fetchone()[0]
    except sqlite3.DatabaseError as error:
        print(f"  \u274c  database         unreadable: {error}")
        return False

    print(f"  \u2705  database         {tables} tables")
    return True


def main() -> int:
    print("=" * 40)
    print("Environment Check")
    print("=" * 40)
    print(f"Python version: {sys.version.split()[0]}")
    print()

    packages_ok = check_packages()
    modules_ok = check_project_modules()
    data_ok = check_data()

    print()
    if packages_ok and modules_ok and data_ok:
        print("\u2705  Everything is ready. Run: make run")
        return 0

    print("\u274c  Something is missing. Run: make install")
    print("=" * 40)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
