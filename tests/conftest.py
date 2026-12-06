import json
import os
import sys

import pytest

from src.config import DB_PATH
from src.db import open_connection


@pytest.fixture()
def connection():
    """A database connection with the shared views registered."""
    conn = open_connection()
    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture(scope="session")
def database():
    assert DB_PATH.exists(), f"missing fixture: {DB_PATH}"
    return DB_PATH


@pytest.fixture(scope="session")
def kernel_env(tmp_path_factory):
    """Register a kernelspec for the running interpreter.

    Makes notebook execution work on machines where only ipykernel is installed
    and the default ``python3`` kernel is not registered.
    """
    spec_dir = tmp_path_factory.mktemp("jupyter") / "kernels" / "local-python"
    spec_dir.mkdir(parents=True)
    spec = {
        "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
        "display_name": "Local Python",
        "language": "python",
    }
    (spec_dir / "kernel.json").write_text(json.dumps(spec), encoding="utf-8")

    env = dict(os.environ)
    env["JUPYTER_PATH"] = str(spec_dir.parents[1])
    return env
