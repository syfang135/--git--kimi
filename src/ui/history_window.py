"""历史数据查询窗口"""

import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QFileDialog,
    QMessageBox, QSplitter, QWidget
)
from PyQt6.QtCore import Qt

from src.ui.plot_widget import HistoryPlotWidget
from src.utils.data_logger import DataLogger
from src.utils.excel_exporter import export_to_excel
from src.exception import safe_call


class HistoryWindow(QDialog):
    """历史数据窗口"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = DataLogger()
        self.current_data = None
        self._init_ui()
        self._refresh_list()

    def _init_ui(self):
        self.setWindowTitle("历史数据查询")
        self.resize(900, 600)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.WindowCloseButtonHint
        )

        layout = QVBoxLayout(self)

        # 分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # 左侧文件列表
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)

        left_layout.addWidget(QLabel("历史记录:"))
        self.file_list = QListWidget()
        self.file_list.itemClicked.connect(self._on_file_selected)
        left_layout.addWidget(self.file_list)

        # 按钮
        btn_layout = QHBoxLayout()
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self._refresh_list)
        self.export_btn = QPushButton("导出Excel")
        self.export_btn.clicked.connect(self._on_export)
        self.clear_btn = QPushButton("清空记录")
        self.clear_btn.clicked.connect(self._on_clear)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.export_btn)
        btn_layout.addWidget(self.clear_btn)
        left_layout.addLayout(btn_layout)

        splitter.addWidget(left_widget)

        # 右侧绘图
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.plot = HistoryPlotWidget()
        right_layout.addWidget(self.plot)

        splitter.addWidget(right_widget)
        splitter.setSizes([250, 650])

        layout.addWidget(splitter)

        # 关闭按钮
        close_layout = QHBoxLayout()
        close_layout.addStretch()
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.accept)
        close_layout.addWidget(self.close_btn)
        layout.addLayout(close_layout)

    def _refresh_list(self):
        self.file_list.clear()
        files = self.logger.get_history_files()
        for f in files:
            item = QListWidgetItem(f)
            item.setData(Qt.ItemDataRole.UserRole, f)
            self.file_list.addItem(item)

    def _on_file_selected(self, item: QListWidgetItem):
        filename = item.data(Qt.ItemDataRole.UserRole)
        def load():
            data = self.logger.load_history(filename)
            if data:
                self.current_data = data.get("data", [])
                self.plot.set_data(self.current_data)
        safe_call(load)

    def _on_export(self):
        if not self.current_data:
            QMessageBox.information(self, "提示", "请先选择一条历史记录")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "导出Excel",
            "simulation_data.xlsx",
            "Excel Files (*.xlsx)"
        )
        if filepath:
            safe_call(export_to_excel, self.current_data, filepath)

    def _on_clear(self):
        reply = QMessageBox.question(
            self, "确认清空",
            "确定要清空所有历史记录吗？此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            def do_clear():
                self.logger.clear_history()
                self._refresh_list()
                self.plot.clear()
                self.current_data = None
            safe_call(do_clear)
