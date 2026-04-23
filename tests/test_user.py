"""用户管理测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import UserRole
from src.user.user_data import UserDataManager


def test_user_data():
    manager = UserDataManager()

    # 测试默认用户认证
    role = manager.authenticate("admin", "admin123")
    assert role == UserRole.ADMIN

    role = manager.authenticate("user", "user123")
    assert role == UserRole.USER

    role = manager.authenticate("admin", "wrong")
    assert role is None

    print("User authentication test passed!")


def test_add_user():
    manager = UserDataManager()
    result = manager.add_user("testuser", "testpass", UserRole.USER)
    assert result or manager.user_exists("testuser")
    print("Add user test passed!")


if __name__ == "__main__":
    test_user_data()
    test_add_user()
    print("All user tests passed!")
