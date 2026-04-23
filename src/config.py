"""全局配置模块 - 路径、参数、权限常量"""

import os
import sys
from enum import Enum, auto
from dataclasses import dataclass


class ControlStrategy(Enum):
    """控制策略枚举"""
    NORMAL_PID = "普通PID控制（无限幅）"
    SINGLE_LOOP_PID = "单回路PID控制（带抗饱和）"
    FEEDFORWARD_FEEDBACK = "前馈+反馈控制"
    CASCADE_PID = "串级PID控制"
    CASCADE_FEEDFORWARD = "串级+前馈控制"


class UserRole(Enum):
    """用户角色枚举"""
    ADMIN = "admin"
    USER = "user"


class Permissions:
    """权限常量"""
    CHANGE_OWN_PASSWORD = "change_own_password"
    MANAGE_USERS = "manage_users"
    CHANGE_USER_PERMISSIONS = "change_user_permissions"
    RUN_SIMULATION = "run_simulation"
    EXPORT_HISTORY = "export_history"

    ROLE_PERMISSIONS = {
        UserRole.ADMIN: [
            CHANGE_OWN_PASSWORD,
            MANAGE_USERS,
            CHANGE_USER_PERMISSIONS,
            RUN_SIMULATION,
            EXPORT_HISTORY,
        ],
        UserRole.USER: [
            CHANGE_OWN_PASSWORD,
            RUN_SIMULATION,
            EXPORT_HISTORY,
        ],
    }

    @classmethod
    def has_permission(cls, role: UserRole, permission: str) -> bool:
        return permission in cls.ROLE_PERMISSIONS.get(role, [])


@dataclass
class TempConfig:
    """温度控制参数配置"""
    SV_MIN: float = 0.0
    SV_MAX: float = 30.0
    SV_DEFAULT: float = 20.0
    PV_MIN: float = 0.0
    PV_MAX: float = 50.0
    U_MIN: float = -30.0
    U_MAX: float = 30.0
    T1_DEFAULT: float = 1.0
    T2_DEFAULT: float = 2.0
    GAIN_DEFAULT: float = 1.0
    TC_DEFAULT: float = 0.1
    SAMPLE_TIME: float = 0.05


@dataclass
class PIDDefaults:
    """PID默认参数"""
    KP_SINGLE: float = 2.0
    TI_SINGLE: float = 2.0
    TD_SINGLE: float = 0.5

    KP_OUTER: float = 2.0
    TI_OUTER: float = 2.0
    TD_OUTER: float = 0.5

    KP_INNER: float = 1.0
    TI_INNER: float = 2.0
    TD_INNER: float = 0.0


class Paths:
    """路径配置 - 自适应开发和打包环境"""
    if getattr(sys, 'frozen', False):
        BASE_DIR = os.path.dirname(sys.executable)
    else:
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    DATA_DIR = os.path.join(BASE_DIR, "data")
    HISTORY_DIR = os.path.join(DATA_DIR, "history_data")
    USERS_DIR = os.path.join(DATA_DIR, "users")
    LOGS_DIR = os.path.join(DATA_DIR, "logs")
    USERS_FILE = os.path.join(USERS_DIR, "users.json")
    LOG_FILE = os.path.join(LOGS_DIR, "error.log")
    ASSETS_DIR = os.path.join(BASE_DIR, "assets")

    @classmethod
    def ensure_directories(cls):
        """确保所有数据目录存在"""
        for d in [cls.DATA_DIR, cls.HISTORY_DIR, cls.USERS_DIR, cls.LOGS_DIR]:
            os.makedirs(d, exist_ok=True)


class AppConfig:
    """应用全局配置"""
    APP_NAME = "PID温度控制仿真系统"
    APP_VERSION = "1.0.0"
    WINDOW_WIDTH = 1400
    WINDOW_HEIGHT = 900
    PLOT_POINTS = 2000
    DEFAULT_USERS = {
        "admin": {
            "password": "admin123",
            "role": UserRole.ADMIN.value,
            "created_at": "2024-01-01 00:00:00",
        },
        "user": {
            "password": "user123",
            "role": UserRole.USER.value,
            "created_at": "2024-01-01 00:00:00",
        },
    }
