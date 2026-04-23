"""PID控制器测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.control.pid_controller import PIDController, SimplePIDController


def test_simple_pid():
    pid = SimplePIDController(kp=2.0, ti=2.0, td=0.5, dt=0.05)
    output = pid.compute(setpoint=20.0, measurement=0.0)
    assert output > 0
    print(f"SimplePID initial output: {output:.2f}")


def test_pid_with_anti_windup():
    pid = PIDController(kp=2.0, ti=2.0, td=0.5, u_min=-30, u_max=30, dt=0.05)
    output = pid.compute(setpoint=20.0, measurement=0.0)
    assert -30 <= output <= 30
    print(f"Anti-windup PID initial output: {output:.2f}")


def test_pid_saturation():
    pid = PIDController(kp=100.0, ti=1.0, td=0.0, u_min=-30, u_max=30, dt=0.05)
    output = pid.compute(setpoint=20.0, measurement=0.0)
    assert output <= 30
    print(f"Saturation test output: {output:.2f}")


if __name__ == "__main__":
    test_simple_pid()
    test_pid_with_anti_windup()
    test_pid_saturation()
    print("All PID tests passed!")
