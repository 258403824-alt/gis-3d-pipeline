# 【Demo B 对话开场】点数据 → SHP → 规则建模 → 上线 → 质检

> 新开一个对话，第一句发：**读 D:\demos\gis-3d-pipeline\docs\对话开场_DemoB_规则建模.md，我们继续做 Demo B**

---

## 目标

用自造的点数据，跑出「CSV → SHP → CityEngine 规则批量建模 → glTF → 3D Tiles → Cesium 展示 → 自动质检报告」这条完整链路，产出一个能写进简历、能给面试官看的独立项目。

## 现在到哪一步了

- 仓库骨架已建好：`D:\demos\gis-3d-pipeline\`
- 数据已生成：`data\points.csv`，200 行，字段 `id / use_type / far / floors / floor_height_m / lon / lat`（深圳附近虚构坐标）
- 质检脚本已跑通：`05_qa\validate.py --demo` 能出 `quality_report.md`（能抓漏生成、高度异常、图斑重叠、字段缺失）
- 网页已跑通：`04_web\index.html`，高德影像底图 + CONFIG 配准 + 属性弹窗，本地 `python -m http.server 8080` 打开
- **2026-12-13 已验证（烟测通过）**：glb → `3d-tiles-tools createTilesetJson` → Cesium 1.148 显示，反算配准误差 0 米。
  烟测产物在 `03_tiles\_smoke\`，`04_web\tiles\` 里现在放的是那个测试盒子，别当成成品。
  - 坑①：旧版 `baseLayer: new Cesium.ImageryLayer(...)` 在 1.148 不生效 → 已改成 `baseLayer: false` + `addImageryProvider`
  - 坑②：切片自带坐标时页面不能再套 modelMatrix，否则偏几公里 → 已加 `CONFIG.georeferenced` 开关
- **卡在这一步：points.csv 只有点，没有面。规则建模必须有 footprint。**
  操作单已写好在 `docs\QGIS补面操作单.md`（用的是「矩形、椭圆、菱形」工具，不是缓冲区——缓冲区出圆）
- **CityEngine 还在下**：`D:\百度网盘download\CityEngine2025.0.zip`，网盘限速约 40 KB/s，装好之前第 2 步动不了

## 环境（都装好了，别重装）

| 软件 | 路径 | 版本 |
|---|---|---|
| QGIS | `D:\tools\QGIS` | 3.44.16 LTR，**界面已中文化** |
| CityEngine | 正在装（2022 版） | — |
| 3d-tiles-tools | `D:\tools\node-global`（已进 PATH，新终端生效） | 最新 |
| Python | `C:\Python314` | 3.14，脚本零依赖 |

机器：GTX 1060 6G / i5-12490F / 32G 内存 / D 盘剩 65G

## 两个关键约定（改了这个后段就崩）

1. **`01_procedural\models.json` 是合同**，字段固定：
   `{"id","file","height_m","floors","footprint_area_m2","bbox":[minlon,minlat,maxlon,maxlat]}`
2. **`01_procedural\rules\building_rules.json` 是规则参数表**，四类用地各一套模板 + `max_height_m` 上限。AI 介入点就是把字段映射成这里的参数。

## 这次对话先解决三件事

1. **补面**：在 QGIS 里把 200 个点 buffer 成方块（跑通流程），再手绘 8~10 个真实地块（出展示图）
2. **跑通一条规则**：CityEngine 导入 SHP，写一条最简单的体块 CGA，导出 glTF
3. **验导出**：glTF 能不能被 `3d-tiles-tools` 切成 tileset.json

## 约束

- 每天 1~1.5 小时，不熬夜
- 数据全部自造，不碰任何前公司项目资料
- 不要用 AI 编造数字，所有指标要么是脚本跑出来的，要么不写
