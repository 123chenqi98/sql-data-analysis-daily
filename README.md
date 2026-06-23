# sql-data-analysis-daily

**SQL 数据分析小题库仓库（永久可日更）**

每日更新内容：

- 每日 1 道业务 SQL 题（用户留存、漏斗转化、车辆销量统计、电商 GMV）
- 配套数据集、建表语句、多版本解题（基础 JOIN / 窗口函数 / CTE 优化）
- 附加业务解读：指标含义、运营视角分析

**适配岗位：** 数据分析师、数仓、业务分析，面试高频考点。

---

## 快速开始

| 资源 | 说明 |
|------|------|
| [面试高频题速查](docs/interview-high-frequency.md) | 30+ SQL 题、方法论、业务 Case、自测清单 |
| [题库索引](questions/INDEX.md) | 按主题浏览每日 SQL 题 |

## 四大主题

```
questions/
├── 01-user-retention/      # 用户留存
├── 02-funnel-conversion/   # 漏斗转化
├── 03-vehicle-sales/       # 车辆销量统计
└── 04-ecommerce-gmv/       # 电商 GMV
```

## 今日题目（Day 01）

| 主题 | 题目 |
|------|------|
| 留存 | [新用户 7 日留存率](questions/01-user-retention/day01-7day-retention.md) |
| 漏斗 | [电商下单漏斗转化率](questions/02-funnel-conversion/day01-checkout-funnel.md) |
| 汽车 | [区域车型销量 TOP 排名](questions/03-vehicle-sales/day01-regional-sales-rank.md) |
| GMV | [电商 GMV 多维拆解](questions/04-ecommerce-gmv/day01-daily-gmv-breakdown.md) |

## 学习建议

1. 先读 [面试高频题速查](docs/interview-high-frequency.md) 建立知识框架  
2. 每天选 1 题：写 SQL → 对答案 → 写 3 句业务解读 → 口述练习  
3. 按 `questions/INDEX.md` 中的日更模板持续追加 Day 02、Day 03…
