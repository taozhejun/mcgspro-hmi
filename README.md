# McgsPro HMI 画面生成工具

用 JSON 描述窗口、控件和变量，在 Windows 上生成可用 McgsPro 打开的触摸屏工程（`.MCP`）。同一份描述可以重复构建，适合批量制作相似画面，也方便在版本管理中核对文字、布局和变量绑定的改动。

本仓库提供 R6.9 使用指南和一个可直接阅读的[单页工程描述](examples/speed.json)。下文的命令适用于已安装 R6.9 工具的计算机。当前仓库未提供运行包。

## 从一个速度显示画面开始

示例采用 TPC7072 机型，画布为 800 × 480。启动后进入“首页”，左侧显示“速度”标签，右侧数值框读取同名浮点变量。示例使用本机变量，无需连接 PLC。

| 描述项 | 示例中的作用 | 常见改法 |
| --- | --- | --- |
| `model` | 指定目标机型 TPC7072 | 换成工具支持的目标型号 |
| `out` | 将结果写入描述文件旁的 `out/我的工程.MCP` | 为不同版本指定不同的输出文件名 |
| `windows[].window.name` | 将窗口命名为“首页” | 按工序或设备名称组织画面 |
| `variables` | 声明浮点数“速度” | 新增本机变量，或为现场工程配置 PLC 地址 |
| `objects` | 放置标签和数值显示控件 | 用 `text` 修改标签，用 `var` 绑定数值来源 |
| `rect` | 指定控件的左边距、上边距、宽度和高度 | 调整四个像素值以移动或缩放控件 |

想让“速度”显示两位小数，可以在 `type` 为 `display` 的对象中加入 `"decimals": 2`。修改输出文件名后重新生成，即可保留前后两个版本进行对照。

## 环境与首次生成

准备 Windows、Python、Pillow 和 32 位 Microsoft Jet。打开工程和运行组态检查还需要安装 McgsPro。HTML 原型转换另需 Chrome 或 Edge。

在包含 `mcgs_project.py` 的工具目录打开 PowerShell。将第一行换成下载的示例文件的完整路径。

```powershell
$spec = (Resolve-Path 'C:\HMI\examples\speed.json').Path
python -X utf8 mcgs_doctor.py
python -X utf8 mcgs_check.py spec $spec --json
python -X utf8 mcgs_project.py $spec --json
$project = Join-Path (Split-Path $spec) 'out\我的工程.MCP'
python -X utf8 mcgs_check.py audit $project --json
```

先查看环境检查结果，补齐缺少的依赖。规格检查通过后再生成工程。成功时生成命令返回 `ok: true` 和输出路径。回读结果中的 `summary.startup` 应为“首页”，`summary.windows` 应为 1。此示例已用 R6.9 完成规格检查、生成和回读，两项检查均为 0 错误、0 警告。

## 其他工作流程

- **从 HTML 原型生成**。给原型中的控件添加 `data-mcgs` 标注，或用项目自己的映射文件指定绑定。运行 `python -X utf8 mcgs_html2spec.py --help` 查看输入、输出和构建选项。原型提供外观和布局，变量及按钮动作仍需指定。
- **编辑已有工程**。运行 `python -X utf8 mcgs_export.py 原工程.MCP 编辑目录`。在导出的窗口 JSON 中修改文字或布局，保留控件的 `_id` 和配套的 `.orig.json`，再检查并构建 `编辑目录/proj_edit.json`。输出使用新的工程文件名。
- **核对 PLC 点表**。对已配好设备的工程运行 `python -X utf8 mcgs_device.py inspect 工程.MCP --csv 点表.csv`，将导出结果与现场点表核对。速度示例仅演示本机数值显示。
- **在 McgsPro 中验收**。在已安装组态软件并具备所需权限的终端运行 `python -X utf8 mcgs_check.py official 工程.MCP --json`。需要核对触摸反馈、数值刷新或跳页时，再进入模拟器逐项操作。上述示例的验证范围为规格检查、文件生成和回读。

## 常见问题

**找不到 Python 脚本怎么办？** 本页命令以 R6.9 工具目录为工作目录。示例 JSON 可以放在其他目录，通过完整路径传入即可。

**输出文件已经存在怎么办？** 修改 JSON 中的 `out` 即可另存。确认需要替换已有结果时，可在工程描述顶层显式设置 `"overwrite": true`。

**McgsPro 装在自定义路径怎么办？** 在当前 PowerShell 会话中将 `$env:MCGSPRO_ROOT` 设为实际安装目录，再运行环境检查。
