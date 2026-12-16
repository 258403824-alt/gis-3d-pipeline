# -*- coding: utf-8 -*-
"""footprints.shp → 01_procedural/models.json（合同文件，05_qa/validate.py 读它）

固定字段：id / file / height_m / floors / footprint_area_m2 / bbox
附加字段：use_type / use_code / far / center（点模型弹属性用，validate 不依赖）
"""
import os, json
import geopandas as gpd

BASE = os.path.dirname(os.path.abspath(__file__))
SHP = os.path.join(BASE, "data", "footprints.shp")
OUT = os.path.join(BASE, "models.json")

g = gpd.read_file(SHP)
g4326 = g.to_crs(4326)

rows = []
for (i, r), (_, r2) in zip(g.iterrows(), g4326.iterrows()):
    x0, y0, x1, y1 = r2.geometry.bounds
    rows.append({
        "id": r["id"],
        "file": "models/city.glb",
        "height_m": round(float(r["height_m"]), 1),
        "floors": int(r["floors"]),
        "footprint_area_m2": round(float(r.geometry.area), 1),
        "bbox": [round(x0, 6), round(y0, 6), round(x1, 6), round(y1, 6)],
        # ↓ 附加字段（弹属性面板用）
        "use_type": r["use_type"],
        "use_code": r["use_code"],
        "far": float(r["far"]),
        "center": [round((x0 + x1) / 2, 6), round((y0 + y1) / 2, 6)],
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

print(f"写出 {OUT}｜{len(rows)} 条｜面积 {min(r['footprint_area_m2'] for r in rows):.0f}"
      f"~{max(r['footprint_area_m2'] for r in rows):.0f} m²")
