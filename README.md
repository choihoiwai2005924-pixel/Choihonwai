# 空间出图渲染｜最小运行说明

作者：蔡汉威  
项目：空间出图渲染 v1  
技术路线：B 路径｜固定视图 + 生成式转绘  
实际出图工具：WorkBuddy ImageGen（图像生成，消耗积分）  
交付范围：渲染代码、三类成品图、本运行说明。不含汇报 PPT、GitHub 仓库、test-log、SKILL.md。

## 环境与依赖

- Python 3.10+
- 标准库即可：`json`、`pathlib`、`hashlib`、`shutil`、`argparse`
- 无第三方包；无需 API Key
- 图像生成依赖 WorkBuddy 内置 ImageGen，兑换/积分由使用方账户承担

## 输入

- `inputs/base/base_perspective.png`：需求方提供的固定机位透视图
- `inputs/lock-list.txt`：锁定对象清单
- `inputs/generated/*_raw.png`：ImageGen 实际生成的原始 PNG
- `config.json`：图种、投影、几何模式、分辨率和输出目录

## 运行

```bash
python render.py --check
python render.py
```

`--check` 只校验输入与命名，不写文件。正式运行会新建 `outputs/run02`，写入三张按 `图种_版本_序号.png` 命名的图片和 `run_manifest.json`。脚本拒绝覆盖已有输出；复跑时修改 `config.json` 的 `output_dir` 或 `version`。

## 输出

- `outputs/run01/Plan_v1_01.png`：俯视总平面，1920×1280
- `outputs/run01/Section_v1_01.png`：建筑剖面，1920×1280
- `outputs/run01/Perspective_v1_01.png`：固定机位透视，1920×1280
- `outputs/run02/`：由 `render.py` 校验并打包的可复跑版本

## 锚点核对

| 锚点 | Plan | Section | Perspective |
|---|---|---|---|
| 建筑外轮廓/层数 | 基本一致，屋顶细节有补全 | 基本一致 | 基本一致 |
| 底部架空柱网 | 可辨认 | 可辨认 | 可辨认 |
| 红色环形动线 | 保留，走向近似 | 保留，局部被剖切面遮挡 | 保留，形态最接近 |
| 绿色景观区 | 保留 | 保留 | 保留 |
| 平台接点 | 可辨认 | 可辨认 | 可辨认 |
| 人物 | 俯视符号，脚底接地 | 剖面投影，脚底接地 | 透视尺度合理 |

## 已知限制

- 当前只有一张透视图。Plan 属正俯视推断，Section 属剖切补全，不能替代严格模型正投影或剖切图。
- 生成式输出存在细节漂移：窗格数量、屋顶设备和室内分隔未逐像素锁定。
- 输出为日间自然光、写实竞赛表现风；人物活动为通用停留与行走，不代表甲方指定行为。
- 未写入任何账户凭证或 API Key。


---

## 补充：最终成品图（v4）

PRD 最小交付的初版成品图仍在 `outputs/run01/`。按需求方后续澄清（红色=架空高架桥、深色地面=车行马路、需窗户与车辆、真实摄影质感、画面四边填满无留白），最终正式版已迭代至 v4，见：

- 本目录 `outputs/final/Plan_v4_01.png`、`Section_v4_01.png`、`Perspective_v4_01.png`
- 完整五图种、T2 变化版、测试记录与运行证据见 `../student-render-skill/`
- 汇报文件见 `../FinalPresentation/`

## 补充：最终正式版（v5 黄昏主风格）

需求方追加「以 T2 · 黄昏暖光 / 深灰金属暖木为主，保持这个风格多个角度」。最终正式版已更新为 v5 黄昏多角度系列，见本目录 `outputs/final/Sunset_*_v5_01.png`（7 张，1920×1170）；日间 v4 图保留于同级目录与 `../student-render-skill/examples/output/run08/`，用于图种覆盖与对照。汇报文件见 `../FinalPresentation/`（13 页 PPTX / PDF）。
