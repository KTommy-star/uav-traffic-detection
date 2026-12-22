# Contributing to uav-traffic-detection

欢迎通过 Issue 反馈问题或提出想法，不需要写代码。

## 可以反馈什么

- **运行问题**：启动脚本（`启动.bat` / `启动.command` / `python3 start.py`）失败、依赖安装报错、模型权重下载失败；写清操作系统、Python 版本与报错文本。
- **分析结果**：检测 / 追踪 / 拥堵指数 / 预警 / 信号配时与 `config.yaml`、README 或源码描述不一致；给出视频特征（分辨率、帧率、场景）、配置改动与期望结果。
- **文档与示例**：README、`docs/` 或站点文案中不清楚、过时或错误的地方；如果愿意，附一段可公开的示例航拍视频说明。

## 本地自检

提交前建议跑一遍：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python start.py                              # 打开 http://localhost:8080 上传一段视频
python3 site/src/build_site.py --check       # 站点源码与 site/index.html 是否一致
```

CI（`.github/workflows/site-checks.yml`）会检查站点构建一致性、占位符、SVG 规范与 README 资源路径。

## 修改插画或站点（可选）

README 中的 4 组浅 / 深色插画与 `assets/logo/` 下的标志，都由 `assets/src/build_art.py` 从同一份几何生成，透明底、文字已转轮廓；站点是 `site/src/`（样式、标记、脚本、字体子集）经 `build_site.py` 内联得到的单文件：

```bash
python3 assets/src/build_art.py            # 写入 assets/editorial/ 与 assets/logo/
python3 assets/src/build_art.py --check    # 校验重建结果与仓库一致
python3 site/src/build_site.py             # 写入 site/index.html
python3 site/src/build_site.py --check     # 校验站点与重建一致
```

`build_art.py` 需要 `fontTools` 与四款 SIL OFL 字体（不随仓库分发，见 `assets/README.md`）；`build_site.py` 只用仓库内已提交的产物与 `site/src/fonts/` 下的 woff2 子集。手改导出 SVG 或 `site/index.html` 会被下一次构建覆盖，请改 `assets/src/` 与 `site/src/` 下的源文件。

## 约定与注意

- 像素-米换算与车道估算基于「轿车宽约 1.8 m、车道宽 3.5 m」的先验，换镜头或航拍高度后建议复核结果。
- 请只提交可公开的示例视频与结果，不要附带未公开的交通监控视频或受限素材。
- 参与即表示你的贡献以仓库许可发布：代码与文档均为 MIT（见 [LICENSE](LICENSE)），原创插画与站点可随源码重建。
