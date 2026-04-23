"""反馈环节模型 - 传感器模拟"""

import random
from typing import Optional


class FeedbackModel:
    """一阶低通滤波器模拟传感器: H(s) = 1 / (Tc*s + 1)"""

    def __init__(self, time_constant: float = 0.1, dt: float = 0.05):
        if time_constant <= 0:
            raise ValueError("时间常数必须大于0")

        self.Tc = time_constant
        self.dt = dt
        self._output = 0.0

    def reset(self, initial_value: float = 0.0):
        self._output = initial_value

    def step(self, input_value: float) -> float:
        """单步滤波"""
        # 前向欧拉离散化
        self._output += self.dt * (input_value - self._output) / self.Tc
        return self._output

    @property
    def output(self) -> float:
        return self._output

    def update_params(self, time_constant: Optional[float] = None):
        if time_constant is not None:
            if time_constant <= 0:
                raise ValueError("时间常数必须大于0")
            self.Tc = time_constant


class SensorWithNoise:
    """带噪声的传感器模型"""

    def __init__(self, time_constant: float = 0.1,
                 noise_amplitude: float = 0.01, dt: float = 0.05):
        self.filter = FeedbackModel(time_constant, dt)
        self.noise_amplitude = noise_amplitude

    def reset(self, initial_value: float = 0.0):
        self.filter.reset(initial_value)

    def step(self, input_value: float) -> float:
        filtered = self.filter.step(input_value)
        noise = random.uniform(-self.noise_amplitude, self.noise_amplitude)
        return filtered + noise

    @property
    def output(self) -> float:
        noise = random.uniform(-self.noise_amplitude, self.noise_amplitude)
        return self.filter.output + noise
