# Day 01 · 电商下单漏斗转化率

> 主题：漏斗转化 | 难度：⭐⭐⭐ | 考点：多步骤 UV、转化率、CTE 链

---

## 业务背景

电商产品关注从「商品详情页浏览」到「支付成功」的转化链路，用于定位流失环节、评估改版与优惠策略效果。

**漏斗步骤（同一用户 7 天内按顺序完成）：**
1. `view_item` — 浏览商品  
2. `add_cart` — 加入购物车  
3. `create_order` — 创建订单  
4. `pay_success` — 支付成功  

---

## 数据集说明

### 表：`dwd_event_log_di`

| 字段 | 类型 | 说明 |
|------|------|------|
| user_id | BIGINT | 用户 ID |
| event_time | DATETIME | 事件时间 |
| event_name | VARCHAR | 事件名 |
| item_id | BIGINT | 商品 ID |
| dt | DATE | 分区日期 |

---

## 建表语句

```sql
CREATE TABLE dwd_event_log_di (
    user_id    BIGINT,
    event_time DATETIME,
    event_name VARCHAR(32),
    item_id    BIGINT,
    dt         DATE,
    KEY idx_user_time (user_id, event_time)
);
```

---

## 题目

统计 **2024-06-01 至 2024-06-07** 整体漏斗：各步骤 UV、步骤间转化率、整体转化率（浏览→支付）。

输出：`step_name`, `uv`, `step_conversion_rate`, `overall_conversion_rate`

---

## 解法：CTE 链式过滤（经典写法）

```sql
WITH base AS (
    SELECT user_id, event_name, MIN(event_time) AS first_time
    FROM dwd_event_log_di
    WHERE dt BETWEEN '2024-06-01' AND '2024-06-07'
      AND event_name IN ('view_item', 'add_cart', 'create_order', 'pay_success')
    GROUP BY user_id, event_name
),
step1 AS (
    SELECT user_id, first_time AS t1 FROM base WHERE event_name = 'view_item'
),
step2 AS (
    SELECT s1.user_id, s1.t1, b.first_time AS t2
    FROM step1 s1
    INNER JOIN base b ON s1.user_id = b.user_id AND b.event_name = 'add_cart'
    WHERE b.first_time > s1.t1
      AND b.first_time <= DATE_ADD(s1.t1, INTERVAL 7 DAY)
),
step3 AS (
    SELECT s2.user_id, s2.t1, s2.t2, b.first_time AS t3
    FROM step2 s2
    INNER JOIN base b ON s2.user_id = b.user_id AND b.event_name = 'create_order'
    WHERE b.first_time > s2.t2
      AND b.first_time <= DATE_ADD(s2.t1, INTERVAL 7 DAY)
),
step4 AS (
    SELECT s3.user_id
    FROM step3 s3
    INNER JOIN base b ON s3.user_id = b.user_id AND b.event_name = 'pay_success'
    WHERE b.first_time > s3.t3
      AND b.first_time <= DATE_ADD(s3.t1, INTERVAL 7 DAY)
),
metrics AS (
    SELECT '1_浏览商品' AS step_name, 1 AS ord, COUNT(*) AS uv FROM step1
    UNION ALL SELECT '2_加购', 2, COUNT(*) FROM step2
    UNION ALL SELECT '3_创单', 3, COUNT(*) FROM step3
    UNION ALL SELECT '4_支付', 4, COUNT(*) FROM step4
)
SELECT
    step_name,
    uv,
    ROUND(uv / LAG(uv) OVER (ORDER BY ord), 4) AS step_conversion_rate,
    ROUND(uv / FIRST_VALUE(uv) OVER (ORDER BY ord), 4) AS overall_conversion_rate
FROM metrics
ORDER BY ord;
```

---

## 业务解读

| 现象 | 可能原因 | 建议动作 |
|------|----------|----------|
| 浏览→加购低 | 价格、评价、规格不清晰 | 优化详情页、券展示 |
| 加购→创单低 | 运费、凑单门槛 | 免邮策略、购物车提醒 |
| 创单→支付低 | 支付失败、流程冗长 | 排查支付渠道、一键支付 |

---

## 面试追问

- 漏斗是否要求**同一 item_id**？业务口径如何定？  
- 用户多次浏览算 1 次还是多次？（通常 UV 去重，取首次）  
- 7 天窗口与 1 天窗口对转化率的影响？
