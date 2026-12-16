#!/usr/bin/env bash
# 重启 CityEngine 到 demo B 自动化 workspace，启动即执行 startup.py（建场景→导入→规则→导出）
# 本机默认 CE 装在 D:\tools\cityengine\...，别处用 CE_EXE 覆盖：
#   CE_EXE="/d/Program Files/ArcGIS/CityEngine2025.0/CityEngine.exe" bash run_ce.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"                    # .../01_procedural/ce_workspace
CE="${CE_EXE:-D:/tools/cityengine/cityengine2025/CityEngine2025.0/CityEngine.exe}"
# CityEngine 是 Windows 原生程序，要的是反斜杠路径
W="$(cygpath -w "$HERE" 2>/dev/null || echo "$HERE")"
LOG="$HERE/run.log"
SCENE="$HERE/demo_b/scenes/demo_b.cej"

powershell -NoProfile -Command "Get-Process CityEngine -ErrorAction SilentlyContinue | Stop-Process -Force" 2>/dev/null
rm -f "$LOG" "$SCENE"
sleep 2
powershell -NoProfile -Command "Start-Process -FilePath '$CE' -ArgumentList '-data','$W'"
for i in $(seq 1 80); do
  sleep 5
  if [ -f "$LOG" ] && grep -qE "ALL OK|ERROR:" "$LOG"; then break; fi
done
grep -vE "scripting module|generateModels -> \[" "$LOG" 2>/dev/null | tail -25 || echo "(no log)"
grep -q "ALL OK" "$LOG" 2>/dev/null
