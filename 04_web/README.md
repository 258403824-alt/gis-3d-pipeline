# 04_web：配准 + 属性展示

```bash
python -m http.server 8080
# 打开 http://localhost:8080
```

## 配准的全部秘密

模型本身**没有坐标**。它飘不飘，只取决于 `index.html` 顶部这个配置：

```js
const CONFIG = {
  lon: 114.0300,   // 拍摄点或地块中心的经度
  lat: 22.5300,    // 纬度
  height: 0,       // 离地高度（米）
  heading: 0,      // 模型朝向（度，顺时针）
  tilesetUrl: './tiles/tileset.json'
};
```

## 验收

- 模型压在天地图的建筑轮廓上，边缘偏差 < 5m
- 点模型能弹属性
- 换一个真实施工坐标点，模型跟着走（说明配准是参数化的，不是硬编码）
