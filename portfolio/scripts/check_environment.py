import sys

print("=" * 40)
print("Environment Check")
print("=" * 40)
print(f"Python version: {sys.version}")
print()

packages = {
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "plotly": "plotly",
    "sqlalchemy": "sqlalchemy",
    "jupyter": "jupyter_core",
    "ipykernel": "ipykernel",
}

all_ok = True
for display_name, import_name in packages.items():
    try:
        mod = __import__(import_name)
        version = getattr(mod, "__version__", "installed")
        print(f"  \u2705  {display_name:<15} {version}")
    except ImportError:
        print(f"  \u274c  {display_name:<15} NOT FOUND")
        all_ok = False

print()
if all_ok:
    print("\u2705  All packages installed correctly. Ready to go!")
    print("   Run: make run")
else:
    print("\u274c  Some packages are missing. Run: make install")
print("=" * 40)
