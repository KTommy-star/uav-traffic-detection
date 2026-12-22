"""
事故预警模块
基于 TTC (Time to Collision) 和 PET (Post-Encroachment Time) 的规则引擎
"""
import numpy as np
import yaml
from typing import Dict, List, Tuple, Optional
from loguru import logger


class AccidentWarning:
    """事故预警系统 - 基于规则"""

    def __init__(self, config_path: str = "config.yaml"):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        self.warn_cfg = cfg["warning"]
        self.levels = self.warn_cfg["levels"]

    def compute_ttc(self, pos_a: np.ndarray, vel_a: np.ndarray,
                    pos_b: np.ndarray, vel_b: np.ndarray,
                    vehicle_radius: float = 2.0) -> float:
        """计算两车间碰撞时间 (TTC)"""
        rel_pos = pos_b - pos_a
        rel_vel = vel_b - vel_a
        dist = np.linalg.norm(rel_pos) - 2 * vehicle_radius
        rel_speed = np.dot(rel_vel, rel_pos / (np.linalg.norm(rel_pos) + 1e-8))

        if rel_speed <= 0:
            return float("inf")

        return dist / rel_speed

    def compute_pet(self, enter_time_a: float, exit_time_a: float,
                    enter_time_b: float, exit_time_b: float) -> float:
        """计算冲突后侵入时间 (PET)"""
        return abs(exit_time_a - enter_time_b)

    def compute_risk(self, tracks: List[Dict], frame_time: float,
                     pixel_to_meter: float = 1.0) -> Dict:
        """综合风险评估 — 基于最小车间距 + 速度方向过滤"""

        if len(tracks) < 2:
            return {
                "risk_level": "safe", "max_prob": 0.0,
                "alerts": [], "alert_count": 0, "timestamp": frame_time,
            }

        alerts = []
        risk_level = "safe"
        max_risk_prob = 0.0

        # 逐对分析
        for i in range(len(tracks)):
            for j in range(i + 1, len(tracks)):
                t_a = tracks[i]
                t_b = tracks[j]

                # 位置（米）
                pos_a = np.array(t_a.get("center", [0, 0])) * pixel_to_meter
                pos_b = np.array(t_b.get("center", [0, 0])) * pixel_to_meter
                dist_m = float(np.linalg.norm(pos_a - pos_b))

                # 速度方向过滤
                vel_a = np.array(t_a.get("velocity", [0, 0]))
                vel_b = np.array(t_b.get("velocity", [0, 0]))
                same_direction = False
                spd_a = float(np.linalg.norm(vel_a))
                spd_b = float(np.linalg.norm(vel_b))
                if spd_a > 0.3 and spd_b > 0.3:
                    cos_angle = np.dot(vel_a, vel_b) / (spd_a * spd_b + 1e-8)
                    if cos_angle > 0.6:
                        same_direction = True

                # 两车几乎不动 → 等红灯或拥堵停车，不报警
                if spd_a < 0.8 and spd_b < 0.8:
                    continue

                # 风险判定
                if same_direction:
                    if dist_m < 3:
                        level, prob = "high", 0.9
                    elif dist_m < 7:
                        level, prob = "mid", 0.6
                    elif dist_m < 12:
                        level, prob = "low", 0.3
                    else:
                        continue
                else:
                    if dist_m < 4:
                        level, prob = "high", 0.9
                    elif dist_m < 10:
                        level, prob = "mid", 0.6
                    elif dist_m < 18:
                        level, prob = "low", 0.3
                    else:
                        continue

                max_risk_prob = max(max_risk_prob, prob)
                alerts.append({
                    "track_a": t_a.get("id"),
                    "track_b": t_b.get("id"),
                    "distance_m": round(dist_m, 1),
                    "prob": round(prob, 2),
                    "level": level,
                    "timestamp": frame_time,
                    "same_direction": same_direction,
                })

        if any(a["level"] == "high" for a in alerts):
            risk_level = "high"
        elif any(a["level"] == "mid" for a in alerts):
            risk_level = "mid"
        elif any(a["level"] == "low" for a in alerts):
            risk_level = "low"

        return {
            "risk_level": risk_level,
            "max_prob": round(max_risk_prob, 2),
            "alerts": alerts,
            "alert_count": len(alerts),
            "timestamp": frame_time,
        }

    def get_risk_response(self, risk_level: str) -> Dict:
        """获取风险响应措施"""
        responses = {
            "high": {
                "action": "信号灯强制红灯 + RSU 广播制动指令",
                "latency_ms": 200,
                "color": "red",
                "icon": "⚠️"
            },
            "mid": {
                "action": "路侧 LED 闪烁 + 车载 HUD 警示",
                "latency_ms": 500,
                "color": "yellow",
                "icon": "⚡"
            },
            "low": {
                "action": "数据记录 + 管理中心弹窗",
                "latency_ms": 1000,
                "color": "blue",
                "icon": "ℹ️"
            },
            "safe": {
                "action": "正常",
                "latency_ms": 0,
                "color": "green",
                "icon": "✅"
            }
        }
        return responses.get(risk_level, responses["safe"])
