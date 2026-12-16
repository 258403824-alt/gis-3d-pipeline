# -*- coding: utf-8 -*-
# CityEngine 自动化入口：放在 workspace 根目录，启动时自动执行（__startup__）。
import os, sys, traceback, time

LOG = r"D:\demos\gis-3d-pipeline\01_procedural\ce_workspace\run.log"
DEMO = r"D:\demos\gis-3d-pipeline\01_procedural"
SHP = os.path.join(DEMO, "data", "footprints.shp")


def log(msg):
    f = open(LOG, "a")
    try:
        f.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), msg))
    finally:
        f.close()


def step(name, fn, retries=1, delay=3):
    log("-> " + name)
    for i in range(retries):
        try:
            r = fn()
            log("   OK %s -> %r" % (name, str(r)[:120]))
            return r
        except:
            if i == retries - 1:
                log("   FAIL %s\n%s" % (name, traceback.format_exc()))
                return None
            log("   retry %s (%d)" % (name, i + 1))
            time.sleep(delay)


def run():
    import scripting
    log("scripting module: %s" % dir(scripting))
    ce = scripting.CE()
    log("startup: CE instance ok")

    step("waitForUIIdle", ce.waitForUIIdle)
    # 关键：把 demo_b 从 CE 项目列表里摘掉再重新挂 —— 否则 Eclipse 资源层不认这个项目，
    # newFile 会报「资源 /demo_b 不存在」
    try:
        ce.removeProject("demo_b")
        log("removeProject ok")
    except:
        log("removeProject skipped")
    try:
        ce.importProject(os.path.join(DEMO, "ce_workspace", "demo_b"), False, "demo_b")
        log("importProject ok")
    except:
        log("importProject failed:\n" + traceback.format_exc())
    step("refreshWorkspace", ce.refreshWorkspace)
    log("projects=%r" % (ce.listProjects(),))
    time.sleep(2)

    # 1. 场景：有就打开，没有就新建
    scene_path = "/demo_b/scenes/demo_b.cej"
    scene_fs = os.path.join(DEMO, "ce_workspace", "demo_b", "scenes", "demo_b.cej")
    if os.path.exists(scene_fs):
        scene = step("openFile", lambda: ce.openFile(scene_path), retries=3, delay=4)
    else:
        scene = step("newFile", lambda: ce.newFile(scene_path), retries=4, delay=5)
    log("scene=%r" % (scene,))
    step("waitForUIIdle2", ce.waitForUIIdle)

    # 3. 导入 SHP（场景里已有 shape 就跳过，避免重复导入）
    shapes = ce.getObjectsFrom(ce.scene, ce.isShape)
    if not shapes:
        ce.setSceneCoordSystem("+proj=tmerc +lat_0=0 +lon_0=114 +k=1 +x_0=500000 +y_0=0 +ellps=GRS80 +units=m +no_defs")
        imp = scripting.SHPImportSettings()
        step("importFile", lambda: ce.importFile(SHP, imp), retries=2, delay=5)
        step("waitForUIIdle3", ce.waitForUIIdle)
        shapes = ce.getObjectsFrom(ce.scene, ce.isShape)
    log("shapes=%d" % len(shapes))
    if not shapes:
        return

    # 4. 赋规则
    step("setRuleFile", lambda: ce.setRuleFile(shapes, "/demo_b/rules/building_block.cga", True))
    step("setStartRule", lambda: ce.setStartRule(shapes, "Footprint"))
    log("diag ruleFile=%r startRule=%r" % (ce.getRuleFile(shapes[0]), ce.getStartRule(shapes[0])))
    for a in ("id", "use_code", "floors", "height_m"):
        step("attrSource:" + a, lambda a=a: ce.setAttributeSource(shapes, a, "OBJECT"))
    log("diag vals: use_type=%r heights=%r %r src=%r" % (
        ce.getAttribute(shapes[0], "use_type"), ce.getAttribute(shapes[0], "height_m"),
        ce.getAttribute(shapes[1], "use_type"), ce.getAttributeSource(shapes[0], "use_type")))

    # 5. 生成
    step("generateModels", lambda: ce.generateModels(shapes, True))
    step("waitForUIIdle4", ce.waitForUIIdle)

    # 6. 导出 glTF 单 glb，以数据集中心为零点（偏移量从 data/center.json 读）
    def do_export():
        import json
        cf = json.load(open(os.path.join(DEMO, "data", "center.json")))
        cx, cy = cf["cx"], cf["cy"]
        log("center=(%.2f, %.2f) lonlat=(%.6f, %.6f)" % (cx, cy, cf["lon"], cf["lat"]))
        s = scripting.GLTFExportModelSettings()
        s.setOutputPath(ce.toFSPath("/demo_b/models"))
        s.setBaseName("city")
        s.setOutputFormat("GLTF_GLB_WITH_SINGLE_BUFFER")
        s.setFileGranularity("MEMORY_BUDGET")
        # 注意轴序：这个数组是导出后 glTF 的 (X, Y上, Z)，不是场景的 (x, y, z)
        s.setGlobalOffset([-cx, 0.0, cy])
        return ce.export(shapes, s)
    step("export", do_export)
    step("waitForUIIdle5", ce.waitForUIIdle)
    step("saveFile", ce.saveFile)


if __name__ == "__startup__":
    if os.path.exists(LOG):
        os.remove(LOG)
    try:
        run()
        log("ALL OK")
    except:
        log("ERROR:\n" + traceback.format_exc())
