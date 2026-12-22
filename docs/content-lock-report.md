# Content-lock report

- Baseline: `readme-baseline.json`
- Candidate: `README.md`
- Verdict: **PASS** — baseline blocks, code, links, images, inline code and numbers preserved

## Summary

| Check | Missing / changed | Added |
| --- | ---: | ---: |
| Text blocks | 0 | 33 |
| Code blocks | 0 | — |
| Links | 0 | 15 |
| Images | 0 | 15 |
| Inline code tokens | 0 | — |
| Numbers | 0 | — |
| Reflowed blocks (same words) | 0 | — |

## Added text blocks (review)

- `[code] @misc{ktommy-star2026uavtraffic, author = {KTommy-star}, title = {UAV Traffic Detection System: YOLOv12 + ByteTrack aerial vehicle flow analytics}, year = {2026}, howpublished = {\url{https://github.com/KTommy-star/uav-traffic-detection}}, note = {Local FastAPI dashboard, MIT License} }`
- `[code] detection: model: yolo12m # yolo12n / yolo12m / yolo12x conf_threshold: 0.25 iou_threshold: 0.45 input_size: 640 frame_skip: 2 # 1=每帧, 2=隔帧, 3=隔两帧 tracking: track_thresh: 0.5 track_buffer: 30 match_thresh: 0.8 congestion: free_flow_speed: 50 # 自由流速度 km/h max_density: 120 # 拥堵密度（辆/km/车道） free_flow_time: 30 # 自由流通行时间 s max_queue_length: 100 # 最大排队容量 weights: # 四维权重 speed_ratio: 0.35 density: 0.40 travel_time_ratio: 0.20 queue_length: 0.05 levels: smooth: [0, 0.3] mild: [0.3, 0.6] moderate: [0.6, 0.8] severe: [0.8, 1.0] warning: levels: high: {prob: 0.8, ttc: 1.2} mid: {prob: 0.6, ttc: 2.5} low: {prob: 0.3, ttc: 5.0} training: # 可选：VisDrone 微调 enabled: false batch_size: 16 epochs: 50 optimizer: AdamW dashboard: port: 8080 auto_open: true`
- `[code] python3 -m venv .venv source .venv/bin/activate # Windows: .venv\Scripts\activate pip install -r requirements.txt python start.py`
- `[heading] 事故预警`
- `[heading] 使用流程`
- `[heading] 手动安装（终端）`
- `[heading] 拥堵指数与预警`
- `[heading] 拥堵指数（CI）`
- `[heading] 流水线`
- `[heading] 贡献与引用`
- `[html] Dashboard 接口一览（FastAPI）`
- `[html] Designed & maintained by Tomphie · KTommy-star`
- `[html] 项目主页 · 功能特性 · 快速开始 · 使用流程 · 系统要求 · 项目结构 · 配置 · 流水线 · 拥堵指数与预警 · 常见问题 · 许可证 · 贡献与引用`
- `[list] 在「检测画面」区域点击上传无人机航拍视频，或把视频放进 data/videos/（data/demo/ 也会被自动查找）。`
- `[list] 在右侧查看拥堵指数与等级、拥堵趋势、车辆类型分布、事故预警列表与信号灯相位。`
- `[list] 引用（Citation）：若在课程、论文或项目中用到本系统，可以这样引用：`
- `[list] 打开浏览器 Dashboard（默认 http://localhost:8080）。`
- `[list] 欢迎提 Issue：遇到运行问题、依赖安装失败，或想补充示例视频与场景说明，直接到 Issues 留言，写清系统、Python 版本与报错信息。仓库已启用 GitHub Actions 检查站点构建一致性与 SVG 规范，欢迎补充更多玩法；更多说明见 CONTRIBUTING.md。`
- `[list] 点击「开始分析」，后台按帧处理并输出 outputs/annotated.mp4 与 outputs/results.json。`
- `[list] 项目主页：ktommy-star.github.io/uav-traffic-detection · 设计文档：docs/（插画说明、内容锁报告与变更记录）。`
- `[paragraph] $$ CI_{\text{raw}} = 0.35\left(1 - \frac{v}{v_f}\right) + 0.40\,\frac{k}{k_{\max}} + 0.20\,\frac{\Delta t}{t_f} + 0.05\,\frac{q}{q_{\max}}, \qquad CI_t = 0.4 \cdot CI_{\text{raw}} + 0.6 \cdot CI_{t-1} $$`
- `[paragraph] src/analysis/congestion.py 把四类指标归一化后加权求和，再做指数滑动平均（EMA），得到 0–1 的拥堵指数：`
- `[paragraph] src/warning/warning.py 以 TTC（碰撞时间）与 PET（后侵入时间）为核心评估两车冲突，并结合车间距与速度方向过滤：`
- `[paragraph] 像素-米比例在 pipeline.py 中自标定：取检测框宽度中位数，按轿车宽约 1.8 m 估算（限幅 0.02–0.15 m/px）；车道数按画面中间 40% 为路面、车道宽 3.5 m 估算，并限制在 1–6 条。`
- `[paragraph] 其中 $v_f = 50$ km/h 为自由流速度，$k_{\max} = 120$ 辆/km/车道为拥堵密度，$t_f = 30$ s 为自由流通行时间，$q_{\max} = 100$ 辆为最大排队容量；四项权重与全部阈值都在 config.yaml 中可调。`
- `[paragraph] 同向 / 异向由速度夹角判断（余弦 > 0.6 视为同向）；两车速度都低于 0.8 时视为静止排队，不触发预警。`
- `[paragraph] 常用默认值（节选，完整字段见 config.yaml）：`
- `[paragraph] 脚本已自动完成虚拟环境与依赖安装；如果想手动执行，在仓库根目录运行：`
- `[quote] TL;DR — 上传无人机航拍视频，本地完成 YOLOv12 检测、ByteTrack 追踪与测速；四维加权拥堵指数（速度 0.35 · 密度 0.40 · 通行时间 0.20 · 排队 0.05）与 TTC / PET 事故预警实时联动自适应信号配时，在 http://localhost:8080 的 Dashboard 一屏看完。`
- `[table] CI 范围 | 等级 | 信号配时（绿 / 黄 / 红，秒） < 0.3 | 畅通 | 45 / 3 / 30 0.3 – 0.6 | 轻度拥堵 | 55 / 3 / 25 0.6 – 0.8 | 中度拥堵 | 65 / 4 / 20 ≥ 0.8 | 重度拥堵 | 80 / 4 / 15`
- `[table] 接口 | 作用 GET /api/config | 返回当前 config.yaml GET /api/status | 处理状态、进度与摘要 POST /api/upload | 上传视频到 data/videos/ POST /api/process | 启动后台处理，可传 video_path GET /api/abort | 中断当前处理 GET /api/results/latest | 最近若干帧结果 GET /api/results/summary | 汇总统计（平均 / 最大 CI、风险分布等） GET /api/chart/ci_trend | 抽样后的 CI 趋势数据 GET /api/chart/heatmap_data | 抽样后的 CI 热度数据 GET /api/signal/status | 当前信号灯相位与配时 GET /api/video/annotated | 返回标注视频 WS /ws/live | 每秒推送进度、最新帧与摘要`
- `[table] 等级 | TTC | 概率 | 同向车间距 | 异向车间距 | 响应动作（延迟） high | ≤ 1.2 s | 0.80 | < 3 m | < 4 m | 信号灯强制红灯 + RSU 广播制动指令（200 ms） mid | ≤ 2.5 s | 0.60 | < 7 m | < 10 m | 路侧 LED 闪烁 + 车载 HUD 警示（500 ms） low | ≤ 5.0 s | 0.30 | < 12 m | < 18 m | 数据记录 + 管理中心弹窗（1000 ms）`
- `[table] 阶段 | 代码 | 做什么 | 关键参数 车辆检测 | src/detection/detector.py | YOLOv12 识别 5 类 COCO 车辆：car / bus / truck / motorcycle / bicycle | conf_threshold: 0.25、iou_threshold: 0.45、input_size: 640、frame_skip: 2 追踪与测速 | src/tracking/tracker.py | 高 / 低置信度两阶段 IoU 匹配；相邻中心点位移换算 km/h；转向分类 | track_thresh: 0.5、track_buffer: 30、match_thresh: 0.8 拥堵指数 | src/analysis/congestion.py | 四维加权：速度比 0.35、密度 0.40、通行时间比 0.20、排队长度 0.05，再做 EMA 时序平滑，输出 0–1 的 CI | free_flow_speed 50、max_density 120、free_flow_time 30、max_queue_length 100、分界 0.3 / 0.6 / 0.8 事故预警 | src/warning/warning.py | TTC / PET 风险评估：按碰撞时间与后侵入时间定级，叠加同向 / 异向车间距判据与低速过滤，输出 high / mid / low 及响应动作 | TTC 1.2 / 2.5 / 5.0 s、概率 0.8 / 0.6 / 0.3、同向 3 / 7 / 12 m、异向 4 / 10 / 18 m 信号配时 | src/control/init.py | 按 CI 等级切换绿 / 黄 / 红配时并循环相位 | 45/3/30、55/3/25、65/4/20、80/4/15 秒 面板推送 | src/dashboard/app.py | FastAPI 接口 + WebSocket 每秒推送 + ECharts 趋势图 | localhost:8080、/ws/live`

## Added links

- `#使用流程`
- `#功能特性`
- `#常见问题`
- `#快速开始`
- `#拥堵指数与预警`
- `#流水线`
- `#系统要求`
- `#许可证`
- `#贡献与引用`
- `#配置`
- `#项目结构`
- `CONTRIBUTING.md`
- `https://github.com/KTommy-star`
- `https://github.com/KTommy-star/uav-traffic-detection/issues`
- `https://ktommy-star.github.io/uav-traffic-detection/`

## Added images

- `assets/editorial/hero-dark.svg`
- `assets/editorial/hero.svg`
- `assets/editorial/index-dark.svg`
- `assets/editorial/index.svg`
- `assets/editorial/pipeline-dark.svg`
- `assets/editorial/pipeline.svg`
- `assets/editorial/start-dark.svg`
- `assets/editorial/start.svg`
- `assets/logo/tomphie-logo-dark.png`
- `assets/logo/tomphie-logo.png`
- `https://img.shields.io/badge/license-MIT-2F9E58?style=flat-square&labelColor=10243A`
- `https://img.shields.io/badge/platform-Windows%2010%2B%20%C2%B7%20macOS%2012%2B-4A6A8A?style=flat-square&labelColor=10243A`
- `https://img.shields.io/badge/python-%E2%89%A5%203.9-1565C0?style=flat-square&labelColor=10243A`
- `https://img.shields.io/badge/stack-YOLOv12%20%C3%97%20ByteTrack-0E8FBF?style=flat-square&labelColor=10243A`
- `https://img.shields.io/badge/version-2.0-1565C0?style=flat-square&labelColor=10243A`

## Added inline code

- `/ws/live`
- `0.3 / 0.6 / 0.8`
- `0.3 – 0.6`
- `0.30`
- `0.6 – 0.8`
- `0.60`
- `0.8`
- `0.8 / 0.6 / 0.3`
- `0.80`
- `1.2 / 2.5 / 5.0 s`
- `3 / 7 / 12 m`
- `4 / 10 / 18 m`
- `45/3/30`
- `55/3/25`
- `65/4/20`
- `80/4/15`
- `< 0.3`
- `< 10 m`
- `< 12 m`
- `< 18 m`
- `< 3 m`
- `< 4 m`
- `< 7 m`
- `> 0.6`
- `GET /api/abort`
- `GET /api/chart/ci_trend`
- `GET /api/chart/heatmap_data`
- `GET /api/config`
- `GET /api/results/latest`
- `GET /api/results/summary`
- `GET /api/signal/status`
- `GET /api/status`
- `GET /api/video/annotated`
- `POST /api/process`
- `POST /api/upload`
- `WS /ws/live`
- `conf_threshold: 0.25`
- `config.yaml`
- `data/demo/`
- `data/videos/`
- `docs/`
- `frame_skip: 2`
- `free_flow_speed 50`
- `free_flow_time 30`
- `http://localhost:8080`
- `input_size: 640`
- `iou_threshold: 0.45`
- `localhost:8080`
- `match_thresh: 0.8`
- `max_density 120`
- `max_queue_length 100`
- `outputs/annotated.mp4`
- `outputs/results.json`
- `pipeline.py`
- `src/analysis/congestion.py`
- `src/control/__init__.py`
- `src/dashboard/app.py`
- `src/detection/detector.py`
- `src/tracking/tracker.py`
- `src/warning/warning.py`
- `track_buffer: 30`
- `track_thresh: 0.5`
- `video_path`
- `≤ 1.2 s`
- `≤ 2.5 s`
- `≤ 5.0 s`
- `≥ 0.8`

## Added numbers

- `0`
- `0.02`
- `0.05`
- `0.15`
- `0.20`
- `0.25`
- `0.3`
- `0.30`
- `0.35`
- `0.4`
- `0.40`
- `0.45`
- `0.5`
- `0.6`
- `0.60`
- `0.8`
- `0.80`
- `1`
- `1.2`
- `1.8`
- `10`
- `100`
- `1000`
- `12`
- `120`
- `15`
- `18`
- `2`
- `2.5`
- `20`
- `200`
- `25`
- `3`
- `3.5`
- `30`
- `4`
- `40%`
- `45`
- `45/3/30`
- `5`
- `5.0`
- `50`
- `500`
- `55`
- `55/3/25`
- `6`
- `640`
- `65`
- `65/4/20`
- `7`
- `80`
- `80/4/15`
- `8080`
