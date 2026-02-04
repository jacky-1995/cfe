import os
import sys
from pathlib import Path  # 更简洁的路径处理，替代os.path
import traceback  # 打印详细异常信息

# -------------------------- 提取常量，集中管理 --------------------------
# 项目根目录（当前脚本的上级上级目录），pathlib写法更直观
PROJ_ROOT = Path(__file__).parent.parent
# 配置文件路径
CONF_FILE = PROJ_ROOT / "handler" / "confighandler.py"
# 图标文件路径（自动适配系统分隔符）
ICON_FILE = PROJ_ROOT / "resource" / "icon.ico"
# 项目版本号与EXE名称
VERSION = "1.1.4"
EXE_NAME = f"MonitorBus-{VERSION}"
# 主程序文件
MAIN_FILE =  PROJ_ROOT / "main.py"

# -------------------------- 初始化模块搜索路径 --------------------------
sys.path.append(str(PROJ_ROOT))  # pathlib对象转字符串，添加到sys.path
try:
    from tool.conf import Conf
    from handler import timehandler
except ImportError as e:
    print(f"【错误】导入自定义模块失败，请检查模块路径是否正确：{e}")
    sys.exit(1)  # 非0退出，标识执行失败

def main():
    try:
        # 1. 动态获取构建时间
        build_time = timehandler.get_yyyy_mm_dd_hh_mm_ss()
        print(f'Set build time to {build_time} ...')

        # 2. 写入配置文件，捕获配置操作异常
        if not os.path.exists(CONF_FILE):
            raise FileNotFoundError(f"配置文件不存在：{CONF_FILE}")
        conf = Conf(str(CONF_FILE), split='=')  # pathlib转字符串传入Conf类
        conf.set('SW_BUILT_TIME', repr(build_time))
        conf.save()
        print("【成功】构建时间已写入配置文件")

        # 3. 检查图标文件是否存在
        if not os.path.exists(ICON_FILE):
            raise FileNotFoundError(f"EXE图标文件缺失：{ICON_FILE}")

        # 4. 构造pyinstaller打包命令（路径转字符串，适配系统）
        pack_cmd = (
            f"pyinstaller -w -i {str(ICON_FILE)} -F {MAIN_FILE} -n {EXE_NAME}"
        )
        print(f"Begin to build exe... 命令：{pack_cmd}")

        # 5. 执行打包，检查返回值
        ret_code = os.system(pack_cmd)
        if ret_code == 0:
            print(f"【成功】EXE打包完成！文件位置：{PROJ_ROOT / 'dist' / f'{EXE_NAME}.exe'}")
        else:
            raise RuntimeError(f"【失败】EXE打包失败，系统命令返回码：{ret_code}")

    except Exception as e:
        # 捕获所有异常，打印详细信息（方便排查）
        print(f"\n【脚本执行失败】错误原因：{e}")
        print("详细异常堆栈：")
        traceback.print_exc()
        sys.exit(1)  # 非0退出，标识脚本执行失败

if __name__ == "__main__":
    main()