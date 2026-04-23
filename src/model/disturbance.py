"""干扰信号发生器"""

import time
from typing import Optional
from PyQt6.QtCore import QObject, pyqtSignal, QTimer


class SquareWaveDisturbance:
    """方波干扰信号"""

    def __init__(self, amplitude: float = 0.0, duration: float = 5.0):
        self.amplitude = amplitude
        self.duration = duration
        self._active = False
        self._start_time = 0.0
        self._elapsed = 0.0

    def trigger(self):
        """触发方波干扰"""
        self._active = True
        self._start_time = time.time()
        self._elapsed = 0.0

    def update(self, dt: float) -> float:
        """更新干扰状态并返回当前干扰值"""
        if not self._active:
            return 0.0

        self._elapsed += dt

        if self._elapsed >= self.duration:
            self._active = False
            return 0.0

        return self.amplitude

    def reset(self):
        """重置干扰"""
        self._active = False
        self._elapsed = 0.0

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def remaining(self) -> float:
        """剩余时间"""
        if not self._active:
            return 0.0
        return max(0.0, self.duration - self._elapsed)


class DisturbanceGenerator(QObject):
    """干扰管理器（带Qt信号）"""

    status_changed = pyqtSignal(bool, float)  # active, remaining

    def __init__(self, amplitude: float = 0.0, duration: float = 5.0,
                 dt: float = 0.05):
        super().__init__()
        self.disturbance = SquareWaveDisturbance(amplitude, duration)
        self.dt = dt
        self._timer = QTimer()
        self._timer.timeout.connect(self._on_timer)

    def trigger(self):
        """触发干扰"""
        self.disturbance.trigger()
        self._timer.start(50)  # 50ms更新
        self.status_changed.emit(True, self.disturbance.duration)

    def _on_timer(self):
        """定时器回调"""
        if not self.disturbance.is_active:
            self._timer.stop()
            self.status_changed.emit(False, 0.0)
        else:
            self.status_changed.emit(True, self.disturbance.remaining)

    def get_value(self) -> float:
        """获取当前干扰值"""
        return self.disturbance.update(self.dt)

    def reset(self):
        """重置"""
        self.disturbance.reset()
        self._timer.stop()
        self.status_changed.emit(False, 0.0)

    def set_params(self, amplitude: float, duration: float):
        """设置参数"""
        self.disturbance.amplitude = amplitude
        self.disturbance.duration = duration

    @property
    def is_active(self) -> bool:
        return self.disturbance.is_active
