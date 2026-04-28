import os
import sys
import subprocess

def run(cmd):
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"\nCommand failed: {cmd}")
        sys.exit(1)

def main():
    print()
    print("==================================")
    print("  Setting up Portfolio Environment")
    print("==================================")
    print()

    # Check Python version
    if sys.version_info < (3, 8):
        print("Python 3.8+ required.")
        print(f"Your version: {sys.version}")
        sys.exit(1)

    print(f"✅  Python: {sys.version.split()[0]}")

    # Paths
    base = os.path.dirname(os.path.abspath(__file__))
    venv = os.path.join(base, ".venv")

    if sys.platform == "win32":
        python  = os.path.join(venv, "Scripts", "python.exe")
        jupyter = os.path.join(venv, "Scripts", "jupyter.exe")
    else:
        python  = os.path.join(venv, "bin", "python")
        jupyter = os.path.join(venv, "bin", "jupyter")

    # Create venv
    print("→  Creating virtual environment...")
    run(f"{sys.executable} -m venv {venv}")

    # Install dependencies
    print("→  Installing dependencies...")
    run(f"{python} -m pip install --upgrade pip -q")
    run(f"{python} -m pip install -r requirements.txt -q")

    # Check environment
    print()
    print("→  Checking environment...")
    run(f"{python} scripts/check_environment.py")

    # Launch Jupyter
    print()
    print("→  Starting Jupyter Notebook...")
    os.chdir(base)
    os.execv(jupyter, [jupyter, "notebook", "notebooks/"])

if __name__ == "__main__":
    main()
