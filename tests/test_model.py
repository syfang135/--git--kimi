"""被控对象模型测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.model.two_inertia_model import TwoInertiaModel
from src.model.feedback_model import FeedbackModel


def test_two_inertia():
    model = TwoInertiaModel(t1=1.0, t2=2.0, gain=1.0, dt=0.05)
    y = model.step(control_input=10.0)
    assert y >= 0
    print(f"TwoInertia step output: {y:.4f}")


def test_feedback():
    sensor = FeedbackModel(time_constant=0.1, dt=0.05)
    y = sensor.step(input_value=10.0)
    assert y >= 0
    print(f"Feedback step output: {y:.4f}")


if __name__ == "__main__":
    test_two_inertia()
    test_feedback()
    print("All model tests passed!")
