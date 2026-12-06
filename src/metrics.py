"""Metric definitions and statistics used by the A/B analysis and the reports.

``delta_hours`` is always "first commit minus deadline": negative is early.
The metric itself is defined once, in ``sql/views.sql``.
"""

import numpy as np
import pandas as pd
from scipy import stats

from src.db import load_sql, read_sql

BOOTSTRAP_ROUNDS = 5000
RANDOM_STATE = 42
CONFIDENCE = 0.95


def group_summary(connection=None) -> pd.DataFrame:
    """Average delta per group and phase for users observed in both phases."""
    return read_sql(load_sql("ab_test_group_summary.sql"), connection)


def user_pairs(connection=None) -> pd.DataFrame:
    """One row per user with before/after values of the metric."""
    pairs = read_sql(load_sql("ab_test_user_pairs.sql"), connection)
    pairs["improvement_hours"] = pairs["before_hours"] - pairs["after_hours"]
    return pairs


def bootstrap_ci(
    values,
    statistic=np.median,
    rounds: int = BOOTSTRAP_ROUNDS,
    confidence: float = CONFIDENCE,
    random_state: int = RANDOM_STATE,
) -> tuple[float, float]:
    """Percentile bootstrap confidence interval for an arbitrary statistic."""
    sample = np.asarray(values, dtype=float)
    if sample.size < 2:
        return (float("nan"), float("nan"))

    rng = np.random.default_rng(random_state)
    draws = rng.choice(sample, size=(rounds, sample.size), replace=True)
    estimates = np.apply_along_axis(statistic, 1, draws)
    alpha = (1 - confidence) / 2
    low, high = np.quantile(estimates, [alpha, 1 - alpha])
    return float(low), float(high)


def cliffs_delta(first, second) -> float:
    """Effect size for two independent samples: +1 means first is always larger."""
    a = np.asarray(first, dtype=float)
    b = np.asarray(second, dtype=float)
    if a.size == 0 or b.size == 0:
        return float("nan")
    greater = (a[:, None] > b[None, :]).sum()
    less = (a[:, None] < b[None, :]).sum()
    return float((greater - less) / (a.size * b.size))


def wilcoxon_p(before, after) -> float:
    """Two-sided Wilcoxon signed-rank p-value for the paired change."""
    difference = np.asarray(before, dtype=float) - np.asarray(after, dtype=float)
    if np.allclose(difference, 0) or difference.size < 5:
        return float("nan")
    return float(stats.wilcoxon(difference, alternative="two-sided").pvalue)


def mann_whitney_p(first, second) -> float:
    """Two-sided Mann-Whitney U p-value for two independent samples."""
    a = np.asarray(first, dtype=float)
    b = np.asarray(second, dtype=float)
    if a.size == 0 or b.size == 0:
        return float("nan")
    return float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)


def summarize_group(pairs: pd.DataFrame) -> pd.DataFrame:
    """Per-group medians, bootstrap CI of the paired improvement and Wilcoxon p."""
    rows = []
    for group, part in pairs.groupby("grp", sort=True):
        improvement = part["improvement_hours"]
        low, high = bootstrap_ci(improvement)
        rows.append(
            {
                "grp": group,
                "users": len(part),
                "median_before": part["before_hours"].median(),
                "median_after": part["after_hours"].median(),
                "median_improvement": improvement.median(),
                "ci_low": low,
                "ci_high": high,
                "wilcoxon_p": wilcoxon_p(part["before_hours"], part["after_hours"]),
            }
        )
    return pd.DataFrame(rows)


def compare_groups(pairs: pd.DataFrame) -> dict:
    """Between-group comparison of the improvement (test vs control)."""
    test = pairs.loc[pairs["grp"] == "test", "improvement_hours"]
    control = pairs.loc[pairs["grp"] == "control", "improvement_hours"]
    return {
        "test_users": len(test),
        "control_users": len(control),
        "median_difference": float(test.median() - control.median()),
        "mann_whitney_p": mann_whitney_p(test, control),
        "cliffs_delta": cliffs_delta(test, control),
    }
