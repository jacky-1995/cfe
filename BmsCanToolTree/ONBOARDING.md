# MonitorBus 项目上手与页面开发说明（入门手册）

说明：本文件为快速上手与如何新增页面（窗口/标签页）的操作文档，适用于在本地对 `CFE/MonitorBus` 项目进行迭代开发和维护。

**一、项目概览**
- 技术栈：Python + PySide6 (Qt) + qtawesome 等。
- 启动入口：`main.py`（位于 `CFE/MonitorBus/main.py`），它会初始化配置并调用 `controller.globalcontroller.run()` 启动 Qt 应用。

**二、主要目录结构与职责**
- `controller/`：MVC 中的控制器，负责创建窗口、对话框、Tab 管理与交互逻辑（例如 `mainwindowctl.py`）。
- `view/`：Qt Designer 的 `.ui` 文件与生成的 UI Python 模块（例如 `admindialog.ui`、`admindialog_ui.py`、`Ui_mainwindow.py`）。
- `bean/`：自定义小组件与复用控件（如 `itemwidget.py`）。
- `handler/`：配置与持久化、资源处理（如 `confighandler.py`、`jsonhandler.py`）。
- `processor/`：数据处理与业务逻辑工厂。
- `protocol/`、`pattern/`、`util/`：协议、设计模式与工具函数。

**三、运行环境与依赖**
推荐 Python 版本：3.8+/3.9+/3.10+。
常用依赖（可能需根据项目进一步补充）：
- PySide6
- qtawesome
- pyserial（如串口功能需要）

建议安装命令：
```powershell
pip install PySide6 qtawesome pyserial
```

如果仓库中存在 `requirements.txt` 或 `Pipfile`，请优先使用。

**四、如何启动项目（本地运行）**
1. 打开 PowerShell，切换到项目目录：
```powershell
cd D:\jacky\CFE\MonitorBus
```
2. 启动应用：
```powershell
python main.py
```
3. 如果需要调试，可在 IDE 中打开 `controller/mainwindowctl.py` 并设置断点，或直接在 `main.py` 前加临时调试代码。

**五、界面与 UI 开发流程（新增页面/窗口/标签页）**
下面以 "新增一个标签页" 为例，说明典型步骤：

步骤 A（使用 Qt Designer 新建 UI）
- 在 `view/` 下新建一个 UI 文件，比如 `mywidget.ui`，使用 Qt Designer 设计控件与布局，设置顶层 QWidget 的 `objectName`（例如 `tabMyWidget`）。

步骤 B（生成或加载 Python UI 模块）
- 方式 1：生成 Python 模块（推荐，性能好、类型明确）
  ```powershell
  pyside6-uic view/mywidget.ui -o view/mywidget_ui.py
  ```
  生成后会在 `view/` 下得到 `mywidget_ui.py` 或者命名风格类似的模块，项目中已有多种命名格式（`*_ui.py` 或 `Ui_*.py`），请与现有风格保持一致。

- 方式 2：运行时加载 `.ui`（不生成文件） — 如果你偏好，可使用 `PySide6.QtUiTools.QUiLoader` 或 `pyside6uic` 动态加载，但当前工程多数为静态生成模块，建议使用生成方式。

步骤 C（实现控制器类）
- 在 `controller/` 目录下新增一个控制器文件，比如 `mywidgetctl.py`：
  - 导入生成的 UI 类，例如 `from view.mywidget_ui import Ui_MyWidget`（根据生成模块实际命名调整）。
  - 创建一个 QWidget 子类并初始化 UI：
    ```python
    class MyWidget(QWidget, Ui_MyWidget):
        def __init__(self, processor, parent=None):
            super().__init__(parent)
            self.setupUi(self)
            self._processor = processor
            # 绑定信号/槽与初始化
    ```
  - 将所有与业务逻辑交互的代码写在该控制器中（尽量把 UI 与逻辑分离）。

步骤 D（在主窗口添加该页面）
- 打开 `controller/mainwindowctl.py`，找到适合的位置（例如 `_setup_bms_tab`、`_setup_home_tab` 或某个菜单动作的处理函数）。
- 导入新建的控制器：`from controller import mywidgetctl`
- 在合适的位置实例化并加入 Tab：
  ```python
  widget = mywidgetctl.MyWidget(self._processor)
  self.treeWidget.addTab(widget, "MyPageTitle")
  ```
- 若需在程序启动时根据配置显示/隐藏，参考已有的 `_setup_bms_tab()`、`_setup_meter_tab()` 等函数的实现风格。

步骤 E（国际化与资源）
- 若需要添加多语言文案，请把字符串放入 `trans` 模块约定的翻译流程（见 `util/trans.py`），并更新 `.ts` 文件后生成 `.qm`。
- 若需添加图标或字体资源，更新 `app.qrc` 并使用 `pyside6-rcc` 生成资源模块（项目中已有 `app.qrc` / `icon_rc.py` 等示例）。

示例：完整的新增 Tab 流程（命令行）
```powershell
# 1. 使用 Qt Designer 保存 view/mywidget.ui
# 2. 生成 Python UI
pyside6-uic view/mywidget.ui -o view/mywidget_ui.py
# 3. 新建控制器文件 controller/mywidgetctl.py（参照其他 ctl 文件）
# 4. 修改 controller/mainwindowctl.py 导入与 addTab
# 5. 运行并验证
python main.py
```

**六、快速定位已有页面示例**
- 对话框（模态/非模态）：`controller/admindialogctl.py` 对应 `view/admindialog.ui` → `view/admindialog_ui.py`。
- 主窗口：`controller/mainwindowctl.py` 对应 `view/mainwindow.ui` → `view/Ui_mainwindow.py`。
- 复用控件：`bean/` 下通常为可复用 Widget（如 `itemwidget.py`）。

**七、调试与常见问题**
- 若启动报缺少模块（ImportError），记录报错模块名并使用 `pip install <模块>` 安装。
- UI 更改后若未生效，请确认使用的是生成的 `_ui.py` 文件而非旧文件；或在运行时清理 `.pyc` 并重启。
- 若要在运行时快速查看某个窗口：在对应 `controller/*ctl.py` 文件末尾通常会有 `if __name__ == '__main__':` 的调试示例，可直接运行该文件进行单窗体调试。

**八、下一步建议**
- 本地先搭建虚拟环境并安装 `PySide6` 与 `qtawesome`，确认 `python main.py` 能正常启动主界面。
- 根据你计划改的第一个功能，选择一个小需求作为练手（例如：新增一个简单设置页或修改菜单项文本），按上面的流程实现并验证。

---
文档已根据当前源码结构编写。如需我把示例控制器代码或为你自动生成一个示例 `view/mywidget.ui` + `controller/mywidgetctl.py` 并集成到 `mainwindowctl.py` 中，请告诉我想要的页面字段与呈现方式，我可以直接为你创建并演示一次完整的新增页面流程。