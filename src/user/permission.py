"""权限校验模块"""

from enum import Enum
from typing import Optional
from src.config import UserRole, Permissions as PermConfig


class CurrentUser:
    """当前用户上下文（单例）"""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._username = ""
            cls._instance._role = UserRole.USER
        return cls._instance

    def login(self, username: str, role: UserRole):
        self._username = username
        self._role = role

    def logout(self):
        self._username = ""
        self._role = UserRole.USER

    @property
    def username(self) -> str:
        return self._username

    @property
    def role(self) -> UserRole:
        return self._role

    @property
    def is_admin(self) -> bool:
        return self._role == UserRole.ADMIN

    def has_permission(self, permission: str) -> bool:
        return PermConfig.has_permission(self._role, permission)

    def __bool__(self) -> bool:
        return bool(self._username)


class Permissions:
    """权限常量别名"""
    CHANGE_OWN_PASSWORD = PermConfig.CHANGE_OWN_PASSWORD
    MANAGE_USERS = PermConfig.MANAGE_USERS
    CHANGE_USER_PERMISSIONS = PermConfig.CHANGE_USER_PERMISSIONS
    RUN_SIMULATION = PermConfig.RUN_SIMULATION
    EXPORT_HISTORY = PermConfig.EXPORT_HISTORY
