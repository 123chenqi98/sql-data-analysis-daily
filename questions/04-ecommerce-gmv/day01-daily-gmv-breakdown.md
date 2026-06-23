# Day 01 · 电商 GMV 多维拆解

> 主题：电商 GMV | 难度：⭐⭐⭐ | 考点：聚合、客单价、新客识别

---

## 业务背景

大促期间运营需每日监控 GMV 构成：订单量、客单价、新客贡献，快速判断增长来自「人多」还是「买得贵」。

**口径：**
- GMV = 支付成功订单的商品金额之和（不含运费，未扣退款）  
- 客单价 = GMV / 支付订单数  
- 新客 = 历史上首次支付成功的用户

---

## 数据集说明

### 表：`dwd_order_pay_di`

| 字段 | 类型 | 说明 |
|------|------|------|
| order_id | BIGINT | 订单 ID |
| user_id | BIGINT | 用户 ID |
| pay_time | DATETIME | 支付时间 |
| gmv | DECIMAL(12,2) | 订单 GMV |
| category_l1 | VARCHAR | 一级品类 |
| dt | DATE | 分区 |

---

## 题目

按 **dt** 统计 2024-06-01 至 2024-06-07 的：`order_cnt`, `gmv`, `avg_order_value`, `new_user_gmv`, `new_user_gmv_ratio`

---

## 解法

```sql
WITH first_pay AS (
    SELECT user_id, MIN(DATE(pay_time)) AS first_pay_date
    FROM dwd_order_pay_di
    GROUP BY user_id
),
daily AS (
    SELECT
        o.dt,
        o.order_id,
        o.user_id,
        o.gmv,
        CASE WHEN o.dt = f.first_pay_date THEN 1 ELSE 0 END AS is_new
    FROM dwd_order_pay_di o
    INNER JOIN first_pay f ON o.user_id = f.user_id
    WHERE o.dt BETWEEN '2024-06-01' AND '2024-06-07'
)
SELECT
    dt,
    COUNT(DISTINCT order_id) AS order_cnt,
    SUM(gmv) AS gmv,
    ROUND(SUM(gmv) / COUNT(DISTINCT order_id), 2) AS avg_order_value,
    SUM(CASE WHEN is_new = 1 THEN gmv ELSE 0 END) AS new_user_gmv,
    ROUND(SUM(CASE WHEN is_new = 1 THEN gmv ELSE 0 END) / SUM(gmv), 4) AS new_user_gmv_ratio
FROM daily
GROUP BY dt
ORDER BY dt;
```

---

## 业务解读

| 指标组合 | 解读 |
|----------|------|
| GMV↑ 订单↑ 客单价→ | 流量/转化驱动，健康增长 |
| GMV↑ 客单价↑ 订单→ | 靠高价或大单，需看品类结构 |
| 新客 GMV 占比过高 | 拉新强但复购弱，关注 D7 复购 |
| GMV↓ 订单→ 客单价→ | 流量问题，查渠道与活动 |

---

## 面试追问

- GMV 要不要减退款？实时看板 vs 财务口径？  
- 新客按「首次支付」还是「首次注册」？  
- 如何用 SQL 做 GMV 的品类贡献度分解？
