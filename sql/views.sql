-- Shared TEMP views. Applied by src.db.open_connection() / read_sql().
--
-- delta_hours is signed on purpose: negative means the first commit happened
-- BEFORE the deadline (delivered early), positive means late. The view is the
-- single definition of this metric; notebooks must not re-derive it.

DROP VIEW IF EXISTS temp.v_lab_deliveries;
CREATE TEMP VIEW v_lab_deliveries AS
SELECT
    'test' AS grp,
    t.uid AS uid,
    t.labname AS lab,
    t.first_view_ts AS first_view_ts,
    t.first_commit_ts AS first_commit_ts,
    (julianday(t.first_commit_ts) - julianday(datetime(d.deadlines, 'unixepoch'))) * 24.0
        AS delta_hours
FROM test AS t
JOIN deadlines AS d ON d.labs = t.labname
WHERE t.labname <> 'project1'

UNION ALL

SELECT
    'control' AS grp,
    c.uid AS uid,
    c.labname AS lab,
    c.first_view_ts AS first_view_ts,
    c.first_commit_ts AS first_commit_ts,
    (julianday(c.first_commit_ts) - julianday(datetime(d.deadlines, 'unixepoch'))) * 24.0
        AS delta_hours
FROM control AS c
JOIN deadlines AS d ON d.labs = c.labname
WHERE c.labname <> 'project1';

DROP VIEW IF EXISTS temp.v_user_phases;
CREATE TEMP VIEW v_user_phases AS
SELECT
    grp,
    uid,
    lab,
    CASE
        WHEN julianday(first_commit_ts) < julianday(first_view_ts) THEN 'before'
        ELSE 'after'
    END AS phase,
    delta_hours
FROM v_lab_deliveries;
