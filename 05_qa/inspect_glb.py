# -*- coding: utf-8 -*-
"""glb 几何体检：三角形数、三角形法向倾角分布（平/斜/直）、整体包围盒、材质数

用法：python 05_qa/inspect_glb.py 03_tiles/city.glb
用来验证 CGA 各分支真的生效：gable 屋顶 → 斜面；parapet/podium → 多边形数上涨。
"""
import json, struct, sys
import numpy as np

path = sys.argv[1] if len(sys.argv) > 1 else "03_tiles/city.glb"
b = open(path, "rb").read()
jlen, = struct.unpack("<I", b[12:16])
j = json.loads(b[20:20 + jlen])
blob = b[20 + jlen + 8:]


def view(ai, dtype, vec3=True):
    a = j["accessors"][ai]
    bv = j["bufferViews"][a["bufferView"]]
    off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    n = a["count"]
    arr = np.frombuffer(blob, dtype=dtype, count=n * (3 if vec3 else 1), offset=off)
    return arr.reshape(n, 3) if vec3 else arr


tilts, tris = [], 0
mn = np.full(3, 1e9)
mx = np.full(3, -1e9)
for m in j["meshes"]:
    for p in m["primitives"]:
        pos = view(p["attributes"]["POSITION"], np.float32)
        mn = np.minimum(mn, pos.min(0)); mx = np.maximum(mx, pos.max(0))
        if "indices" in p:
            ia = j["accessors"][p["indices"]]
            dt = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[ia["componentType"]]
            idx = view(p["indices"], dt, vec3=False).astype(np.int64).reshape(-1, 3)
        else:
            idx = np.arange(len(pos)).reshape(-1, 3)
        t = pos[idx]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        up = np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12)
        tilts.append(np.degrees(np.arccos(np.clip(up, 0, 1))))
        tris += len(idx)

t = np.concatenate(tilts)
print(f"{path}")
print(f"  三角形 {tris}｜网格 {len(j['meshes'])}｜材质 {len(j.get('materials', []))}")
print(f"  包围盒 X {mn[0]:.1f}~{mx[0]:.1f}  Y {mn[1]:.1f}~{mx[1]:.1f}  Z {mn[2]:.1f}~{mx[2]:.1f}")
print(f"  法向倾角(与竖直轴夹角)：水平<2° {100*(t<2).mean():.1f}%｜屋面斜面 8~30° {100*((t>8)&(t<30)).mean():.2f}%｜垂直墙 >80° {100*(t>80).mean():.1f}%")
