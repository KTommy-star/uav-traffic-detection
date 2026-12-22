"""
主处理 Pipeline
整合 YOLOv12 检测 → ByteTrack 追踪 → 特征提取 → 拥堵评估 → 预警
"""
import cv2
import numpy as np
import yaml
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from loguru import logger
from collections import defaultdict

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from detection.detector import VehicleDetector
from tracking.tracker import ByteTracker, FeatureExtractor
from analysis.congestion import CongestionIndex
from warning.warning import AccidentWarning


# ---- 检测框绘制颜色 ----
CLASS_COLORS = {
    "car":        (0, 255, 0),     # 绿
    "bus":        (255, 140, 0),   # 橙
    "truck":      (0, 140, 255),   # 蓝
    "motorcycle": (255, 255, 0),   # 青
    "bicycle":    (255, 0, 255),   # 紫
}

CI_COLORS_BGR = {
    "畅通":   (0, 255, 0),
    "轻度拥堵": (0, 255, 255),
    "中度拥堵": (0, 165, 255),
    "重度拥堵": (0, 0, 255),
}

RISK_LEVEL_EN = {
    "high": "HIGH",
    "mid":  "MID",
    "low":  "LOW",
    "safe": "SAFE",
}

def _ci_level_en(ci_val: float) -> str:
    """直接从 CI 数值返回英文标签，不依赖中文字符串"""
    if ci_val < 0.3:
        return "Smooth"
    elif ci_val < 0.6:
        return "Mild Congestion"
    elif ci_val < 0.8:
        return "Moderate Congestion"
    else:
        return "Severe Congestion"


class TrafficPipeline:
    """完整的交通分析 Pipeline — 真实 YOLO 检测"""

    def __init__(self, config_path: str = None, progress_callback=None):
        if config_path is None:
            config_path = Path(__file__).resolve().parent.parent / "config.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.detector = VehicleDetector(config_path)
        self.tracker = ByteTracker(config_path)
        self.feature_extractor = FeatureExtractor(config_path)
        self.congestion = CongestionIndex(config_path)
        self.warning_system = AccidentWarning(config_path)
        self.progress_callback = progress_callback

        self.output_dir = Path(self.config["paths"]["output_dir"])
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 跳帧缓存
        self._last_detections: List[dict] = []
        self._last_detection_frame: Dict[int, dict] = {}

        # 全局状态
        self.global_tracks: Dict[int, dict] = {}
        self.result_history: List[Dict] = []
        self._abort = False

    def abort(self):
        """中断处理"""
        self._abort = True

    def run(self, video_path: str, output_video: Optional[str] = None,
            callback=None) -> List[Dict]:
        """运行完整 pipeline

        Args:
            video_path: 输入视频路径
            output_video: 输出标注视频路径
            callback: 每帧回调 fn(frame_idx, frame_result)
        """
        # 加载模型
        self.detector.load_model()

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise FileNotFoundError(f"无法打开视频: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        w, h = int(cap.get(3)), int(cap.get(4))
        logger.info(f"Pipeline 启动: {video_path} | {fps:.1f}fps | {w}x{h} | {total_frames}帧")

        # 自标定：从检测到的车辆尺寸反推像素-米比例
        # 典型轿车宽 ~1.8m，取所有检测框宽度的中位数估计
        self._px2m = 0.05  # 初始默认值
        self._px2m_samples = []

        # 输出分辨率限制（最大 1920 宽，保持比例）
        MAX_OUTPUT_W = 1920
        out_w, out_h = w, h
        if w > MAX_OUTPUT_W:
            scale = MAX_OUTPUT_W / w
            out_w, out_h = MAX_OUTPUT_W, int(h * scale)

        # 输出写入器（优先 H.264，浏览器兼容）
        writer = None
        if output_video:
            for codec in ["avc1", "mp4v"]:
                fourcc = cv2.VideoWriter_fourcc(*codec)
                writer = cv2.VideoWriter(output_video, fourcc, fps, (out_w, out_h))
                if writer.isOpened():
                    logger.info(f"输出编码: {codec}, 分辨率: {out_w}x{out_h}")
                    break
                writer = None

        t_start = time.time()
        pixel_to_meter = self._px2m  # 自标定值，随帧更新

        for frame_idx in range(total_frames):
            if self._abort:
                logger.info("Pipeline 被中断")
                break

            ret, frame = cap.read()
            if not ret:
                break

            # ---- Step 1: YOLO 检测（带跳帧） ----
            if self.detector.should_detect():
                detections = self.detector.detect(frame)
                self._last_detections = detections
                self._last_detection_frame = {
                    self._box_key(d): d for d in detections
                }
                # 自标定：用车宽中位数估算像素-米比例
                self._calibrate_scale(detections)
                pixel_to_meter = self._px2m
            else:
                detections = self._last_detections

            # ---- Step 2: ByteTrack 追踪 ----
            active_tracks = self.tracker.update(detections)

            # ---- Step 3: 特征提取 ----
            for track in active_tracks:
                track["speed"] = self.feature_extractor.compute_speed(
                    track, pixel_to_meter, fps)
                track["turn"] = self.feature_extractor.classify_turn(track)

                traj = track.get("trajectory", [])
                if len(traj) >= 2:
                    p1, p2 = traj[-2], traj[-1]
                    dx = (p2[0] - p1[0]) * pixel_to_meter * fps
                    dy = (p2[1] - p1[1]) * pixel_to_meter * fps
                    track["velocity"] = (dx, dy)
                else:
                    track["velocity"] = (0.0, 0.0)

                tid = track["id"]
                if tid in self.global_tracks:
                    self.global_tracks[tid]["trajectory"] = track["trajectory"]
                    self.global_tracks[tid]["speed_history"].append(track["speed"])
                else:
                    self.global_tracks[tid] = {
                        "id": tid,
                        "class": track["class"],
                        "trajectory": track["trajectory"],
                        "speed_history": [track["speed"]],
                        "turn_history": [track.get("turn", "unknown")],
                    }

            # ---- Step 4: 拥堵指数 ----
            if len(active_tracks) > 0:
                avg_speed = float(np.mean([t.get("speed", 0) for t in active_tracks]))
            else:
                avg_speed = 0.0

            # ---- CI 输入（自标定尺度） ----
            road_length_m = w * self._px2m
            road_width_m = h * 0.4 * self._px2m       # 画面中间 40% 为路面
            num_lanes = max(1, min(6, int(road_width_m / 3.5)))
            road_length_km = max(0.01, road_length_m / 1000)

            density = len(active_tracks) / (road_length_km * num_lanes) if road_length_km > 0 else 0

            queue_length = sum(1 for t in active_tracks if t.get("speed", 0) < 10)

            ci_result = self.congestion.compute(
                avg_speed, density, 0, queue_length,
                vehicle_count=len(active_tracks),
                road_length_m=road_length_m,
                num_lanes=num_lanes)

            # ---- Step 5: 预警 ----
            risk_result = self.warning_system.compute_risk(
                active_tracks, frame_idx / max(fps, 1), pixel_to_meter)

            # ---- 汇总 ----
            frame_ts = round(frame_idx / max(fps, 1), 2)
            frame_result = {
                "frame": frame_idx,
                "timestamp": frame_ts,
                "vehicle_count": len(active_tracks),
                "detections": len(detections),
                "congestion": ci_result,
                "warning": risk_result,
                "tracks": [{
                    "id": t["id"],
                    "class": t["class"],
                    "bbox": t.get("bbox", []),
                    "center": t["center"],
                    "speed": round(t.get("speed", 0), 2),
                    "confidence": round(t.get("confidence", 0), 2),
                    "turn": t.get("turn", "unknown"),
                    "trajectory_length": len(t.get("trajectory", [])),
                } for t in active_tracks],
            }
            self.result_history.append(frame_result)

            # ---- 绘制到帧上 ----
            if writer:
                self._draw_frame(frame, active_tracks, frame_result)

            # ---- 写入输出视频 ----
            if writer:
                out_frame = cv2.resize(frame, (out_w, out_h)) if (out_w, out_h) != (w, h) else frame
                writer.write(out_frame)

            # ---- 回调 ----
            if callback:
                callback(frame_idx, frame_result)

            # ---- 进度日志 ----
            if frame_idx % 50 == 0:
                elapsed = time.time() - t_start
                eta = (elapsed / (frame_idx + 1)) * (total_frames - frame_idx - 1)
                logger.info(
                    f"Frame {frame_idx}/{total_frames} | "
                    f"车辆: {len(active_tracks)} | CI: {ci_result['ci']:.3f}({ci_result['level']}) | "
                    f"ETa {eta:.0f}s")

            # ---- 进度回调 ----
            if self.progress_callback:
                self.progress_callback(frame_idx, total_frames)

        cap.release()
        if writer:
            writer.release()

        elapsed = time.time() - t_start
        logger.info(f"Pipeline 完成 | {len(self.result_history)}帧 | 耗时 {elapsed:.0f}s | "
                    f"速度 {len(self.result_history)/elapsed:.1f} fps")
        return self.result_history

    def _draw_frame(self, frame: np.ndarray, tracks: List[dict], result: Dict):
        """绘制检测框 + 标签"""
        ci = result["congestion"]
        warn = result["warning"]
        h, w = frame.shape[:2]

        # ---- 检测框 + 标签 ----
        FONT = cv2.FONT_HERSHEY_SIMPLEX
        FONT_SCALE = 0.7
        FONT_THICK = 2

        for track in tracks:
            bbox = track.get("bbox", [])
            if len(bbox) != 4:
                continue
            x1, y1, x2, y2 = map(int, bbox)
            cls_name = track.get("class", "car").title()
            color = CLASS_COLORS.get(cls_name.lower(), (255, 255, 255))
            conf = track.get("confidence", 0)

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)

            label = f"{cls_name} {conf:.2f}"
            (lw, lh), baseline = cv2.getTextSize(label, FONT, FONT_SCALE, FONT_THICK)
            label_y = y1 - 6 if y1 - lh - 8 > 0 else y1 + lh + 8
            cv2.rectangle(frame, (x1, label_y - lh - 4), (x1 + lw + 6, label_y + 4), color, -1)
            cv2.putText(frame, label, (x1 + 3, label_y),
                        FONT, FONT_SCALE, (255, 255, 255), FONT_THICK, cv2.LINE_AA)

            speed = track.get("speed", 0)
            if speed > 2:
                spd_label = f"{speed:.0f} km/h"
                cv2.putText(frame, spd_label, (x1, y2 + 18),
                            FONT, 0.5, color, 1, cv2.LINE_AA)

            center = track.get("center", ((x1 + x2) // 2, (y1 + y2) // 2))
            cv2.circle(frame, (int(center[0]), int(center[1])), 4, color, -1)

    def _calibrate_scale(self, detections: List[dict]):
        """从车辆检测框宽度自标定像素-米比例
        典型轿车宽 ~1.8m，取历史中位数抗 outlier"""
        widths = []
        for d in detections:
            bbox = d.get("bbox", [])
            if len(bbox) == 4:
                w_px = bbox[2] - bbox[0]
                if 20 < w_px < 500:   # 合理车宽范围（像素）
                    widths.append(w_px)
        if len(widths) >= 3:
            median_w = float(np.median(widths))
            est = 1.8 / median_w
            self._px2m_samples.append(est)
            # 保留最近 300 个样本，取中位数
            if len(self._px2m_samples) > 300:
                self._px2m_samples = self._px2m_samples[-300:]
            self._px2m = float(np.median(self._px2m_samples))
            # 安全范围：每像素 0.02-0.15m（对应道路宽度 60-450m@1920px）
            self._px2m = max(0.02, min(0.15, self._px2m))

    @staticmethod
    def _box_key(det: dict) -> int:
        """用 bbox 的 hash 做简易 key"""
        b = det.get("bbox", [0, 0, 0, 0])
        return int((b[0] + b[2]) * 1000 + (b[1] + b[3]) * 1000)

    def save_results(self, output_path: Optional[str] = None):
        """保存结果到 JSON"""
        if output_path is None:
            output_path = str(self.output_dir / "results.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.result_history, f, indent=2, default=str)
        logger.info(f"结果已保存: {output_path}")

    def get_summary(self) -> Dict:
        """生成分析摘要"""
        if not self.result_history:
            return {"error": "无数据"}

        ci_values = [r["congestion"]["ci"] for r in self.result_history]
        vehicle_counts = [r["vehicle_count"] for r in self.result_history]
        risk_levels = [r["warning"]["risk_level"] for r in self.result_history]

        from collections import Counter
        level_dist = Counter(r["congestion"]["level"] for r in self.result_history)
        risk_dist = Counter(risk_levels)

        return {
            "duration_s": self.result_history[-1]["timestamp"],
            "total_frames": len(self.result_history),
            "avg_ci": round(np.mean(ci_values), 4),
            "max_ci": round(np.max(ci_values), 4),
            "congestion_distribution": dict(level_dist),
            "avg_vehicle_count": round(np.mean(vehicle_counts), 1),
            "risk_distribution": dict(risk_dist),
            "high_risk_alerts": sum(1 for r in self.result_history
                                    if r["warning"]["risk_level"] == "high"),
        }
