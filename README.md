# gis-3d-pipeline

**Demo B：点数据 → 补面 → CityEngine 规则建模 → 3D Tiles → Cesium 上线 → 质检**，一条命令从 200 条点数据跑到可点击的三维城市页面。

![总览](docs/shots/demob_overview.png)

> **在线体验**：<https://258403824-alt.github.io/gis-3d-pipeline/>
> （GitHub Pages 托管；打开后按住右键拖动旋转、滚轮缩放、**左键点任意一栋楼弹属性**）

## 这条 demo 证明什么

| 能力 | 证据 |
|---|---|
| 一条命令重跑全链路 | `bash run_demo_b.sh`：补面 → 规则建模 → glb → 切片 → 上线 → 质检 |
| 规范驱动，不是手搓 | `01_procedural/rules/building_rules.json` 参数表 → `building_block.cga` 四种模板（居住 / 商业 / 工业 / 公共） |
| 质量可量化 | `05_qa/quality_report.md`：漏 0｜多 0｜超高 0｜重叠 0｜缺字段 0 → 通过 |
| 配准可反算，不看图说话 | `05_qa/verify_registration.py`：ECEF 反算偏差 0.00 m |
| 换输入不改代码 | `python 03_tiles/relocate.py 114.93 25.386` 换个经纬度重切，页面零改动 |
| 属性可查 | 左键点楼 → 名称 / 编号 / 用途 / 层数 / 层高 / 高度 / 高度分级 / 基底面积 / 总建筑面积 / 容积率 / 绿地率 / 车位 / 结构 / 耐火等级 / 建成年份 / 产权年限 / 状态 / 地址 |

## 链路

```
data/points.csv（自造 200 条，固定随机种子）
   └─▶ 01_procedural  补面 SHP → CityEngine 规则建模（CGA 四类模板）→ city.glb + models.json
          └─▶ 03_tiles  createTilesetJson 切片（坐标写进 tileset）
                 └─▶ 04_web  Cesium 页面 + 高德影像底图 + 点击弹属性
                        └─▶ 05_qa  validate.py 质检报告 + inspect_glb.py 几何体检 + verify_registration.py 配准反算
```

## 快速开始

```bash
bash run_demo_b.sh          # 补面 → CityEngine → glb → 切片 → 上线目录 → 质检报告
cd 04_web && python -m http.server 8080
# 浏览器打开 http://localhost:8080/index.html
```

- **前置**：Python 3 + geopandas / pyproj、[3d-tiles-tools](https://github.com/CesiumGS/3d-tiles-tools)、CityEngine 2025（路径用环境变量 `CE_EXE` 覆盖，本机默认 `D:/tools/cityengine/cityengine2025/CityEngine2025.0/CityEngine.exe`）
- **换经纬度**：`python 03_tiles/relocate.py 114.93 25.386`（页面代码不动，反算 0.00 m）
- **几何体检**：`python 05_qa/inspect_glb.py 03_tiles/city.glb`
- **发布在线版**：`bash scripts/publish_pages.sh`（把 `04_web/` 推到 `gh-pages` 分支）
- **截图**：`docs/shots/demob_*.png`

## 目录

| 目录 | 做什么 | 输入 | 输出 | 验收 |
|---|---|---|---|---|
| `data/` | 造样例点表 | — | `points.csv`（200 行，含用地性质 / 容积率 / 层数） | 200 行、字段齐全 |
| `01_procedural/` | 点 → SHP → 规则建模 | points.csv | `city.glb` + `models.json` | 200 个地块都有模型，四类模板都生效 |
| `03_tiles/` | 切片 | .glb | `tileset.json` | Cesium 能加载 |
| `04_web/` | 配准 + 属性展示 | tileset.json + models.json | 可访问页面 | 模型压在地图建筑轮廓上，偏差 < 5 m |
| `05_qa/` | 质量校验 | points.csv + models.json | `quality_report.md` | 报出漏生成、异常高度、重叠、字段缺失 |
| `docs/` | 说明 / 截图 / 数据来源 | | | |

## 规则模板（`01_procedural/rules/building_block.cga`）

| 用地 | 模板 | 退线 | 屋顶 |
|---|---|---|---|
| 居住 R | residential_slab | 3 m | 平屋顶 + 女儿墙 |
| 商业 C | commercial_tower | 5 m | 裙房 20% + 塔楼内收 2.5 m + 塔顶女儿墙 |
| 工业 I | industrial_shed | 2 m | 双坡屋顶（14°） |
| 公共 P | public_block | 4 m | 平顶 + 挑檐 |

第三版：每栋基底 0.25 m 台座；立面用 4 张可平铺立面贴图（居住 / 商业 / 工业 / 公共，按层高换算贴图高度平铺）；Cesium 页面开了光照和阴影。

> 贴图是自制的 1024×1024 可平铺立面图，放在 `01_procedural/rules/textures/`（CityEngine 的 `texture()` 路径相对工程 `assets/` 目录，一键脚本会自动拷到 `ce_workspace/demo_b/assets/facades/`）。
> 贴图比例做过归一：原图里居住窗带只占贴图高度 18%、公共暗色玻璃占 75%，直接按层平铺窗户会变细线；`textures/normalize_textures.py` 把居住窗带拉到 40%、公共玻璃压到 45%（原图在 `textures/orig/`）。

## 截图

| 总览 | 点击模型弹属性 |
|---|---|
| ![总览](docs/shots/demob_overview.png) | ![点击](docs/shots/demob_click_props.png) |

换经纬度（`relocate.py 114.93 25.386`，信丰县城）后的页面：`docs/shots/demob_relocated_xinfeng.png`

## 已知限制

- 单份 glb 没有逐栋属性（batch table）→ 点击面板用落点经纬度在 `models.json` 的 bbox 里反查（容差 1e-6° ≈ 0.1 m）。真·逐栋 pick 需要 CityEngine 按对象分文件导出 + batch table，成本高，没做。
- 体块级精度：高度 = 层数 × 层高（数据自造），不是真实建筑设计。
- 点击面板里的**名称 / 用途 / 建成年份 / 结构 / 绿地率 / 车位 / 产权年限 / 地址**等字段是由 `id` 的 MD5 确定性派生的演示数据（`make_models_json.py`），不是真实业务数据。
- 底图用高德公开影像瓦片（仅供本地/演示叠加，不用于分发）。
- 无道路、地形、场地铺装。

## 相关仓库

- **Demo A（摄影测量：照片 → 空三 → 模型）**：<https://github.com/258403824-alt/gis-3d-photogrammetry>

## 数据来源与 License

数据全部自造，不含任何项目资料（见 `docs/数据来源声明.md`）。
代码 MIT（见 `LICENSE`）；自造数据 CC0。
