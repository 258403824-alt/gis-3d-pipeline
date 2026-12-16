#!/usr/bin/env bash
# 一条命令重跑 Demo B 全链路：
#   points.csv → footprints.shp → CityEngine 规则建模 → glb → 3D Tiles → 上线目录 → 质检报告
# 用法：bash run_demo_b.sh   （在仓库根目录；Windows 用 git-bash）
set -eu
cd "$(dirname "$0")"
ROOT="$(pwd)"

# Python：本机固定路径 > 环境变量 > PATH 里的 python3/python
if [ -z "${PY:-}" ]; then
  if [ -x /c/Python314/python.exe ]; then PY=/c/Python314/python.exe; else PY=python3; fi
fi
# 3d-tiles-tools（npm i -g 3d-tiles-tools）；本机默认装在 D:\tools\node-global
command -v 3d-tiles-tools >/dev/null 2>&1 || export PATH="/d/tools/node-global:$PATH"

# 点表被 .gitignore 排除了，首次克隆靠脚本复现（固定随机种子）
[ -f data/points.csv ] || $PY data/make_sample_points.py

echo "== 1/5 补面 =="
$PY 01_procedural/make_footprints.py 2>&1 | grep -vE "Warning|to_file|ogr_write"

echo "== 2/5 CityEngine 规则建模 + 导出 glb =="
cp 01_procedural/rules/building_block.cga 01_procedural/ce_workspace/demo_b/rules/building_block.cga
# CityEngine 的 texture() 路径相对于工程 assets 目录，不是规则文件目录
mkdir -p 01_procedural/ce_workspace/demo_b/assets/facades
cp 01_procedural/rules/textures/*.png 01_procedural/ce_workspace/demo_b/assets/facades/
bash 01_procedural/ce_workspace/run_ce.sh

echo "== 3/5 拷贝 glb =="
mkdir -p 01_procedural/models
cp 01_procedural/ce_workspace/demo_b/models/city_0.glb 01_procedural/models/city.glb
cp 01_procedural/models/city.glb 03_tiles/city.glb

echo "== 4/5 切片 + 上线 =="
read LON LAT <<<"$($PY -c "import json;c=json.load(open('01_procedural/data/center.json',encoding='utf-8'));print(c['lon'],c['lat'])")"
3d-tiles-tools createTilesetJson -i 03_tiles/city.glb -o 03_tiles/tileset.json \
  --cartographicPositionDegrees "$LON" "$LAT" 0 -f 2>&1 | tail -1
mkdir -p 04_web/tiles
cp 03_tiles/city.glb 03_tiles/tileset.json 04_web/tiles/

echo "== 5/5 模型清单 + 质检报告 =="
$PY 01_procedural/make_models_json.py
mkdir -p 04_web/data
cp 01_procedural/models.json 04_web/data/models.json
$PY 05_qa/validate.py
echo "完成：$ROOT/04_web/index.html（CONFIG.georeferenced=true，lon=$LON lat=$LAT）"
echo "看效果：cd 04_web && $PY -m http.server 8080 → http://127.0.0.1:8080/index.html"
