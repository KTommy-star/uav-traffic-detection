"""
FastAPI Web Dashboard — 无人机车流检测系统
提供实时监控、拥堵热力图、预警面板、视频上传等功能
"""
import asyncio
import json
import sys
import threading
import webbrowser
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import yaml
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from loguru import logger
import uvicorn

_src_dir = str(Path(__file__).resolve().parent.parent)
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

from pipeline import TrafficPipeline
from control import SignalController

signal_ctrl = SignalController()


# ---- JSON 序列化安全 ----
def _py_type(obj):
    """递归转换 numpy 类型为 Python 原生类型"""
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, dict):
        return {k: _py_type(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_py_type(v) for v in obj]
    return obj


def json_response(data, status_code=200):
    """JSONResponse with numpy-safe serialization"""
    return JSONResponse(_py_type(data), status_code=status_code)

# ---- 全局状态 ----
pipeline: Optional[TrafficPipeline] = None
current_results = []
processing = False
process_error: Optional[str] = None
process_progress = {"current": 0, "total": 0}
config: dict = {}
_ws_clients: list = []


def load_config():
    global config
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)


load_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Dashboard 启动中...")
    load_config()
    # 自动打开浏览器
    if config.get("dashboard", {}).get("auto_open", True):
        host = config.get("dashboard", {}).get("host", "0.0.0.0")
        port = config.get("dashboard", {}).get("port", 8080)
        threading.Thread(target=lambda: (
            __import__("time").sleep(1.5),
            webbrowser.open(f"http://localhost:{port}")
        ), daemon=True).start()
    yield
    logger.info("Dashboard 关闭")


app = FastAPI(title="无人机车流检测系统", version="2.0", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def index():
    template_path = Path(__file__).parent / "templates" / "index.html"
    return template_path.read_text(encoding="utf-8")


@app.get("/api/config")
async def get_config():
    return json_response(config)


@app.get("/api/status")
async def get_status():
    try:
        global processing, current_results, process_progress
        summary = {}
        if pipeline:
            try:
                summary = pipeline.get_summary()
            except Exception:
                pass
        return json_response({
            "processing": processing,
            "results_count": len(current_results),
            "error": process_error,
            "progress": process_progress or {"current": 0, "total": 0},
            "summary": summary,
        })
    except Exception as e:
        return json_response({"processing": False, "results_count": 0, "error": str(e), "progress": {"current":0,"total":0}, "summary": {}})


@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):
    """上传视频"""
    video_dir = Path(config["paths"]["video_dir"])
    video_dir.mkdir(parents=True, exist_ok=True)
    file_path = video_dir / file.filename
    content = await file.read()
    file_path.write_bytes(content)
    logger.info(f"视频已上传: {file_path}")
    return json_response({"status": "ok", "path": str(file_path)})


def _on_progress(current: int, total: int):
    """处理进度回调"""
    global process_progress
    process_progress = {"current": current, "total": total}


def _run_pipeline(video_path: str):
    """后台运行 pipeline"""
    global pipeline, current_results, processing, process_error, process_progress
    processing = True
    process_error = None
    current_results = []
    process_progress = {"current": 0, "total": 0}
    pipeline = TrafficPipeline(progress_callback=_on_progress)
    try:
        output_path = str(Path(config["paths"]["output_dir"]) / "annotated.mp4")
        current_results = pipeline.run(video_path, output_path)
        pipeline.save_results()
        logger.info(f"处理完成: {len(current_results)} 帧")
    except Exception as e:
        logger.error(f"处理失败: {e}")
        process_error = str(e)
    finally:
        processing = False


@app.post("/api/process")
async def start_processing(background_tasks: BackgroundTasks,
                           video_path: Optional[str] = None):
    """开始处理视频（后台异步）"""
    global processing, process_error

    if processing:
        return json_response({"status": "error", "message": "已在处理中"})

    # 自动查找视频
    if not video_path:
        for d in [config["paths"]["video_dir"], config["paths"]["demo_dir"]]:
            videos = list(Path(d).glob("*.mp4"))
            if videos:
                video_path = str(videos[0])
                break
        if not video_path:
            return json_response({"status": "error", "message": "无可用视频，请先上传"})

    if not Path(video_path).exists():
        return json_response({"status": "error", "message": f"视频不存在: {video_path}"})

    process_error = None
    background_tasks.add_task(_run_pipeline, video_path)
    logger.info(f"处理已启动: {video_path}")
    return json_response({"status": "ok", "message": "处理已启动", "video": video_path})


@app.get("/api/abort")
async def abort_processing():
    """中断处理"""
    global processing
    if pipeline:
        pipeline.abort()
    processing = False
    return json_response({"status": "ok"})


@app.get("/api/results/latest")
async def latest_results(limit: int = 50):
    src = current_results or (pipeline.result_history if pipeline else [])
    if not src:
        return json_response([])
    return json_response(src[-min(limit, len(src)):])


@app.get("/api/results/summary")
async def results_summary():
    if pipeline:
        return json_response(pipeline.get_summary())
    return json_response({"error": "请先处理视频"})


@app.get("/api/chart/ci_trend")
async def ci_trend_data():
    src = current_results or (pipeline.result_history if pipeline else [])
    if not src:
        return json_response([])
    step = max(1, len(src) // 200)
    sampled = src[::step]
    result = []
    for r in sampled:
        # count vehicle types
        vtypes = {}
        for t in r.get("tracks", []):
            cls = t.get("class", "unknown")
            vtypes[cls] = vtypes.get(cls, 0) + 1
        result.append({
            "timestamp": r["timestamp"],
            "ci": r["congestion"]["ci"],
            "level": r["congestion"]["level"],
            "vehicle_count": r["vehicle_count"],
            "risk": r["warning"]["risk_level"],
            "vehicle_types": vtypes,
            "weights": r["congestion"].get("weights", {}),
            "components": r["congestion"].get("components", {}),
        })
    return json_response(result)


@app.get("/api/chart/heatmap_data")
async def heatmap_data():
    if not current_results:
        return json_response([])
    step = max(1, len(current_results) // 100)
    return json_response([{
        "x": i * step,
        "y": 0,
        "value": current_results[i]["congestion"]["ci"],
    } for i in range(0, len(current_results), step)])


@app.get("/api/signal/status")
async def signal_status():
    """信号灯控制状态"""
    global current_results, pipeline
    src = current_results or (pipeline.result_history if pipeline else [])
    if src:
        latest = src[-1]
        ci_val = latest["congestion"]["ci"]
        ci_level = latest["congestion"]["level"]
    else:
        ci_val, ci_level = 0.0, "畅通"
    status = signal_ctrl.update(ci_val, ci_level)
    return json_response(status)


@app.get("/api/video/annotated")
async def get_video():
    video_path = Path(config["paths"]["output_dir"]) / "annotated.mp4"
    if video_path.exists():
        return FileResponse(str(video_path), media_type="video/mp4")
    return json_response({"error": "标注视频不存在"}, status_code=404)


@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 实时推送进度 + 结果"""
    await websocket.accept()
    global current_results, processing, process_progress, _ws_clients
    _ws_clients.append(websocket)
    last_idx = 0
    try:
        while True:
            await asyncio.sleep(1)
            new_data = current_results[last_idx:]
            last_idx = len(current_results)
            await websocket.send_json(_py_type({
                "processing": processing,
                "progress": process_progress,
                "new_frames": len(new_data),
                "latest": current_results[-1] if current_results else None,
                "summary": pipeline.get_summary() if pipeline else {},
            }))
    except WebSocketDisconnect:
        _ws_clients.remove(websocket)


def main():
    host = config.get("dashboard", {}).get("host", "0.0.0.0")
    port = config.get("dashboard", {}).get("port", 8080)
    logger.info(f"Dashboard 启动: http://localhost:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
