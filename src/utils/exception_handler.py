"""异常处理工具类"""

from PyQt6.QtWidgets import QMessageBox
from src.exception import log_exception


def show_error_dialog(parent, message: str, title: str = "错误"):
    """显示错误对话框"""
    QMessageBox.critical(parent, title, message)


def show_info_dialog(parent, message: str, title: str = "提示"):
    """显示信息对话框"""
    QMessageBox.information(parent, title, message)


def show_warning_dialog(parent, message: str, title: str = "警告"):
    """显示警告对话框"""
    QMessageBox.warning(parent, title, message)


def show_confirm_dialog(parent, message: str, title: str = "确认") -> bool:
    """显示确认对话框"""
    reply = QMessageBox.question(
        parent, title, message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No
    )
    return reply == QMessageBox.StandardButton.Yes
