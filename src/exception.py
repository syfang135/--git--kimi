"""全局异常捕获与处理"""

import os
import sys
import traceback
import logging
from datetime import datetime
from PyQt6.QtWidgets import QMessageBox, QApplication
from src.config import Paths


# 确保日志目录存在后再配置日志
os.makedirs(os.path.dirname(Paths.LOG_FILE), exist_ok=True)
logging.basicConfig(
    filename=Paths.LOG_FILE,
    level=logging.ERROR,
    format='%(asctime)s [%(levelname)s] %(message)s',
    encoding='utf-8',
)
logger = logging.getLogger(__name__)


class CalculationException(Exception):
    """计算异常"""
    pass


class ParameterException(Exception):
    """参数异常"""
    pass


class PermissionException(Exception):
    """权限异常"""
    pass


class UserDataException(Exception):
    """用户数据异常"""
    pass


def log_exception(exc_type, exc_value, exc_tb):
    """记录异常到日志文件"""
    error_msg = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
    logger.error(f"未捕获异常:\n{error_msg}")


def show_error_dialog(message: str, title: str = "错误"):
    """显示错误对话框"""
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
    except Exception as e:
        logger.error(f"显示错误对话框失败: {e}")
        print(f"错误: {message}")


def show_info_dialog(message: str, title: str = "提示"):
    """显示信息对话框"""
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
    except Exception as e:
        logger.error(f"显示信息对话框失败: {e}")
        print(f"提示: {message}")


def show_warning_dialog(message: str, title: str = "警告"):
    """显示警告对话框"""
    try:
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.exec()
    except Exception as e:
        logger.error(f"显示警告对话框失败: {e}")
        print(f"警告: {message}")


def global_exception_handler(exc_type, exc_value, exc_tb):
    """全局异常处理钩子"""
    log_exception(exc_type, exc_value, exc_tb)
    error_msg = str(exc_value) if str(exc_value) else "发生未知错误"
    show_error_dialog(f"程序发生错误:\n{error_msg}\n\n详细错误已记录到日志。", "程序错误")


def install_exception_handler():
    """安装全局异常处理器"""
    sys.excepthook = global_exception_handler

    # 确保日志目录存在
    try:
        Paths.ensure_directories()
    except Exception:
        pass


def safe_call(func, *args, default_return=None, **kwargs):
    """安全调用函数，捕获所有异常"""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        log_exception(type(e), e, e.__traceback__)
        show_error_dialog(f"操作失败: {e}")
        return default_return
