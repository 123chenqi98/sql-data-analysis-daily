-- 解法二（SQLite 方言）：窗口函数 + CTE
WITH cohort AS (
    SELECT user_id, register_date
    FROM dim_user
    WHERE register_date BETWEEN '2024-06-01' AND '2024-06-07'
),
retention_flags AS (
    SELECT
        c.register_date,
        c.user_id,
        MAX(CASE
            WHEN CAST(julianday(a.dt) - julianday(c.register_date) AS INTEGER) = 1
            THEN 1 ELSE 0
        END) AS is_d1,
        MAX(CASE
            WHEN CAST(julianday(a.dt) - julianday(c.register_date) AS INTEGER) = 7
            THEN 1 ELSE 0
        END) AS is_d7
    FROM cohort c
    LEFT JOIN dwd_user_active_di a
        ON c.user_id = a.user_id
       AND a.event_type = 'app_launch'
       AND CAST(julianday(a.dt) - julianday(c.register_date) AS INTEGER) IN (1, 7)
    GROUP BY c.register_date, c.user_id
)
SELECT
    register_date,
    COUNT(*) AS register_uv,
    SUM(is_d1) AS d1_retained_uv,
    ROUND(CAST(SUM(is_d1) AS REAL) / COUNT(*), 4) AS d1_retention_rate,
    SUM(is_d7) AS d7_retained_uv,
    ROUND(CAST(SUM(is_d7) AS REAL) / COUNT(*), 4) AS d7_retention_rate
FROM retention_flags
GROUP BY register_date
ORDER BY register_date;
