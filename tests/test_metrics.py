import numpy as np
import pytest

from src.metrics import (
    bootstrap_ci,
    cliffs_delta,
    compare_groups,
    group_summary,
    mann_whitney_p,
    summarize_group,
    user_pairs,
    wilcoxon_p,
)


def test_group_summary_covers_two_groups_and_phases(connection):
    summary = group_summary(connection)
    assert set(summary["grp"]) == {"test", "control"}
    assert set(summary["phase"]) == {"before", "after"}
    assert len(summary) == 4


def test_only_users_with_both_phases_are_paired(connection):
    pairs = user_pairs(connection)
    assert pairs["before_hours"].notna().all()
    assert pairs["after_hours"].notna().all()
    assert pairs.groupby("grp").size().to_dict() == {"control": 15, "test": 7}


def test_improvement_is_before_minus_after(connection):
    pairs = user_pairs(connection)
    expected = pairs["before_hours"] - pairs["after_hours"]
    assert np.allclose(pairs["improvement_hours"], expected)


def test_group_medians_match_the_fixture(connection):
    summary = summarize_group(user_pairs(connection)).set_index("grp")
    assert summary.loc["test", "median_improvement"] == pytest.approx(58.23, abs=0.01)
    assert summary.loc["control", "median_improvement"] == pytest.approx(5.16, abs=0.01)


def test_between_group_comparison_is_stable(connection):
    comparison = compare_groups(user_pairs(connection))
    assert comparison["median_difference"] == pytest.approx(53.07, abs=0.01)
    assert comparison["mann_whitney_p"] == pytest.approx(0.267, abs=0.001)
    assert -1 <= comparison["cliffs_delta"] <= 1


def test_bootstrap_ci_brackets_the_point_estimate():
    values = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
    low, high = bootstrap_ci(values, rounds=2000)
    assert low < np.median(values) < high


def test_bootstrap_is_reproducible():
    values = np.array([10.0, 20.0, 30.0, 40.0, 50.0])
    assert bootstrap_ci(values, rounds=500) == bootstrap_ci(values, rounds=500)


def test_bootstrap_needs_at_least_two_points():
    low, high = bootstrap_ci([1.0])
    assert np.isnan(low) and np.isnan(high)


def test_cliffs_delta_extremes():
    assert cliffs_delta([5, 6, 7], [1, 2, 3]) == 1.0
    assert cliffs_delta([1, 2, 3], [5, 6, 7]) == -1.0
    assert cliffs_delta([1, 2, 3], [1, 2, 3]) == 0.0


def test_identical_samples_give_no_effect():
    sample = [1.0, 2.0, 3.0, 4.0]
    assert mann_whitney_p(sample, sample) == pytest.approx(1.0)


def test_wilcoxon_requires_enough_pairs():
    assert np.isnan(wilcoxon_p([1, 2, 3], [4, 5, 6]))
