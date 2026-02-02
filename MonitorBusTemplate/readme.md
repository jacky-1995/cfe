# MonitorBusTemplate

轻量化的 MonitorBus 框架模板，基于 MonitorBusDemo 的模块化设计（controller/handler/processor/protocol/view/resource/util）。

快速开始：

- 安装依赖（如果需要GUI）：

# MonitorBusTemplate

轻量化项目模板（来源：MonitorBusDemo）。

已完成：
- 精简的 `handler`、`protocol`、`processor`、`controller` 示例实现
- 模拟串口 `simserialhandler` 与真实串口 `serialcmdhandler`（`pyserial` 可选）
- 基本 GUI 控制器样例 `view/mainwindowctl.py`
- 简易测试 `tests/test_processor.py`
- 打包占位脚本 `tool/package.py`
- CI 工作流模板 `.github/workflows/ci.yml`

快速运行：

```powershell
python main.py
```

如果需要真实串口支持：

```powershell
pip install pyserial
# 然后在 `handler/confighandler.py` 中将 `serial.port` 设置为你的串口，例如 `COM3`
```

说明：模板已尽量去重，只保留每项功能的一份代表性实现。你可以继续从 `MonitorBusDemo` 精选模块逐步完善模板。