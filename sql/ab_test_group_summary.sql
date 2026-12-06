-- Average signed deadline delta per group and phase, over users who have both
-- a "before" and an "after" delivery (otherwise the comparison is not paired).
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
    phase,
    COUNT(DISTINCT uid) AS users,
    AVG(delta_hours) AS avg_delta_hours
FROM per_user
GROUP BY grp, phase
ORDER BY grp, CASE WHEN phase = 'after' THEN 0 ELSE 1 END;
