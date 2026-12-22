# 无人机车流检测系统 v2.0

基于 YOLOv12 + ByteTrack 的无人机航拍车流实时检测与分析系统。

> **TL;DR** — 上传无人机航拍视频，本地完成 YOLOv12 检测、ByteTrack 追踪与测速；四维加权拥堵指数（速度 0.35 · 密度 0.40 · 通行时间 0.20 · 排队 0.05）与 TTC / PET 事故预警实时联动自适应信号配时，在 `http://localhost:8080` 的 Dashboard 一屏看完。

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/hero-dark.svg">
    <img src="assets/editorial/hero.svg" alt="UAV Traffic Detection 插画：左侧是 UAV Traffic Detection 字标与 YOLOv12 × ByteTrack 标签；右侧航拍道路面板里有 car、bus、truck、moto、bike 五类车辆检测框、扫描无人机与 CI 0.42 Mild 指数卡" width="100%">
  </picture>
</div>

<p align="center">
  <img alt="version 2.0" src="https://img.shields.io/badge/version-2.0-1565C0?style=flat-square&amp;labelColor=10243A">
  <img alt="license MIT" src="https://img.shields.io/badge/license-MIT-2F9E58?style=flat-square&amp;labelColor=10243A">
  <img alt="python 3.9 or newer" src="https://img.shields.io/badge/python-%E2%89%A5%203.9-1565C0?style=flat-square&amp;labelColor=10243A">
  <img alt="platform Windows 10+ and macOS 12+" src="https://img.shields.io/badge/platform-Windows%2010%2B%20%C2%B7%20macOS%2012%2B-4A6A8A?style=flat-square&amp;labelColor=10243A">
  <img alt="stack YOLOv12 and ByteTrack" src="https://img.shields.io/badge/stack-YOLOv12%20%C3%97%20ByteTrack-0E8FBF?style=flat-square&amp;labelColor=10243A">
</p>

<p align="center">
  <a href="https://ktommy-star.github.io/uav-traffic-detection/"><b>项目主页</b></a> · <a href="#功能特性">功能特性</a> · <a href="#快速开始">快速开始</a> · <a href="#使用流程">使用流程</a> · <a href="#系统要求">系统要求</a> · <a href="#项目结构">项目结构</a> · <a href="#配置">配置</a> · <a href="#流水线">流水线</a> · <a href="#拥堵指数与预警">拥堵指数与预警</a> · <a href="#常见问题">常见问题</a> · <a href="#许可证">许可证</a> · <a href="#贡献与引用">贡献与引用</a>
</p>

## 功能特性

- **车辆检测** — YOLOv12m 模型，支持 5 类车辆（轿车、公交车、卡车、摩托车、自行车）
- **多目标追踪** — ByteTrack 算法，实时轨迹追踪与速度估算
- **拥堵指数** — 综合速度比、密度、通行时间比、排队长度四个维度
- **事故预警** — 基于 TTC（碰撞时间）的风险等级评估
- **信号灯控制** — 自适应配时，根据拥堵等级动态调整绿灯时长
- **Web Dashboard** — 实时监控面板，支持视频上传、在线分析、结果可视化

Dashboard 包含实时视频标注、拥堵指数趋势图（ECharts）、车辆类型统计、预警列表、信号灯状态面板、明暗主题切换。

## 快速开始

**Windows**：双击 `启动.bat`。首次运行自动创建虚拟环境并安装依赖。

**macOS**：双击 `启动.command`，或终端运行 `python3 start.py`。首次双击若提示无法验证开发者，右键文件 -> 打开 -> 点"打开"。

服务启动后浏览器自动打开 http://localhost:8080。

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/start-dark.svg">
    <img src="assets/editorial/start.svg" alt="一键启动插画：启动.bat 与 启动.command 指向终端中的 python3 start.py，终端显示 Dashboard 地址并打开本地控制台" width="100%">
  </picture>
</div>

### 手动安装（终端）

脚本已自动完成虚拟环境与依赖安装；如果想手动执行，在仓库根目录运行：

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python start.py
```

## 使用流程

1. 打开浏览器 Dashboard（默认 `http://localhost:8080`）。
2. 在「检测画面」区域点击上传无人机航拍视频，或把视频放进 `data/videos/`（`data/demo/` 也会被自动查找）。
3. 点击「开始分析」，后台按帧处理并输出 `outputs/annotated.mp4` 与 `outputs/results.json`。
4. 在右侧查看拥堵指数与等级、拥堵趋势、车辆类型分布、事故预警列表与信号灯相位。

<details>
<summary>Dashboard 接口一览（FastAPI）</summary>

| 接口 | 作用 |
| --- | --- |
| `GET /api/config` | 返回当前 `config.yaml` |
| `GET /api/status` | 处理状态、进度与摘要 |
| `POST /api/upload` | 上传视频到 `data/videos/` |
| `POST /api/process` | 启动后台处理，可传 `video_path` |
| `GET /api/abort` | 中断当前处理 |
| `GET /api/results/latest` | 最近若干帧结果 |
| `GET /api/results/summary` | 汇总统计（平均 / 最大 CI、风险分布等） |
| `GET /api/chart/ci_trend` | 抽样后的 CI 趋势数据 |
| `GET /api/chart/heatmap_data` | 抽样后的 CI 热度数据 |
| `GET /api/signal/status` | 当前信号灯相位与配时 |
| `GET /api/video/annotated` | 返回标注视频 |
| `WS /ws/live` | 每秒推送进度、最新帧与摘要 |

</details>

## 系统要求

| 项目 | 要求 |
|------|------|
| Python | 3.9+ |
| 操作系统 | Windows 10+ / macOS 12+ |
| GPU（推荐） | NVIDIA CUDA / Apple MPS |
| 浏览器 | Chrome / Edge / Safari |

CPU 模式可用，但处理速度约为 GPU 的 1/5。

## 项目结构

```text
├── start.py                  # 一键启动入口
├── 启动.bat                  # Windows 启动脚本
├── 启动.command              # macOS 启动脚本
├── config.yaml               # 全局配置文件
├── requirements.txt          # Python 依赖
├── src/
│   ├── detection/            # YOLOv12 车辆检测
│   ├── tracking/             # ByteTrack 追踪 + 特征提取
│   ├── analysis/             # 拥堵指数计算
│   ├── warning/              # 事故预警
│   ├── control/              # 信号灯控制
│   ├── dashboard/            # Web Dashboard
│   │   └── templates/        # HTML 模板
│   └── pipeline.py           # 主处理流水线
├── models/                   # 模型权重（自动下载）
├── data/
│   ├── videos/               # 上传视频
│   └── demo/                 # 示例视频
└── outputs/                  # 输出结果
```

## 配置

编辑 `config.yaml` 调整检测参数：`detection.model`（yolo12n/yolo12m/yolo12x）、`detection.frame_skip`（跳帧间隔）、`congestion.levels`（拥堵等级阈值）、`dashboard.port`（Web 端口）。

常用默认值（节选，完整字段见 `config.yaml`）：

```yaml
detection:
  model: yolo12m        # yolo12n / yolo12m / yolo12x
  conf_threshold: 0.25
  iou_threshold: 0.45
  input_size: 640
  frame_skip: 2         # 1=每帧, 2=隔帧, 3=隔两帧
tracking:
  track_thresh: 0.5
  track_buffer: 30
  match_thresh: 0.8
congestion:
  free_flow_speed: 50   # 自由流速度 km/h
  max_density: 120      # 拥堵密度（辆/km/车道）
  free_flow_time: 30    # 自由流通行时间 s
  max_queue_length: 100 # 最大排队容量
  weights:              # 四维权重
    speed_ratio: 0.35
    density: 0.40
    travel_time_ratio: 0.20
    queue_length: 0.05
  levels:
    smooth: [0, 0.3]
    mild: [0.3, 0.6]
    moderate: [0.6, 0.8]
    severe: [0.8, 1.0]
warning:
  levels:
    high: {prob: 0.8, ttc: 1.2}
    mid:  {prob: 0.6, ttc: 2.5}
    low:  {prob: 0.3, ttc: 5.0}
training:               # 可选：VisDrone 微调
  enabled: false
  batch_size: 16
  epochs: 50
  optimizer: AdamW
dashboard:
  port: 8080
  auto_open: true
```

## 流水线

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/pipeline-dark.svg">
    <img src="assets/editorial/pipeline.svg" alt="流水线插画：五张卡片依次为 YOLOv12 检测、ByteTrack 追踪、四维加权拥堵指数（四级色条，CI 0.42 Mild）、TTC / PET 风险预警（TTC 1.1 s，HIGH 0.80）与信号灯和面板（45/3/30 至 80/4/15 秒）" width="100%">
  </picture>
</div>

| 阶段 | 代码 | 做什么 | 关键参数 |
| --- | --- | --- | --- |
| 车辆检测 | `src/detection/detector.py` | YOLOv12 识别 5 类 COCO 车辆：car / bus / truck / motorcycle / bicycle | `conf_threshold: 0.25`、`iou_threshold: 0.45`、`input_size: 640`、`frame_skip: 2` |
| 追踪与测速 | `src/tracking/tracker.py` | 高 / 低置信度两阶段 IoU 匹配；相邻中心点位移换算 km/h；转向分类 | `track_thresh: 0.5`、`track_buffer: 30`、`match_thresh: 0.8` |
| 拥堵指数 | `src/analysis/congestion.py` | 四维加权：速度比 0.35、密度 0.40、通行时间比 0.20、排队长度 0.05，再做 EMA 时序平滑，输出 0–1 的 CI | `free_flow_speed 50`、`max_density 120`、`free_flow_time 30`、`max_queue_length 100`、分界 `0.3 / 0.6 / 0.8` |
| 事故预警 | `src/warning/warning.py` | TTC / PET 风险评估：按碰撞时间与后侵入时间定级，叠加同向 / 异向车间距判据与低速过滤，输出 high / mid / low 及响应动作 | TTC `1.2 / 2.5 / 5.0 s`、概率 `0.8 / 0.6 / 0.3`、同向 `3 / 7 / 12 m`、异向 `4 / 10 / 18 m` |
| 信号配时 | `src/control/__init__.py` | 按 CI 等级切换绿 / 黄 / 红配时并循环相位 | `45/3/30`、`55/3/25`、`65/4/20`、`80/4/15` 秒 |
| 面板推送 | `src/dashboard/app.py` | FastAPI 接口 + WebSocket 每秒推送 + ECharts 趋势图 | `localhost:8080`、`/ws/live` |

像素-米比例在 `pipeline.py` 中自标定：取检测框宽度中位数，按轿车宽约 1.8 m 估算（限幅 0.02–0.15 m/px）；车道数按画面中间 40% 为路面、车道宽 3.5 m 估算，并限制在 1–6 条。

## 拥堵指数与预警

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/editorial/index-dark.svg">
    <img src="assets/editorial/index.svg" alt="拥堵指数说明图：四维加权公式（速度比 0.35、密度 0.40、通行时间比 0.20、排队长度 0.05）与算例 0.42（轻度拥堵），四级 CI 色条（0.30 / 0.60 / 0.80）与 CI 0.42 标记，TTC 风险阈值卡与信号配时卡" width="100%">
  </picture>
</div>

### 拥堵指数（CI）

`src/analysis/congestion.py` 把四类指标归一化后加权求和，再做指数滑动平均（EMA），得到 0–1 的拥堵指数：

$$
CI_{\text{raw}} = 0.35\left(1 - \frac{v}{v_f}\right) + 0.40\,\frac{k}{k_{\max}} + 0.20\,\frac{\Delta t}{t_f} + 0.05\,\frac{q}{q_{\max}}, \qquad
CI_t = 0.4 \cdot CI_{\text{raw}} + 0.6 \cdot CI_{t-1}
$$

其中 $v_f = 50$ km/h 为自由流速度，$k_{\max} = 120$ 辆/km/车道为拥堵密度，$t_f = 30$ s 为自由流通行时间，$q_{\max} = 100$ 辆为最大排队容量；四项权重与全部阈值都在 `config.yaml` 中可调。

| CI 范围 | 等级 | 信号配时（绿 / 黄 / 红，秒） |
| --- | --- | --- |
| `< 0.3` | 畅通 | 45 / 3 / 30 |
| `0.3 – 0.6` | 轻度拥堵 | 55 / 3 / 25 |
| `0.6 – 0.8` | 中度拥堵 | 65 / 4 / 20 |
| `≥ 0.8` | 重度拥堵 | 80 / 4 / 15 |

### 事故预警

`src/warning/warning.py` 以 TTC（碰撞时间）与 PET（后侵入时间）为核心评估两车冲突，并结合车间距与速度方向过滤：

| 等级 | TTC | 概率 | 同向车间距 | 异向车间距 | 响应动作（延迟） |
| --- | --- | --- | --- | --- | --- |
| high | `≤ 1.2 s` | `0.80` | `< 3 m` | `< 4 m` | 信号灯强制红灯 + RSU 广播制动指令（200 ms） |
| mid | `≤ 2.5 s` | `0.60` | `< 7 m` | `< 10 m` | 路侧 LED 闪烁 + 车载 HUD 警示（500 ms） |
| low | `≤ 5.0 s` | `0.30` | `< 12 m` | `< 18 m` | 数据记录 + 管理中心弹窗（1000 ms） |

同向 / 异向由速度夹角判断（余弦 `> 0.6` 视为同向）；两车速度都低于 `0.8` 时视为静止排队，不触发预警。

## 常见问题

<details>
<summary>Windows 提示"未找到 Python"</summary>
安装 Python 3.9+，安装时勾选 "Add Python to PATH"<br>
https://www.python.org/downloads/
</details>

<details>
<summary>中文乱码</summary>
浏览器右键 -> 编码 -> UTF-8（Unicode）
</details>

<details>
<summary>处理速度慢</summary>
CPU 模式较慢是正常的。检查是否有 NVIDIA 显卡并安装了 CUDA 版本的 PyTorch。
</details>

<details>
<summary>macOS 提示"无法验证开发者"</summary>
右键 .command 文件 -> 打开 -> 点"打开"（仅首次需要）
</details>

## 许可证

MIT License（见 [LICENSE](LICENSE)）。**Tomphie 品牌名称、签名 logo 与图标（`assets/logo/tomphie-*`）为作者个人品牌资产，保留所有权利，不在 MIT 许可范围内。** 第三方依赖、字体与 Ultralytics AGPL-3.0 的许可说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 贡献与引用

- **欢迎提 Issue**：遇到运行问题、依赖安装失败，或想补充示例视频与场景说明，直接到 [Issues](https://github.com/KTommy-star/uav-traffic-detection/issues) 留言，写清系统、Python 版本与报错信息。仓库已启用 GitHub Actions 检查站点构建一致性与 SVG 规范，欢迎补充更多玩法；更多说明见 [CONTRIBUTING.md](CONTRIBUTING.md)。
- **引用（Citation）**：若在课程、论文或项目中用到本系统，可以这样引用：

```bibtex
@misc{ktommy-star2026uavtraffic,
  author       = {KTommy-star},
  title        = {UAV Traffic Detection System: YOLOv12 + ByteTrack aerial vehicle flow analytics},
  year         = {2026},
  howpublished = {\url{https://github.com/KTommy-star/uav-traffic-detection}},
  note         = {Local FastAPI dashboard, MIT License}
}
```

- **项目主页**：[ktommy-star.github.io/uav-traffic-detection](https://ktommy-star.github.io/uav-traffic-detection/) · **设计文档**：`docs/`（插画说明、内容锁报告与变更记录）。

---

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/tomphie-logo-dark.png">
    <img src="assets/logo/tomphie-logo.png" alt="Tomphie 签名标志：手写连笔 Tomphie 原笔画，黄色笔身配墨色描边、蓝色与青色叠影，右侧三条速度线为天青、品牌蓝与安全黄，四周是四个检测角标" width="300">
  </picture><br>
  <sub>Designed &amp; maintained by <b>Tomphie</b> · <a href="https://github.com/KTommy-star">KTommy-star</a></sub>
</p>
