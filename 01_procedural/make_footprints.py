# -*- coding: utf-8 -*-
"""points.csv → 200 个 200×200 m 方块 footprint → footprints.shp（EPSG:4547）

等价于 docs/QGIS补面操作单.md 里手点的四步，一条命令可重跑。
产出与 QGIS 手做版同字段，另加一列 height_m（层数 × 层高），规则建模直接读。

用法：python 01_procedural/make_footprints.py
"""
import os, sys
import geopandas as gpd
import pandas as pd
from shapely.geometry import box

BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE, "..", "data", "points.csv")
OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "data", "footprints.shp")
SIDE = 200.0          # 方块边长（米）
SRC_CRS, DST_CRS = "EPSG:4326", "EPSG:4547"


def main():
    df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")
    pts = gpd.GeoDataFrame(
        df, geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs=SRC_CRS
    ).to_crs(DST_CRS)

    # 基地边长按层数反推：每层 500 m²，边长限 30~80 m
    # 200×200 m 的大方块配 9~63 m 的高度，比例失真（看着像煎饼），实测截图确认过
    side = (pts["floors"] * 500.0).clip(upper=6400).pow(0.5).clip(lower=30)
    pts["geometry"] = [box(x - s / 2, y - s / 2, x + s / 2, y + s / 2)
                       for x, y, s in zip(pts.geometry.x, pts.geometry.y, side)]
    pts["height_m"] = (pts["floors"] * pts["floor_height_m"]).round(2)
    # CityEngine 读 DBF 中文会乱码（读成 '\u934f\ue100\u53e1'），规则里不要比中文——
    # 额外出一列 ASCII 用地代码给 CGA 用：R 居住 / C 商业 / I 工业 / P 公共
    pts["use_code"] = pts["use_type"].map({"居住": "R", "商业": "C", "工业": "I", "公共": "P"}).fillna("R")

    # DBF 字段名上限 10 字符，floor_height_m 会被截成 floor_heig —— 已在文档里注明
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    out = pts.drop(columns=["lon", "lat"])[["id", "use_type", "use_code", "far", "floors",
                                           "floor_height_m", "height_m", "geometry"]]
    out.to_file(OUT_PATH, encoding="utf-8")

    print(f"写出 {OUT_PATH}")
    print(f"要素 {len(out)} 个｜面积 min {out.area.min():.1f} / max {out.area.max():.1f} m²"
          f"｜height_m {out['height_m'].min():.0f}~{out['height_m'].max():.0f} m")
    print("字段：", list(out.columns))

    # 配准基准点：数据集外包围盒中心（CityEngine 导出偏移与 tileset 定位都用它）
    x0, y0, x1, y1 = out.total_bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lonlat = gpd.GeoSeries([__import__("shapely.geometry", fromlist=["Point"]).Point(cx, cy)],
                           crs=DST_CRS).to_crs(4326).iloc[0]
    center = {"cx": round(float(cx), 3), "cy": round(float(cy), 3),
              "lon": round(float(lonlat.x), 6), "lat": round(float(lonlat.y), 6)}
    import json
    with open(os.path.join(os.path.dirname(OUT_PATH), "center.json"), "w", encoding="utf-8") as f:
        json.dump(center, f, ensure_ascii=False, indent=1)
    print("配准基准（center.json）：", center)


if __name__ == "__main__":
    main()
