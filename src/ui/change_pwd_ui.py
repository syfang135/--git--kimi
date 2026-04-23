"""修改密码对话框"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt

from src.user.user_manager import UserManager
from src.user.permission import CurrentUser
from src.exception import safe_call


class ChangePasswordDialog(QDialog):
    """修改密码对话框"""

    def __init__(self, username: str = None, parent=None):
        super().__init__(parent)
        self.username = username or CurrentUser().username
        self.user_manager = UserManager()
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("修改密码")
        self.setFixedSize(350, 220)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        # 用户名（只读）
        user_layout = QHBoxLayout()
        user_layout.addWidget(QLabel("用户名:"))
        self.user_label = QLabel(self.username)
        user_layout.addWidget(self.user_label)
        user_layout.addStretch()
        layout.addLayout(user_layout)

        # 旧密码
        old_layout = QHBoxLayout()
        old_layout.addWidget(QLabel("旧密码:"))
        self.old_pwd = QLineEdit()
        self.old_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        old_layout.addWidget(self.old_pwd)
        layout.addLayout(old_layout)

        # 新密码
        new_layout = QHBoxLayout()
        new_layout.addWidget(QLabel("新密码:"))
        self.new_pwd = QLineEdit()
        self.new_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        new_layout.addWidget(self.new_pwd)
        layout.addLayout(new_layout)

        # 确认密码
        confirm_layout = QHBoxLayout()
        confirm_layout.addWidget(QLabel("确认密码:"))
        self.confirm_pwd = QLineEdit()
        self.confirm_pwd.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_layout.addWidget(self.confirm_pwd)
        layout.addLayout(confirm_layout)

        layout.addStretch()

        # 按钮
        btn_layout = QHBoxLayout()
        self.ok_btn = QPushButton("确定")
        self.ok_btn.clicked.connect(self._on_ok)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

    def _on_ok(self):
        old = self.old_pwd.text()
        new = self.new_pwd.text()
        confirm = self.confirm_pwd.text()

        if not old or not new:
            QMessageBox.warning(self, "警告", "密码不能为空")
            return

        if new != confirm:
            QMessageBox.warning(self, "警告", "两次输入的新密码不一致")
            return

        def do_change():
            if self.user_manager.change_password(self.username, old, new):
                self.accept()

        safe_call(do_change)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Return:
            self._on_ok()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)
