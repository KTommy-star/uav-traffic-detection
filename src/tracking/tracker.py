"""
ByteTrack 多目标追踪模块
轻量化追踪器，对遮挡和低分辨率目标鲁棒
"""
import numpy as np
from typing import List, Dict, Tuple
from collections import defaultdict
from scipy.optimize import linear_sum_assignment
from loguru import logger
import yaml


class ByteTracker:
    """简易 ByteTrack 实现（不依赖外部库）"""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            track_cfg = yaml.safe_load(f)["tracking"]

        self.track_thresh = track_cfg["track_thresh"]
        self.track_buffer = track_cfg["track_buffer"]
        self.match_thresh = track_cfg["match_thresh"]
        self.frame_rate = track_cfg["frame_rate"]

        self.next_id = 0
        self.active_tracks: Dict[int, dict] = {}  # track_id -> track_info
        self.lost_tracks: Dict[int, dict] = {}     # 短暂丢失的轨迹
        self.frame_count = 0

    def update(self, detections: List[dict]) -> List[dict]:
        """更新追踪器，返回当前帧的轨迹"""
        self.frame_count += 1

        # 分离高/低置信度检测
        high_dets = [d for d in detections if d["confidence"] >= self.track_thresh]
        low_dets = [d for d in detections if d["confidence"] < self.track_thresh]

        # Step 1: 高置信度检测与活跃轨迹匹配
        matched, unmatched_dets, unmatched_tracks = self._match(
            high_dets, list(self.active_tracks.keys()))

        # Step 2: 更新匹配的轨迹
        for det_idx, track_id in matched:
            det = high_dets[det_idx]
            track = self.active_tracks[track_id]
            track["bbox"] = det["bbox"]
            track["center"] = det["center"]
            track["class"] = det["class"]
            track["confidence"] = det["confidence"]
            track["lost"] = 0
            track["trajectory"].append(det["center"])
            track["frames"].append(self.frame_count)
            if len(track["trajectory"]) > 300:
                track["trajectory"] = track["trajectory"][-300:]

        # Step 3: 未匹配的高置信度检测 → 新轨迹
        for det_idx in unmatched_dets:
            det = high_dets[det_idx]
            self.active_tracks[self.next_id] = {
                "id": self.next_id,
                "bbox": det["bbox"],
                "center": det["center"],
                "class": det["class"],
                "confidence": det["confidence"],
                "start_frame": self.frame_count,
                "frames": [self.frame_count],
                "trajectory": [det["center"]],
                "lost": 0,
                "velocity": (0, 0),
                "speed_history": [],
            }
            self.next_id += 1

        # Step 4: 低置信度检测尝试恢复丢失轨迹
        if low_dets and self.lost_tracks:
            lost_matched, _, _ = self._match(low_dets, list(self.lost_tracks.keys()))
            for det_idx, track_id in lost_matched:
                track = self.lost_tracks.pop(track_id)
                det = low_dets[det_idx]
                track["bbox"] = det["bbox"]
                track["center"] = det["center"]
                track["confidence"] = det["confidence"]
                track["lost"] = 0
                track["trajectory"].append(det["center"])
                self.active_tracks[track_id] = track

        # Step 5: 未匹配的活跃轨迹 → 标记丢失
        for track_id in unmatched_tracks:
            if track_id in self.active_tracks:
                track = self.active_tracks.pop(track_id)
                track["lost"] += 1
                if track["lost"] <= self.track_buffer:
                    self.lost_tracks[track_id] = track

        # 清理长期丢失的轨迹
        expired = [tid for tid, t in self.lost_tracks.items()
                   if t["lost"] > self.track_buffer]
        for tid in expired:
            del self.lost_tracks[tid]

        # 返回当前活跃轨迹
        return list(self.active_tracks.values())

    def _match(self, detections: List[dict], track_ids: List[int]) -> Tuple:
        """匈牙利匹配"""
        if not detections or not track_ids:
            return [], list(range(len(detections))), list(track_ids)

        # 计算 IoU 代价矩阵
        cost_matrix = np.zeros((len(detections), len(track_ids)))
        for i, det in enumerate(detections):
            for j, tid in enumerate(track_ids):
                track = self.active_tracks.get(tid) or self.lost_tracks.get(tid)
                if track:
                    cost_matrix[i, j] = 1 - self._iou(det["bbox"], track["bbox"])
                else:
                    cost_matrix[i, j] = 1.0

        row_ind, col_ind = linear_sum_assignment(cost_matrix)

        matched = []
        matched_det_idx = set()
        matched_track_idx = set()

        for r, c in zip(row_ind, col_ind):
            if cost_matrix[r, c] < (1 - self.match_thresh):
                matched.append((r, track_ids[c]))
                matched_det_idx.add(r)
                matched_track_idx.add(track_ids[c])

        unmatched_dets = [i for i in range(len(detections)) if i not in matched_det_idx]
        unmatched_tracks = [tid for tid in track_ids if tid not in matched_track_idx]

        return matched, unmatched_dets, unmatched_tracks

    def _iou(self, bbox1: List[float], bbox2: List[float]) -> float:
        """计算两个边界框的 IoU"""
        x1 = max(bbox1[0], bbox2[0])
        y1 = max(bbox1[1], bbox2[1])
        x2 = min(bbox1[2], bbox2[2])
        y2 = min(bbox1[3], bbox2[3])
        inter = max(0, x2 - x1) * max(0, y2 - y1)
        area1 = (bbox1[2] - bbox1[0]) * (bbox1[3] - bbox1[1])
        area2 = (bbox2[2] - bbox2[0]) * (bbox2[3] - bbox2[1])
        return inter / (area1 + area2 - inter + 1e-8)


class FeatureExtractor:
    """从追踪结果提取速度、密度、转向特征"""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        self.cfg = cfg["feature"]
        self.ref_length = cfg["feature"]["reference_length_m"]

    def compute_speed(self, track: dict, pixel_to_meter: float, fps: float) -> float:
        """计算车辆瞬时速度 (km/h)"""
        traj = track["trajectory"]
        if len(traj) < 2:
            return 0.0

        p1, p2 = traj[-2], traj[-1]
        pixel_dist = np.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
        real_dist = pixel_dist * pixel_to_meter
        speed_ms = real_dist * fps
        speed_kmh = speed_ms * 3.6

        # 过滤异常值
        if speed_kmh > 150:
            return 0.0
        return speed_kmh

    def compute_density(self, tracks: List[dict], roi_area_m2: float) -> float:
        """计算区域密度 (辆/km/车道)"""
        if roi_area_m2 <= 0:
            return 0.0
        count = len(tracks)
        density_per_km2 = (count / roi_area_m2) * 1e6
        density_per_km_lane = density_per_km2 / 3.5  # 标准车道宽度 3.5m
        return density_per_km_lane

    def classify_turn(self, track: dict) -> str:
        """基于轨迹方向角分类转向"""
        traj = track["trajectory"]
        if len(traj) < 5:
            return "unknown"

        start = np.array(traj[0])
        end = np.array(traj[-1])
        vec = end - start
        angle = np.degrees(np.arctan2(vec[1], vec[0]))

        if -20 <= angle <= 20:
            return "straight"
        elif 20 < angle <= 160:
            return "left_turn"
        elif -160 <= angle < -20:
            return "right_turn"
        else:
            return "u_turn"

    def compute_flow_rate(self, track_history: Dict[int, dict],
                          time_window_s: float = 300) -> float:
        """计算单位时间流量 (辆/分钟)"""
        now = max(t["frames"][-1] for t in track_history.values() if t.get("frames"))
        window_start = now - time_window_s * 30  # 假设 30fps
        count = sum(1 for t in track_history.values()
                    if t.get("frames") and t["frames"][-1] >= window_start)
        return count / (time_window_s / 60)

    @staticmethod
    def pixel_to_meter_ratio(reference_pixel_length: float,
                             reference_real_length_m: float = 3.5) -> float:
        """计算像素到米的转换系数"""
        return reference_real_length_m / reference_pixel_length
