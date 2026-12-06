-- One row per user: the same metric measured before and after the first page view.
-- Used for the paired tests (Wilcoxon) and for the between-group comparison.
WITH eligible AS (
    SELECT grp, uid
    FROM v_user_phases
    GROUP BY grp, uid
    HAVING COUNT(DISTINCT phase) = 2
),
per_user AS (
    SELECT
        p.grp,
        p.uid,
        p.phase,
        AVG(p.delta_hours) AS delta_hours
    FROM v_user_phases AS p
    JOIN eligible AS e ON e.grp = p.grp AND e.uid = p.uid
    GROUP BY p.grp, p.uid, p.phase
)
SELECT
    grp,
    uid,
    MAX(CASE WHEN phase = 'before' THEN delta_hours END) AS before_hours,
    MAX(CASE WHEN phase = 'after' THEN delta_hours END) AS after_hours
FROM per_user
GROUP BY grp, uid
ORDER BY grp, uid;
