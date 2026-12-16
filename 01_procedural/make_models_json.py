# -*- coding: utf-8 -*-
"""footprints.shp → 01_procedural/models.json（合同文件，05_qa/validate.py 读它）

固定字段：id / file / height_m / floors / footprint_area_m2 / bbox
附加字段：use_type / use_code / far / center（点模型弹属性用，validate 不依赖）
演示字段：name / usage / built_year / structure / height_class / floor_height_m /
         gfa_m2 / land_tenure_years / green_ratio_pct / parking_spots /
         fire_resistance / status
         —— 全部由 id 的 MD5 确定性派生（同一 id 每次生成同一个结果），仅作演示
"""
import os, json, hashlib
import geopandas as gpd

BASE = os.path.dirname(os.path.abspath(__file__))
SHP = os.path.join(BASE, "data", "footprints.shp")
OUT = os.path.join(BASE, "models.json")

NAMES = {
    "R": ["翠竹苑", "滨江花园", "荔园新村", "梧桐公寓", "紫荆家园", "金桂园", "香樟里", "云栖雅苑"],
    "C": ["万象城", "中环广场", "星河金融中心", "时代大厦", "天汇国际", "财富中心", "银座大厦"],
    "I": ["智造产业园", "联东产业园", "光电子产业园", "欣达科技园"],
    "P": ["实验小学", "第一中学", "人民医院", "文体中心", "图书馆", "街道服务中心", "体育中心"],
}
SUFFIX = {"R": ["{n}栋", "{n}号楼"], "C": ["A座", "B座", "C座"], "I": ["{n}号厂房", "{n}号仓库"], "P": [""]}
USAGE = {
    "R": ["普通住宅", "人才公寓", "安置房"],
    "C": ["商业综合体", "甲级写字楼", "酒店式公寓", "购物中心"],
    "I": ["标准厂房", "仓储物流", "研发车间"],
    "P": ["教育设施", "医疗卫生", "文化体育", "行政服务"],
}
STRUCT = {"R": ["剪力墙结构", "框架结构"], "C": ["框架-核心筒", "钢结构"], "I": ["门式钢架", "钢结构"], "P": ["框架结构"]}
TENURE = {"R": 70, "C": 40, "I": 50, "P": 50}

def height_class(h):
    if h < 10: return "低层"
    if h < 24: return "多层"
    if h < 50: return "小高层"
    if h <= 100: return "高层"
    return "超高层"

g = gpd.read_file(SHP)
g4326 = g.to_crs(4326)

rows = []
for (i, r), (_, r2) in zip(g.iterrows(), g4326.iterrows()):
    x0, y0, x1, y1 = r2.geometry.bounds
    code = r["use_code"]
    h = int(hashlib.md5(str(r["id"]).encode("utf-8")).hexdigest()[:8], 16)
    n = 1 + (h % 12)
    name = NAMES.get(code, ["建筑"])[h % len(NAMES.get(code, ["建筑"]))] + SUFFIX.get(code, [""])[ (h >> 4) % len(SUFFIX.get(code, [""])) ].format(n=n)
    area = round(float(r.geometry.area), 1)
    floors = int(r["floors"])
    rows.append({
        "id": r["id"],
        "file": "models/city.glb",
        "height_m": round(float(r["height_m"]), 1),
        "floors": floors,
        "footprint_area_m2": area,
        "bbox": [round(x0, 6), round(y0, 6), round(x1, 6), round(y1, 6)],
        # ↓ 附加字段（弹属性面板用）
        "use_type": r["use_type"],
        "use_code": code,
        "far": float(r["far"]),
        "center": [round((x0 + x1) / 2, 6), round((y0 + y1) / 2, 6)],
        # ↓ 演示字段（确定性派生，非真实业务数据）
        "name": name,
        "usage": USAGE.get(code, ["其他"])[h % len(USAGE.get(code, ["其他"]))],
        "built_year": 1996 + (h % 29),
        "structure": STRUCT.get(code, ["框架结构"])[h % len(STRUCT.get(code, ["框架结构"]))],
        "height_class": height_class(float(r["height_m"])),
        "floor_height_m": round(float(r["height_m"]) / max(floors, 1), 2),
        "gfa_m2": round(area * floors, 1),
        "land_tenure_years": TENURE.get(code, 50),
        "green_ratio_pct": round(25 + (h % 21), 1),
        "parking_spots": int(round(area * floors * 0.006)),
        "fire_resistance": "一级" if float(r["height_m"]) > 50 else "二级",
        "status": "在建" if (h % 23 == 0) else "已建成",
        "address": "示范区 %s 路 %d 号" % ("一二三四五六七八九"[(h >> 8) % 9], 1 + (h % 200)),
    })

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

print(f"写出 {OUT}｜{len(rows)} 条｜面积 {min(r['footprint_area_m2'] for r in rows):.0f}"
      f"~{max(r['footprint_area_m2'] for r in rows):.0f} m²")
