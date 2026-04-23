"""实时波形显示组件"""

import numpy as np
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSpinBox
from PyQt6.QtCore import Qt

import pyqtgraph as pg


class PlotWidget(QWidget):
    """实时波形显示"""

    def __init__(self, max_points: int = 2000, parent=None):
        super().__init__(parent)
        self.max_points = max_points
        self._paused = False
        self._init_ui()
        self._init_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # 按钮栏
        btn_layout = QHBoxLayout()
        self.pause_btn = QPushButton("暂停")
        self.pause_btn.setCheckable(True)
        self.pause_btn.clicked.connect(self._on_pause)
        btn_layout.addWidget(self.pause_btn)

        btn_layout.addWidget(QLabel("显示点数:"))
        self.points_spin = QSpinBox()
        self.points_spin.setRange(100, 10000)
        self.points_spin.setValue(self.max_points)
        self.points_spin.valueChanged.connect(self._on_points_changed)
        btn_layout.addWidget(self.points_spin)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # 绘图区域
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setLabel('left', '数值')
        self.plot_widget.setLabel('bottom', '时间 (s)')
        self.plot_widget.addLegend()
        self.plot_widget.showGrid(x=True, y=True)
        layout.addWidget(self.plot_widget)

        # 曲线
        self.curve_sv = self.plot_widget.plot(pen=pg.mkPen('r', width=2), name='SV')
        self.curve_pv = self.plot_widget.plot(pen=pg.mkPen('g', width=2), name='PV')
        self.curve_u = self.plot_widget.plot(pen=pg.mkPen('b', width=2), name='u')
        self.curve_dist = self.plot_widget.plot(
            pen=pg.mkPen('m', width=1, style=Qt.PenStyle.DashLine), name='干扰'
        )
        self.curve_error = self.plot_widget.plot(
            pen=pg.mkPen('c', width=1, style=Qt.PenStyle.DotLine), name='误差'
        )

    def _init_data(self):
        self.time_data = np.zeros(self.max_points)
        self.sv_data = np.zeros(self.max_points)
        self.pv_data = np.zeros(self.max_points)
        self.u_data = np.zeros(self.max_points)
        self.dist_data = np.zeros(self.max_points)
        self.error_data = np.zeros(self.max_points)
        self._index = 0

    def add_data(self, t: float, sv: float, pv: float, u: float,
                 disturbance: float = 0.0):
        if self._paused:
            return

        error = sv - pv

        if self._index < self.max_points:
            self.time_data[self._index] = t
            self.sv_data[self._index] = sv
            self.pv_data[self._index] = pv
            self.u_data[self._index] = u
            self.dist_data[self._index] = disturbance
            self.error_data[self._index] = error
            self._index += 1
        else:
            # 循环覆盖
            self.time_data = np.roll(self.time_data, -1)
            self.sv_data = np.roll(self.sv_data, -1)
            self.pv_data = np.roll(self.pv_data, -1)
            self.u_data = np.roll(self.u_data, -1)
            self.dist_data = np.roll(self.dist_data, -1)
            self.error_data = np.roll(self.error_data, -1)
            self.time_data[-1] = t
            self.sv_data[-1] = sv
            self.pv_data[-1] = pv
            self.u_data[-1] = u
            self.dist_data[-1] = disturbance
            self.error_data[-1] = error

        self._update_plot()

    def _update_plot(self):
        n = min(self._index, self.max_points)
        if n == 0:
            return

        self.curve_sv.setData(self.time_data[:n], self.sv_data[:n])
        self.curve_pv.setData(self.time_data[:n], self.pv_data[:n])
        self.curve_u.setData(self.time_data[:n], self.u_data[:n])
        self.curve_dist.setData(self.time_data[:n], self.dist_data[:n])
        self.curve_error.setData(self.time_data[:n], self.error_data[:n])

    def clear(self):
        self._init_data()
        self.curve_sv.clear()
        self.curve_pv.clear()
        self.curve_u.clear()
        self.curve_dist.clear()
        self.curve_error.clear()

    def _on_pause(self, checked):
        self._paused = checked
        self.pause_btn.setText("继续" if checked else "暂停")

    def _on_points_changed(self, value):
        self.max_points = value
        self._init_data()

    def set_paused(self, paused: bool):
        self._paused = paused
        self.pause_btn.setChecked(paused)
        self.pause_btn.setText("继续" if paused else "暂停")


class HistoryPlotWidget(QWidget):
    """历史曲线显示"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setLabel('left', '数值')
        self.plot_widget.setLabel('bottom', '时间 (s)')
        self.plot_widget.addLegend()
        self.plot_widget.showGrid(x=True, y=True)
        layout.addWidget(self.plot_widget)

        self.curve_sv = self.plot_widget.plot(pen=pg.mkPen('r', width=2), name='SV')
        self.curve_pv = self.plot_widget.plot(pen=pg.mkPen('g', width=2), name='PV')
        self.curve_u = self.plot_widget.plot(pen=pg.mkPen('b', width=2), name='u')

    def set_data(self, data: list):
        if not data:
            return

        times = [d['time'] for d in data]
        sv = [d['sv'] for d in data]
        pv = [d['pv'] for d in data]
        u = [d['u'] for d in data]

        self.curve_sv.setData(times, sv)
        self.curve_pv.setData(times, pv)
        self.curve_u.setData(times, u)

    def clear(self):
        self.curve_sv.clear()
        self.curve_pv.clear()
        self.curve_u.clear()
