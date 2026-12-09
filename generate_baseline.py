#!/usr/bin/env python3
"""Generate the scene-baseline specification and validate every referenced file.

The document ("reference baseline / layer tree / named views") is derived from
the LAYER_GROUPS, VIEWS and REQUIRED_FILES tables below. Because the same tables
drive both the Markdown and the validation, the specification can never drift
from the files that actually exist on disk.

Honesty constraints (aligned with records/execution-evidence.md):
  * The baseline is ONE PNG perspective view, NOT a Rhino .3dm. There is no
    BRep / geometry count and no UnitSystem to declare.
  * Plan / Section / Elevation / AXO are inferred views, not strict model
    exports; Section is a cutaway *representation*, not a Rhino ClippingPlane.
  * Surrounding city blocks are generated context, not surveyed site data.
  * Output is 1920x1170 (~1.64:1), i.e. approximately, not exactly, 16:10.
  * config.json "version" stays "v4" because render.py packages the daylight
    five-view set; the primary presentation style is v5 (golden-hour sunset).

Usage:
    python3 scripts/generate_baseline.py --check          # validate only
    python3 scripts/generate_baseline.py                  # write spec + report
    python3 scripts/generate_baseline.py --force          # overwrite existing spec
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


PRIMARY_STYLE_VERSION = "v5"          # 黄昏暖光 / 深灰金属 + 暖木（主风格）
DAY_VERSION = "v4"                    # config.json 驱动的日间五图种
PRIMARY_STYLE_LABEL = "黄昏暖光 / 深灰金属 + 暖木"
OUTPUT_SIZE = (1920, 1170)
LOCK_IDS = [f"A{i}" for i in range(1, 11)]

# 投影 -> 几何来源（显式声明，避免由"是否存在黄昏图"反推）
GEOMETRY_MODE: dict[str, str] = {
    "fixed_camera_perspective": "固定机位锁定 / 生成式同风格转绘",
    "parallel_axonometric": "推断补全（单张透视图，平行轴测）",
    "orthographic_top": "推断正俯视 / 生成式同风格转绘",
    "orthographic_elevation": "推断正立面 / 生成式同风格转绘",
    "section_cutaway": "推断剖切式表现（非严格模型剖切）",
    "oblique_aerial_45": "生成式新机位（主体锚点锁定）",
    "three_quarter_rear": "生成式新机位（主体锚点锁定）",
    "low_angle_upward": "生成式新机位（主体锚点锁定）",
}


class BaselineError(RuntimeError):
    pass


# --------------------------------------------------------------------------
# Single source of truth
# --------------------------------------------------------------------------

BASELINE = {
    "path": "examples/input/base_perspective.png",
    "size": (1652, 858),
    "kind": "单张建筑模型透视图 PNG，由需求方提供",
    "note": (
        "非 Rhino .3dm，无 UnitSystem 与 BRep / 几何计数；"
        "场景语义以 examples/input/lock-list.txt 的 A1–A10 为准；"
        "Plan / Section / Elevation / AXO 使用 examples/input/inferred/ 下的推断底图。"
    ),
}

LAYER_GROUPS: list[dict[str, Any]] = [
    {
        "prefix": "01_Locked",
        "title": "锁定图层",
        "rule": "9 个子层，绝不修改",
        "layers": [
            {"name": "Site_Road", "note": "深灰沥青车行马路，白色车道分隔线、轮胎磨痕、路缘石", "anchors": ["A5"]},
            {"name": "Site_Sidewalk", "note": "人行道与路缘石，保持建筑前方与右侧位置关系", "anchors": ["A5", "A6"]},
            {"name": "Red_Flyover_Ramp", "note": "鲜红架空环形匝道：明显离地高度、可见桥墩、坡度与护栏，接到右侧平台", "anchors": ["A4"]},
            {"name": "Building_Structure", "note": "主体建筑外轮廓、可见层数、底部架空柱网与柱位节奏", "anchors": ["A1", "A2"]},
            {"name": "Building_Window_Grid", "note": "横向带窗 / 玻璃幕墙与竖向窗梃，保持原图窗格密度与节奏", "anchors": ["A3"]},
            {"name": "Roof_Garden", "note": "前景绿色景观区、右侧条带状绿化与几何屋顶花园的空间关系", "anchors": ["A6"]},
            {"name": "Human_Figures", "note": "人物 H1–H3，尺度与建筑协调，脚底落在对应地面或楼面，姿态随投影变化", "anchors": ["A7"]},
            {"name": "Vehicles", "note": "少量尺度准确、车轮接触路面的车辆，不遮挡主入口与主要通道", "anchors": ["A8"]},
            {"name": "Context_CityBlocks", "note": "周边街区、行道树、路灯、远处天际线与车流，四边填满、无空白雾面", "anchors": ["A9", "A10"]},
        ],
    },
    {
        "prefix": "02_Variable",
        "title": "可变图层",
        "rule": "允许的材料 / 时段覆盖",
        "layers": [
            {"name": "Facade_Metal_Fins", "note": "深炭灰金属竖鳍，v5 主风格默认", "anchors": []},
            {"name": "Facade_WarmWood_Cladding", "note": "暖木 / 铜色格栅，v5 主风格默认", "anchors": []},
            {"name": "Glass_CurtainWall", "note": "玻璃幕墙，映夕照与室内暖光；日间轮次为浅色混凝土 + 玻璃", "anchors": []},
            {"name": "Sky_And_Light", "note": "橙红晚霞云层、暖色轮廓光与方向一致的长阴影；T2 为主风格", "anchors": []},
            {"name": "Paving_Accent", "note": "铺装点缀；不得把马路替换为浅色广场铺装", "anchors": []},
        ],
    },
    {
        "prefix": "99_Tools",
        "title": "工具图层",
        "rule": "仅用于出图定位，不进入成品语义",
        "layers": [
            {"name": "Section_Clip_AA", "note": "隐藏参考面，用于 Section 剖切定位；本项目为推断剖切式表现，不是 Rhino ClippingPlane", "anchors": []},
        ],
    },
]

VIEWS: list[dict[str, Any]] = [
    {
        "id": "Perspective_Main", "projection": "fixed_camera_perspective",
        "desc": "固定机位 30mm 移轴透视：建筑主体、红色架空匝道、马路车辆、H1–H3 与四边城市环境",
        "day": "examples/output/run08/Perspective_v4_01.png",
        "sunset": "examples/output/run09/Sunset_FixedView_v5_01.png",
    },
    {
        "id": "Perspective_StreetLevel", "projection": "fixed_camera_perspective",
        "desc": "街道低角度人视新机位，前景为沥青马路、亮灯车辆与行人",
        "day": None,
        "sunset": "examples/output/run09/Sunset_StreetLevel_v5_01.png",
    },
    {
        "id": "AXO_Iso", "projection": "parallel_axonometric",
        "desc": "平行等距轴测视图，红色匝道保持架空高差与桥墩",
        "day": "examples/output/run08/AXO_v4_01.png",
        "sunset": None,
    },
    {
        "id": "Plan_Top", "projection": "orthographic_top",
        "desc": "正交平面俯视图，人物与车辆按俯视投影表达",
        "day": "examples/output/run08/Plan_v4_01.png",
        "sunset": "examples/output/run09/Sunset_TopDown_v5_01.png",
    },
    {
        "id": "Elevation_Front", "projection": "orthographic_elevation",
        "desc": "正面平视正交立面，保持窗户分格与匝道高差",
        "day": "examples/output/run08/Elevation_v4_01.png",
        "sunset": "examples/output/run09/Sunset_Frontal_v5_01.png",
    },
    {
        "id": "Section_AA", "projection": "section_cutaway",
        "desc": "沿 X=0.0 向东望的剖切式视图，推断补全，非严格模型剖切",
        "day": "examples/output/run08/Section_v4_01.png",
        "sunset": None,
    },
    {
        "id": "Aerial45_NE", "projection": "oblique_aerial_45",
        "desc": "对侧 45° 高位鸟瞰，完整展现环形匝道与屋顶花园",
        "day": None,
        "sunset": "examples/output/run09/Sunset_Aerial45_v5_01.png",
    },
    {
        "id": "RearSide_3Q", "projection": "three_quarter_rear",
        "desc": "后侧三分之四视角，红色匝道向画面纵深收束",
        "day": None,
        "sunset": "examples/output/run09/Sunset_RearSide_v5_01.png",
    },
    {
        "id": "UnderRamp_Low", "projection": "low_angle_upward",
        "desc": "高架桥下仰视，红色桥体与桥墩占据前景上方",
        "day": None,
        "sunset": "examples/output/run09/Sunset_UnderRamp_v5_01.png",
    },
]

# (relative path, purpose, required, expected_size)
# expected_size=None -> skip size assertion; otherwise (w, h)
REQUIRED_FILES: list[tuple[str, str, bool, tuple[int, int] | None]] = [
    ("examples/input/base_perspective.png", "唯一几何依据：需求方透视图", True, (1652, 858)),
    ("examples/input/lock-list.txt", "A1–A10 最终语义锁定清单", True, None),
    ("examples/input/inferred/plan_base.png", "Plan 推断底图", True, None),
    ("examples/input/inferred/section_base.png", "Section 推断底图", True, None),
    ("examples/input/inferred/elevation_base.png", "Elevation 推断底图", True, None),
    ("examples/input/inferred/axo_base.png", "AXO 推断底图", True, None),
    ("examples/output/run08/Plan_v4_01.png", "v4 日间 Plan", True, OUTPUT_SIZE),
    ("examples/output/run08/Section_v4_01.png", "v4 日间 Section", True, OUTPUT_SIZE),
    ("examples/output/run08/Elevation_v4_01.png", "v4 日间 Elevation", True, OUTPUT_SIZE),
    ("examples/output/run08/AXO_v4_01.png", "v4 日间 AXO", True, OUTPUT_SIZE),
    ("examples/output/run08/Perspective_v4_01.png", "v4 日间 Perspective", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_FixedView_v5_01.png", "v5 主风格固定机位", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_TopDown_v5_01.png", "v5 俯视", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_StreetLevel_v5_01.png", "v5 街道低角度", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_Frontal_v5_01.png", "v5 正面平视", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_Aerial45_v5_01.png", "v5 45° 鸟瞰", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_RearSide_v5_01.png", "v5 后侧三分之四", True, OUTPUT_SIZE),
    ("examples/output/run09/Sunset_UnderRamp_v5_01.png", "v5 桥下仰视", True, OUTPUT_SIZE),
    ("examples/output/run05/run_manifest.json", "render.py 打包清单", True, None),
    ("assets/compare_v5_preview.png", "v5 锚点对照页", True, None),
    ("../FinalPresentation/FinalPresentation.pptx", "13 页汇报 PPTX", True, None),
    ("../FinalPresentation/FinalPresentation.pdf", "13 页汇报 PDF", True, None),
]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def png_size(path: Path) -> tuple[int, int]:
    """Read PNG dimensions from the IHDR header without Pillow dependency."""
    if not path.is_file():
        raise BaselineError(f"PNG file not found: {path}")
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise BaselineError(f"Not a valid PNG file: {path}")
    return int.from_bytes(header[16:20], "big"), int.from_bytes(header[20:24], "big")


def digest(path: Path, length: int = 12) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()[:length]


def rel(base: Path, path: Path) -> str:
    try:
        return path.relative_to(base).as_posix()
    except ValueError:
        return path.as_posix()


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------

def validate(base: Path, config: dict[str, Any] | None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    checked: list[dict[str, str]] = []

    for relpath, purpose, required, expected in REQUIRED_FILES:
        path = (base / relpath).resolve()
        if not path.is_file():
            line = f"MISSING  {relpath}  ({purpose})"
            (errors if required else warnings).append(line)
            checked.append({"path": relpath, "status": "MISSING", "purpose": purpose})
            continue
        size = ""
        if expected is not None:
            try:
                w, h = png_size(path)
                size = f"{w}x{h}"
                if (w, h) != expected:
                    errors.append(f"SIZE     {relpath}  expected {expected[0]}x{expected[1]}, got {w}x{h}")
            except BaselineError as exc:
                errors.append(f"BADPNG   {relpath}  {exc}")
        checked.append({"path": relpath, "status": "OK", "size": size,
                        "sha256": digest(path), "purpose": purpose})

    # Lock-list must contain the complete final semantic set A1..A10.
    lock_list = base / "examples/input/lock-list.txt"
    if lock_list.is_file():
        text = lock_list.read_text(encoding="utf-8")
        missing_ids = [k for k in LOCK_IDS if k not in text]
        if missing_ids:
            errors.append(f"LOCKLIST missing anchors: {', '.join(missing_ids)}")
    else:
        errors.append("LOCKLIST file not found: examples/input/lock-list.txt")

    # Cross-check config.json paths (optional, warn-only).
    if config is not None:
        for key in ("source_image", "lock_list"):
            value = config.get(key)
            if value and not (base / value).is_file():
                warnings.append(f"CONFIG    config.json -> {key} = {value} not found on disk")

    # Layer table -> all anchors must exist and be covered.
    covered = {a for g in LAYER_GROUPS for layer in g["layers"] for a in layer["anchors"]}
    not_covered = [k for k in LOCK_IDS if k not in covered]
    if not_covered:
        errors.append(f"LAYERS    no locked layer covers: {', '.join(not_covered)}")
    for g in LAYER_GROUPS:
        for layer in g["layers"]:
            for a in layer["anchors"]:
                if a not in LOCK_IDS:
                    errors.append(f"LAYERS    unknown anchor {a} in {g['prefix']}::{layer['name']}")

    # Views must point at real files, and every projection needs an explicit
    # geometry-mode declaration (so the spec never guesses one).
    for view in VIEWS:
        if view["projection"] not in GEOMETRY_MODE:
            errors.append(f"VIEWS     {view['id']} has undeclared projection: {view['projection']}")
        if not view["day"] and not view["sunset"]:
            errors.append(f"VIEWS     {view['id']} references no output file")
        for key in ("day", "sunset"):
            value = view[key]
            if value and not (base / value).is_file():
                errors.append(f"VIEWS     {view['id']}.{key} -> {value} not found")

    return {"errors": errors, "warnings": warnings, "checked": checked}


# --------------------------------------------------------------------------
# Markdown generation (fully derived from the tables above)
# --------------------------------------------------------------------------

def layer_count() -> int:
    return sum(len(g["layers"]) for g in LAYER_GROUPS)


def build_markdown(base: Path, config: dict[str, Any] | None) -> str:
    baseline_path = BASELINE["path"]
    baseline_size = f"{BASELINE['size'][0]}×{BASELINE['size'][1]}"
    config_version = config.get("version", DAY_VERSION) if config else DAY_VERSION
    lines: list[str] = []

    lines.append(
        f"参考基线 `{baseline_path}`（{BASELINE['kind']}，{baseline_size}；{BASELINE['note']}）。"
    )
    lines.append("")
    lines.append(f"> 本文件由 `scripts/generate_baseline.py` 依据同一份数据表生成。"
                 f"主风格：{PRIMARY_STYLE_LABEL}（{PRIMARY_STYLE_VERSION}）；"
                 f"`config.json` 的 `version` 为 `{config_version}`，"
                 f"因为它驱动 `render.py` 打包日间五图种，两版不互相覆盖。")
    lines.append("")
    lines.append(f"## 图层结构（{layer_count()} 层）")
    lines.append("")
    for group in LAYER_GROUPS:
        lines.append(f"### {group['title']}（`{group['prefix']}:*` — {group['rule']}）")
        lines.append("")
        for layer in group["layers"]:
            anchors = ""
            if layer["anchors"]:
                anchors = "；对应锁定项 " + "、".join(f"`{a}`" for a in layer["anchors"])
            lines.append(f"- `{group['prefix']}::{layer['name']}`（{layer['note']}{anchors}）")
        lines.append("")

    lines.append(f"## 已校准命名视图（{OUTPUT_SIZE[0]}×{OUTPUT_SIZE[1]}，≈16:10）")
    lines.append("")
    for index, view in enumerate(VIEWS, start=1):
        parts = [f"`{view['id']}` — {view['desc']}"]
        refs = []
        if view["day"]:
            refs.append(f"日间：`{view['day']}`")
        if view["sunset"]:
            refs.append(f"主风格：`{view['sunset']}`")
        if refs:
            parts.append("（" + "；".join(refs) + "）")
        lines.append(f"{index}. " + "".join(parts))
        lines.append(f"   - 投影：`{view['projection']}`；几何模式："
                     f"{GEOMETRY_MODE.get(view['projection'], '未声明')}")
    lines.append("")

    lines.append("## 与示例基线（waterfront-pavilion.3dm）的差异 · 诚信声明")
    lines.append("")
    lines.append("- 示例基线为 Rhino 8 `.3dm`、`UnitSystem.Meters`、144 个有效几何形状（BRep）；"
                 "本项目只有一张 PNG 透视图，**不声明 BRep 计数、单位系统或图层内几何对象数**。")
    lines.append("- 示例的 `Section_Clip_AA` 是真实 `ClippingPlane` 剖切；本项目 `Section` 为"
                 "**剖切式表现 / 推断补全**，不是严格模型正投影或剖面渲染。")
    lines.append("- 示例命名视图为精确 16:10；本项目成品为 "
                 f"{OUTPUT_SIZE[0]}×{OUTPUT_SIZE[1]}（≈1.64:1），**仅为近似 16:10**。")
    lines.append("- 周边城市街区、车流、人物与远处的天际线为**生成式环境补全**，"
                 "不是实测场地记录；须与 A1–A10 主体锚点区分核对。")
    lines.append("- 成品右下角平台水印条已统一裁去，带水印生成原图留档于 "
                 "`records/watermarked_originals_v5/`。")
    lines.append("- 允许变化：材质、时段、人物活动、少量车辆型号与数量；"
                 "禁止变化：主体体块、机位、平台接点、红色匝道离地关系、马路属性、"
                 "窗户节奏与四边填满的构图。完整口径见 `examples/input/lock-list.txt`。")
    lines.append("")
    return "\n".join(lines)


def build_report(base: Path, result: dict[str, Any], config: dict[str, Any] | None) -> str:
    out = [
        "场景基线校验报告 / baseline_check",
        f"生成时间: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"工作根目录: {base.as_posix()}",
        f"主风格: {PRIMARY_STYLE_LABEL} ({PRIMARY_STYLE_VERSION})",
        f"图层数: {layer_count()}  命名视图数: {len(VIEWS)}  校验文件数: {len(REQUIRED_FILES)}",
        "",
        "--- 文件校验 ---",
    ]
    for row in result["checked"]:
        size = f" {row['size']}" if row.get("size") else ""
        sha = f" sha256:{row['sha256']}" if row.get("sha256") else ""
        out.append(f"{row['status']:8} {row['path']}{size}{sha}  # {row['purpose']}")
    out.append("")
    out.append("--- 警告 ---")
    out.extend(result["warnings"] or ["(none)"])
    out.append("")
    out.append("--- 错误 ---")
    out.extend(result["errors"] or ["(none)"])
    out.append("")
    out.append(f"RESULT: {'PASS' if not result['errors'] else 'FAIL'}  "
               f"errors={len(result['errors'])} warnings={len(result['warnings'])}")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def load_config(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise BaselineError(f"Invalid JSON config: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate the scene-baseline spec and validate referenced files.")
    parser.add_argument("--config", default="config.json",
                        help="Project config.json (default: ./config.json)")
    parser.add_argument("--output", default="examples/input/scene_baseline.md",
                        help="Generated Markdown spec path (relative to project root)")
    parser.add_argument("--report", default="records/baseline_check.txt",
                        help="Validation report path (relative to project root)")
    parser.add_argument("--check", action="store_true",
                        help="Validate only; do not write any file")
    parser.add_argument("--force", action="store_true",
                        help="Overwrite existing spec and report")
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    base = config_path.parent
    try:
        config = load_config(config_path)
        result = validate(base, config)
    except (BaselineError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    report_text = build_report(base, result, config)
    print(report_text, end="")

    if result["errors"]:
        print("\nValidation FAILED: spec not written (document would not match disk).",
              file=sys.stderr)
        return 1
    if args.check:
        print("\nCHECK OK — no files written.")
        return 0

    spec_path = base / args.output
    report_path = base / args.report
    for path in (spec_path, report_path):
        if path.exists() and not args.force:
            print(f"ERROR: Refusing to overwrite existing file: {path}\n"
                  f"       Re-run with --force or choose a different --output.",
                  file=sys.stderr)
            return 1

    spec_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    spec_path.write_text(build_markdown(base, config), encoding="utf-8")
    report_path.write_text(report_text, encoding="utf-8")

    print(f"\nWROTE: {rel(base, spec_path)}")
    print(f"WROTE: {rel(base, report_path)}")
    print(f"layers={layer_count()} views={len(VIEWS)} "
          f"checked={len(result['checked'])} errors=0 warnings={len(result['warnings'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
