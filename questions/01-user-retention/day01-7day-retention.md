# Day 01 · 新用户 7 日留存率

> 主题：用户留存 | 难度：⭐⭐⭐ | 考点：Cohort、自连接、窗口函数

---

## 业务背景

产品运营需要按**注册日期** cohort 观察新用户在注册后第 1、3、7 天是否仍有「有效活跃」（任意一次 `app_launch` 事件），用于评估渠道质量与 onboarding 效果。

**指标定义：**
- **D7 留存** = 注册后第 7 天（自然日）仍活跃的用户数 / 该日注册用户数  
- 用户 `user_id` 在注册日当天算 D0，次日算 D1，以此类推

---

## 数据集说明

> 可运行数据集见 [`data/`](data/) 目录，一键闭环：`python run.py`

### 表：`dim_user`（用户维表）

| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | BIGINT | 用户 ID |
| register_date | DATE | 注册日期 |
| channel | VARCHAR | 注册渠道 |

### 表：`dwd_user_active_di`（日活跃明细）

| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | BIGINT | 用户 ID |
| dt | DATE | 活跃日期 |
| event_type | VARCHAR | 事件类型，如 `app_launch` |

---

## 建表语句（MySQL 示例）

```sql
CREATE TABLE dim_user (
    user_id       BIGINT PRIMARY KEY,
    register_date DATE NOT NULL,
    channel       VARCHAR(32)
);

CREATE TABLE dwd_user_active_di (
    user_id     BIGINT NOT NULL,
    dt          DATE NOT NULL,
    event_type  VARCHAR(32),
    PRIMARY KEY (user_id, dt, event_type)
);
```

---

## 题目

**请计算 2024-06-01 至 2024-06-07 每天注册 cohort 的 D1、D7 留存率，并按 `register_date` 输出。**

输出字段：`register_date`, `register_uv`, `d1_retained_uv`, `d1_retention_rate`, `d7_retained_uv`, `d7_retention_rate`

---

## 解题思路

1. 圈选注册 cohort 及注册 UV  
2. 关联活跃表，计算 `active_date - register_date` 的天数差  
3. 分别统计 day_diff = 1 和 day_diff = 7 的去重用户数  
4. 留存率 = 留存 UV / 注册 UV

---

## 解法一：基础 JOIN + 条件聚合

```sql
WITH cohort AS (
    SELECT user_id, register_date
    FROM dim_user
    WHERE register_date BETWEEN '2024-06-01' AND '2024-06-07'
),
active_days AS (
    SELECT
        c.register_date,
        c.user_id,
        DATEDIFF(a.dt, c.register_date) AS day_diff
    FROM cohort c
    INNER JOIN dwd_user_active_di a
        ON c.user_id = a.user_id
       AND a.event_type = 'app_launch'
       AND a.dt BETWEEN c.register_date AND DATE_ADD(c.register_date, INTERVAL 7 DAY)
)
SELECT
    register_date,
    COUNT(DISTINCT user_id) AS register_uv,
    COUNT(DISTINCT CASE WHEN day_diff = 1 THEN user_id END) AS d1_retained_uv,
    ROUND(COUNT(DISTINCT CASE WHEN day_diff = 1 THEN user_id END)
          / COUNT(DISTINCT user_id), 4) AS d1_retention_rate,
    COUNT(DISTINCT CASE WHEN day_diff = 7 THEN user_id END) AS d7_retained_uv,
    ROUND(COUNT(DISTINCT CASE WHEN day_diff = 7 THEN user_id END)
          / COUNT(DISTINCT user_id), 4) AS d7_retention_rate
FROM (
    SELECT register_date, user_id FROM cohort
    UNION ALL
    SELECT register_date, user_id FROM active_days WHERE day_diff IN (1, 7)
) t
GROUP BY register_date;
```

> 更简洁写法：cohort 单独 GROUP，active 子查询 pivot 后 LEFT JOIN cohort 汇总。

---

## 解法二：窗口函数 + CTE（推荐）

```sql
WITH cohort AS (
    SELECT user_id, register_date
    FROM dim_user
    WHERE register_date BETWEEN '2024-06-01' AND '2024-06-07'
),
retention_flags AS (
    SELECT
        c.register_date,
        c.user_id,
        MAX(CASE WHEN DATEDIFF(a.dt, c.register_date) = 1 THEN 1 ELSE 0 END) AS is_d1,
        MAX(CASE WHEN DATEDIFF(a.dt, c.register_date) = 7 THEN 1 ELSE 0 END) AS is_d7
    FROM cohort c
    LEFT JOIN dwd_user_active_di a
        ON c.user_id = a.user_id
       AND a.event_type = 'app_launch'
       AND DATEDIFF(a.dt, c.register_date) IN (1, 7)
    GROUP BY c.register_date, c.user_id
)
SELECT
    register_date,
    COUNT(*) AS register_uv,
    SUM(is_d1) AS d1_retained_uv,
    ROUND(SUM(is_d1) / COUNT(*), 4) AS d1_retention_rate,
    SUM(is_d7) AS d7_retained_uv,
    ROUND(SUM(is_d7) / COUNT(*), 4) AS d7_retention_rate
FROM retention_flags
GROUP BY register_date
ORDER BY register_date;
```

---

## 业务解读（运营视角）

1. **D1 低、D7 相对高**：首日体验或 push 触达有问题，但产品有粘性，应优化新手引导。  
2. **某渠道 D7 明显低于均值**：渠道假量或用户预期不匹配，需调整投放素材与落地页。  
3. **周末注册 cohort 留存偏低**：可能与用户使用场景（工作日工具型）有关，可对比 weekday cohort。

---

## 面试追问

- D7 留存分母要不要排除注册当天活跃？（口径一致即可，通常 D0 不算「留存」）  
- 如何处理时区？（统一 UTC 或业务时区，注册日与活跃日同一规则）  
- 活跃定义从 `app_launch` 改成「有效行为 ≥30s」，指标变化如何解读？

---

## 本地运行（闭环）

```bash
cd questions/01-user-retention
python run.py
```

**文件说明：**

| 文件 | 作用 |
|------|------|
| `data/01_ddl.sql` | 建表 |
| `data/02_seed.sql` | 模拟数据（20 用户 + 26 条活跃记录） |
| `data/03_solution_sqlite.sql` | SQLite 解题 SQL |
| `data/03_solution_mysql.sql` | MySQL 解题 SQL |
| `data/expected_output.txt` | 预期结果 |
| `run.py` | 建库 → 灌数 → 查询 → 打印结果 |

**预期输出（节选）：**

```
register_date | register_uv | d1_retained_uv | d1_retention_rate | d7_retained_uv | d7_retention_rate
2024-06-01    | 4           | 2              | 0.5               | 2              | 0.5
2024-06-06    | 2           | 1              | 0.5               | 0              | 0.0    ← 周末 cohort D7 偏低
2024-06-07    | 3           | 3              | 1.0               | 0              | 0.0    ← D7 观测日未到
```

**MySQL 手动运行：**

```bash
mysql -u root -p your_db < data/01_ddl.sql
mysql -u root -p your_db < data/02_seed.sql
mysql -u root -p your_db < data/03_solution_mysql.sql
```
