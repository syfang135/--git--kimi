"""双惯性环节串联模型"""

from typing import Optional


class FirstOrderLag:
    """一阶惯性环节: G(s) = K / (Ts + 1)"""

    def __init__(self, time_constant: float = 1.0, gain: float = 1.0, dt: float = 0.05):
        if time_constant <= 0:
            raise ValueError("时间常数必须大于0")
        if gain <= 0:
            raise ValueError("增益必须大于0")

        self.T = time_constant
        self.K = gain
        self.dt = dt
        self._output = 0.0

    def reset(self, initial_value: float = 0.0):
        self._output = initial_value

    def step(self, input_value: float) -> float:
        """单步仿真（前向欧拉离散化）"""
        # dy/dt = (K*u - y) / T
        # y[n+1] = y[n] + dt * (K*u - y[n]) / T
        self._output += self.dt * (self.K * input_value - self._output) / self.T
        return self._output

    @property
    def output(self) -> float:
        return self._output

    def update_params(self, time_constant: Optional[float] = None,
                      gain: Optional[float] = None):
        if time_constant is not None:
            if time_constant <= 0:
                raise ValueError("时间常数必须大于0")
            self.T = time_constant
        if gain is not None:
            if gain <= 0:
                raise ValueError("增益必须大于0")
            self.K = gain


class TwoInertiaModel:
    """双惯性环节串联模型"""

    def __init__(self, t1: float = 1.0, t2: float = 2.0,
                 gain: float = 1.0, dt: float = 0.05):
        self.gain = gain
        self.dt = dt
        self.inertia1 = FirstOrderLag(t1, 1.0, dt)
        self.inertia2 = FirstOrderLag(t2, 1.0, dt)

    def reset(self):
        self.inertia1.reset()
        self.inertia2.reset()

    def step(self, control_input: float, disturbance: float = 0.0) -> float:
        """
        单步仿真
        :param control_input: 控制量u
        :param disturbance: 干扰（叠加在最终输出）
        :return: 最终输出y
        """
        # 控制量经过两个惯性环节
        mid = self.inertia1.step(control_input)
        output = self.inertia2.step(mid)

        # 总增益
        output *= self.gain

        # 叠加干扰
        return output + disturbance

    @property
    def intermediate(self) -> float:
        """中间变量（第一惯性环节输出）"""
        return self.inertia1.output

    @property
    def output(self) -> float:
        """最终输出（第二惯性环节输出*增益）"""
        return self.inertia2.output * self.gain

    def update_params(self, t1: Optional[float] = None,
                      t2: Optional[float] = None,
                      gain: Optional[float] = None):
        self.inertia1.update_params(t1)
        self.inertia2.update_params(t2)
        if gain is not None:
            if gain <= 0:
                raise ValueError("增益必须大于0")
            self.gain = gain
