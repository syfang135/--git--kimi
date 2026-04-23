"""主界面"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QStatusBar, QLabel,
    QMessageBox, QSplitter, QFrame, QDoubleSpinBox,
    QPushButton, QGroupBox, QGridLayout, QComboBox,
    QCheckBox, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QAction

from src.config import AppConfig, ControlStrategy, TempConfig, UserRole
from src.control.control_strategy import ControlStrategyManager, AutoManualMode
from src.model.two_inertia_model import TwoInertiaModel
from src.model.feedback_model import FeedbackModel
from src.model.disturbance import DisturbanceGenerator
from src.user.permission import CurrentUser
from src.utils.data_logger import DataLogger
from src.utils.validator import validate_temp_range
from src.exception import safe_call, show_info_dialog

from .plot_widget import PlotWidget
from .widgets import (
    PIDParamGroup, ModelParamGroup, ControlModeWidget,
    DisturbanceWidget, StatusBar
)
from .history_window import HistoryWindow
from .user_manager_ui import UserManagerWindow
from .change_pwd_ui import ChangePasswordDialog


class MainWindow(QMainWindow):
    """主窗口"""

    logout_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.current_user = CurrentUser()
        self.temp_config = TempConfig()

        # 仿真组件
        self.dt = self.temp_config.SAMPLE_TIME
        self.strategy_manager = ControlStrategyManager(self.dt)
        self.plant = TwoInertiaModel(dt=self.dt)
        self.sensor = FeedbackModel(dt=self.dt)
        self.disturbance_gen = DisturbanceGenerator(dt=self.dt)
        self.data_logger = DataLogger()

        # 仿真状态
        self.sim_time = 0.0
        self.sv = self.temp_config.SV_DEFAULT
        self.pv = 0.0
        self.inner_pv = 0.0
        self.control_output = 0.0
        self.disturbance_val = 0.0
        self.is_running = False

        self._init_ui()
        self._init_timer()
        self._update_ui_by_role()

    def _init_ui(self):
        self.setWindowTitle(f"{AppConfig.APP_NAME} v{AppConfig.APP_VERSION}")
        self.resize(AppConfig.WINDOW_WIDTH, AppConfig.WINDOW_HEIGHT)

        # 菜单栏
        self._init_menubar()

        # 状态栏
        self.status = StatusBar()
        self.setStatusBar(self.status)
        self._update_status()

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # 左侧控制面板
        left_panel = self._create_left_panel()
        main_layout.addWidget(left_panel, 0)

        # 右侧绘图
        self.plot = PlotWidget(max_points=AppConfig.PLOT_POINTS)
        main_layout.addWidget(self.plot, 1)

    def _init_menubar(self):
        menubar = self.menuBar()

        # 系统菜单
        sys_menu = menubar.addMenu("系统")
        logout_act = QAction("退出登录", self)
        logout_act.triggered.connect(self._on_logout)
        sys_menu.addAction(logout_act)
        exit_act = QAction("退出程序", self)
        exit_act.triggered.connect(self.close)
        sys_menu.addAction(exit_act)

        # 功能菜单
        func_menu = menubar.addMenu("功能")
        history_act = QAction("历史曲线", self)
        history_act.triggered.connect(self._on_history)
        func_menu.addAction(history_act)

        # 用户管理菜单
        self.user_menu = menubar.addMenu("用户管理")
        change_pwd_act = QAction("修改密码", self)
        change_pwd_act.triggered.connect(self._on_change_password)
        self.user_menu.addAction(change_pwd_act)

        self.manage_users_act = QAction("管理用户", self)
        self.manage_users_act.triggered.connect(self._on_manage_users)
        self.user_menu.addAction(self.manage_users_act)

        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        about_act = QAction("关于软件", self)
        about_act.triggered.connect(self._on_about)
        help_menu.addAction(about_act)

    def _create_left_panel(self) -> QWidget:
        panel = QWidget()
        panel.setFixedWidth(320)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 仿真控制
        sim_group = QGroupBox("仿真控制")
        sim_layout = QHBoxLayout(sim_group)
        self.start_btn = QPushButton("启动")
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        self.start_btn.clicked.connect(self._on_start_stop)
        self.reset_btn = QPushButton("重置")
        self.reset_btn.clicked.connect(self._on_reset)
        sim_layout.addWidget(self.start_btn)
        sim_layout.addWidget(self.reset_btn)
        layout.addWidget(sim_group)

        # 设定值
        sv_group = QGroupBox("设定值")
        sv_layout = QHBoxLayout(sv_group)
        sv_layout.addWidget(QLabel("SV:"))
        self.sv_spin = QDoubleSpinBox()
        self.sv_spin.setRange(self.temp_config.SV_MIN, self.temp_config.SV_MAX)
        self.sv_spin.setDecimals(1)
        self.sv_spin.setValue(self.temp_config.SV_DEFAULT)
        self.sv_spin.valueChanged.connect(self._on_sv_changed)
        sv_layout.addWidget(self.sv_spin)
        layout.addWidget(sv_group)

        # 控制模式
        self.mode_widget = ControlModeWidget()
        self.mode_widget.mode_changed.connect(self._on_mode_changed)
        self.mode_widget.manual_value_changed.connect(self._on_manual_value_changed)
        self.mode_widget.strategy_changed.connect(self._on_strategy_changed)
        layout.addWidget(self.mode_widget)

        # PID参数
        self.pid_single = PIDParamGroup("单回路PID参数", "single")
        self.pid_single.params_changed.connect(self._on_pid_params_changed)
        layout.addWidget(self.pid_single)

        self.pid_outer = PIDParamGroup("串级外环参数", "outer")
        self.pid_outer.params_changed.connect(self._on_pid_params_changed)
        layout.addWidget(self.pid_outer)

        self.pid_inner = PIDParamGroup("串级内环参数", "inner")
        self.pid_inner.params_changed.connect(self._on_pid_params_changed)
        layout.addWidget(self.pid_inner)

        # 被控对象参数
        self.model_widget = ModelParamGroup()
        self.model_widget.params_changed.connect(self._on_model_params_changed)
        layout.addWidget(self.model_widget)

        # 干扰设置
        self.dist_widget = DisturbanceWidget()
        self.dist_widget.trigger_clicked.connect(self._on_disturbance_trigger)
        layout.addWidget(self.dist_widget)

        # 当前值显示
        display_group = QGroupBox("当前值")
        display_layout = QGridLayout(display_group)
        display_layout.addWidget(QLabel("PV:"), 0, 0)
        self.pv_label = QLabel("0.00")
        self.pv_label.setStyleSheet("font-weight: bold; color: green;")
        display_layout.addWidget(self.pv_label, 0, 1)
        display_layout.addWidget(QLabel("u:"), 1, 0)
        self.u_label = QLabel("0.00")
        self.u_label.setStyleSheet("font-weight: bold; color: blue;")
        display_layout.addWidget(self.u_label, 1, 1)
        display_layout.addWidget(QLabel("干扰:"), 2, 0)
        self.dist_label = QLabel("0.00")
        self.dist_label.setStyleSheet("font-weight: bold; color: purple;")
        display_layout.addWidget(self.dist_label, 2, 1)
        layout.addWidget(display_group)

        layout.addStretch()
        return panel

    def _init_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._simulation_step)
        self.timer.start(int(self.dt * 1000))  # ms

    def _simulation_step(self):
        if not self.is_running:
            return

        try:
            # 获取干扰值
            self.disturbance_val = self.disturbance_gen.get_value()

            # 串级控制需要中间变量
            inner_feedback = self.plant.intermediate

            # 计算控制量
            self.control_output = self.strategy_manager.compute(
                self.sv, self.pv, inner_feedback, self.disturbance_val
            )

            # 被控对象仿真
            raw_output = self.plant.step(self.control_output, self.disturbance_val)

            # 反馈环节（传感器）
            self.pv = self.sensor.step(raw_output)
            self.inner_pv = inner_feedback

            # 误差
            error = self.sv - self.pv

            # 记录数据
            self.data_logger.log(
                self.sim_time, self.sv, self.pv,
                self.control_output, self.disturbance_val, error
            )

            # 更新显示
            self.plot.add_data(
                self.sim_time, self.sv, self.pv,
                self.control_output, self.disturbance_val
            )

            # 更新标签
            self.pv_label.setText(f"{self.pv:.2f}")
            self.u_label.setText(f"{self.control_output:.2f}")
            self.dist_label.setText(f"{self.disturbance_val:.2f}")

            self.sim_time += self.dt

        except Exception as e:
            self._on_start_stop()  # 暂停仿真
            from src.exception import show_error_dialog, log_exception
            log_exception(type(e), e, e.__traceback__)
            show_error_dialog(f"仿真计算错误: {e}")

    def _on_start_stop(self):
        if self.is_running:
            self.is_running = False
            self.start_btn.setText("启动")
            self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
            self.status.set_status("仿真已暂停")
            self.data_logger.stop()
            self.dist_widget.set_enabled(True)
        else:
            self.is_running = True
            self.start_btn.setText("停止")
            self.start_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold;")
            self.status.set_status("仿真运行中")
            self.data_logger.start()
            self.dist_widget.set_enabled(True)

    def _on_reset(self):
        self.is_running = False
        self.start_btn.setText("启动")
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        self.status.set_status("已重置")

        self.sim_time = 0.0
        self.pv = 0.0
        self.inner_pv = 0.0
        self.control_output = 0.0
        self.disturbance_val = 0.0

        self.plant.reset()
        self.sensor.reset()
        self.strategy_manager.reset()
        self.disturbance_gen.reset()
        self.data_logger.stop()
        self.plot.clear()

        self.pv_label.setText("0.00")
        self.u_label.setText("0.00")
        self.dist_label.setText("0.00")

    def _on_sv_changed(self, value):
        self.sv = value

    def _on_mode_changed(self, mode: str):
        if mode == "auto":
            self.strategy_manager.set_mode(AutoManualMode.AUTO)
            self.status.set_status("自动模式")
        else:
            self.strategy_manager.set_mode(AutoManualMode.MANUAL)
            self.status.set_status("手动模式")

    def _on_manual_value_changed(self, value: float):
        self.strategy_manager.manual_output = value

    def _on_strategy_changed(self, strategy):
        self.strategy_manager.set_strategy(strategy)
        self.status.set_status(f"策略: {strategy.value}")

    def _on_pid_params_changed(self, controller_type: str, kp: float, ti: float, td: float):
        self.strategy_manager.update_pid_params(kp, ti, td, controller_type)

    def _on_model_params_changed(self, t1: float, t2: float, gain: float):
        self.plant.update_params(t1, t2, gain)

    def _on_disturbance_trigger(self, amplitude: float, duration: float):
        self.disturbance_gen.set_params(amplitude, duration)
        self.disturbance_gen.trigger()
        self.status.set_status(f"干扰已施加: 振幅={amplitude}, 持续={duration}s")

    def _on_logout(self):
        reply = QMessageBox.question(
            self, "确认", "确定要退出登录吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.current_user.logout()
            self.logout_requested.emit()
            self.close()

    def _on_history(self):
        win = HistoryWindow(self)
        win.exec()

    def _on_change_password(self):
        dlg = ChangePasswordDialog(parent=self)
        dlg.exec()

    def _on_manage_users(self):
        win = UserManagerWindow(self)
        win.exec()

    def _on_about(self):
        QMessageBox.about(
            self, "关于",
            f"<h2>{AppConfig.APP_NAME}</h2>"
            f"<p>版本: {AppConfig.APP_VERSION}</p>"
            f"<p>PID温度控制仿真教学软件</p>"
            f"<p>支持5种控制策略、实时波形显示、历史数据记录</p>"
        )

    def _update_ui_by_role(self):
        user = self.current_user
        self.manage_users_act.setEnabled(user.has_permission("manage_users"))
        self.status.set_user(user.username, "管理员" if user.is_admin else "普通用户")

    def _update_status(self):
        from src.utils.time_format import get_current_time_str
        self.status.set_time(get_current_time_str())

    def closeEvent(self, event):
        if self.is_running:
            self.data_logger.stop()
        event.accept()
