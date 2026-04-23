"""用户管理界面（管理员专用）"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QComboBox, QGroupBox, QGridLayout,
    QInputDialog
)
from PyQt6.QtCore import Qt

from src.config import UserRole
from src.user.user_manager import UserManager
from src.user.permission import CurrentUser
from src.exception import safe_call


class UserManagerWindow(QDialog):
    """用户管理窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_manager = UserManager()
        self._init_ui()
        self._refresh_table()

    def _init_ui(self):
        self.setWindowTitle("用户管理")
        self.resize(600, 450)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # 用户列表
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["用户名", "角色", "创建时间", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 80)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 150)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

        # 添加用户
        add_group = QGroupBox("添加新用户")
        add_layout = QGridLayout(add_group)

        add_layout.addWidget(QLabel("用户名:"), 0, 0)
        self.new_username = QLineEdit()
        add_layout.addWidget(self.new_username, 0, 1)

        add_layout.addWidget(QLabel("密码:"), 0, 2)
        self.new_password = QLineEdit()
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        add_layout.addWidget(self.new_password, 0, 3)

        add_layout.addWidget(QLabel("角色:"), 1, 0)
        self.role_combo = QComboBox()
        self.role_combo.addItem("普通用户", UserRole.USER)
        self.role_combo.addItem("管理员", UserRole.ADMIN)
        add_layout.addWidget(self.role_combo, 1, 1)

        self.add_btn = QPushButton("添加用户")
        self.add_btn.clicked.connect(self._on_add)
        add_layout.addWidget(self.add_btn, 1, 2, 1, 2)

        layout.addWidget(add_group)

        # 关闭按钮
        btn_layout = QHBoxLayout()
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addStretch()
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

    def _refresh_table(self):
        users = self.user_manager.get_user_list()
        self.table.setRowCount(len(users))

        for i, user in enumerate(users):
            self.table.setItem(i, 0, QTableWidgetItem(user["username"]))
            self.table.setItem(i, 1, QTableWidgetItem(user["role"]))
            self.table.setItem(i, 2, QTableWidgetItem(user.get("created_at", "")))

            # 操作按钮
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)

            reset_btn = QPushButton("重置密码")
            reset_btn.setProperty("username", user["username"])
            reset_btn.clicked.connect(self._on_reset_pwd)

            delete_btn = QPushButton("删除")
            delete_btn.setProperty("username", user["username"])
            delete_btn.clicked.connect(self._on_delete)

            if user["username"] == "admin":
                reset_btn.setEnabled(False)
                delete_btn.setEnabled(False)

            btn_layout.addWidget(reset_btn)
            btn_layout.addWidget(delete_btn)
            self.table.setCellWidget(i, 3, btn_widget)

    def _on_add(self):
        username = self.new_username.text().strip()
        password = self.new_password.text()
        role = self.role_combo.currentData()

        def do_add():
            if self.user_manager.add_user(username, password, role):
                self.new_username.clear()
                self.new_password.clear()
                self._refresh_table()

        safe_call(do_add)

    def _on_delete(self):
        btn = self.sender()
        username = btn.property("username")

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除用户 '{username}' 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            def do_delete():
                if self.user_manager.delete_user(username):
                    self._refresh_table()
            safe_call(do_delete)

    def _on_reset_pwd(self):
        btn = self.sender()
        username = btn.property("username")

        new_pwd, ok = QInputDialog.getText(
            self, "重置密码",
            f"请输入用户 '{username}' 的新密码:"
        )
        if ok and new_pwd:
            def do_reset():
                if self.user_manager.admin_change_password(username, new_pwd):
                    self._refresh_table()
            safe_call(do_reset)
