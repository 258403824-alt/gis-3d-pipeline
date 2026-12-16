#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""配准校验：把 tileset.json 里 root.transform 的 ECEF 平移量反算成经纬度，
   与期望坐标比对，输出米级偏差。

用法：
    python verify_registration.py tileset.json 114.030002 22.529997
    python verify_registration.py tileset.json 114.030002 22.529997 --tol 0.5

退出码：0 = 通过，1 = 超差或读不到 transform。
"""
import argparse, json, math, sys

a = 6378137.0
f = 1 / 298.257223563
b = a * (1 - f)
e2 = 1 - (b * b) / (a * a)
ep2 = (a * a) / (b * b) - 1


def ecef_to_geodetic(x, y, z):
    p = math.hypot(x, y)
    lon = math.degrees(math.atan2(y, x))
    th = math.atan2(z * a, p * b)
    lat = math.atan2(z + ep2 * b * math.sin(th) ** 3,
                     p - e2 * a * math.cos(th) ** 3)
    n = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - n
    return lon, math.degrees(lat), h


def find_transform(node):
    """在瓦片树里找第一个带 transform 的节点（通常是 root）。"""
    if not isinstance(node, dict):
        return None
    if isinstance(node.get("transform"), list) and len(node["transform"]) == 16:
        return node["transform"]
    for key in ("children", "root"):
        val = node.get(key)
        if isinstance(val, list):
            for c in val:
                t = find_transform(c)
                if t:
                    return t
        elif isinstance(val, dict):
            t = find_transform(val)
            if t:
                return t
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tileset")
    ap.add_argument("lon", type=float)
    ap.add_argument("lat", type=float)
    ap.add_argument("--tol", type=float, default=0.5, help="允许偏差 m")
    args = ap.parse_args()

    with open(args.tileset, encoding="utf-8") as fp:
        ts = json.load(fp)
    m = find_transform(ts)
    if not m:
        print("FAIL 找不到 transform：切片没有坐标（需要 createTilesetJson --cartographicPositionDegrees）")
        sys.exit(1)

    x, y, z = m[12], m[13], m[14]
    lon, lat, h = ecef_to_geodetic(x, y, z)
    dy = (lat - args.lat) * 110574.0
    dx = (lon - args.lon) * 111320.0 * math.cos(math.radians(lat))
    dist = math.hypot(dx, dy)

    print(f"反算: {lon:.6f}, {lat:.6f}  高 {h:.2f} m")
    print(f"期望: {args.lon:.6f}, {args.lat:.6f}")
    print(f"偏差: 东 {dx:+.2f} m / 北 {dy:+.2f} m / 合计 {dist:.2f} m")
    if dist <= args.tol:
        print("PASS 配准通过")
    else:
        print(f"FAIL 超差（阈值 {args.tol} m）")
        sys.exit(1)


if __name__ == "__main__":
    main()
