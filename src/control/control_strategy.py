"""控制策略管理器 - 5种策略切换、手动/自动模式"""

from typing import Optional, Dict, Any
from enum import Enum

from src.config import ControlStrategy, TempConfig
from .pid_controller import PIDController, SimplePIDController
from .cascade_control import CascadeController, CascadeWithFeedforward
from .feedforward_control import FeedforwardFeedbackController


class AutoManualMode(Enum):
    """自动/手动模式"""
    AUTO = "自动"
    MANUAL = "手动"


class ControlStrategyManager:
    """控制策略管理器"""

    def __init__(self, dt: float = 0.05):
        self.dt = dt
        self.strategy = ControlStrategy.SINGLE_LOOP_PID
        self.mode = AutoManualMode.AUTO
        self.manual_output = 0.0

        self.temp_config = TempConfig()
        u_min = self.temp_config.U_MIN
        u_max = self.temp_config.U_MAX

        # 初始化所有控制器
        self._simple_pid = SimplePIDController(dt=dt)
        self._pid = PIDController(u_min=u_min, u_max=u_max, dt=dt)
        self._ff_fb = FeedforwardFeedbackController(u_min=u_min, u_max=u_max, dt=dt)
        self._cascade = CascadeController(u_min=u_min, u_max=u_max, dt=dt)
        self._cascade_ff = CascadeWithFeedforward(u_min=u_min, u_max=u_max, dt=dt)

        # 当前使用的控制器引用
        self._current_controller = self._pid

        self._last_output = 0.0

    def set_strategy(self, strategy: ControlStrategy):
        """切换控制策略（无缝切换，积分跟踪）"""
        if self.strategy == strategy:
            return

        self.strategy = strategy

        # 根据策略设置当前控制器
        if strategy == ControlStrategy.NORMAL_PID:
            self._current_controller = self._simple_pid
        elif strategy == ControlStrategy.SINGLE_LOOP_PID:
            self._current_controller = self._pid
        elif strategy == ControlStrategy.FEEDFORWARD_FEEDBACK:
            self._current_controller = self._ff_fb
        elif strategy == ControlStrategy.CASCADE_PID:
            self._current_controller = self._cascade
        elif strategy == ControlStrategy.CASCADE_FEEDFORWARD:
            self._current_controller = self._cascade_ff

        # 积分跟踪，确保无扰切换
        if self.mode == AutoManualMode.AUTO:
            self._track_integral()

    def set_mode(self, mode: AutoManualMode):
        """切换自动/手动模式（无扰切换）"""
        if self.mode == mode:
            return

        if mode == AutoManualMode.AUTO:
            # 手动切自动：积分跟踪当前手动输出
            self._track_integral()

        self.mode = mode

    def _track_integral(self):
        """积分跟踪当前输出"""
        output = self._last_output
        if isinstance(self._current_controller, SimplePIDController):
            self._current_controller.integral = output / max(self._current_controller.kp, 0.001)
        elif isinstance(self._current_controller, PIDController):
            self._current_controller.set_integral_tracking(output)
        elif hasattr(self._current_controller, 'set_integral_tracking'):
            self._current_controller.set_integral_tracking(output)

    def compute(self, setpoint: float, pv: float, inner_pv: float = 0.0,
                disturbance: float = 0.0) -> float:
        """
        计算控制输出
        :param setpoint: 设定值
        :param pv: 过程值（外环反馈）
        :param inner_pv: 内环反馈（中间变量）
        :param disturbance: 干扰
        :return: 控制量u
        """
        if self.mode == AutoManualMode.MANUAL:
            self._last_output = self.manual_output
            return self.manual_output

        # 自动模式
        if self.strategy == ControlStrategy.NORMAL_PID:
            output = self._simple_pid.compute(setpoint, pv)
        elif self.strategy == ControlStrategy.SINGLE_LOOP_PID:
            output = self._pid.compute(setpoint, pv)
        elif self.strategy == ControlStrategy.FEEDFORWARD_FEEDBACK:
            output = self._ff_fb.compute(setpoint, pv, disturbance)
        elif self.strategy == ControlStrategy.CASCADE_PID:
            output = self._cascade.compute(setpoint, pv, inner_pv)
        elif self.strategy == ControlStrategy.CASCADE_FEEDFORWARD:
            output = self._cascade_ff.compute(setpoint, pv, inner_pv, disturbance)
        else:
            output = 0.0

        # 手动模式限幅
        if self.strategy != ControlStrategy.NORMAL_PID:
            output = max(self.temp_config.U_MIN, min(self.temp_config.U_MAX, output))

        self._last_output = output
        return output

    def update_pid_params(self, kp: Optional[float] = None,
                          ti: Optional[float] = None,
                          td: Optional[float] = None,
                          controller_type: str = "single"):
        """更新PID参数（实时生效）"""
        if controller_type == "single":
            self._simple_pid.update_params(kp, ti, td)
            self._pid.update_params(kp, ti, td)
            if hasattr(self._ff_fb, 'update_pid_params'):
                self._ff_fb.update_pid_params(kp, ti, td)
        elif controller_type == "outer":
            self._cascade.update_outer_params(kp, ti, td)
            self._cascade_ff.update_outer_params(kp, ti, td)
        elif controller_type == "inner":
            self._cascade.update_inner_params(kp, ti, td)
            self._cascade_ff.update_inner_params(kp, ti, td)

    def reset(self):
        """重置所有控制器"""
        self._simple_pid.reset()
        self._pid.reset()
        self._ff_fb.reset()
        self._cascade.reset()
        self._cascade_ff.reset()
        self._last_output = 0.0

    def get_current_params(self) -> Dict[str, Any]:
        """获取当前控制器参数"""
        if hasattr(self._current_controller, 'params'):
            return self._current_controller.params
        return {}

    def get_output_limits(self) -> tuple:
        """获取当前策略的输出限幅"""
        if self.strategy == ControlStrategy.NORMAL_PID:
            return (float('-inf'), float('inf'))
        return (self.temp_config.U_MIN, self.temp_config.U_MAX)
