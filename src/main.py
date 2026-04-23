"""程序入口：初始化→登录→主界面"""

import sys
import os

# 确保能正确导入src模块
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from src.config import Paths, AppConfig
from src.exception import install_exception_handler, show_error_dialog
from src.user.login_window import LoginWindow
from src.user.permission import CurrentUser
from src.ui.main_window import MainWindow


def main():
    """主函数"""
    # 安装全局异常处理器
    install_exception_handler()

    # 确保数据目录存在
    Paths.ensure_directories()

    # 创建应用
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName(AppConfig.APP_NAME)
    app.setApplicationVersion(AppConfig.APP_VERSION)

    # 全局样式
    app.setStyle('Fusion')

    # 登录循环
    while True:
        login = LoginWindow()
        if login.exec() != LoginWindow.DialogCode.Accepted:
            sys.exit(0)

        user = CurrentUser()
        if not user:
            continue

        # 启动主界面
        main_win = MainWindow()
        main_win.logout_requested.connect(lambda: None)
        main_win.show()

        result = app.exec()

        # 如果用户没有退出登录，则直接结束程序
        if not user:
            continue  # 返回登录界面
        break

    sys.exit(result)


if __name__ == "__main__":
    main()
