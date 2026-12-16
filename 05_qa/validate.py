# -*- coding: utf-8 -*-
"""质量校验：点表 vs 模型清单，输出 quality_report.md

用法：
    python validate.py --demo   # 用 data/points.csv 造一份带缺陷的假清单，验证流程
    python validate.py          # 读 ../01_procedural/models.json 做真实校验
"""
import argparse, csv, json, os, sys
from itertools import combinations

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
POINTS = os.path.join(ROOT, "data", "points.csv")
RULES = os.path.join(ROOT, "01_procedural", "rules", "building_rules.json")
MODELS = os.path.join(ROOT, "01_procedural", "models.json")
REPORT = os.path.join(BASE, "quality_report.md")


def load_points():
    if not os.path.exists(POINTS):
        sys.exit(f"缺 {POINTS}，先跑 python data/make_sample_points.py")
    with open(POINTS, encoding="utf-8-sig") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def load_rules():
    with open(RULES, encoding="utf-8") as f:
        return json.load(f)["rules"]


def load_models(demo, points):
    if not demo:
        if not os.path.exists(MODELS):
            sys.exit(f"缺 {MODELS}，加 --demo 先跑流程")
        with open(MODELS, encoding="utf-8") as f:
            return json.load(f)

    # ---- demo 模式：故意埋 4 类缺陷，证明校验器能抓到 ----
    models, ids = [], sorted(points)
    for i, pid in enumerate(ids):
        p = points[pid]
        if i in (17, 88):                      # 漏生成 2 个
            continue
        h = float(p["floors"]) * float(p["floor_height_m"])
        if i in (5, 60, 130):                  # 高度异常 3 个（层高单位写错）
            h *= 10
        lon, lat = float(p["lon"]), float(p["lat"])
        d = 0.0004
        if i in (40, 41):                      # 重叠 2 个（bbox 完全重合）
            lon = lat = 0.0
        models.append({
            "id": pid, "file": f"models/{pid}.glb",
            "height_m": round(h, 1), "floors": int(p["floors"]),
            "footprint_area_m2": 400.0,
            "bbox": [lon - d, lat - d, lon + d, lat + d],
        })
    return models


def bbox_overlap_ratio(a, b):
    """两 bbox 相交面积 / 较小者面积"""
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    if inter <= 0:
        return 0.0
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    smaller = min(area_a, area_b)
    return inter / smaller if smaller > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="用假清单跑通流程")
    args = ap.parse_args()

    points, rules = load_points(), load_rules()
    if args.demo:  # 埋 5 条字段缺失，证明这一项也能抓到
        for pid in list(sorted(points))[:5]:
            points[pid] = dict(points[pid], far="")
    models = load_models(args.demo, points)
    by_id = {m["id"]: m for m in models}

    missing = [pid for pid in points if pid not in by_id]
    extra = [mid for mid in by_id if mid not in points]
    no_attr = [pid for pid, p in points.items()
               if not p.get("use_type") or not p.get("far")]
    tall = []
    for m in models:
        p = points.get(m["id"], {})
        rule = rules.get(p.get("use_type", ""), {})
        cap = rule.get("max_height_m", 999)
        if m["height_m"] > cap or m["height_m"] <= 0:
            tall.append((m["id"], m["height_m"], cap, p.get("use_type", "?")))

    overlaps = []
    for a, b in combinations(models, 2):
        r = bbox_overlap_ratio(a["bbox"], b["bbox"])
        if r > 0.3:
            overlaps.append((a["id"], b["id"], round(r * 100, 1)))

    total_defects = len(missing) + len(extra) + len(tall) + len(overlaps) + len(no_attr)
    verdict = "通过" if total_defects == 0 else f"不通过（{total_defects} 项）"

    lines = [
        "# 质量校验报告" + ("（DEMO 数据）" if args.demo else ""),
        "",
        f"- 点表 {len(points)} 条｜生成模型 {len(models)} 个｜**结论：{verdict}**",
        "",
        "| 检查项 | 判定标准 | 命中 |",
        "|---|---|---|",
        f"| 漏生成 | 点表有、模型无 | {len(missing)} |",
        f"| 多余模型 | 模型有、点表无 | {len(extra)} |",
        f"| 高度异常 | 超规则上限或 ≤0 | {len(tall)} |",
        f"| 图斑重叠 | bbox 相交 > 30% | {len(overlaps)} |",
        f"| 字段缺失 | 缺 use_type / far | {len(no_attr)} |",
        "",
    ]
    if missing:
        lines += ["## 漏生成", "", "`" + "`, `".join(missing) + "`", ""]
    if tall:
        lines += ["## 高度异常", "", "| id | 实际 | 上限 | 用地 |", "|---|---|---|---|"]
        lines += [f"| {i} | {h} m | {c} m | {u} |" for i, h, c, u in tall]
        lines += [""]
    if overlaps:
        lines += ["## 图斑重叠", "", "| A | B | 重叠占比 |", "|---|---|---|"]
        lines += [f"| {a} | {b} | {r}% |" for a, b, r in overlaps]
        lines += [""]
    if no_attr:
        lines += ["## 字段缺失", "", "`" + "`, `".join(no_attr) + "`", ""]

    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"点表 {len(points)} 条 → 模型 {len(models)} 个")
    print(f"漏 {len(missing)}｜多 {len(extra)}｜超高 {len(tall)}｜重叠 {len(overlaps)}｜缺字段 {len(no_attr)}")
    print(f"结论：{verdict}\n报告：{REPORT}")


if __name__ == "__main__":
    main()
