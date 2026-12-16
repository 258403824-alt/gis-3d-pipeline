# 03_tiles：模型 → 3D Tiles

两个 demo 共用这里。输入 `.glb`，输出 `tiles/tileset.json`。

## 路线 A：本地切片（推荐，免费、可离线）

```bash
# 工具已装在 D:\tools\node-global（用户 PATH 已含，新终端生效）
# 注意：没有 glbToTileset 这个子命令，正确的是 createTilesetJson

# glb → 3D Tiles（带地理定位参数，配准一步到位）
3d-tiles-tools createTilesetJson `
  -i .\model.glb `
  -o .\tiles\tileset.json `
  --cartographicPositionDegrees 114.93 25.38 0 `
  --rotationDegrees 0 0 0
```

`--cartographicPositionDegrees` 吃「经度 纬度 高度(米)」，`--rotationDegrees` 吃「heading pitch roll」。
坐标写进 tileset 之后，**页面里就不要再套 modelMatrix**，否则坐标套两遍会偏几公里。

或 obj2tiles：

```bash
pip install obj2tiles
obj2tiles model.obj -o ./tiles
```

## 路线 B：Cesium ion（快，但依赖在线服务）

上传 `.glb` → 自动切片 → 拿 `assetId` → 页面里用 `Cesium3DTileset.fromIonAssetId(id)`。

## 验收

- `tileset.json` 能在 Cesium 里加载
- 切片后总大小 ≤ 原模型 1.5 倍（超了说明简化没做好）
