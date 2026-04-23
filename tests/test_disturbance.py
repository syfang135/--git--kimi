"""干扰信号测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.model.disturbance import SquareWaveDisturbance


def test_square_wave():
    dist = SquareWaveDisturbance(amplitude=5.0, duration=2.0)
    assert dist.update(0.05) == 0.0

    dist.trigger()
    assert dist.is_active

    val = dist.update(dt=0.05)
    assert val == 5.0

    # 模拟超时
    for _ in range(50):
        val = dist.update(dt=0.05)

    assert not dist.is_active
    assert val == 0.0
    print("SquareWave disturbance test passed!")


if __name__ == "__main__":
    test_square_wave()
