-- One row per visitor and traffic source. Count distinct people across sources.
WITH statuses AS (
    SELECT user_id,
           CASE WHEN COUNT(DISTINCT COALESCE(lead_status, 'Unknown')) > 1
                THEN 'Conflict' ELSE MAX(lead_status) END AS status
    FROM crm GROUP BY user_id
), visits AS (
    SELECT user_id, COALESCE(utm_source, 'Unknown') AS source,
           COUNT(DISTINCT session_id) AS sessions
    FROM web GROUP BY user_id, COALESCE(utm_source, 'Unknown')
)
SELECT v.user_id, v.source, v.sessions,
       COALESCE(s.status, 'Unknown') AS status
FROM visits AS v
LEFT JOIN statuses AS s ON v.user_id = s.user_id
ORDER BY v.source, v.user_id;
