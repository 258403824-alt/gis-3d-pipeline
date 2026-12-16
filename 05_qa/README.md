# 05_qa：质量校验

这个 demo 的核心卖点。**不看模型，纯数据比对就能出结论。**

```bash
python validate.py --demo   # 用 data/points.csv 造一份假清单，跑通流程
python validate.py          # 读真实的 ../01_procedural/models.json
```

## 检查项

| 检查 | 判据 | 为什么重要 |
|---|---|---|
| 数量缺失 | CSV 有 200 条，模型 198 个 | 漏生成是最常见的交付事故 |
| 高度异常 | height_m > 规则表 max_height_m | 容积率单位错、层高错 |
| 图斑重叠 | 两个 bbox 相交面积 > 30% | 模型互相穿插 |
| 字段缺失 | 缺 use_type / far | 属性表脏数据 |

## 输出

`quality_report.md`：一行结论 + 明细清单。

## 待补

- 覆盖度检查（有没有地块完全没出模型外的空白区）
- 与影像比对（模型 footprint 和影像建筑轮廓的偏移量）
