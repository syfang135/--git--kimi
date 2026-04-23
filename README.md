# PID温度控制仿真系统

## 简介

基于PyQt6和pyqtgraph开发的温度控制仿真教学软件，支持5种控制策略的实时仿真与波形显示。

## 功能特性

- **5种控制策略**: 普通PID、单回路PID(抗饱和)、前馈+反馈、串级PID、串级+前馈
- **用户管理**: 管理员/普通用户双角色，支持增删改用户
- **实时仿真**: 双惯性环节被控对象，可实时调整参数
- **波形显示**: SV/PV/u/干扰/误差实时曲线
- **历史记录**: 自动保存仿真数据，支持查询和Excel导出
- **异常处理**: 完善的异常捕获，程序任何情况下不闪退

## 运行环境

- Python 3.10+
- Windows 10/11

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行程序

```bash
python src/main.py
```

## 默认账号

- 管理员: `admin` / `admin123`
- 普通用户: `user` / `user123`

## 打包发布

```bash
python build_exe.py
```

打包输出: `dist/PID温度控制仿真系统.exe`

## 项目结构

```
src/           # 源代码
├── main.py              # 程序入口
├── config.py            # 全局配置
├── exception.py         # 异常处理
├── control/             # 控制算法
├── model/               # 系统模型
├── ui/                  # 用户界面
├── user/                # 用户管理
└── utils/               # 工具类
```

## 版本信息

- 版本: v1.0.0
- 最后更新: 2024年
