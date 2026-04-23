"""数据记录器 - 历史数据存储与查询"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from src.config import Paths
from src.exception import log_exception


class DataLogger:
    """仿真数据记录器"""

    def __init__(self, max_points: int = 10000):
        self.max_points = max_points
        self._data: List[Dict[str, Any]] = []
        self._start_time = None
        self._is_recording = False

    def start(self):
        """开始记录"""
        self._data.clear()
        self._start_time = datetime.now()
        self._is_recording = True

    def stop(self):
        """停止记录并保存"""
        self._is_recording = False
        if self._data:
            self._save_to_file()

    def log(self, time_val: float, sv: float, pv: float, u: float,
            disturbance: float = 0.0, error: float = 0.0):
        """记录单点数据"""
        if not self._is_recording:
            return

        self._data.append({
            "time": round(time_val, 3),
            "sv": round(sv, 4),
            "pv": round(pv, 4),
            "u": round(u, 4),
            "disturbance": round(disturbance, 4),
            "error": round(error, 4),
        })

        # 限制内存中数据点数
        if len(self._data) > self.max_points:
            self._data = self._data[-self.max_points:]

    def _save_to_file(self):
        """保存到文件"""
        try:
            Paths.ensure_directories()
            timestamp = self._start_time.strftime("%Y%m%d_%H%M%S")
            filename = f"simulation_{timestamp}.json"
            filepath = os.path.join(Paths.HISTORY_DIR, filename)

            record = {
                "start_time": self._start_time.strftime("%Y-%m-%d %H:%M:%S"),
                "data_count": len(self._data),
                "data": self._data,
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(record, f, ensure_ascii=False, indent=2)

        except Exception as e:
            log_exception(type(e), e, e.__traceback__)

    def get_history_files(self) -> List[str]:
        """获取所有历史记录文件列表"""
        try:
            Paths.ensure_directories()
            files = []
            for f in os.listdir(Paths.HISTORY_DIR):
                if f.endswith('.json') and f.startswith('simulation_'):
                    files.append(f)
            return sorted(files, reverse=True)
        except Exception:
            return []

    def load_history(self, filename: str) -> Optional[Dict[str, Any]]:
        """加载历史记录"""
        try:
            filepath = os.path.join(Paths.HISTORY_DIR, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log_exception(type(e), e, e.__traceback__)
            return None

    def clear_history(self):
        """清空所有历史记录"""
        try:
            Paths.ensure_directories()
            for f in os.listdir(Paths.HISTORY_DIR):
                if f.endswith('.json') and f.startswith('simulation_'):
                    os.remove(os.path.join(Paths.HISTORY_DIR, f))
        except Exception as e:
            log_exception(type(e), e, e.__traceback__)

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    @property
    def data(self) -> List[Dict[str, Any]]:
        return self._data.copy()
