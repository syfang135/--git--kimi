"""登录界面"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFrame, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from src.config import AppConfig, UserRole
from src.user.user_manager import UserManager
from src.user.permission import CurrentUser
from src.exception import safe_call


class LoginWindow(QDialog):
    """登录窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_manager = UserManager()
        self.current_user = CurrentUser()
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle(f"登录 - {AppConfig.APP_NAME}")
        self.setFixedSize(400, 300)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # 标题
        title = QLabel(AppConfig.APP_NAME)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 版本
        version = QLabel(f"版本 {AppConfig.APP_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        layout.addSpacing(20)

        # 用户名
        user_layout = QHBoxLayout()
        user_label = QLabel("用户名:")
        user_label.setFixedWidth(60)
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入用户名")
        user_layout.addWidget(user_label)
        user_layout.addWidget(self.username_edit)
        layout.addLayout(user_layout)

        # 密码
        pwd_layout = QHBoxLayout()
        pwd_label = QLabel("密码:")
        pwd_label.setFixedWidth(60)
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        pwd_layout.addWidget(pwd_label)
        pwd_layout.addWidget(self.password_edit)
        layout.addLayout(pwd_layout)

        layout.addSpacing(20)

        # 按钮
        btn_layout = QHBoxLayout()
        self.login_btn = QPushButton("登录")
        self.login_btn.setDefault(True)
        self.login_btn.clicked.connect(self._on_login)

        self.exit_btn = QPushButton("退出")
        self.exit_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.login_btn)
        btn_layout.addWidget(self.exit_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # 提示
        hint = QLabel("默认管理员: admin / admin123\n默认用户: user / user123")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet("color: gray; font-size: 11px;")
        layout.addWidget(hint)

        layout.addStretch()

    def _on_login(self):
        username = self.username_edit.text().strip()
        password = self.password_edit.text()

        def do_login():
            role = self.user_manager.login(username, password)
            if role:
                self.current_user.login(username, role)
                self.accept()
            else:
                self.password_edit.clear()
                self.password_edit.setFocus()

        safe_call(do_login)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Return:
            self._on_login()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)
