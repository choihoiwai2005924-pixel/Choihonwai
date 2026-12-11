# Execution Evidence｜一次完整运行链路（v4 最终版）

> **性质声明**：本文是学生本机 WorkBuddy 环境中的真实执行记录，用于满足「至少提供一次完整运行证据」的要求。它**不等于教师独立复现**；教师复跑需自行确认当机图像工具可用。
> 证据形式：工具调用记录 + 实际文件 + manifest + 逐张图像核对 + 对照页截图，可追溯到 `.agents/skills/spatial-view-render/SKILL.md`。
> 日期：2026-12-04　Skill：spatial-view-render v4

---

## 0. 入口与前置检查

| 项 | 实际值 |
|---|---|
| Skill 路径 | `.agents/skills/spatial-view-render/SKILL.md` |
| 调用方式 | 通过 WorkBuddy 技能加载接口**显式载入** `spatial-view-render`（对应课程「显式调用」要求） |
| 图像工具确认 | WorkBuddy ImageGen 可用，能实际写出 PNG 文件（非仅能读图/写提示词） |
| 锁定清单 | `examples/input/lock-list.txt`（A1–A10，v2 语义口径） |
| 源视图 | `examples/input/base_perspective.png` |
| 源视图 SHA-256 | `70916fa2a0358601b33cd3ca97fa242cd3253a801eee2519fe301b79298a76d1` |
| 锁定清单 SHA-256 | 见 `examples/output/run05/run_manifest.json`（清单已在 v2 修订，哈希随版本更新） |

## 1. 运行 A｜v4 成组出图（T1）

**输入与依据**：五图种均以 `examples/input/base_perspective.png` 为唯一几何依据；Plan / Section / Elevation / AXO 另参考 `examples/input/inferred/*_base.png` 推断底图，均标记为推断补全。

**实际工具调用（逐图种，参数摘要）**

| 图种 | 工具 | 关键参数 | 输入图 | 输出目录 |
|---|---|---|---|---|
| Plan | WorkBuddy ImageGen | 1920×1280 / high / input_fidelity=high | base_perspective.png | `examples/output/run08/` |
| Section | WorkBuddy ImageGen | 同上 | base_perspective.png | `examples/output/run08/` |
| Elevation | WorkBuddy ImageGen | 同上 | base_perspective.png | `examples/output/run08/` |
| AXO | WorkBuddy ImageGen | 同上 | base_perspective.png | `examples/output/run08/` |
| Perspective | WorkBuddy ImageGen | 同上 | base_perspective.png | `examples/output/run08/` |

每个提示词均包含：投影方式、A1–A10 锁定对象（红色架空高架桥 / 深色车行马路 / 立面窗户 / 车辆 / 四边城市环境填满）、真实建筑摄影要求（自然天空、材质风化、沥青磨痕、方向一致的长阴影、真实车型、细微颗粒）、人物与车辆按对应投影且接地、禁止改变机位与增删主体建筑、禁止任何文字水印。

**后期**：带水印生成原图留档 `records/watermarked_originals_v4/`；统一裁去底部 110px 水印条 → 成品 1920×1170；轻微对比度/色彩增强。

**实际输出文件**

```
examples/output/run08/Plan_v4_01.png
examples/output/run08/Section_v4_01.png
examples/output/run08/Elevation_v4_01.png
examples/output/run08/AXO_v4_01.png
examples/output/run08/Perspective_v4_01.png
```

全部 1920×1170 PNG，经 PNG 头校验与逐张缩略图核对，可正常读取。

**逐张锚点核对（A1–A10）**

| 图种 | 投影表达 | 红色高架桥 / 深色马路 | 窗户 / 车辆 / 人物 | 构图与真实感 | 判定 |
|---|---|---|---|---|---|
| Plan | 正俯视航拍 | 桥面与桥墩俯视投影 / 沥青车道线 | 窗格清晰 / 车辆俯视 / 人物符号 | 周边街区屋顶与道路填满四边 | 通过 |
| Section | 剖切式表现 | 鲜红桥体、桥墩与高差 / 沥青路面 | 横向带窗 / 车辆侧影 / 人物剖面 | 城市轮廓与真实地面填满 | 通过（推断补全） |
| Elevation | 南立面正投影 | 高于地面线的红色桥梁与桥墩 / 车道线 | 清晰窗格 / 车辆侧影 / 人物 | 相邻建筑、行道树与街道填满 | 通过（推断补全） |
| AXO | 平行轴测 | 架空坡度与桥墩 / 沥青车道线 | 窗格 / 车辆 / 人物同投影 | 城市街区延伸到四边 | 通过（推断补全） |
| Perspective | 固定机位 | 桥墩、坡度、护栏、离地高度 / 沥青车道线 | 玻璃幕墙 / 真实车型 / 人物接地 | 周边建筑、行道树、远处天际线填满 | 通过 |

**可见偏差（如实记录）**：窗格数量与分格节奏、屋顶设备、室内分隔、车辆型号、周边建筑形态在生成式输出中存在漂移；周边城市街区为生成式环境补全，不是真实场地记录；Section 为剖切式表现，非严格正投影剖面。验收按锚点而非逐像素一致判定，未把偏差掩盖为完全成功。

## 2. 运行 B｜T2 合理变化出图

| 项 | 内容 |
|---|---|
| 变化条件 | 时段：日间自然光 → 黄昏暖光；材质：浅色混凝土/玻璃 → 深灰金属 + 暖木 + 保留玻璃 |
| 保持不变 | 机位、体量、层数、架空柱网、红色高架桥、深色车行马路、绿色景观、平台接点、人物与车辆（A1–A10） |
| 工具 | WorkBuddy ImageGen，同规格 + Pillow 裁切 |
| 实际输出 | `examples/output/run08_t2/T2_Perspective_v4_01.png`（1920×1170 PNG） |
| 结果 | 晚霞天空、玻璃映出夕照、路灯车灯、材质变化出现；锁定对象与四边填满的城市环境保持；PASS |

## 3. 运行 C｜校验与打包（可复跑证据）

```bash
python3 scripts/render.py --check --config config.json
python3 scripts/render.py --config config.json        # output_dir 指向 run05，version=v4
```

- `--check` 结果：`status = check_passed`，列出源图、锁定清单与 5 个计划输出名。
- 正式运行：创建 `examples/output/run05/`，写入五张版本化 PNG 与 `run_manifest.json`。
- `run_manifest.json` 记录：生成工具、输入 SHA-256、每张输出的尺寸 / SHA-256 / 投影 / 几何模式 / 来源原图、时间。
- 脚本行为：拒绝覆盖已存在输出；输出目录不得包含输入文件；输入只读；manifest 内路径相对化。

## 4. 运行 D｜T3 缺项测试

```bash
python3 scripts/render.py --check --config tests/t3_missing_input_config.json
```

- 实际返回：`ERROR: Source image not found: …/DOES_NOT_EXIST_source_view.png`，退出码 `1`。
- 未生成任何输出目录或 PNG。完整输出见 `records/t3_missing_input_output.txt`。

## 5. 前版留档（修订链，可回查）

| 版本 | 目录 | 留档内容 |
|---|---|---|
| v1 | `examples/output/run01/` `run02/` `run03/` | 红色贴地动线、浅色铺装、无车辆；修订前 |
| v2 | `examples/output/run04/` `run04_t2/` | 语义修正；`records/Section_v2_01_bridge_color_lost.png` 为红色丢失的失败版 |
| v3 | `examples/output/run06/` `run06_t2/` | 真实摄影质感，仍有留白雾面 |
| v4 | `examples/output/run08/` `run08_t2/` `run05/` | 城市环境填满、无留白、无水印；日间五图种 |
| v5 | `examples/output/run09/` | 黄昏暖光主风格，7 张多角度正式图；最终正式版 |
| 原图 | `records/watermarked_originals_v3/` `records/watermarked_originals_v4/` | 带平台水印的生成原图，未修改 |

## 6. 证据文件清单

| 文件 | 作用 |
|---|---|
| `examples/input/base_perspective.png` / `lock-list.txt` | 可复测输入 |
| `examples/input/inferred/*.svg|png` | 推断底图 |
| `examples/input/generated/*_raw.png` | v4 生成原图，`render.py` 复跑输入 |
| `examples/output/run01/–run08/` | 四次真实运行的输出 |
| `examples/output/run05/run_manifest.json` | 输入/输出哈希与规格，可审查 |
| `assets/compare_preview.png` | v4 锚点对照页 |
| `records/Elevation_v1_01_annotated.png` | 修订前带标注版 |
| `records/Section_v2_01_bridge_color_lost.png` | 修订前红色丢失版 |
| `records/watermarked_originals_v3/` `v4/` `v5/` | 带水印生成原图 |
| `records/t3_missing_input_output.txt` | T3 真实报错输出 |
| `tests/test-log.md` | T1–T4 测试记录与修订历史 |

## 8. Final Presentation 交付与验证（补记）

| 项 | 结果 |
|---|---|
| 可编辑文件 | `../FinalPresentation/FinalPresentation.pptx`，13 页，1280×720 学术蓝版式 |
| 同源 PDF | `../FinalPresentation/FinalPresentation.pdf`，13 页；由最终 PPTX 逐页截图（1920×1080）合成，144 dpi 对应 13.333×7.5 in 的 16:9 页面 |
| 页源 | `../FinalPresentation/slides/01.slide`–`13.slide`；`build_slides.py` 生成，`fix_slides.py` 收紧字号 |
| 布局校验 | `../FinalPresentation/build_final.log`：13 页 `upsert-dsl` 全部成功，`lint` diagnostics = 0，最终 `slideCount = 13` |
| 视觉抽查 | `../FinalPresentation/pdf_pages/_thumb_01.png`、`_thumb_05.png`、`_thumb_09.png`、`_thumb_12.png`，以及 v5 的 `_v5_thumb_01.png`、`_v5_thumb_13.png`：标题、配图、卡片、对照判定、结论条与页脚均完整，无截断或遮挡 |
| 一致性 | PDF 由最终 PPTX 渲染生成，非另行排版，故两份内容一致 |
| 修复记录 | 第 12 页 DSL 中 `.agents/skills/<name>/` 的尖括号被 JSX 解析器当成标签（报 `Expression expected`），改为实际目录名后通过；05/06/09/10 页通过收紧内容带高度与精简文案消除 `child-containment`；封面 `A1–A7` 旧口径改为 `A1–A10` |
| 仍待本人 | GitHub Repository URL / 最终 Commit ID、Codex 技能选择器显式调用与自动触发证据（T4） |

## 7. 不能确认的内容

- 未验证 Codex 技能选择器中的 `$spatial-view-render` 显式调用与自动触发（T4 待核验）。
- 未建立远程 GitHub 仓库，无 Repository URL 与 Commit ID；须本人提交时填写。
- 除 Perspective 外的图种非严格模型导出，周边城市街区为生成式补全；不宣称几何与原始三维模型或真实场地一致。
- 本记录是本机执行，不代表教师在他机独立复现结果。

## 9. v5 主风格系列（补记）

| 项 | 结果 |
|---|---|
| 触发 | 需求方追加「以 T2 · 黄昏暖光 / 深灰金属暖木为主，保持这个风格多个角度」 |
| 工具 | WorkBuddy ImageGen 图生图：以 `run08_t2/T2_Perspective_v4_01.png` 为风格锚点，`input_fidelity=high`；6 次真实调用，各产出 1920×1280 PNG |
| 角度 | 高位俯视 / 街道低角度人视 / 正面平视 / 45° 高位鸟瞰 / 后侧三分之四 / 高架桥下仰视，加固定机位主图共 7 张 |
| 成品 | `examples/output/run09/Sunset_*_v5_01.png`，统一裁水印条 → 1920×1170 |
| 留档 | 带水印原图 `records/watermarked_originals_v5/`，缩略检查图 `run09/_inspect/` |
| 核对 | 6 张拼版 `_contact.png` 逐格检查：晚霞天空、深灰金属 + 暖木、玻璃映夕照、红色高架桥、沥青马路与车辆、四边城市填满均保持；A1–A10 通过 |
| 汇报 | PPTX / PDF 扩为 13 页；第 13 页展示 6 个新角度，封面换用黄昏主风格图（`assets/cover_sunset.png`） |
| 诚信 | 多角度为生成式同风格转绘，非严格模型导出或实测摄影；日间 v4 五图种保留，不与 v5 互相覆盖 |

## 10. 场景基线规格脚本（补记）

| 项 | 结果 |
|---|---|
| 触发 | 需求方要求按课程示例格式产出「参考基线 / 图层结构 / 命名视图」的可复现生成脚本 |
| 实现 | `scripts/generate_baseline.py`：LAYER_GROUPS / VIEWS / REQUIRED_FILES / GEOMETRY_MODE 四张表同时驱动文档生成与校验；只读 `config.json`，不修改任何输入 |
| 正向 | `python3 scripts/generate_baseline.py --check`：22 个文件全部存在，尺寸断言与 SHA-256 记录完整，errors=0 warnings=0，退出码 0 |
| 防覆盖 | 不带 `--force` 重跑返回 1 并拒绝覆盖；`--force` 连续两次生成的 spec SHA-256 一致，幂等通过 |
| 负向 | 空目录 + 仅 `config.json` 执行 `--check`：44 条 MISSING、退出码 1，不写规格文档 |
| 产物 | `examples/input/scene_baseline.md`（15 层 / 9 视图 / 诚信声明）、`records/baseline_check.txt` |
| 诚信 | 规格明确写「非 Rhino `.3dm`、无 BRep 计数」「Section 为推断剖切式表现」「1920×1170 仅近似 16:10」「周边街区为生成式补全」 |
