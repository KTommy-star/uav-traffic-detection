"""
信号灯控制模拟模块
基于 CI 拥堵等级的自适应信号配时
"""
import time
from typing import Dict
from loguru import logger


class SignalController:
    """自适应信号灯控制器"""

    PHASES = ["GREEN", "YELLOW", "RED"]
    PHASE_COLORS = {"GREEN": "#4caf50", "YELLOW": "#ff9800", "RED": "#f44336"}
    PHASE_CN = {"GREEN": "绿灯通行", "YELLOW": "黄灯过渡", "RED": "红灯等待"}

    # 基础配时 (秒) — 按拥堵等级
    BASE_TIMING = {
        "畅通":   {"green": 45, "yellow": 3, "red": 30},
        "轻度拥堵": {"green": 55, "yellow": 3, "red": 25},
        "中度拥堵": {"green": 65, "yellow": 4, "red": 20},
        "重度拥堵": {"green": 80, "yellow": 4, "red": 15},
    }

    def __init__(self):
        self._phase = "GREEN"
        self._phase_start = time.time()
        self._current_timing = self.BASE_TIMING["畅通"]
        self._ci_level = "畅通"
        self._ci_value = 0.0

    def update(self, ci_value: float, ci_level: str) -> Dict:
        """根据 CI 更新信号灯状态"""
        self._ci_value = ci_value
        self._ci_level = ci_level

        # 获取当前等级配时
        timing = self.BASE_TIMING.get(ci_level, self.BASE_TIMING["畅通"])
        self._current_timing = timing

        # 检查当前相位是否超时
        elapsed = time.time() - self._phase_start
        current_duration = timing[self._phase.lower()]

        if elapsed >= current_duration:
            self._advance_phase()

        remaining = max(0, current_duration - elapsed)

        return self.status(remaining)

    def _advance_phase(self):
        """切换到下一相位"""
        if self._phase == "GREEN":
            self._phase = "YELLOW"
        elif self._phase == "YELLOW":
            self._phase = "RED"
        else:
            self._phase = "GREEN"
        self._phase_start = time.time()

    def status(self, remaining: float = None) -> Dict:
        """当前信号灯状态"""
        timing = self._current_timing
        if remaining is None:
            elapsed = time.time() - self._phase_start
            remaining = max(0, timing[self._phase.lower()] - elapsed)

        return {
            "phase": self._phase,
            "phase_label": self.PHASE_CN[self._phase],
            "phase_color": self.PHASE_COLORS[self._phase],
            "remaining_s": round(remaining, 1),
            "timing": {
                "green": timing["green"],
                "yellow": timing["yellow"],
                "red": timing["red"],
            },
            "ci_level": self._ci_level,
            "ci_value": round(self._ci_value, 4),
        }
