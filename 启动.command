#!/bin/bash
# 无人机车流检测系统 — Mac 一键启动（双击即可）
set -e
cd "$(cd "$(dirname "$0")" && pwd)"

echo "========================================="
echo "  无人机车流检测系统 v2.0"
echo "========================================="

# ---- 找 Python ----
PY=""
for cmd in python3 python; do
    if command -v $cmd &>/dev/null; then
        PY=$cmd
        break
    fi
done

if [ -z "$PY" ]; then
    echo "[ERROR] 未找到 Python，请先安装 Python 3.9+"
    echo "        https://www.python.org/downloads/"
    read -p "按回车退出..."
    exit 1
fi
echo "[OK] $($PY --version)"

# ---- 创建 venv + 安装依赖 ----
if [ ! -d ".venv" ]; then
    echo "[1/2] 创建虚拟环境并安装依赖（首次运行约 3-5 分钟）..."
    $PY -m venv .venv
    .venv/bin/pip install --upgrade pip
    .venv/bin/pip install -r requirements.txt
    echo "[OK] 依赖安装完成"
fi

# ---- 确保目录 ----
mkdir -p data/videos outputs

# ---- 启动 ----
echo ""
echo "  服务启动中: http://localhost:8080"
echo "  按 Ctrl+C 停止"
echo ""

sleep 1 && open http://localhost:8080 2>/dev/null &
exec .venv/bin/python3 start.py
