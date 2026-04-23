"""Excel导出功能"""

import os
from datetime import datetime
from typing import List, Dict, Any

try:
    import openpyxl
    from openpyxl.styles import Font, Alignment, PatternFill
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

from src.exception import show_error_dialog, show_info_dialog, log_exception


def export_to_excel(data: List[Dict[str, Any]], filepath: str) -> bool:
    """导出数据到Excel文件"""
    if not HAS_OPENPYXL:
        show_error_dialog("导出Excel失败：未安装openpyxl库\n请运行: pip install openpyxl")
        return False

    if not data:
        show_error_dialog("没有数据可导出")
        return False

    try:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "仿真数据"

        # 标题行
        headers = ["时间(s)", "设定值SV", "过程值PV", "控制量u", "干扰", "误差"]
        ws.append(headers)

        # 标题样式
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        # 数据行
        for row in data:
            ws.append([
                row.get("time", 0),
                row.get("sv", 0),
                row.get("pv", 0),
                row.get("u", 0),
                row.get("disturbance", 0),
                row.get("error", 0),
            ])

        # 调整列宽
        column_widths = [12, 12, 12, 12, 12, 12]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = width

        # 保存
        wb.save(filepath)
        show_info_dialog(f"数据已导出到:\n{filepath}")
        return True

    except Exception as e:
        log_exception(type(e), e, e.__traceback__)
        show_error_dialog(f"导出Excel失败: {e}")
        return False
