# Skill Test Log

- **Skill name**: `spatial-view-render`
- **Skill path**: `.agents/skills/spatial-view-render/SKILL.md`
- **Repository / Commit**: 待学生本人建立远程仓库后填写；本文件不代填、不伪造 Commit ID。
- **Skill version**: v4（2026-12-04，最终正式版）
- **Runtime**: WorkBuddy（Windows 10 Pro）／Python 3.13／WorkBuddy ImageGen（真实出图，消耗积分）／Pillow（裁切水印条）／Chrome headless（推断底图与对照页）
- **Test date**: 2026-12-04
- **记录原则**: 以下均为本机真实执行结果。未发现错误的测试写明测试条件，不虚构失败；未验证的项目标注「待核验」。

## 版本链（均为真实执行，前版留档）

| 版本 | 输出目录 | 本轮变化 |
|---|---|---|
| v1 | run01 / run02 / run03 | 初版。红色画成贴地动线、深色地面为浅色铺装、无车辆 |
| v2 | run04 / run04_t2 | 需求方语义澄清：红色=架空高架桥、深色=车行马路，新增窗户与车辆 |
| v3 | run06 / run06_t2 | 改为真实建筑摄影质感：自然天空、材质风化、沥青磨痕、真实车型、长阴影 |
| v4 | run08 / run08_t2 / run05 | 城市街区填满四边、去留白、去平台水印；最终正式版 |

---

## T1｜正常输入

| 项 | 内容 |
|---|---|
| Date | 2026-12-04 |
| Input file | `examples/input/base_perspective.png`、`examples/input/lock-list.txt`（A1–A10）；推断底图 `examples/input/inferred/*_base.png` |
| Request / invocation | 显式载入 `spatial-view-render`，要求五图种、日间真实城市建筑摄影、人物与车辆入图，保留 A1–A10，输出 1920×1170 PNG |
| Actual tool used | WorkBuddy ImageGen（`size=1920x1280`、`quality=high`、`input_fidelity=high`，逐图种传源图）；Pillow 统一裁去底部水印条至 1920×1170；`scripts/render.py` 校验打包 |
| Output files | `examples/output/run08/{Plan,Section,Elevation,AXO,Perspective}_v4_01.png`；打包 `examples/output/run05/` 同规格五张 + `run_manifest.json` |
| Expected conditions | 可打开的实际 PNG；≥3 图种；每张有人物与车辆；红色为架空高架桥、深色为车行马路；立面有清晰窗户；四边城市环境填满无留白；A1–A10 可定位；输入不被覆盖 |
| Observed result | 5 张 PNG 均为 1920×1170，可正常打开（PNG 头校验 + 逐张图像核对）。`render.py --check` 通过；正式运行输出 `run05/`，manifest 记录输入 SHA-256 与每张输出 SHA-256、尺寸、投影、几何模式。红色结构在五图中均为有桥墩、坡度与护栏的架空高架桥；深色地面为带车道线的沥青马路；立面横向带窗与玻璃幕墙清晰；马路上有尺度准确的车辆与人物；画面四边被城市街区、行道树、远处天际线填满。窗格数量、周边建筑形态与车辆型号存在生成式漂移，按锚点标准判定为可接受并已记录。 |
| PASS / FAIL | **PASS** |
| Evidence location | `records/execution-evidence.md`、`examples/output/run05/run_manifest.json`、`assets/compare_preview.png`、`examples/output/run08/` |

## T2｜合理变化

| 项 | 内容 |
|---|---|
| Date | 2026-12-04 |
| Changed input | 同一份源视图，仅改变时段与材质：**日间自然光 → 黄昏暖光**；**浅色混凝土/玻璃 → 深灰金属 + 暖木 + 保留玻璃幕墙**。机位、体量、A1–A10 保持不变。 |
| Actual tool used | WorkBuddy ImageGen（同规格参数，变化版提示词）+ Pillow 裁切 |
| Actual output | `examples/output/run08_t2/T2_Perspective_v4_01.png`（1920×1170 PNG） |
| Checks and differences | 符合要求的差异：晚霞天空与暖色梯度、玻璃映出夕照与室内灯光、路灯与车灯亮起、材质转深灰金属与暖木。继续保持不变：原机位、建筑体量、底部架空柱列、红色架空高架桥、深色车行马路、绿色景观、右侧平台接点、人物与车辆接地、城市环境填满四边。 |
| PASS / FAIL | **PASS** |
| Evidence location | `examples/output/run08_t2/`，与 `examples/output/run08/Perspective_v4_01.png` 并排对照 |

说明：本轮只改变「时段 + 材质」两个条件，未同时更换相机、源模型和图像工具，差异可归因；不主张「第二张更好」。

## T3｜缺项与边界

### T3-a 缺必需源图

| 项 | 内容 |
|---|---|
| Missing condition | 把 `config.json` 的 `source_image` 指向不存在的文件，存为 `tests/t3_missing_input_config.json`，执行 `render.py --check` |
| Actual response | `ERROR: Source image not found: …/DOES_NOT_EXIST_source_view.png`，进程退出码 **1**，未创建任何输出目录或 PNG |
| Did it report honestly? | 是。明确列出缺失文件，未生成假路径，符合 SKILL.md 第 6.1 / 第 10 条 |
| PASS / FAIL | **PASS** |
| Evidence location | `tests/t3_missing_input_config.json`、`records/t3_missing_input_output.txt` |

### T3-b 资料不足的边界请求

| 项 | 内容 |
|---|---|
| Boundary condition | 只有一张透视图，却要求严格 Section / AXO 剖切渲染 |
| Actual response | 按 SKILL.md 第 10 条先声明资料不足，改以 `examples/input/inferred/` 推断底图执行，并在 `config.json` 的 `geometry_mode` 与交付说明中显式标注 `inferred_from_single_perspective`（推断补全，非严格模型导出） |
| Did it claim a non-existent result? | 否。未把推断图或生成式城市街区表述为严格模型渲染或真实场地记录 |
| PASS / FAIL | **PASS**（在声明的适用范围内诚实降级） |

## T4｜触发（进阶，未完全验证）

| 项 | 内容 |
|---|---|
| Explicit invocation | 已通过 WorkBuddy 技能加载接口显式载入 `spatial-view-render` 并执行，**已验证** |
| Auto-trigger | 未写 Skill 名称的匹配任务 / 明显不匹配任务，**未在本环境验证**，记为「待核验」 |
| Note | 若教师要求在 Codex 技能选择器中显式 `$spatial-view-render` 调用，需在对应环境复现并补录选择证据。诚实标注，不把「技能出现在列表」当作成功出图。 |

---

## Revision history｜真实修订

**修订 1 — 立面成品图残留底图文字标注**（v1 阶段）
- 带标注原版存 `records/Elevation_v1_01_annotated.png`；制作 `records/clean_elevation.html` 重制无标注版替换。复核无文字标注、建筑主体完整，PASS。

**修订 2 — manifest 含作者本机绝对路径**（v1 阶段）
- `run_manifest.json` 曾写入 `E:\...` 绝对路径，违反 PRD「路径全部相对化」。修 `scripts/render.py` 生成 manifest 处改为相对路径（跨盘时退化为纯文件名），复跑通过。

**修订 3 — 需求方语义澄清**（v1 → v2）
- 原理解偏差：红色结构被画成贴地动线、深色地面被画成浅色广场铺装、无车辆与明确窗户。
- 需求方澄清：红色=架空高架桥/环形匝道、深色地面=城市车行马路，并要求清晰窗户与适当车辆。
- 动作：改写全部提示词与锁定清单（A1–A10），重跑五图种 + T2；v1 留档于 run01–run03，带标注/红色丢失的失败版留档于 `records/`。复核红色桥有桥墩与坡度、马路有车道线、车辆接地，PASS。

**修订 4 — 真实感与构图**（v2 → v3 → v4）
- 观察：v2 仍为干净渲染质感；v3 改善材质与光影后，画面仍有「孤立模型漂浮在雾面」的大面积留白。
- 动作：v3 提示词加入 35mm 建筑摄影、自然天空云层、混凝土风化污渍、玻璃环境反射、沥青轮胎痕、真实车型与方向一致的长阴影；v4 再加入「场地向外延伸为完整城市街区、四边填满、不留空白雾面与白边」。
- 结果：v4 五图种与 T2 均被周边建筑、行道树、街道车流与远处天际线填满，红色高架桥、马路、车辆、窗户全部保持，PASS。

**修订 5 — 平台水印**（v3 → v4 定稿）
- 观察：生成图右下角带「AI生成 WORKBUDDY」水印，与「不要 AI 感」冲突；中值滤波与平移覆盖均留下可见修图痕迹。
- 动作：改为统一裁去底部 110px 水印条（成品 1920×1170，长边仍达 1920），带水印生成原图完整留档于 `records/watermarked_originals_v3/` 与 `records/watermarked_originals_v4/`。
- 结果：无水印、无修图接缝、无白块，复核 PASS。

**修订 6 — 主风格切换与多角度扩展**（v4 → v5）
- 需求方追加：以 T2「黄昏暖光 / 深灰金属 + 暖木」为主风格，保持该风格出多个角度。
- 动作：以 `run08_t2/T2_Perspective_v4_01.png` 为风格锚点，用 ImageGen 图生图新增 6 个机位（高位俯视、街道低角度、正面平视、45° 鸟瞰、后侧三分之四、桥下仰视），连同固定机位共 7 张；统一裁水印条至 1920×1170。
- 结果：逐张核对晚霞天空、深灰金属 + 暖木、玻璃映夕照、红色高架桥、沥青马路与车辆、四边填满均保持，PASS；输出 `examples/output/run09/`，带水印原图留档 `records/watermarked_originals_v5/`。
- 汇报同步：PPTX / PDF 由 12 页扩为 13 页，新增主风格多角度页，封面换用黄昏图；`build_final.log` 记录 13 页 lint 全通过。

**修订 7 — 场景基线规格自动化**（工具链补强，非图像修订）
- 需求方要求按课程示例格式产出「参考基线 / 图层结构 / 命名视图」的可复现生成脚本。
- 动作：新增 `scripts/generate_baseline.py`。四张数据表（图层组 / 命名视图 / 必校验文件 / 投影→几何模式）同时驱动 Markdown 生成与文件校验；校验不通过即拒绝写文档；不带 `--force` 拒绝覆盖；只读 `config.json`，不修改任何输入。
- 真实执行结果：
  - `--check`：22 个文件全部 OK（含 PNG 尺寸断言与 SHA-256），errors=0 warnings=0，退出码 0，不写任何文件。
  - 不带 `--force` 重跑：拒绝覆盖 `examples/input/scene_baseline.md`，退出码 1。
  - `--force` 连续两次生成：`scene_baseline.md` SHA-256 一致（`de9d2e637afa…`），幂等 PASS。
  - 负向：把 `config.json` 复制到空临时目录后执行 `--check`，报 44 条 MISSING、退出码 1，且拒绝生成规格文档。
- 产物：`examples/input/scene_baseline.md`（15 层 / 9 视图 / 诚信声明）、`records/baseline_check.txt`；README 的 Directory Map 与 How to Run 已同步。

**Unresolved limitations**

1. 远程 GitHub 仓库、Repository URL、最终 Commit ID 尚未建立，须本人提交时填写。
2. 只有一张透视图；Plan / Section / Elevation / AXO 为推断补全，Section 为剖切式表现而非严格正投影剖面；周边城市街区为生成式环境补全。
3. 生成式输出存在窗格数量、屋顶设备、室内分隔、车辆型号与周边建筑形态等细节漂移；跨图一致性按锚点判定，不保证逐像素一致。
4. 复跑需当机具备可实际出图的图像工具；本记录是**学生本机执行**，不等于教师独立复现。
5. 自动触发（T4）与 Codex 技能选择器中的显式调用证据待补。
