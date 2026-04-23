"""UI组件测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)


def test_plot_widget():
    from src.ui.plot_widget import PlotWidget
    plot = PlotWidget()
    plot.add_data(0.0, 20.0, 0.0, 0.0, 0.0)
    plot.add_data(0.05, 20.0, 1.0, 2.0, 0.0)
    print("PlotWidget test passed!")


if __name__ == "__main__":
    test_plot_widget()
    print("All UI tests passed!")
