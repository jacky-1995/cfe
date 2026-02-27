新增 `用户数据` 页面：详细步骤与示例（针对 MonitorBus 项目）

目标：在 `MonitorBus` 中添加一个新的 Tab 页面，用于显示用户列表（表格 + 刷新）。示例会包含 UI 文件、生成的 UI Python 模块、控制器、以及在主窗口注册该 Tab 的修改。

1. 在 Qt Designer 中创建 UI（示例已生成）
- 文件位置：`view/userdataview.ui`
- 顶层 Widget: QWidget，objectName 可为 `UserDataView`
- 包含控件：`QTableWidget` (objectName=`tableUsers`) 与 `QPushButton` (objectName=`btnRefresh`)

2. 生成 Python UI 模块（可选，示例已包含）
- 命令（若你重新修改 `.ui` 后需要生成）：
```powershell
pyside6-uic view/userdataview.ui -o view/userdataview_ui.py
```

3. 控制器实现（示例文件为 `controller/userdataviewctl.py`）
- 主要类：`UserDataView(QWidget, Ui_UserDataView)`
- 关键步骤：在构造中调用 `self.setupUi(self)`，通过 `self._processor` 获取数据源（若有），实现 `refresh()` 刷新表格。
- 单独调试：可直接运行该文件（包含 `if __name__ == '__main__'` 的示例）。

4. 在主窗口注册 Tab
- 修改文件：`controller/mainwindowctl.py`
- 在 `_setup_body()` 中增加 `self._setup_user_tab()` 调用；并新增 `_setup_user_tab()` 方法来实例化 `UserDataView` 并 `addTab()`。
- 说明：示例中采用局部 import (`from controller.userdataviewctl import UserDataView`)，以避免模块导入环形依赖。

5. 运行与验证
- 先在虚拟环境中安装依赖：
```powershell
pip install PySide6 qtawesome
```
- 运行主程序：
```powershell
cd D:\jacky\CFE\MonitorBus
python main.py
```
- 也可单独调试新窗体：
```powershell
python controller\userdataviewctl.py
```

6. 把数据逻辑放在 `processor` 层（推荐）
- 若你希望使用项目现有的数据接口，请在 `processor` 中添加或使用 `get_user_list()` 风格的函数，然后在 `UserDataView.refresh()` 中调用 `self._processor.get_user_list()`。

7. 常见问题排查
- ImportError：确认文件路径与模块名，检查 `view/userdataview_ui.py` 是否存在。
- AttributeError（找不到控件）：确认 Qt Designer 中控件 `objectName` 与代码一致。
- 界面未显示：确认 `self.treeWidget.addTab(...)` 在 `setupUi()` 之后调用。

文件清单（示例已添加到仓库）：
- `view/userdataview.ui`
- `view/userdataview_ui.py`
- `controller/userdataviewctl.py`
- `controller/mainwindowctl.py`（已添加 `_setup_user_tab` 并在 `_setup_body()` 调用）

如需我把 `UserDataView` 的表格绑定到项目中某个具体的用户数据来源（例如数据库/配置/远程接口），请告诉我数据来源详情，我可以把 `refresh()` 实现为具体的调用并演示一次完整的运行验证。