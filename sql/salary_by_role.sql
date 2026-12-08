SELECT title, COUNT(*) AS listings,
       ROUND(AVG((salary_min + salary_max) / 2.0), 0) AS median_proxy
FROM dim_job
WHERE salary_min IS NOT NULL AND salary_max IS NOT NULL
GROUP BY title
HAVING COUNT(*) >= 3
ORDER BY median_proxy DESC;
