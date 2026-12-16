# -*- coding: utf-8 -*-
"""把同一份 city.glb 重新定位到任意经纬度（验收判据 4：换坐标模型跟着走，页面代码不动）

用法：
    python 03_tiles/relocate.py 114.9300 25.3860     # 例：搬到信丰县城
    python 03_tiles/relocate.py --home               # 回到中心点（data/center.json）
"""
import json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TILES = os.path.join(ROOT, "03_tiles")
WEB_TILES = os.path.join(ROOT, "04_web", "tiles")
CENTER = os.path.join(ROOT, "01_procedural", "data", "center.json")
TOOL = "3d-tiles-tools"  # 在 PATH 里（D:\tools\node-global）

args = sys.argv[1:]
if not args:
    print(__doc__)
    sys.exit(1)
if args[0] == "--home":
    c = json.load(open(CENTER, encoding="utf-8"))
    lon, lat = c["lon"], c["lat"]
else:
    lon, lat = float(args[0]), float(args[1])

env = dict(os.environ)
env["PATH"] = r"D:\tools\node-global;" + env.get("PATH", "")

cmd = [TOOL, "createTilesetJson", "-i", os.path.join(TILES, "city.glb"),
       "-o", os.path.join(TILES, "tileset.json"),
       "--cartographicPositionDegrees", str(lon), str(lat), "0", "-f"]
r = subprocess.run(cmd, env=env, capture_output=True, text=True, shell=True)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip())

for name in ("tileset.json", "city.glb"):
    shutil.copy2(os.path.join(TILES, name), os.path.join(WEB_TILES, name))
print(f"已定位到 {lon}, {lat} → 04_web/tiles/tileset.json（页面 CONFIG 不用改，zoomTo 会跟着走）")
