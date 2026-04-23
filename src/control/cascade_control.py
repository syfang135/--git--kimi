"""串级控制器实现"""

from typing import Optional
from .pid_controller import PIDController
from .feedforward_control import FeedforwardController


class CascadeController:
    """串级PID控制器（外环+内环）"""

    def __init__(self,
                 outer_kp: float = 2.0, outer_ti: float = 2.0, outer_td: float = 0.5,
                 inner_kp: float = 1.0, inner_ti: float = 2.0, inner_td: float = 0.0,
                 u_min: float = -30.0, u_max: float = 30.0,
                 dt: float = 0.05):
        # 外环控制器 - 控制最终输出
        self.outer = PIDController(outer_kp, outer_ti, outer_td,
                                   u_min=u_min, u_max=u_max, dt=dt)
        # 内环控制器 - 控制中间变量
        self.inner = PIDController(inner_kp, inner_ti, inner_td,
                                   u_min=u_min, u_max=u_max, dt=dt)
        self.u_min = u_min
        self.u_max = u_max
        self.dt = dt

    def reset(self):
        self.outer.reset()
        self.inner.reset()

    def compute(self, setpoint: float, outer_feedback: float,
                inner_feedback: float) -> float:
        """
        计算串级控制输出
        :param setpoint: 外环设定值
        :param outer_feedback: 外环反馈（最终输出+干扰）
        :param inner_feedback: 内环反馈（中间变量）
        :return: 控制量u
        """
        # 外环计算内环设定值
        inner_setpoint = self.outer.compute(setpoint, outer_feedback)

        # 内环计算控制量
        output = self.inner.compute(inner_setpoint, inner_feedback)

        return max(self.u_min, min(self.u_max, output))

    def set_integral_tracking(self, output: float):
        """设置积分跟踪"""
        self.inner.set_integral_tracking(output)
        # 外环也跟踪中间值
        self.outer.set_integral_tracking(output)

    def update_outer_params(self, kp: Optional[float] = None,
                            ti: Optional[float] = None,
                            td: Optional[float] = None):
        self.outer.update_params(kp, ti, td)

    def update_inner_params(self, kp: Optional[float] = None,
                            ti: Optional[float] = None,
                            td: Optional[float] = None):
        self.inner.update_params(kp, ti, td)

    @property
    def params(self) -> dict:
        return {
            "outer": self.outer.params,
            "inner": self.inner.params,
        }


class CascadeWithFeedforward:
    """串级+前馈复合控制器"""

    def __init__(self,
                 outer_kp: float = 2.0, outer_ti: float = 2.0, outer_td: float = 0.5,
                 inner_kp: float = 1.0, inner_ti: float = 2.0, inner_td: float = 0.0,
                 ff_gain: float = -0.5,
                 u_min: float = -30.0, u_max: float = 30.0,
                 dt: float = 0.05):
        self.cascade = CascadeController(
            outer_kp, outer_ti, outer_td,
            inner_kp, inner_ti, inner_td,
            u_min, u_max, dt
        )
        self.feedforward = FeedforwardController(ff_gain, dt)
        self.u_min = u_min
        self.u_max = u_max

    def reset(self):
        self.cascade.reset()
        self.feedforward.reset()

    def compute(self, setpoint: float, outer_feedback: float,
                inner_feedback: float, disturbance: float = 0.0) -> float:
        """计算串级+前馈控制输出"""
        # 串级部分
        u_cascade = self.cascade.compute(setpoint, outer_feedback, inner_feedback)

        # 前馈补偿（作用于最终控制量）
        u_ff = self.feedforward.compute(disturbance)

        # 总输出限幅
        total = u_cascade + u_ff
        return max(self.u_min, min(self.u_max, total))

    def set_integral_tracking(self, output: float):
        self.cascade.set_integral_tracking(output)

    def update_outer_params(self, kp: Optional[float] = None,
                            ti: Optional[float] = None,
                            td: Optional[float] = None):
        self.cascade.update_outer_params(kp, ti, td)

    def update_inner_params(self, kp: Optional[float] = None,
                            ti: Optional[float] = None,
                            td: Optional[float] = None):
        self.cascade.update_inner_params(kp, ti, td)

    @property
    def params(self) -> dict:
        return {
            **self.cascade.params,
            "ff_gain": self.feedforward.gain,
        }
