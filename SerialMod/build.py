# build.py - 打包脚本
import os
import sys
import subprocess
import PyInstaller.__main__

def create_icon():
    """创建一个图标文件（如果不存在）"""
    icon_path = r"D:\jacky\CFE\SerialMod\logo.ico"
    
    # 如果已经有图标文件，直接使用
    if os.path.exists(icon_path):
        print(f"找到图标文件: {icon_path}")
        return icon_path
    
    # 如果没有图标文件，我们可以创建一个简单的，或者使用默认的
    print(f"未找到图标文件，将使用默认图标")
    return None

def build_exe():
    """构建可执行文件"""
    script_name =  r"D:\jacky\CFE\SerialMod\serialTool.py"
    read_me_file_path = r"D:\jacky\CFE\SerialMod\README.md"
    app_name = "串口通信客户端"
    
    # 获取图标文件路径
    icon_file = create_icon()
    
    # PyInstaller 参数
    pyinstaller_args = [
        script_name,
        '--name=' + app_name,
        '--windowed',  # 不显示控制台窗口
        '--onefile',   # 打包成单个文件
        '--clean',     # 清理临时文件
        '--noconfirm', # 替换输出目录无需确认
    ]
    
    # 添加图标参数
    if icon_file:
        pyinstaller_args.append(f'--icon={icon_file}')
    
    # 添加其他参数
    pyinstaller_args.extend([
        f'--add-data={read_me_file_path};.',  # 添加README文件
        '--hidden-import=PySide6.QtXml',
        '--hidden-import=PySide6.QtNetwork',
    ])
    
    print("开始打包...")
    print(f"参数: {' '.join(pyinstaller_args)}")
    
    # 运行 PyInstaller
    PyInstaller.__main__.run(pyinstaller_args)
    
    print("打包完成！")
    print(f"可执行文件位置: dist/{app_name}.exe")

def create_spec_file():
    """创建spec文件（可选，用于更高级的配置）"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['serialTool.py'],
    pathex=[],
    binaries=[],
    datas=[('README.md', '.')],
    hiddenimports=['PySide6.QtXml', 'PySide6.QtNetwork'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='串口通信客户端',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='serialTool.ico',
)
'''
    
    with open('serialTool.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    print("已创建 spec 文件: serialTool.spec")

if __name__ == "__main__":
    print("串口通信客户端 - 打包工具")
    print("=" * 50)
    # 创建spec文件
    create_spec_file()
    
    # 构建可执行文件
    build_exe()
    
    # 可选：清理临时文件
    cleanup = input("\n是否清理临时文件? (y/n): ").lower()
    if cleanup == 'y':
        import shutil
        if os.path.exists('build'):
            shutil.rmtree('build')
        print("已清理临时文件")
    
    print("\n打包完成！")
    print("可执行文件位于 dist/ 目录中")