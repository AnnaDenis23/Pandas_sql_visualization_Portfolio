import numpy as np
import pandas as pd

from src.db import read_sql

EXPECTED_TABLES = {"checker", "pageviews", "deadlines", "test", "control", "datamart"}
EXPECTED_VIEWS = {"v_lab_deliveries", "v_user_phases"}


def test_database_fixture_is_present(database):
    assert database.stat().st_size > 0


def test_expected_tables_exist(connection):
    names = set(
        read_sql("SELECT name FROM sqlite_master WHERE type = 'table';", connection)["name"]
    )
    assert EXPECTED_TABLES <= names


def test_shared_views_are_registered(connection):
    names = set(
        read_sql("SELECT name FROM sqlite_temp_master WHERE type = 'view';", connection)["name"]
    )
    assert EXPECTED_VIEWS <= names


def test_project1_is_excluded_from_deliveries(connection):
    labs = read_sql("SELECT DISTINCT lab FROM v_lab_deliveries;", connection)["lab"]
    assert "project1" not in set(labs)


def test_delta_hours_is_commit_minus_deadline(connection):
    deliveries = read_sql(
        "SELECT lab, first_commit_ts, delta_hours FROM v_lab_deliveries;", connection
    )
    deadlines = read_sql("SELECT labs, deadlines FROM deadlines;", connection).set_index("labs")

    deadline_ts = pd.to_datetime(deadlines.loc[deliveries["lab"], "deadlines"].to_numpy(), unit="s")
    expected = (
        pd.to_datetime(deliveries["first_commit_ts"]) - deadline_ts
    ).dt.total_seconds() / 3600

    assert np.allclose(deliveries["delta_hours"], expected, atol=1e-6)


def test_phases_cover_both_groups(connection):
    phases = read_sql(
        "SELECT DISTINCT grp, phase FROM v_user_phases ORDER BY grp, phase;", connection
    )
    assert set(zip(phases["grp"], phases["phase"], strict=False)) == {
        ("control", "after"),
        ("control", "before"),
        ("test", "after"),
        ("test", "before"),
    }
