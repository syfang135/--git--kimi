"""参数校验工具"""

from typing import Tuple, Optional
from src.config import TempConfig


def validate_pid_params(kp: float, ti: float, td: float) -> Tuple[bool, Optional[str]]:
    """校验PID参数"""
    if kp < 0:
        return False, "比例增益Kp不能为负数"
    if ti <= 0:
        return False, "积分时间常数Ti必须大于0"
    if td < 0:
        return False, "微分时间常数Td不能为负数"
    return True, None


def validate_temp_range(value: float, name: str = "温度") -> Tuple[bool, Optional[str]]:
    """校验温度范围"""
    config = TempConfig()
    if value < config.SV_MIN or value > config.SV_MAX:
        return False, f"{name}必须在[{config.SV_MIN}, {config.SV_MAX}]范围内"
    return True, None


def validate_positive(value: float, name: str = "参数") -> Tuple[bool, Optional[str]]:
    """校验正数"""
    if value <= 0:
        return False, f"{name}必须大于0"
    return True, None


def validate_non_negative(value: float, name: str = "参数") -> Tuple[bool, Optional[str]]:
    """校验非负数"""
    if value < 0:
        return False, f"{name}不能为负数"
    return True, None


def safe_float(text: str, default: float = 0.0) -> Tuple[float, bool]:
    """安全转换为浮点数"""
    try:
        return float(text), True
    except (ValueError, TypeError):
        return default, False
