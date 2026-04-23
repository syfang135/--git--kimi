"""PID控制器实现"""

from typing import Optional
from src.exception import CalculationException


class PIDController:
    """带抗积分饱和的位置式PID控制器"""

    def __init__(self, kp: float = 2.0, ti: float = 2.0, td: float = 0.5,
                 u_min: float = -30.0, u_max: float = 30.0, dt: float = 0.05):
        self.kp = kp
        self.ti = ti
        self.td = td
        self.u_min = u_min
        self.u_max = u_max
        self.dt = dt

        self._integral = 0.0
        self._prev_error = 0.0
        self._output = 0.0

    def reset(self):
        """重置控制器状态"""
        self._integral = 0.0
        self._prev_error = 0.0
        self._output = 0.0

    def set_integral_tracking(self, output: float):
        """设置积分跟踪值（用于手动/自动无扰切换）"""
        if self.ti > 0:
            self._integral = output / self.kp
        else:
            self._integral = 0.0

    def compute(self, setpoint: float, measurement: float) -> float:
        """计算PID输出（带条件积分抗饱和）"""
        error = setpoint - measurement

        # 比例项
        p_term = self.kp * error

        # 条件积分抗饱和
        if self.ti > 0:
            if (self._output >= self.u_max and error > 0) or \
               (self._output <= self.u_min and error < 0):
                # 暂停积分累积
                pass
            else:
                self._integral += error * self.dt

            i_term = (self.kp / self.ti) * self._integral
        else:
            i_term = 0.0

        # 微分项
        if self.td > 0 and self.dt > 0:
            d_term = self.kp * self.td * (error - self._prev_error) / self.dt
        else:
            d_term = 0.0

        self._prev_error = error

        # 计算输出
        output = p_term + i_term + d_term
        self._output = max(self.u_min, min(self.u_max, output))

        # 积分反馈修正（抗饱和）
        if output != self._output and self.ti > 0:
            self._integral -= (output - self._output) / self.kp * self.ti

        return self._output

    @property
    def integral(self) -> float:
        return self._integral

    @integral.setter
    def integral(self, value: float):
        self._integral = value

    @property
    def params(self) -> dict:
        return {"kp": self.kp, "ti": self.ti, "td": self.td}

    def update_params(self, kp: Optional[float] = None,
                      ti: Optional[float] = None,
                      td: Optional[float] = None):
        """实时更新参数"""
        if kp is not None:
            self.kp = kp
        if ti is not None:
            self.ti = ti
        if td is not None:
            self.td = td


class SimplePIDController:
    """纯PID控制器（无限幅，用于教学演示积分饱和）"""

    def __init__(self, kp: float = 2.0, ti: float = 2.0, td: float = 0.5, dt: float = 0.05):
        self.kp = kp
        self.ti = ti
        self.td = td
        self.dt = dt

        self._integral = 0.0
        self._prev_error = 0.0

    def reset(self):
        """重置控制器状态"""
        self._integral = 0.0
        self._prev_error = 0.0

    def compute(self, setpoint: float, measurement: float) -> float:
        """计算PID输出（无限幅）"""
        error = setpoint - measurement

        p_term = self.kp * error

        if self.ti > 0:
            self._integral += error * self.dt
            i_term = (self.kp / self.ti) * self._integral
        else:
            i_term = 0.0

        if self.td > 0 and self.dt > 0:
            d_term = self.kp * self.td * (error - self._prev_error) / self.dt
        else:
            d_term = 0.0

        self._prev_error = error
        return p_term + i_term + d_term

    def update_params(self, kp: Optional[float] = None,
                      ti: Optional[float] = None,
                      td: Optional[float] = None):
        if kp is not None:
            self.kp = kp
        if ti is not None:
            self.ti = ti
        if td is not None:
            self.td = td

    @property
    def integral(self) -> float:
        return self._integral

    @integral.setter
    def integral(self, value: float):
        self._integral = value
