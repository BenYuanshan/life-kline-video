# 人生 K 线视频 · Life K-Line Video

![Version](https://img.shields.io/badge/version-4.2.0--rc.1-orange) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License](https://img.shields.io/badge/License-Apache--2.0-green)

> 将人物生平转化为动态 K 线、电影式运镜、音乐卡点与 2.5D 场景，生成 45–59 秒的竖屏人物叙事视频。

本项目既是可供 AI Agent 阅读的 [SKILL.md](SKILL.md)，也是独立的 Python 视频渲染工具。适合历史人物、企业家、明星等有可核实公开生平资料的人物。当前需要人工或 Agent 整理事件 JSON 后渲染，并非仅输入姓名即可完全自动出片的在线服务。

**当前版本：4.2.0-rc.1（验收候选版）**。高清主观审片、跨人物效果和平台留存仍待验证。

## 目录

- [核心功能](#核心功能) · [工作流程](#工作流程) · [环境安装](#环境安装) · [快速开始](#快速开始) · [人物配置](#人物配置) · [参数说明](#参数说明) · [作为-agent-skill-使用](#作为-agent-skill-使用) · [项目结构](#项目结构) · [版本路线图](#版本路线图) · [质检与常见问题](#质检与常见问题) · [许可与致谢](#许可与致谢)

## 核心功能

| 模块 | 当前能力 |
|---|---|
| 人生 K 线 | 红涨绿跌、关键事件、镜头推进、局部运动反馈与全局回顾 |
| 黄金 3 秒 | 对比、反转、提问钩子，支持自动选择 |
| 视频规格 | 45–59 秒，默认 1080×1920、30fps，H.264 MP4 / AAC |
| 四种主题 | paper 暖纸、ink 水墨、blackgold 黑金、terminal 终端 |
| 2.5D 场景 | village、gate、lake、palace，程序化分层视差，非写实 3D |
| 音乐优先 | 真实音频瞬态检测、事件时间微调、印章音效、卡点报告 |
| 批量渲染 | 目录内 JSON 逐个生成视频与关键帧预览 |

## 工作流程

```mermaid
flowchart TD
 A[输入人物或事件配置] --> B[核验生平资料]
 B --> C[编写叙事与 JSON]
 C --> D[选择合法音乐与主题]
 D --> E[音乐瞬态分析与事件对齐]
 E --> F[渲染视频与预览]
 F --> G[完整解码与人工审片]
 G --> H[交付成片]
```

建议先低分辨率试跑，确认叙事、字幕、音乐与节奏，再输出高清成片。

## 环境安装

需要 Python 3.10+、FFmpeg（含 ffprobe、libx264 和 AAC 编码器）、中文字体，以及 NumPy、Pillow、OpenCV。

```bash
git clone https://github.com/BenYuanshan/life-kline-video.git
cd life-kline-video
python -m venv .venv
```

Windows PowerShell 激活环境：
```powershell
.\.venv\Scripts\Activate.ps1
```
macOS / Linux 激活环境：
```bash
source .venv/bin/activate
```

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
ffmpeg -version
ffprobe -version
```

Debian / Ubuntu 可执行 `sudo apt install ffmpeg fonts-noto-cjk`。macOS 可使用 Homebrew 安装 FFmpeg；Windows 从 FFmpeg 官方下载页选择构建并加入 PATH。默认字体为 Linux Noto Serif CJK；其他系统请通过 `--font` 指定实际中文字体文件。名称含 Noto 时渲染器默认使用字体集合索引 2，若不兼容，请换用适合的字体文件。

## 快速开始

### 1. 使用原创合成音乐快速预览（推荐首次运行）

不需要第三方录音、API 密钥或付费服务。仓库不附带背景音乐文件。

```bash
python rhythm_score.py --style arcade --duration 55 --out arcade.wav
python music_first.py --config examples/zhuyuanzhang.json --audio arcade.wav --offset 0 --out preview.mp4 --report preview.cues.json --size 360 --fps 12 --previews previews
```

### 2. 输出高清成片

```bash
python music_first.py --config examples/zhuyuanzhang.json --audio arcade.wav --offset 0 --out output.mp4 --report output.cues.json --size 1080 --fps 30 --theme paper --hook auto --previews previews
```

可将 arcade.wav 替换为自己有授权、长度足够的音乐。非 Linux 环境建议追加 `--font "实际中文字体路径"`。输出报告所在目录需提前创建。

### 3. 原始 Skill 默认配乐兼容模式

未传 `--audio` 的 `studio.py` 默认从 `assets/bgm.aac` 或环境变量 `LIFE_KLINE_BGM` 指定的文件读取原配乐，连续选段起点为 37.4 秒；55 秒样例需至少覆盖 92.4 秒。原配乐未随仓库发布，缺失时会报错，不静默换曲。仅在确认音乐授权后自行准备该文件，来源见 [SKILL.md](SKILL.md)。

```bash
python studio.py --config examples/zhuyuanzhang.json --out output.mp4 --previews previews --theme paper --hook auto
```

直接传 `studio.py --audio` 使用指定音轨进入传统渲染路径，不重新检测真实音频瞬态；要进行真实音频卡点，请使用 `music_first.py`。

### 4. 批量制作与仅分析

```bash
python batch.py --configs examples --out output --audio arcade.wav --theme ink --size 360 --fps 12
python music_first.py --config examples/zhuyuanzhang.json --audio arcade.wav --out preview.mp4 --report cues.json --plan-only
```

批量入口逐个读取 JSON，输出 MP4 与预览目录。指定 --audio 时走传统渲染路径；不指定时走默认音乐优先路径。--plan-only 只生成分析报告。

## 人物配置

完整示例：[examples/zhuyuanzhang.json](examples/zhuyuanzhang.json)。复制示例后修改人物及事件。

| 字段 | 含义 |
|---|---|
| name / subtitle | 人物名与副标题 |
| birth / death | 叙事起止年份；在世人物可使用资料截止年份作为叙事结束年份，避免暗示死亡 |
| duration | 视频秒数，45 ≤ duration < 60 |
| hook / hook_second | 前 3 秒反差文案 |
| closing | 结尾总结 |
| events | 建议 8–12 个按时间排序的事件 |
| scenes | 事件标题到可选场景类型的映射 |

事件结构：`[开始秒, 结束秒, 年份, 起始指数, 结束指数, K线数量, 事件标题, 简短说明, 印章文字]`。

```json
[29, 33, 1368, 91, 99.8, 12, "登基称帝", "建立大明，定年号洪武。", "洪武"]
```

第一事件从第 3 秒开始，最后事件结束后保留 3–5 秒全局回顾。音乐优先模式要求事件长度至少 1.5 秒。相邻事件时间建议连续、标题唯一、指数建议在 0–100 范围内。指数仅为艺术演绎，不是历史统计、客观人物评价或金融行情。正式发布前仍需核验示例事实。

场景映射示例：
```json
{"scenes":{"登基称帝":"palace","鄱阳险境":"lake"}}
```

## 参数说明

| 参数 | 作用 |
|---|---|
| --config | 人物 JSON |
| --out | 输出 MP4 路径 |
| --size | 视频宽度，默认 1080，预览建议 360 |
| --fps | 帧率，默认 30，预览建议 12 |
| --theme | paper / ink / blackgold / terminal |
| --hook | auto / contrast / reversal / question |
| --font | 本地中文字体路径 |
| --previews | 导出关键帧目录 |
| --audio | 合法本地音乐 |
| --offset | music_first.py 音乐选段起点（秒） |
| --report | music_first.py 卡点 JSON 路径，必填 |
| --plan-only | music_first.py 仅分析 |
| --configs | batch.py 批量 JSON 目录 |

查看钩子候选而不生成视频：
```bash
python studio.py --config examples/zhuyuanzhang.json --out unused.mp4 --list-hooks
```

## 作为 Agent Skill 使用

适用于能够读取 Agent Skill 指令和执行 Python / FFmpeg 的 Codex、WorkBuddy 或其他兼容环境。不同客户端的安装位置和注册方式不同；只在聊天窗口阅读 SKILL.md 并不等同于原生安装或拥有渲染环境。请保留完整仓库目录，而不是仅复制 SKILL.md。

让 Agent 读取 [SKILL.md](SKILL.md) 和本 README，可使用以下提示词：

```text
使用 life-kline-video Skill 为朱元璋制作一条 55 秒人生 K 线视频。
先核验生平事件与可靠资料，生成 JSON，设计真实且能兑现的开头与高潮，使用暖纸风格及合法音乐。
先渲染 360×640 / 12fps 预览，检查关键帧和完整解码，再输出 1080×1920 / 30fps 成片。
交付事件配置、MP4、卡点报告和质检结果，并明确未验证的事实或限制。
```

## 项目结构

```text
life-kline-video/
├── README.md              # 独立安装与使用文档
├── SKILL.md               # Agent Skill 入口
├── VERSION                # 版本
├── CHANGELOG.md           # 历史版本与验证
├── studio.py              # 统一入口
├── render.py              # 基础 K 线渲染
├── music_first.py         # 音频分析、事件对齐与混音
├── rhythm_score.py        # 原创电子乐候选
├── orchestral.py          # 可选 FluidSynth 音乐
├── music.py / cues.py     # 音乐与时间轴
├── themes.py              # 视觉主题
├── scenes.py              # 2.5D 场景
├── motion42.py            # 局部运动反馈
├── batch.py               # 批量处理
├── examples/
│   └── zhuyuanzhang.json  # 55 秒示例
├── requirements.txt
└── LICENSE
```

## 版本路线图

| 版本 | 功能 | 状态 |
|---|---|---|
| V3.0–3.1 | 电影运镜与高燃竖屏 | 历史实现 |
| V3.2–3.4 | 自动钩子、音乐卡点、四主题 | 历史实现 |
| V4.0 | 2.5D 场景与批量制作 | 历史实现 |
| V4.1 RC | 真实音频卡点 | 验收候选 |
| V4.2.0-rc.1 | 局部运动反馈 | 当前版本，高清验收待完成 |
| V4.3 | HyperFrames 动效引擎 | 规划，未实现 |
| V4.4 | 沉浸式 3D 场景 | 规划，未实现 |
| V5.5 | 输入人物名全自动生产 | 规划，未实现 |

更多记录：[CHANGELOG.md](CHANGELOG.md)、[MUSIC_FIRST.md](MUSIC_FIRST.md)、[RHYTHM_MOTION.md](RHYTHM_MOTION.md)。

## 质检与常见问题

原 V4.2 候选曾完成 55 秒、360×640、12fps、660 帧渲染与完整解码。V4.0 曾完成 1080×1920/30fps 完整解码。这不等同于本次公开迁移后重新测试或 V4.2 高清人工验收。

```bash
ffprobe -v error -show_format -show_streams output.mp4
ffmpeg -v error -i output.mp4 -f null -
```

交付前核验分辨率、帧率、时长、音轨、字幕、关键帧、完整播放观感以及人物事实。音频瞬态检测并非经过验证的音乐节拍网格；不保证完播率或自动选择最佳高潮。

| 问题 | 处理方式 |
|---|---|
| 找不到 FFmpeg | 安装并加入 PATH |
| 中文乱码或字体错误 | 指定兼容字体，核对集合索引 |
| Original BGM missing | 合法准备默认配乐，或按原创音乐快速开始 |
| Music must cover the full video | 更换更长音乐或减少 offset |
| 渲染慢 | 先 --size 360 --fps 12 |
| 配置断言失败 | 检查总时长、首事件、回顾与事件长度 |

## 许可与致谢

保留仓库已有的 [Apache License 2.0](LICENSE)，适用于有权授权的项目代码。第三方音乐、字体、音源、人物图像等素材不因仓库公开而取得再分发许可。本仓库不附带原始背景音乐、字体、商用音源或其他私有 Skill。

创作方向参考 [原始人生 K 线项目](https://github.com/zhu558573-ux/-k-)；本项目记录独立渲染实现和迭代，不声称取得上游配乐授权。人物指数及 2.5D 场景均为艺术示意。

欢迎通过 Issues 提交可复现问题，请附版本、系统、命令、配置与报错，不上传私人资料或未经许可的素材。
