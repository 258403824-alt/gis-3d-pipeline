# 01_procedural：点数据 → SHP → 规则建模

## 步骤

1. **CSV → SHP**
   打开 QGIS → 图层 → 添加分隔文本图层 → 选 `../data/points.csv`
   → X 字段 `lon`、Y 字段 `lat`、坐标系 `EPSG:4326`
   → 右键图层 → 导出 → 要素另存为 → 格式 ESRI Shapefile → 坐标系转 `EPSG:4547`（CGCS2000 / 3-degree Gauss-Kruger CM 114E，深圳常用）

2. **规则建模**（二选一，建议都做，出对照）
   - **CityEngine**：导入 SHP → 按 `rules/building_rules.json` 写 CGA → 导出 glTF
   - **python_impl/**：同一套规则用 Python 复现（shapely 拉伸 + trimesh 导出）

3. **输出规范**（后段依赖这个，别改字段名）
   - `models/P0001.glb` … 每地块一个
   - `models.json`：清单，见下

## models.json 格式

```json
[
  {"id": "P0001", "file": "models/P0001.glb",
   "height_m": 18.0, "floors": 6, "footprint_area_m2": 420.5,
   "bbox": [114.0301, 22.5302, 114.0303, 22.5304]}
]
```

`05_qa/validate.py` 就读这个文件。**这是两个 demo 和后段之间的合同。**

## 验收

- 200 个地块 → 模型数量对得上（漏了要在报告里能看出来）
- 模型站在地块中心，不飘、不埋地
- 同一个 `use_type` 出来的屋顶形式一致
