# Day 01 · 区域车型销量 TOP 排名

> 主题：车辆销量统计 | 难度：⭐⭐ | 考点：GROUP BY、窗口排名、同比

---

## 业务背景

汽车主机厂需按**省份 × 车型**统计月度销量，识别区域强势/弱势市场，支撑排产与经销商考核。

---

## 数据集说明

### 表：`dwd_vehicle_order_di`（交车订单）

| 字段 | 类型 | 说明 |
|------|------|------|
| order_id | BIGINT | 订单 ID |
| dealer_id | BIGINT | 经销商 ID |
| province | VARCHAR | 省份 |
| model_code | VARCHAR | 车型编码 |
| model_name | VARCHAR | 车型名称 |
| deliver_date | DATE | 交车日期 |
| amount | DECIMAL | 成交价 |

### 表：`dim_dealer`

| 字段 | 类型 | 说明 |
|------|------|------|
| dealer_id | BIGINT | 经销商 ID |
| province | VARCHAR | 所属省份 |
| city | VARCHAR | 城市 |

---

## 题目

统计 **2024 年 5 月** 各省份销量 TOP 3 车型（按交车台数），并计算各省份 5 月相对 4 月的**销量环比增长率**。

输出：`province`, `model_name`, `sales_cnt`, `province_rank`, `mom_growth_rate`

---

## 解法：聚合 + 窗口函数

```sql
WITH monthly_sales AS (
    SELECT
        province,
        model_name,
        DATE_FORMAT(deliver_date, '%Y-%m') AS ym,
        COUNT(*) AS sales_cnt
    FROM dwd_vehicle_order_di
    WHERE deliver_date >= '2024-04-01' AND deliver_date < '2024-06-01'
    GROUP BY province, model_name, DATE_FORMAT(deliver_date, '%Y-%m')
),
may AS (
    SELECT province, model_name, sales_cnt
    FROM monthly_sales WHERE ym = '2024-05'
),
apr AS (
    SELECT province, SUM(sales_cnt) AS apr_cnt
    FROM monthly_sales WHERE ym = '2024-04'
    GROUP BY province
),
ranked AS (
    SELECT
        m.province,
        m.model_name,
        m.sales_cnt,
        RANK() OVER (PARTITION BY m.province ORDER BY m.sales_cnt DESC) AS province_rank
    FROM may m
)
SELECT
    r.province,
    r.model_name,
    r.sales_cnt,
    r.province_rank,
    ROUND((SUM(r.sales_cnt) OVER (PARTITION BY r.province) - a.apr_cnt)
          / NULLIF(a.apr_cnt, 0), 4) AS mom_growth_rate
FROM ranked r
LEFT JOIN apr a ON r.province = a.province
WHERE r.province_rank <= 3
ORDER BY r.province, r.province_rank;
```

---

## 业务解读

1. **某省 TOP 车型以入门款为主**：市场消费力或渠道结构偏下沉，可对比人均 GDP。  
2. **环比大幅下滑**：区分季节性（春节后淡季）vs 竞品上市 vs 经销商库存问题。  
3. **排名稳定但总量下降**：份额被竞品蚕食，需区域战役而非单品调整。

---

## 面试追问

- 销量用「交车」还是「开票」？口径不一致如何对齐？  
- 经销商跨区销售如何归属省份？  
- 如何用 SQL 做「市占率」？（需行业总量外部表）
