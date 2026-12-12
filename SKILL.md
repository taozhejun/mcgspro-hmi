---
name: mcgspro-hmi
description: 在 Windows 上生成、检查和编辑 McgsPro 触摸屏工程，将带标注的 HTML 原型转换为工程描述，并导出 PLC 点表。
---

## 必读速查文档（先读再写 JSON / HTML，禁止盲猜字段）

- **[工程描述 JSON 速查手册](references/spec-format.md)**：顶层结构、全局变量、常用控件必填/可选字段（`label`、`roundrect`、`line`、`display`、`edit`、`button`、`mulbtn`、`slider`、`trend`、`bitmap`、`alarm_bar`/`alarm_table`）、时钟实现方案、最小可运行多窗口示例。
- **[HTML 原型 `data-mcgs` 标注速查](references/proto-annotations.md)**：`data-mcgs` 标注规则、防呆提醒说明与完整 HTML 片段示例。
- 命令与环境说明见 [README.md](README.md)。

## 工作流与防呆要求

在本文件所在目录通过 `mcgs.cmd` 调用工具。先运行 `.\mcgs.cmd doctor` 检查依赖，在用户工作目录中保存工程描述和输出文件，传给命令的文件与输出目录使用完整路径。

1. **新建工程**：优先在工程顶层 `variables` 统一声明跨窗口共享变量，严格按 `references/spec-format.md` 编写控件（`mulbtn` 必须配置 `op`/`num_op`/`set_const`/`set_var` 之一，按钮 `script` 写入的变量须与显示控件一致，时钟用 `SysTime = $TIME` + `edit` 或静态 `label`）。依次执行 `check spec` → `project` → `check audit`。
2. **HTML 原型转换**：按 `references/proto-annotations.md` 标注 `data-mcgs`，不要在同一元素重复写 `data-mcgs*`，不要漏标可见文字（如顶栏时间）。执行 `html2spec <原型.html> <输出目录> --build`，并核对输出中的提醒清单。
3. **修改现有工程**：先执行 `export`，保留导出的 `_id` 与 `.orig.json` 存档，修改后用 `proj_edit.json` 生成独立输出；批量锁参数权限、改输入上下限或与博途 `DB.xml`/`.scl` 三方对账用 `field_ops`（`protect-params`、`set-limit`、`audit-s7-db`）。
4. **验收分层**：按用户要求调用 `check official` 或 `--sim`，并明确区分静态检查、原厂检查、模拟运行与现场通信的验证边界。
