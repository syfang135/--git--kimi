"""一键打包脚本 - PyInstaller"""

import os
import sys
import shutil
import subprocess


def clean_build():
    """清理构建目录"""
    dirs_to_remove = ['build', 'dist']
    for d in dirs_to_remove:
        if os.path.exists(d):
            shutil.rmtree(d)
            print(f"已删除: {d}")


def build():
    """执行打包"""
    clean_build()

    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--name=PID温度控制仿真系统',
        '--onefile',
        '--windowed',
        '--clean',
        '--noconfirm',
        '--add-data=src;src',
        '--add-data=assets;assets',
        'src/main.py',
    ]

    print("开始打包...")
    print(f"命令: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)

    if result.returncode == 0:
        print("\n打包成功!")
        print("输出目录: dist/")
    else:
        print("\n打包失败!")
        sys.exit(1)


if __name__ == "__main__":
    build()
