"""
拥堵指数 (CI) 计算引擎
基于车流密度 + 低速占比的鲁棒计算
"""
import numpy as np
import yaml
from typing import Dict, List, Tuple
from loguru import logger
from collections import deque


class CongestionIndex:
    """拥堵指数计算与评估"""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        ci_cfg = cfg["congestion"]

        self.free_flow_speed = ci_cfg["free_flow_speed"]
        self.max_density = ci_cfg["max_density"]
        self.free_flow_time = ci_cfg["free_flow_time"]
        self.max_queue = ci_cfg["max_queue_length"]
        self.levels = ci_cfg["levels"]

        # 历史平滑
        self.history = deque(maxlen=30)

    def compute(self, avg_speed: float, density: float,
                travel_time: float, queue_length: float,
                vehicle_count: int = 0,
                road_length_m: float = 50.0,
                num_lanes: int = 3) -> Dict:
        """计算拥堵指数

        核心思路：可见区域内能容纳的最大车辆数是有限的。
        max_vehicles = road_length_km × lanes × jam_density
        CI = vehicle_count / max_vehicles + 低速修正
        """

        # ---- 1. 密度指数 (主要指标) ----
        road_length_km = max(0.01, road_length_m / 1000)
        max_vehicles = road_length_km * num_lanes * self.max_density
        max_vehicles = max(3, max_vehicles)  # 至少 3 辆

        ci_density = min(1.0, vehicle_count / max_vehicles)

        # ---- 2. 组合 CI ----
        ci = ci_density

        # EMA 平滑 (α=0.5)
        if self.history:
            ci = 0.4 * ci + 0.6 * self.history[-1]
        ci = max(0.0, min(1.0, ci))
        self.history.append(ci)

        level, level_info = self._classify(ci)

        return {
            "ci": round(ci, 4),
            "level": level,
            "level_info": level_info,
            "weights": {"density": 1.0},
            "components": {
                "ci_density": round(ci_density, 4),
            },
            "indicators": {
                "vehicle_count": vehicle_count,
                "max_capacity": round(max_vehicles, 1),
                "slow_vehicles": int(queue_length),
            }
        }

    def _classify(self, ci: float) -> Tuple[str, Dict]:
        """四级拥堵分类"""
        if ci < 0.3:
            return "畅通", {"desc": "Free flow"}
        elif ci < 0.6:
            return "轻度拥堵", {"desc": "Mild congestion"}
        elif ci < 0.8:
            return "中度拥堵", {"desc": "Moderate congestion"}
        else:
            return "重度拥堵", {"desc": "Severe congestion"}

    def get_trend(self, window: int = 10) -> List[float]:
        return list(self.history)[-window:]
