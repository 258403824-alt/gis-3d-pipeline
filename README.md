# gis-3d-pipeline

三维空间数据的两条生产路线，共用同一套"切片 → 上线 → 质检"后段。

```
                         ┌──────────────────────────────┐
   照片（自拍 40~60 张）  │  02_recon                    │
   ─────────────────────▶│  空三 → 网格 → 减面 → glTF    │──┐
                         └──────────────────────────────┘  │
                                                            ├──▶ 03_tiles ──▶ 04_web ──▶ 05_qa
                         ┌──────────────────────────────┐  │    切片          配准上线     质量报告
   CSV 点数据（自造 200） │  01_procedural               │  │
   ─────────────────────▶│  SHP → 规则建模 → glTF        │──┘
                         └──────────────────────────────┘
```

两条入口，一套后段。前段不一样（重建 vs 规则生成），后段必须一样（都得能切片、能上线、能自证质量）。

## 快速开始

```bash
# 1. 造样例点数据（无依赖，纯标准库）
python data/make_sample_points.py

# 2. 本地起一个静态服务，打开 Cesium 页面
cd 04_web && python -m http.server 8080
# 浏览器打开 http://localhost:8080

# 3. 跑质量校验（demo 模式会假装生成了一份模型清单）
python 05_qa/validate.py --demo
# 报告输出到 05_qa/quality_report.md
```

## Demo B：一条命令重跑（点数据 → 3D Tiles → 上线）

```bash
bash run_demo_b.sh        # 补面 → CityEngine 规则建模 → glb → 切片 → 上线目录 → 质检报告
```

链路：`data/points.csv` → `01_procedural/data/footprints.shp` → 四类用地 CGA 规则 → `city.glb` →
`03_tiles/tileset.json` → `04_web/`（Cesium 页面，点模型弹属性）→ `05_qa/quality_report.md`。

- 前置：Python 3 + geopandas / pyproj、`3d-tiles-tools`、CityEngine 2025（路径用 `CE_EXE` 覆盖）
- 换经纬度：`python 03_tiles/relocate.py 114.93 25.386`（页面代码不动，配准反算 0.00 m）
- glb 几何体检：`python 05_qa/inspect_glb.py 03_tiles/city.glb`
- 效果截图：`docs/shots/demob_*.png`（总览 / 点击属性 /  relocate 到信丰）

## 目录与验收标准

| 目录 | 做什么 | 输入 | 输出 | 验收 |
|---|---|---|---|---|
| `data/` | 造样例数据 | — | `points.csv` | 200 行、含用地性质/容积率/层数 |
| `01_procedural/` | 点 → SHP → 规则建模 | points.csv / .shp | `models/*.glb` + `models.json` | 每个地块出一个体块模型 |
| `02_recon/` | 照片 → 三维模型 | 40~60 张照片 | `recon/model.glb` | 模型无大面积破洞、面数 ≤ 15 万 |
| `03_tiles/` | 模型 → 3D Tiles | .glb | `tiles/tileset.json` | Cesium 能加载 |
| `04_web/` | 配准 + 属性展示 | tileset.json | 可访问页面 | 模型压在地图建筑轮廓上，偏差 < 5m |
| `05_qa/` | 质量校验 | points.csv + models.json | `quality_report.md` | 报出漏生成、异常高度、重叠、字段缺失 |

## 已知限制

- 显卡 GTX 1060 6GB：空三照片上限约 40~60 张（1200 万像素），超了会 OOM
- Meshroom 对**中文路径**支持差：所有工作目录必须纯英文
- CityEngine 为商业软件，展示版本须用试用版或 `01_procedural/python_impl/` 的复现版

## 数据来源

全部自造或自采，不含任何项目资料：
- `data/points.csv`：脚本随机生成，坐标为虚构
- `02_recon/photos/`：自己拍摄
- 底图：公开影像服务，仅用于本地叠加验证

详见 `docs/数据来源声明.md`。
