## 环境搭建

- 开发环境使用vscode
- 安装依赖包：`pip install -r request.txt`
- 安装PYQT Integration插件
- 配置PYQT插件，填写各种工具路径，例如D:\Program Files\Python310\Scripts\pyside6-uic

## 打包

- `python -m tool.package`

## 国际化

- pyside6-lupdate可以作用于xxx.ui文件，也可以作用于编译生成的py文件，但作用于py文件时无法处理u修饰的字符串
- 命令举例：`pyside6-lupdate mainwindow.ui maingui.py -ts zh_CN.ts`
- lupdate的工作机制是更新，无需担心丢失已经存在的翻译
- 使用 `pyside6-linguist zh_CN.ts`打开ts文件，填写翻译，并发布，生成zh_CN.qm文件
- 报错lupdate: File ... won't be updated: it contains translation but the target language is not recognized，需要在ts文件中增加`<TS version="2.1" language="zh_CN">`
- qt的国际化需要设置context（上下文）参数，对于不确定在哪个类中显示的字符串，可以将上下文设置为objcet

## 运行inverter模拟器

- `python -m tool.emulator`

## 其他注意事项

- 以模块方式运行：e.g.:`python -m controller.ctlmainwindow`,注意"."
- python文件换行符使用\n就可以了，会根据系统自动适配。如果在windows中使用os.linesep反而会多出一个\r

## 对程序设计的一些思考

- handler用来处理通讯，例如串口通讯，USB通讯，以太网通讯等。一个handler应该包含一些特定的方法，例如exec，open，close等，一个设备可能有多个handler
- protocol用来实现通讯协议，一个设备可能有多个协议，例如串口协议，SNMP协议等
- processor用来调用handler处理protocol，获取数据，执行命令
- controller是mvc中的c，v为pyside6窗口对象， m就是processor,使用了观察者模式

## 避坑指南

- mac版本的pyside6-linguist不可用，可以安装qtcreator，用他的Linguist工具代替

## 使用过的快捷键

- ABCDEFGHIJLMNOPRST
