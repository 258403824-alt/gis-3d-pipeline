# -*- coding: utf-8 -*-
"""造 200 个虚构地块点，输出 data/points.csv（纯标准库，无依赖）"""
import csv, math, os, random

N = 200
SEED = 20261213
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.csv")

# 深圳附近的一块虚构范围
LON0, LAT0 = 114.0300, 22.5300
SPAN = 0.02

USE_TYPES = [("居住", 0.35), ("商业", 0.30), ("工业", 0.20), ("公共", 0.15)]
# 每类用地的容积率区间与层高（m）
FAR_RANGE = {"居住": (1.0, 3.5), "商业": (2.0, 5.0), "工业": (0.8, 2.0), "公共": (0.8, 2.5)}
FLOOR_H = {"居住": 3.0, "商业": 4.2, "工业": 6.0, "公共": 4.5}


def pick_use(rng):
    r, acc = rng.random(), 0.0
    for name, w in USE_TYPES:
        acc += w
        if r <= acc:
            return name
    return USE_TYPES[-1][0]


def main():
    rng = random.Random(SEED)
    rows = []
    for i in range(1, N + 1):
        use = pick_use(rng)
        lo, hi = FAR_RANGE[use]
        far = round(rng.uniform(lo, hi), 2)
        # 粗略：层数 ≈ 容积率 × 3（经验系数），至少 1 层
        floors = max(1, int(round(far * 3)))
        # 网点式排布 + 抖动，避免重叠成一坨
        col, row = (i - 1) % 20, (i - 1) // 20
        lon = LON0 + col * (SPAN / 20) + rng.uniform(-0.00005, 0.00005)
        lat = LAT0 + row * (SPAN / 10) + rng.uniform(-0.00005, 0.00005)
        rows.append({
            "id": f"P{i:04d}",
            "use_type": use,
            "far": far,
            "floors": floors,
            "floor_height_m": FLOOR_H[use],
            "lon": f"{lon:.6f}",
            "lat": f"{lat:.6f}",
        })

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"写出 {len(rows)} 行 -> {OUT}")
    print("字段：", ", ".join(rows[0].keys()))


if __name__ == "__main__":
    main()
