# -*- coding: utf-8 -*-
"""烟测用：纯标准库生成一个 40×40×30m 的盒子 GLB（Y 轴朝上，原点在底面中心）。
只为验证 glb → tileset.json → Cesium 这条链路，不是交付物。
"""
import json, struct, os

W, D, H = 40.0, 40.0, 30.0
hx, hz = W / 2, D / 2

# 8 角点（Y 为高度）
P = [(-hx, 0, -hz), (hx, 0, -hz), (hx, 0, hz), (-hx, 0, hz),
     (-hx, H, -hz), (hx, H, -hz), (hx, H, hz), (-hx, H, hz)]
FACES = [(0, 1, 2), (0, 2, 3),      # 底
         (4, 6, 5), (4, 7, 6),      # 顶
         (0, 4, 5), (0, 5, 1),      # 北
         (1, 5, 6), (1, 6, 2),      # 东
         (2, 6, 7), (2, 7, 3),      # 南
         (3, 7, 4), (3, 4, 0)]      # 西

pos = b"".join(struct.pack("<3f", *p) for p in P)
idx = b"".join(struct.pack("<3H", *f) for f in FACES)
idx += b"\x00\x00"  # 4 字节对齐
buf = pos + idx

positions = [c for p in P for c in p]
mins = [min(positions[i::3]) for i in range(3)]
maxs = [max(positions[i::3]) for i in range(3)]

gltf = {
    "asset": {"version": "2.0", "generator": "smoke-test"},
    "scene": 0,
    "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "name": "smoke_box"}],
    "meshes": [{"name": "box", "primitives": [{
        "attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
    "materials": [{"name": "smoke", "pbrMetallicRoughness": {
        "baseColorFactor": [0.75, 0.62, 0.45, 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.9},
        "doubleSided": True}],
    "accessors": [
        {"bufferView": 0, "componentType": 5126, "count": len(P), "type": "VEC3",
         "min": mins, "max": maxs},
        {"bufferView": 1, "componentType": 5123, "count": len(FACES) * 3, "type": "SCALAR"},
    ],
    "bufferViews": [
        {"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
        {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx), "target": 34963},
    ],
    "buffers": [{"byteLength": len(buf)}],
}

js = json.dumps(gltf, separators=(",", ":")).encode()
js += b" " * ((4 - len(js) % 4) % 4)
out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(buf))
out += struct.pack("<I4s", len(js), b"JSON") + js
out += struct.pack("<I4s", len(buf), b"BIN\x00") + buf

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke_box.glb")
with open(path, "wb") as f:
    f.write(out)
print(f"{path}  {len(out)} bytes  {W}x{D}x{H}m")
