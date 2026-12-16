# QGIS 补面操作单（10 分钟，一次点完）

> 目标产物：`01_procedural/data/footprints.shp` — 200 个 200×200 m 方块，带原始属性，CRS = EPSG:4547。
> 界面是中文版 QGIS 3.44 LTR，`D:\tools\QGIS`。

---

## 为什么要改成"矩形"而不是"缓冲区"

准备清单里写的是「固定距离缓冲区 100m」——那样出来的是**圆**（200 边形近似），
CityEngine 拉伸圆面会得到圆柱体，不像楼。要方块就用**矩形**工具，输出正好 200×200 m，面积 40 000 m²。

还有一条硬规矩：**先投影，再做矩形**。在 EPSG:4326 里填"200 米"，QGIS 会当成 **200 度**，出来的方块能盖住半个地球。

---

## 第 1 步 导入 CSV（约 1 分钟）

1. 菜单 `图层` → `添加图层` → `添加分隔文本图层…`
2. 文件名：`D:\demos\gis-3d-pipeline\data\points.csv`
3. 文件格式 `CSV`，编码 `UTF-8`，勾选「首行为字段名」
4. 几何图形定义：`点坐标`，X 字段 `lon`，Y 字段 `lat`，几何图形 CRS 搜 `4326`
5. 添加 → 图层名改成 `points_4326`

## 第 2 步 投影到米制（约 1 分钟）

1. 右键 `points_4326` → `导出` → `要素另存为…`
2. 格式 `ESRI Shapefile`，文件名 `D:\demos\gis-3d-pipeline\01_procedural\data\points.shp`
3. CRS 下拉里点「选择 CRS」，搜 `4547`，选 **CGCS2000 / 3-degree Gauss-Kruger CM 114E**
4. 勾「添加保存的文件到地图」，确定 → 图层名改成 `points_4547`

> 4547 是 CM 114E 不带带号；若和影像对不上（差 500km 那种），换成 `4548`（带 38 带号）再试。

## 第 3 步 点 → 方块（约 2 分钟）

1. 菜单 `处理` → `工具箱`（Ctrl+Alt+T），搜索框输入「矩形」
2. 选 `矢量几何` → **矩形、椭圆、菱形**
3. 参数：
   - 输入图层 `points_4547`
   - 形状 **矩形**
   - 宽度 **200**、高度 **200**（单位跟着图层 CRS，即米）
   - 旋转 **0**、分段 **1**
   - 输出：右上角选「保存到文件」→ `D:\demos\gis-3d-pipeline\01_procedural\data\footprints.shp`
4. 运行 → 图层名改成 `footprints`

## 第 4 步 三眼验收（关键，别跳）

1. **行数**：右键 `footprints` → `打开属性表` → 左下角应显示 `要素总数: 200`
2. **面积**：属性表里点 `字段计算器`（Ctrl+I）→ 勾「新建字段」`area_m2`，类型 `十进制数(实数)`，表达式填 `$area` → 确定。
   结果应该全是 **40000** 左右（±1 以内）
3. **属性没丢**：`use_type`、`floors`、`floor_height_m` 三列都在，中文没变问号
   （变问号 = 编码问题：右键图层 → 属性 → 数据源编码改 `UTF-8`，或导出时在「图层选项」里加 `ENCODING=UTF-8`）

命令行复核（PowerShell）：

```powershell
D:\tools\QGIS\bin\ogrinfo.exe -al -so D:\demos\gis-3d-pipeline\01_procedural\data\footprints.shp
```

看到 `Feature Count: 200`、`Extent` 是几公里见方、`Geometry: Polygon` 就算过。

## 第 5 步（可选，出图用）手绘 8~10 个真实地块

1. 浏览器面板 → `XYZ Tiles` → 右键 `新建连接`
   URL 填：`https://webst01.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}`
   （QGIS 不支持 `{s}` 通配，子域必须写死一个）→ 最大缩放级别 18
2. 双击这个连接，地图上出现高德影像，缩到深圳某片区
3. `图层` → `创建图层` → `新建临时图元图层…` → 几何类型 **多边形**，CRS `4547`
4. 工具栏选 `添加多边形要素`，对着楼的外轮廓点一圈，右键闭合 → 弹出属性框，填：
   `id`（H001…）、`use_type`（居住/商业/工业/公共）、`floors`、`floor_height_m`
5. 画完 → 右键图层 → `导出` → `要素另存为…` → 追加进 `footprints.shp`

> 手绘地块别超过 8 个顶点，也别画出凹角。规则建模阶段几何越简单，问题越少出在几何上。

---

## 下一步（等 CityEngine）

`footprints.shp` 导出后：
1. CityEngine 新建场景，坐标系选 `CGCS2000 / 3-degree GK CM 114E`
2. `File → Import → Shapes`，导入 `footprints.shp`，属性表会自动带进 `id / use_type / floors / floor_height_m`
3. 一个地块一条 CGA 规则 → 导 glTF

导出后用这条命令切片，**配准一次到位**（`--cartographicPositionDegrees` 填地块中心经纬度）：

```powershell
3d-tiles-tools createTilesetJson -i export\models.glb -o ..\04_web\tiles\tileset.json `
  --cartographicPositionDegrees 114.0355 22.5302 0 -f
```

页面上 `CONFIG.georeferenced` 保持 `true`（切片自带坐标，页面不要再套模型矩阵）。
