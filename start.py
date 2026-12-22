#!/usr/bin/env python3
"""
无人机车流检测系统 — 一键启动入口
用法: python3 start.py
自动: 检测 GPU → 启动 FastAPI 服务 → 打开浏览器
"""
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

# ---- Windows 终端中文编码修复 ----
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR / "src"))

import yaml
from dashboard.app import app
import uvicorn


def _check_torch_gpu():
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            print(f"[GPU] CUDA: {name}")
            return "cuda"
        elif torch.backends.mps.is_available():
            print("[GPU] Apple MPS (Metal Performance Shaders)")
            return "mps"
        else:
            print("[GPU] 无 GPU 加速，使用 CPU（速度较慢但可用）")
            return "cpu"
    except ImportError:
        print("[GPU] torch 未安装，将使用 CPU")
        return "cpu"


def open_browser(port: int):
    time.sleep(1.5)
    webbrowser.open(f"http://localhost:{port}")


def main():
    config_path = PROJECT_DIR / "config.yaml"
    if not config_path.exists():
        print("[ERROR] config.yaml not found!")
        sys.exit(1)

    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f)

    host = config.get("dashboard", {}).get("host", "0.0.0.0")
    port = config.get("dashboard", {}).get("port", 8080)
    auto_open = config.get("dashboard", {}).get("auto_open", True)

    for d in ["data/videos", "data/demo", "models", "outputs"]:
        (PROJECT_DIR / d).mkdir(parents=True, exist_ok=True)

    _check_torch_gpu()

    if auto_open:
        threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    print(f"""
╔══════════════════════════════════════════╗
║     🛸 无人机车流检测系统 v2.0         ║
║     Dashboard: http://localhost:{port}    ║
║     按 Ctrl+C 停止服务                  ║
╚══════════════════════════════════════════╝
""")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
