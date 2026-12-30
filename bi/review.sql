-- Input: the Visits table from export_bi.py (one row per visitor and channel).
-- Count channels before isolating unresolved cases so the filter cannot change the denominator.
WITH reach AS (
    SELECT user_id, source, status, sessions,
           COUNT(*) OVER (PARTITION BY user_id) AS channels
    FROM Visits
)
SELECT user_id, source, status, sessions, channels
FROM reach
WHERE status IN ('Conflict', 'Unknown')
ORDER BY CASE status WHEN 'Conflict' THEN 0 ELSE 1 END, channels DESC, user_id, source;
