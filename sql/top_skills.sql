SELECT s.skill, COUNT(*) AS job_count,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM dim_job), 1) AS share_pct
FROM bridge_job_skill AS s
GROUP BY s.skill
ORDER BY job_count DESC
LIMIT 20;
