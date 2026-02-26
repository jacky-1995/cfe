import sys
import os
# 获取当前脚本所在目录
current_dir=os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录（MonitorBusDemo）
project_root=os.path.dirname(current_dir)
# 将项目根目录加入Python搜索路径
sys.path.append(project_root)