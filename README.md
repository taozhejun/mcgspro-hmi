# McgsPro HMI 工具包

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

在 Windows 上根据 JSON 工程描述或带标注的 HTML 原型生成 McgsPro 触摸屏工程（`.MCP`）。画面中的窗口、变量、按钮、数值显示和报警控件可在 McgsPro 组态环境中继续编辑。已有工程也可以按窗口导出，修改后生成新的工程文件。

> **必读字段与标注速查文档（请直接照抄，无需猜测字段）**：
> - **[工程描述 JSON 速查手册](references/spec-format.md)**：全部常用控件字段（`label`、`roundrect`、`line`、`display`、`edit`、`button`、`mulbtn`、`slider`、`trend`、`bitmap`、`alarm_bar`/`alarm_table`）、时钟实现方案与最小可运行多窗口 JSON 示例。
> - **[HTML 原型 `data-mcgs` 标注速查](references/proto-annotations.md)**：`data-mcgs` 标注规则、高频避坑清单与完整 HTML 标注片段示例。

**[前往 Releases 下载 Windows 工具包](https://github.com/taozhejun/mcgspro-hmi/releases)**。在 **v1.0.4** 的 **Assets** 中选择 `mcgspro-hmi-v1.0.4-windows.zip`，完整解压后使用。

## 画面与工程功能

| 功能 | 可以完成的工作 |
| --- | --- |
| 工程生成 | 从空白模板或已有基础工程构建，指定触摸屏型号、分辨率、启动窗口和输出路径。多个窗口可以写在同一份描述里，也可以拆成独立文件维护。 |
| 画面布局 | 在画布上放置文字、线条、矩形、圆角矩形、指示灯和图片。分别设置控件的位置、尺寸、颜色、字体与对齐方式。 |
| 操作与反馈 | 配置跳页、变量写入、按下与释放动作，以及操作确认和权限要求。用状态图、可见条件和变量回显表达按钮状态与设备状态。 |
| 数据显示与输入 | 将显示框、输入框、组合框和滑动输入器绑定到变量。数值框支持小数位数和对齐方式，滑动输入器支持轨道、滑块与刻度外观。 |
| 趋势、报警与报表 | 配置实时趋势的时间跨度、纵轴范围、网格和曲线颜色。用报警条显示当前消息，用报警表设置列宽、行高和字体。历史报表支持按值组合 And / Or 筛选条件。 |
| 变量与 PLC 点表 | 声明本机变量，配置设备与通信变量，绑定受支持的 PLC 地址。可检查西门子 S7-1200 通道映射，并将工程点表导出为 CSV 供现场核对。 |
| HTML 原型转换 | 从带 `data-mcgs` 标注的页面读取布局、文字和状态样式，转换为工程描述。可通过 `--setup` 指定项目自己的绑定脚本，通过 `--build` 连续执行转换、检查和生成。 |
| 已有工程修改 | 导出全部或指定的用户窗口，调整布局、属性或绑定，再以原工程为基础构建新文件。导出目录中的控件标识和配套存档用于保留已有对象。 |
| 工程检查与验收 | 构建前检查规格、变量和控件配置，生成后回读窗口、启动页和变量。安装 McgsPro 后可调用原厂组态检查或启动本机模拟器。视觉比对可根据截图清单输出差异报告。 |

## 安装与环境

1. 准备 64 位 Windows 和 **CPython 3.14.x**。公开包内的运行模块按 Python 3.14 构建。`mcgs.cmd` 优先使用环境变量 `MCGS_PYTHON` 指定的解释器，否则依次探测 PATH 中的 python.exe 和 Windows 启动器 `py -3.14`。实际路径和版本写入标准错误，JSON 仍可单独重定向。
2. 若缺少兼容版本，可运行 `winget install -e --id Python.Python.3.14`。自定义安装可用 PowerShell 指定路径，例如 `$env:MCGS_PYTHON = 'D:\Python 314\python.exe'`，再用 `& $env:MCGS_PYTHON -m pip install Pillow` 安装依赖。工程读写还需要 Windows 的 32 位 PowerShell 与 Microsoft Jet 4.0。
3. 完整解压工具包，进入含有 `mcgs.cmd` 的目录，在 PowerShell 运行 `.\mcgs.cmd doctor`。自检会检查依赖、模板、组态环境，并在临时目录试生成工程。
4. HTML 页面采集需要本机 Chrome 或 Edge。原厂检查、下载和模拟运行需要安装 McgsPro。工具开发验证版本为 **3.3.6.6354 SP1.3**。自定义安装路径可通过环境变量 `MCGSPRO_ROOT` 指定。

## 命令参考

在工具目录运行 `.\mcgs.cmd --help` 查看入口。下表中尖括号表示需要替换的文件或目录，含空格的路径请加双引号。

| 命令 | 输入及结果 |
| --- | --- |
| `doctor` | 检查本机环境，报告通过项、提醒与修复提示。 |
| `check spec <工程描述.json> --json` | 检查工程描述并试生成，返回错误数、警告数和定位信息。 |
| `project <工程描述.json> --json` | 在临时副本上构建，校验后写入描述中指定的 `out` 路径，返回生成结果。 |
| `check audit <工程.MCP> --json` | 回读生成文件，核对工程中的变量、窗口与引用，报告启动页和检查结果。 |
| `html2spec <原型.html> <输出目录>` | 提取页面并生成工程描述，可追加 `--setup <映射.js>` 和 `--build`。 |
| `export <工程.MCP> <输出目录> [窗口名 ...]` | 导出窗口描述与 `proj_edit.json`，省略窗口名时导出全部用户窗口。 |
| `device inspect <工程.MCP> --csv <点表.csv>` | 查看设备配置与通道绑定，并保存点表。 |
| `check official <工程.MCP> --json` | 通过本机 McgsPro 执行原厂组态检查，返回错误和警告。 |
| `download <工程.MCP>` | 在管理员 PowerShell 中将已交付的工程副本下载到本机模拟器并启动。 |
| `project <工程描述.json> --sim` | 生成工程，下载到本机模拟器并启动运行。请在具备管理员权限的终端执行。 |
| `visual_gate <截图清单.json> <报告.json>` | 对照原型截图与运行截图，根据清单中的区域和阈值计算差异。 |

## 工程描述与文件管理

工程 JSON 用 `base` 指定基础工程，取值 `blank` 时使用随包模板。新建工程可通过 `model` 或 `resolution` 指定目标画布。`windows` 包含窗口描述或其文件路径，`startup` 指定启动窗口，`out` 指定生成文件的位置。

每个窗口用 `window.name` 命名，以 `variables` 声明变量，以 `objects` 列出控件。控件通过 `type` 选择类型，`rect` 的四个值依次为左边距、上边距、宽度和高度，单位为像素。可显示变量的控件用 `var` 指定绑定，固定标签用 `text` 指定文字。

修改已有工程时，保留导出目录里的 `_id` 和 `.orig.json` 文件，修改窗口描述后对 `proj_edit.json` 执行规格检查与构建。输入和输出应使用不同路径。输出文件已存在时，换一个 `out` 文件名即可保留两个版本，确认覆盖时可显式设置 `overwrite` 为 `true`。

建议按“规格检查 → 生成 → 工程回读 → 原厂检查”的顺序核对结果。按钮按下反馈、报警滚动和数值刷新等运行表现，可在模拟器中逐项核对。现场通信还需在目标设备上验证。

## 许可证

本仓库及 v1.0.4 工具包中由 taozhejun 持有版权的代码采用 [MIT 许可证](LICENSE)。允许商用、修改和再分发。分发软件副本或实质性部分时，请保留版权声明和许可声明。第三方组件及原厂软件遵循各自的许可条款。

Windows 工具包中的核心 Python 模块以编译后的字节码分发，仓库未包含这些模块的完整源码。
