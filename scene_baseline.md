参考基线 `examples/input/base_perspective.png`（单张建筑模型透视图 PNG，由需求方提供，1652×858；非 Rhino .3dm，无 UnitSystem 与 BRep / 几何计数；场景语义以 examples/input/lock-list.txt 的 A1–A10 为准；Plan / Section / Elevation / AXO 使用 examples/input/inferred/ 下的推断底图。）。

> 本文件由 `scripts/generate_baseline.py` 依据同一份数据表生成。主风格：黄昏暖光 / 深灰金属 + 暖木（v5）；`config.json` 的 `version` 为 `v4`，因为它驱动 `render.py` 打包日间五图种，两版不互相覆盖。

## 图层结构（15 层）

### 锁定图层（`01_Locked:*` — 9 个子层，绝不修改）

- `01_Locked::Site_Road`（深灰沥青车行马路，白色车道分隔线、轮胎磨痕、路缘石；对应锁定项 `A5`）
- `01_Locked::Site_Sidewalk`（人行道与路缘石，保持建筑前方与右侧位置关系；对应锁定项 `A5`、`A6`）
- `01_Locked::Red_Flyover_Ramp`（鲜红架空环形匝道：明显离地高度、可见桥墩、坡度与护栏，接到右侧平台；对应锁定项 `A4`）
- `01_Locked::Building_Structure`（主体建筑外轮廓、可见层数、底部架空柱网与柱位节奏；对应锁定项 `A1`、`A2`）
- `01_Locked::Building_Window_Grid`（横向带窗 / 玻璃幕墙与竖向窗梃，保持原图窗格密度与节奏；对应锁定项 `A3`）
- `01_Locked::Roof_Garden`（前景绿色景观区、右侧条带状绿化与几何屋顶花园的空间关系；对应锁定项 `A6`）
- `01_Locked::Human_Figures`（人物 H1–H3，尺度与建筑协调，脚底落在对应地面或楼面，姿态随投影变化；对应锁定项 `A7`）
- `01_Locked::Vehicles`（少量尺度准确、车轮接触路面的车辆，不遮挡主入口与主要通道；对应锁定项 `A8`）
- `01_Locked::Context_CityBlocks`（周边街区、行道树、路灯、远处天际线与车流，四边填满、无空白雾面；对应锁定项 `A9`、`A10`）

### 可变图层（`02_Variable:*` — 允许的材料 / 时段覆盖）

- `02_Variable::Facade_Metal_Fins`（深炭灰金属竖鳍，v5 主风格默认）
- `02_Variable::Facade_WarmWood_Cladding`（暖木 / 铜色格栅，v5 主风格默认）
- `02_Variable::Glass_CurtainWall`（玻璃幕墙，映夕照与室内暖光；日间轮次为浅色混凝土 + 玻璃）
- `02_Variable::Sky_And_Light`（橙红晚霞云层、暖色轮廓光与方向一致的长阴影；T2 为主风格）
- `02_Variable::Paving_Accent`（铺装点缀；不得把马路替换为浅色广场铺装）

### 工具图层（`99_Tools:*` — 仅用于出图定位，不进入成品语义）

- `99_Tools::Section_Clip_AA`（隐藏参考面，用于 Section 剖切定位；本项目为推断剖切式表现，不是 Rhino ClippingPlane）

## 已校准命名视图（1920×1170，≈16:10）

1. `Perspective_Main` — 固定机位 30mm 移轴透视：建筑主体、红色架空匝道、马路车辆、H1–H3 与四边城市环境（日间：`examples/output/run08/Perspective_v4_01.png`；主风格：`examples/output/run09/Sunset_FixedView_v5_01.png`）
   - 投影：`fixed_camera_perspective`；几何模式：固定机位锁定 / 生成式同风格转绘
2. `Perspective_StreetLevel` — 街道低角度人视新机位，前景为沥青马路、亮灯车辆与行人（主风格：`examples/output/run09/Sunset_StreetLevel_v5_01.png`）
   - 投影：`fixed_camera_perspective`；几何模式：固定机位锁定 / 生成式同风格转绘
3. `AXO_Iso` — 平行等距轴测视图，红色匝道保持架空高差与桥墩（日间：`examples/output/run08/AXO_v4_01.png`）
   - 投影：`parallel_axonometric`；几何模式：推断补全（单张透视图，平行轴测）
4. `Plan_Top` — 正交平面俯视图，人物与车辆按俯视投影表达（日间：`examples/output/run08/Plan_v4_01.png`；主风格：`examples/output/run09/Sunset_TopDown_v5_01.png`）
   - 投影：`orthographic_top`；几何模式：推断正俯视 / 生成式同风格转绘
5. `Elevation_Front` — 正面平视正交立面，保持窗户分格与匝道高差（日间：`examples/output/run08/Elevation_v4_01.png`；主风格：`examples/output/run09/Sunset_Frontal_v5_01.png`）
   - 投影：`orthographic_elevation`；几何模式：推断正立面 / 生成式同风格转绘
6. `Section_AA` — 沿 X=0.0 向东望的剖切式视图，推断补全，非严格模型剖切（日间：`examples/output/run08/Section_v4_01.png`）
   - 投影：`section_cutaway`；几何模式：推断剖切式表现（非严格模型剖切）
7. `Aerial45_NE` — 对侧 45° 高位鸟瞰，完整展现环形匝道与屋顶花园（主风格：`examples/output/run09/Sunset_Aerial45_v5_01.png`）
   - 投影：`oblique_aerial_45`；几何模式：生成式新机位（主体锚点锁定）
8. `RearSide_3Q` — 后侧三分之四视角，红色匝道向画面纵深收束（主风格：`examples/output/run09/Sunset_RearSide_v5_01.png`）
   - 投影：`three_quarter_rear`；几何模式：生成式新机位（主体锚点锁定）
9. `UnderRamp_Low` — 高架桥下仰视，红色桥体与桥墩占据前景上方（主风格：`examples/output/run09/Sunset_UnderRamp_v5_01.png`）
   - 投影：`low_angle_upward`；几何模式：生成式新机位（主体锚点锁定）

## 与示例基线（waterfront-pavilion.3dm）的差异 · 诚信声明

- 示例基线为 Rhino 8 `.3dm`、`UnitSystem.Meters`、144 个有效几何形状（BRep）；本项目只有一张 PNG 透视图，**不声明 BRep 计数、单位系统或图层内几何对象数**。
- 示例的 `Section_Clip_AA` 是真实 `ClippingPlane` 剖切；本项目 `Section` 为**剖切式表现 / 推断补全**，不是严格模型正投影或剖面渲染。
- 示例命名视图为精确 16:10；本项目成品为 1920×1170（≈1.64:1），**仅为近似 16:10**。
- 周边城市街区、车流、人物与远处的天际线为**生成式环境补全**，不是实测场地记录；须与 A1–A10 主体锚点区分核对。
- 成品右下角平台水印条已统一裁去，带水印生成原图留档于 `records/watermarked_originals_v5/`。
- 允许变化：材质、时段、人物活动、少量车辆型号与数量；禁止变化：主体体块、机位、平台接点、红色匝道离地关系、马路属性、窗户节奏与四边填满的构图。完整口径见 `examples/input/lock-list.txt`。
