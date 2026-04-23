"""用户管理逻辑"""

from typing import Dict, Any, List, Optional
from src.config import UserRole
from src.exception import show_error_dialog, show_info_dialog
from .user_data import UserDataManager


class UserManager:
    """用户管理器"""

    def __init__(self):
        self._data = UserDataManager()

    def login(self, username: str, password: str) -> Optional[UserRole]:
        """登录验证"""
        if not username or not password:
            show_error_dialog("请输入用户名和密码")
            return None
        role = self._data.authenticate(username, password)
        if role is None:
            show_error_dialog("用户名或密码错误")
        return role

    def add_user(self, username: str, password: str, role: UserRole) -> bool:
        """添加用户"""
        if not username or not password:
            show_error_dialog("用户名和密码不能为空")
            return False
        if self._data.user_exists(username):
            show_error_dialog(f"用户 '{username}' 已存在")
            return False
        if self._data.add_user(username, password, role):
            show_info_dialog(f"用户 '{username}' 添加成功")
            return True
        return False

    def delete_user(self, username: str) -> bool:
        """删除用户"""
        if username == "admin":
            show_error_dialog("不能删除管理员账户")
            return False
        if self._data.delete_user(username):
            show_info_dialog(f"用户 '{username}' 已删除")
            return True
        show_error_dialog(f"删除用户 '{username}' 失败")
        return False

    def change_password(self, username: str, old_password: str,
                        new_password: str) -> bool:
        """修改密码（需要旧密码）"""
        if not new_password:
            show_error_dialog("新密码不能为空")
            return False
        role = self._data.authenticate(username, old_password)
        if role is None:
            show_error_dialog("旧密码错误")
            return False
        if self._data.change_password(username, new_password):
            show_info_dialog("密码修改成功")
            return True
        return False

    def admin_change_password(self, username: str, new_password: str) -> bool:
        """管理员修改他人密码"""
        if not new_password:
            show_error_dialog("新密码不能为空")
            return False
        if self._data.change_password(username, new_password):
            show_info_dialog(f"用户 '{username}' 密码已修改")
            return True
        return False

    def change_role(self, username: str, role: UserRole) -> bool:
        """修改用户角色"""
        if username == "admin":
            show_error_dialog("不能修改管理员角色")
            return False
        if self._data.change_role(username, role):
            show_info_dialog(f"用户 '{username}' 角色已更新")
            return True
        return False

    def get_user_list(self) -> List[Dict[str, Any]]:
        """获取用户列表"""
        users = self._data.get_users()
        result = []
        for username, info in users.items():
            result.append({
                "username": username,
                "role": info["role"],
                "created_at": info.get("created_at", ""),
            })
        return result

    def user_exists(self, username: str) -> bool:
        return self._data.user_exists(username)
