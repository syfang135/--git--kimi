"""前馈控制器实现"""

from typing import Optional
from .pid_controller import PIDController


class FeedforwardController:
    """前馈控制器 - 干扰补偿"""

    def __init__(self, gain: float = -0.5, dt: float = 0.05):
        self.gain = gain
        self.dt = dt
        self._prev_disturbance = 0.0

    def compute(self, disturbance: float) -> float:
        """计算前馈补偿量"""
        return self.gain * disturbance

    def compute_dynamic(self, disturbance: float) -> float:
        """动态前馈补偿（考虑变化率）"""
        diff = (disturbance - self._prev_disturbance) / self.dt
        self._prev_disturbance = disturbance
        # 静态补偿 + 动态补偿
        return self.gain * disturbance + 0.1 * diff

    def reset(self):
        self._prev_disturbance = 0.0


class FeedforwardFeedbackController:
    """前馈+反馈复合控制器"""

    def __init__(self, kp: float = 2.0, ti: float = 2.0, td: float = 0.5,
                 ff_gain: float = -0.5,
                 u_min: float = -30.0, u_max: float = 30.0, dt: float = 0.05):
        self.pid = PIDController(kp, ti, td, u_min, u_max, dt)
        self.feedforward = FeedforwardController(ff_gain, dt)
        self.u_min = u_min
        self.u_max = u_max

    def reset(self):
        self.pid.reset()
        self.feedforward.reset()

    def compute(self, setpoint: float, measurement: float,
                disturbance: float = 0.0) -> float:
        """计算前馈+反馈控制输出"""
        # 反馈部分
        u_pid = self.pid.compute(setpoint, measurement)

        # 前馈补偿（与干扰方向相反）
        u_ff = self.feedforward.compute(disturbance)

        # 总输出限幅
        total = u_pid + u_ff
        return max(self.u_min, min(self.u_max, total))

    def set_integral_tracking(self, output: float):
        """设置积分跟踪"""
        self.pid.set_integral_tracking(output)

    def update_pid_params(self, kp: Optional[float] = None,
                          ti: Optional[float] = None,
                          td: Optional[float] = None):
        self.pid.update_params(kp, ti, td)

    @property
    def params(self) -> dict:
        return {**self.pid.params, "ff_gain": self.feedforward.gain}
