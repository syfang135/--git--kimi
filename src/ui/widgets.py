"""自定义控件"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGroupBox, QComboBox,
    QSpinBox, QDoubleSpinBox, QCheckBox, QFrame,
    QGridLayout, QSizePolicy, QStatusBar
)
from PyQt6.QtCore import Qt, pyqtSignal


class PIDParamGroup(QGroupBox):
    """PID参数面板"""

    params_changed = pyqtSignal(str, float, float, float)

    def __init__(self, title: str = "PID参数", controller_type: str = "single",
                 parent=None):
        super().__init__(title, parent)
        self.controller_type = controller_type
        self._init_ui()

    def _init_ui(self):
        layout = QGridLayout(self)
        layout.setSpacing(8)

        # Kp
        layout.addWidget(QLabel("Kp:"), 0, 0)
        self.kp_spin = QDoubleSpinBox()
        self.kp_spin.setRange(0, 9999)
        self.kp_spin.setDecimals(2)
        self.kp_spin.setValue(2.0)
        self.kp_spin.setSingleStep(0.1)
        layout.addWidget(self.kp_spin, 0, 1)

        # Ti
        layout.addWidget(QLabel("Ti:"), 1, 0)
        self.ti_spin = QDoubleSpinBox()
        self.ti_spin.setRange(0.01, 9999)
        self.ti_spin.setDecimals(2)
        self.ti_spin.setValue(2.0)
        self.ti_spin.setSingleStep(0.1)
        layout.addWidget(self.ti_spin, 1, 1)

        # Td
        layout.addWidget(QLabel("Td:"), 2, 0)
        self.td_spin = QDoubleSpinBox()
        self.td_spin.setRange(0, 9999)
        self.td_spin.setDecimals(2)
        self.td_spin.setValue(0.5)
        self.td_spin.setSingleStep(0.1)
        layout.addWidget(self.td_spin, 2, 1)

        # 应用按钮
        self.apply_btn = QPushButton("应用")
        self.apply_btn.clicked.connect(self._on_apply)
        layout.addWidget(self.apply_btn, 3, 0, 1, 2)

    def _on_apply(self):
        self.params_changed.emit(
            self.controller_type,
            self.kp_spin.value(),
            self.ti_spin.value(),
            self.td_spin.value(),
        )

    def set_params(self, kp: float, ti: float, td: float):
        self.kp_spin.setValue(kp)
        self.ti_spin.setValue(ti)
        self.td_spin.setValue(td)

    def get_params(self) -> tuple:
        return self.kp_spin.value(), self.ti_spin.value(), self.td_spin.value()


class ModelParamGroup(QGroupBox):
    """模型参数面板"""

    params_changed = pyqtSignal(float, float, float)

    def __init__(self, parent=None):
        super().__init__("被控对象参数", parent)
        self._init_ui()

    def _init_ui(self):
        layout = QGridLayout(self)

        layout.addWidget(QLabel("T1:"), 0, 0)
        self.t1_spin = QDoubleSpinBox()
        self.t1_spin.setRange(0.01, 9999)
        self.t1_spin.setDecimals(2)
        self.t1_spin.setValue(1.0)
        self.t1_spin.setSingleStep(0.1)
        layout.addWidget(self.t1_spin, 0, 1)

        layout.addWidget(QLabel("T2:"), 1, 0)
        self.t2_spin = QDoubleSpinBox()
        self.t2_spin.setRange(0.01, 9999)
        self.t2_spin.setDecimals(2)
        self.t2_spin.setValue(2.0)
        self.t2_spin.setSingleStep(0.1)
        layout.addWidget(self.t2_spin, 1, 1)

        layout.addWidget(QLabel("增益:"), 2, 0)
        self.gain_spin = QDoubleSpinBox()
        self.gain_spin.setRange(0.01, 9999)
        self.gain_spin.setDecimals(2)
        self.gain_spin.setValue(1.0)
        self.gain_spin.setSingleStep(0.1)
        layout.addWidget(self.gain_spin, 2, 1)

        self.apply_btn = QPushButton("应用")
        self.apply_btn.clicked.connect(self._on_apply)
        layout.addWidget(self.apply_btn, 3, 0, 1, 2)

    def _on_apply(self):
        self.params_changed.emit(
            self.t1_spin.value(),
            self.t2_spin.value(),
            self.gain_spin.value(),
        )

    def set_params(self, t1: float, t2: float, gain: float):
        self.t1_spin.setValue(t1)
        self.t2_spin.setValue(t2)
        self.gain_spin.setValue(gain)


class ControlModeWidget(QGroupBox):
    """控制模式选择"""

    mode_changed = pyqtSignal(str)
    manual_value_changed = pyqtSignal(float)
    strategy_changed = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__("控制模式", parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # 策略选择
        strategy_layout = QHBoxLayout()
        strategy_layout.addWidget(QLabel("控制策略:"))
        self.strategy_combo = QComboBox()
        from src.config import ControlStrategy
        for strategy in ControlStrategy:
            self.strategy_combo.addItem(strategy.value, strategy)
        strategy_layout.addWidget(self.strategy_combo)
        layout.addLayout(strategy_layout)

        # 自动/手动
        mode_layout = QHBoxLayout()
        self.auto_radio = QCheckBox("自动模式")
        self.auto_radio.setChecked(True)
        self.auto_radio.stateChanged.connect(self._on_mode_changed)
        mode_layout.addWidget(self.auto_radio)
        layout.addLayout(mode_layout)

        # 手动输出
        manual_layout = QHBoxLayout()
        manual_layout.addWidget(QLabel("手动输出:"))
        self.manual_spin = QDoubleSpinBox()
        self.manual_spin.setRange(-100, 100)
        self.manual_spin.setDecimals(2)
        self.manual_spin.setValue(0.0)
        self.manual_spin.setEnabled(False)
        self.manual_spin.valueChanged.connect(self.manual_value_changed.emit)
        manual_layout.addWidget(self.manual_spin)
        layout.addLayout(manual_layout)

        self.strategy_combo.currentIndexChanged.connect(self._on_strategy_changed)

    def _on_mode_changed(self, state):
        is_auto = state == Qt.CheckState.Checked.value
        self.manual_spin.setEnabled(not is_auto)
        self.mode_changed.emit("auto" if is_auto else "manual")

    def _on_strategy_changed(self, index):
        strategy = self.strategy_combo.itemData(index)
        if strategy:
            self.strategy_changed.emit(strategy)

    def get_strategy(self):
        return self.strategy_combo.currentData()

    def is_auto(self) -> bool:
        return self.auto_radio.isChecked()

    def get_manual_value(self) -> float:
        return self.manual_spin.value()


class DisturbanceWidget(QGroupBox):
    """干扰控制面板"""

    trigger_clicked = pyqtSignal(float, float)

    def __init__(self, parent=None):
        super().__init__("干扰设置", parent)
        self._init_ui()

    def _init_ui(self):
        layout = QGridLayout(self)

        layout.addWidget(QLabel("振幅:"), 0, 0)
        self.amp_spin = QDoubleSpinBox()
        self.amp_spin.setRange(-50, 50)
        self.amp_spin.setDecimals(2)
        self.amp_spin.setValue(0.0)
        layout.addWidget(self.amp_spin, 0, 1)

        layout.addWidget(QLabel("持续时间(s):"), 1, 0)
        self.dur_spin = QDoubleSpinBox()
        self.dur_spin.setRange(0.1, 300)
        self.dur_spin.setDecimals(1)
        self.dur_spin.setValue(5.0)
        layout.addWidget(self.dur_spin, 1, 1)

        self.trigger_btn = QPushButton("施加方波干扰")
        self.trigger_btn.clicked.connect(self._on_trigger)
        layout.addWidget(self.trigger_btn, 2, 0, 1, 2)

    def _on_trigger(self):
        self.trigger_clicked.emit(self.amp_spin.value(), self.dur_spin.value())

    def set_enabled(self, enabled: bool):
        self.trigger_btn.setEnabled(enabled)


class StatusBar(QStatusBar):
    """状态栏"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        self.status_label = QLabel("就绪")
        self.addWidget(self.status_label)

        self.user_label = QLabel("未登录")
        self.addPermanentWidget(self.user_label)

        self.time_label = QLabel("")
        self.addPermanentWidget(self.time_label)

    def set_status(self, text: str):
        self.status_label.setText(text)

    def set_user(self, username: str, role: str):
        self.user_label.setText(f"用户: {username} ({role})")

    def set_time(self, text: str):
        self.time_label.setText(text)
