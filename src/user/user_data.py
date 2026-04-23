"""用户数据存储 - JSON加密"""

import json
import os
import base64
from datetime import datetime
from typing import Dict, Any, Optional
from src.config import Paths, AppConfig, UserRole
from src.exception import UserDataException, log_exception


def _simple_encode(text: str) -> str:
    """简单编码（Base64，非安全加密但足够防止明文）"""
    return base64.b64encode(text.encode()).decode()


def _simple_decode(text: str) -> str:
    """简单解码"""
    return base64.b64decode(text.encode()).decode()


class UserDataManager:
    """用户数据管理"""

    def __init__(self):
        self._users: Dict[str, Dict[str, Any]] = {}
        self._load()

    def _load(self):
        """加载用户数据"""
        try:
            Paths.ensure_directories()
            if os.path.exists(Paths.USERS_FILE):
                with open(Paths.USERS_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._users = self._decode_users(data)
            else:
                # 初始化默认用户
                self._users = self._create_default_users()
                self._save()
        except Exception as e:
            log_exception(type(e), e, e.__traceback__)
            self._users = self._create_default_users()

    def _save(self):
        """保存用户数据"""
        try:
            Paths.ensure_directories()
            encoded = self._encode_users(self._users)
            with open(Paths.USERS_FILE, 'w', encoding='utf-8') as f:
                json.dump(encoded, f, ensure_ascii=False, indent=2)
        except Exception as e:
            log_exception(type(e), e, e.__traceback__)
            raise UserDataException(f"保存用户数据失败: {e}")

    def _create_default_users(self) -> Dict[str, Dict[str, Any]]:
        """创建默认用户"""
        users = {}
        for username, info in AppConfig.DEFAULT_USERS.items():
            users[username] = {
                "password": _simple_encode(info["password"]),
                "role": info["role"],
                "created_at": info["created_at"],
            }
        return users

    def _encode_users(self, users: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """编码用户数据"""
        encoded = {}
        for username, info in users.items():
            encoded[username] = {
                "password": info["password"],  # 密码已经是编码状态
                "role": info["role"],
                "created_at": info.get("created_at", ""),
            }
        return encoded

    def _decode_users(self, data: Dict[str, Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """解码用户数据"""
        decoded = {}
        for username, info in data.items():
            decoded[username] = {
                "password": info["password"],
                "role": info["role"],
                "created_at": info.get("created_at", ""),
            }
        return decoded

    def authenticate(self, username: str, password: str) -> Optional[UserRole]:
        """验证用户密码"""
        if username not in self._users:
            return None
        stored = _simple_decode(self._users[username]["password"])
        if stored == password:
            role_str = self._users[username]["role"]
            return UserRole(role_str)
        return None

    def add_user(self, username: str, password: str, role: UserRole) -> bool:
        """添加用户"""
        if not username or not password:
            return False
        if username in self._users:
            return False

        self._users[username] = {
            "password": _simple_encode(password),
            "role": role.value,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._save()
        return True

    def delete_user(self, username: str) -> bool:
        """删除用户"""
        if username not in self._users:
            return False
        if username == "admin":
            return False  # 不能删除admin
        del self._users[username]
        self._save()
        return True

    def change_password(self, username: str, new_password: str) -> bool:
        """修改密码"""
        if username not in self._users:
            return False
        self._users[username]["password"] = _simple_encode(new_password)
        self._save()
        return True

    def change_role(self, username: str, role: UserRole) -> bool:
        """修改用户角色"""
        if username not in self._users:
            return False
        if username == "admin":
            return False  # 不能修改admin角色
        self._users[username]["role"] = role.value
        self._save()
        return True

    def get_users(self) -> Dict[str, Dict[str, Any]]:
        """获取所有用户（密码隐藏）"""
        result = {}
        for username, info in self._users.items():
            result[username] = {
                "role": info["role"],
                "created_at": info.get("created_at", ""),
            }
        return result

    def user_exists(self, username: str) -> bool:
        return username in self._users
