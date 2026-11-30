# 工程描述 JSON 速查手册（spec-format）

本文档为 `mcgspro-hmi` 公开工具包的字段速查参考，所有字段均与 `mcgs.cmd check spec` / `mcgs.cmd project` 保持严格一致，可直接照抄。

---

## 1. 工程顶层结构

```json
{
  "base": "blank",
  "resolution": [1024, 600],
  "out": "pump_demo.MCP",
  "overwrite": true,
  "startup": "主控总览",
  "variables": [ ... ],
  "windows": [ ... ]
}
```

| 顶层键 | 必填 | 说明 |
| --- | --- | --- |
| `base` | 是 | `"blank"`（内置空白模板）或已有 `.MCP` 文件路径（只读副本） |
| `out` | 是 | 输出 `.MCP` 路径，不能与 `base` 相同 |
| `overwrite` | 否 | 输出文件已存在时写 `true` 才允许覆盖 |
| `startup` | 否 | 启动窗口名（空白工程默认第 1 个窗口） |
| `model` / `resolution` | 否 | 型号（如 `"TPC1071"`、`"TPC1570"`、`"TPC7072"`）或 `[宽, 高]`（默认 `[1024, 600]`） |
| `replace` | 否 | 已有同名窗口时写 `true` 原位替换 |
| `variables` | 推荐 | **工程级全局变量列表**（强烈建议所有多窗口共享变量统一写在这里，避免各窗口重复声明或 KPI/趋势分家） |
| `windows` | 是 | 窗口对象数组或窗口 JSON 文件路径数组 |
| `device` | 否 | 新建 PLC 设备：`{"name":"PLC1","driver":"s1200"|"modbus","remote_ip":"192.168.0.1","remote_port":102,"status_var":"PLC1_通讯状态"}` |
| `strategies` | 否 | 运行策略列表（`启动` / `退出` / `后台` / `循环` / `用户` / `事件` / `报警`） |
| `recipes` | 否 | 配方组定义：`[{"name":"配方1","vars":[{"name":"温度","type":"浮点数"}],"rows":[["A",80]]}]` |

### 窗口对象结构

```json
{
  "window": {
    "name": "主控总览",
    "bg": "#0D1518",
    "size": [1024, 600],
    "scripts": {
      "open": "系统时间 = $TIME",
      "loop": "系统时间 = $TIME",
      "loop_ms": 1000
    }
  },
  "variables": [],
  "objects": [ ... ]
}
```

- `window.name`（必填）：窗口名。
- `window.bg`：背景色 `#RRGGBB`。
- `window.size`：尺寸 `[宽, 高]`，建议与工程分辨率一致。
- `window.scripts`：可选 `open` / `loop` / `close`（字符串或字符串数组）与 `loop_ms`（毫秒，默认 1000）。

---

## 2. 变量定义（`variables`）

```json
[
  {"name": "PumpRun",     "type": "整数",   "init": 1},
  {"name": "PressureMPa", "type": "浮点数", "init": 0.58,
   "alarms": [{"type": "上限", "value": 0.85, "desc": "出口压力过高"}]},
  {"name": "SetpointMPa", "type": "浮点数", "init": 0.60},
  {"name": "SysTime",     "type": "字符串", "init": "00:00:00"},
  {"name": "PLC_Start",   "type": "整数",   "plc": "DB1.DBX0.0", "access": "读写"}
]
```

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 变量名，最长 32 字，**不能以数字开头**，不能含空格或运算符 |
| `type` | 推荐 | `"整数"` / `"浮点数"` / `"字符串"` / `"组对象"` |
| `init` | 否 | 初值（同名变量跨窗口声明时，类型和初值必须一致，否则 `check spec` 报错） |
| `plc` | 否 | 西门子（如 `DB1.DBD0`、`M10.0`）或 Modbus（如 `40001:f32`、`00001`）地址 |
| `access` | 否 | `"读写"`（默认）/ `"只读"` / `"只写"` |
| `alarms` | 否 | 报警配置列表，如 `{"type":"上限","value":90,"desc":"超限"}` |

> **变量共享建议**：多窗口工程把所有共享变量统一声明在顶层 `variables` 中，KPI 显示、趋势曲线、加减按钮绑定同一个变量名（如统一用 `PressureMPa` / `SetpointMPa`），不要拆成 `KPI1` 与 `Pressure` 或 `Setpoint` 与 `SetpointMPa`。

---

## 3. 通用控件属性

- `type`（必填）：控件类型。
- `rect`（必填，`line`/`flow`/`group` 除外）：`[x, y, 宽, 高]`，单位像素，左上角为 `[0, 0]`。
- 颜色：`"none"` 或 `"#RRGGBB"`（6 位十六进制）。
- 外观通用键：`name`、`fill`（填充色）、`line`（边线色）、`line_width`（线宽）、`color`（字色）、`font`（默认 `"宋体"`，常用 `"微软雅黑"`）、`size`（字号 px）、`bold`（布尔）、`italic`（布尔）。
- 附加动画：`visible`（`"表达式"` 或 `{"expr":"...","hide":true}`；**注意 `button` 与 `flow` 不支持 `visible`**）、`blink`、`fill_anim`、`line_anim`、`text_anim`、`hmove`、`vmove`、`size_anim`、`permission`。

---

## 4. 常用控件字段速查

### 4.1 `label`（标签）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` | 是 | `"label"`、`[x, y, w, h]` |
| `text` | 是 | 静态文本 |
| `color` / `fill` / `line` | 否 | 字色、底色（默认 `"none"`）、边线（默认 `"none"`） |
| `font` / `size` / `bold` | 否 | 字体、字号、粗体（透明无边单行标签宽度请预留至少 `字宽 + 12px` 防裁切） |
| `align` / `valign` | 否 | `"left"` / `"center"` / `"right"`；`"top"` / `"middle"` / `"bottom"` |

```json
{"type": "label", "rect": [20, 14, 240, 28], "text": "供水泵站监控系统",
 "font": "微软雅黑", "size": 18, "bold": true, "color": "#E6F1F5", "align": "left"}
```

### 4.2 `roundrect` / `rect`（圆角矩形 / 矩形）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` | 是 | `"roundrect"` 或 `"rect"`、`[x, y, w, h]` |
| `fill` / `line` / `line_width` | 否 | 填充色、边线色、线宽 |
| `radius` | 否 | 仅 `roundrect`：圆角半径（像素，默认 16） |

```json
{"type": "roundrect", "rect": [20, 64, 300, 140], "radius": 10,
 "fill": "#141D21", "line": "#24343B", "line_width": 1}
```

### 4.3 `line`（直线）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` | 是 | `"line"` |
| `points` | 是 | 端点列表 `[[x1, y1], [x2, y2]]` |
| `line` / `line_width` | 否 | 线条颜色、线宽 |

```json
{"type": "line", "points": [[20, 56], [1004, 56]], "line": "#24343B", "line_width": 1}
```

### 4.4 `display`（数值显示）

> 仅支持 `整数` / `浮点数` 变量（**字符串变量请用 `edit`**）。

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` / `var` | 是 | `"display"`、`[x, y, w, h]`、绑定的数值变量名 |
| `decimals` | 推荐 | 浮点数小数位数 `0–10`（建议显式指定） |
| `align` / `valign` | 否 | `"left"` / `"center"` / `"right"`；`"top"` / `"middle"` / `"bottom"` |
| `fill` / `line` / `color` / `size` / `font` / `bold` | 否 | 底色、边线、字色、字号、字体、粗体 |
| `input` | 否 | `true` 时允许点击弹数字键盘改值（仅浮点数变量） |

```json
{"type": "display", "rect": [36, 108, 140, 38], "var": "PressureMPa",
 "decimals": 2, "align": "right", "valign": "middle",
 "fill": "#141D21", "line": "none", "color": "#22C5A5", "font": "微软雅黑", "size": 24, "bold": true}
```

### 4.5 `edit`（输入框 / 字符串显示）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` / `var` | 是 | `"edit"`、`[x, y, w, h]`、变量名（支持 `整数` / `浮点数` / `字符串`） |
| `size` / `font` / `color` / `fill` / `line` | 否 | 字号及外观 |
| `enable` | 否 | 使能条件表达式（如 `"0"` 可作只读字符串显示，用于实时时钟） |

```json
{"type": "edit", "rect": [880, 12, 120, 30], "var": "SysTime", "size": 15, "enable": "0"}
```

### 4.6 `button`（标准按钮）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` | 是 | `"button"`、`[x, y, w, h]` |
| `text` | 推荐 | 按钮文案（纯色按钮必填；图片按钮可为 `""`） |
| `bg` / `color` / `line` / `size` / `font` / `bold` | 否 | 背景色、字色、边线色、字体样式 |
| `up` | 常用 | **抬起动作列表**（数组，每项为一个动作对象，见下） |
| `down` | 否 | 按下动作列表（同 `up`，不含 `按1松0`/`按0松1`/`exit`） |
| `script` / `script_down` | 常用 | 抬起 / 按下脚本（字符串或多行字符串数组） |
| `enable` | 否 | 使能控制：`"表达式"` 或 `{"expr":"...","when":"非0"|"为0","style":"变灰"|"禁用图标"|"隐藏"}`（按钮用 `enable` 隐藏，**不能写 `visible`**） |
| `confirm` / `hold` | 否 | `confirm: true`（弹窗确认）或 `hold: 2`（长按 2 秒生效） |
| `image` / `image_down` / `image_fit` | 否 | 图片按钮常态/按下图（`image_fit`: `stretch`/`contain`/`cover`/`keep`） |

**`up` 动作对象准确写法（数组元素）**：
- 跳转窗口：`{"open": "窗口名"}`
- 关闭窗口：`{"close": "self"}` 或 `{"close": "窗口名"}`
- 变量操作：`{"var": "PumpRun", "op": "置1"}` — `op` 可选：`"置1"` / `"清0"` / `"取反"` / `"按1松0"` / `"按0松1"`
- 执行策略：`{"strategy": "策略名"}`
- 打印/退出：`{"print": true}`、`{"exit": true}`（仅 `up`）

**按钮 `script` 写法注意事项**：
- 赋值：`SetpointMPa = SetpointMPa + 0.05`
- 多行条件（`IF`/`THEN`/`ELSE`/`ENDIF` 必须分行写）：
  ```json
  "script": [
    "SetpointMPa = SetpointMPa + 0.05",
    "IF SetpointMPa > 1.0 THEN",
    "  SetpointMPa = 1.0",
    "ENDIF"
  ]
  ```
- **变量联动**：脚本写入的变量应与画面上 `display`/`trend`/`mulbtn` 绑定的变量完全同名，否则 `check spec` / `check audit` 会报“只写不读孤立变量 / 疑似断联”警告。

```json
{"type": "button", "rect": [820, 540, 120, 40], "text": "历史趋势",
 "bg": "#1B2E38", "color": "#E6F1F5", "line": "#2D4754", "font": "微软雅黑", "size": 15,
 "up": [{"open": "趋势分析"}]}
```

### 4.7 `mulbtn`（动画按钮 / 多状态切换按钮）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` / `var` | 是 | `"mulbtn"`、`[x, y, w, h]`、绑定的 `整数` 或 `浮点数` 变量 |
| `states` | 是 | 2–50 个状态对象，每项支持 `text`、`bg`、`color`、`image`、`size`、`bold` |
| `points` | 否 | 与 `states` 等长的分段阈值（默认 `[0, 1, 2, ...]`） |
| **点击操作（必填其一）** | **是** | 必须显式配置以下之一，否则 `check spec` 会警告“只显示不响应点击”： |
| ├ `op` | 三选一 | 布尔操作：`"取反"` / `"置1"` / `"置0"` / `"按1松0"` / `"按0松1"` |
| ├ `set_const` | 三选一 | 设为常量（如模式键 `0`/`1`/`2`）：`"set_const": 1` |
| └ `num_op` | 三选一 | 数值操作：`{"op": "加"|"减"|"递加"|"递减"|"循环加"|"循环减", "value": 1, "min": 0, "max": 100}` |
| `set_var` | 否 | 点击时修改另一个变量（显示 `var`，点击改 `set_var`） |
| `bit` | 否 | 位操作位号 `0–31`（配整数变量与 `op`: `"取反"`/`"置1"`/`"清0"`） |
| `on_release` | 否 | `true` 表示抬起时执行 |

> 若只需要按变量切换文字/颜色而**不需要点击**，请使用 `muldis`（动画显示），不要用无动作的 `mulbtn`。

```json
{"type": "mulbtn", "rect": [36, 220, 140, 44], "var": "PumpRun", "op": "取反",
 "font": "微软雅黑", "size": 15, "bold": true,
 "states": [
   {"text": "泵已停止", "bg": "#3A2328", "color": "#F5A3AC"},
   {"text": "泵运行中", "bg": "#154D42", "color": "#62E8B4"}
 ]}
```

### 4.8 `slider`（滑动输入器）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` / `var` | 是 | `"slider"`、`[x, y, w, h]`、绑定的 `浮点数` 变量 |
| `min` / `max` | 否 | 量程上下限（默认 `0` / `100`，须 `min < max`） |
| `bg` / `line` / `thumb_color` / `track_color` / `scale_color` | 否 | 暗色/浅色主题配色 |
| `show_scale` / `show_numbers` | 否 | 是否显示刻度/数字；**开启刻度时高度建议 `≥44px`，紧凑高度（如 34px）请设 `"show_scale": false`** |

```json
{"type": "slider", "rect": [36, 290, 260, 34], "var": "SetpointMPa",
 "min": 0, "max": 1, "bg": "#141D21", "line": "none",
 "thumb_color": "#22C5A5", "track_color": "#24343B", "show_scale": false}
```

### 4.9 `trend`（实时曲线）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` | 是 | `"trend"`、`[x, y, w, h]` |
| `pens` | 是 | 1–6 条曲线：`[{"var": "浮点数变量", "color": "#22C5A5", "width": 2}]` |
| `bg` / `line` / `grid` / `minor_grid` / `axis_color` | 否 | 背景、外框、主/次网格、坐标轴色 |
| `y_min` / `y_max` / `y_decimals` | 否 | 纵轴范围与小数位（`0–6`） |
| `span_sec` / `span_min` | 否 | 横轴时间跨度（秒或分钟） |

```json
{"type": "trend", "rect": [340, 64, 660, 360],
 "bg": "#141D21", "line": "#24343B", "grid": "#24343B", "minor_grid": "#1A262B", "axis_color": "#C8DCE5",
 "y_min": 0.0, "y_max": 1.0, "y_decimals": 2, "span_sec": 60,
 "pens": [{"var": "PressureMPa", "color": "#22C5A5", "width": 2}]}
```

### 4.10 `bitmap`（位图）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `type` / `rect` / `image` | 是 | `"bitmap"`、`[x, y, w, h]`、图片相对路径（PNG/JPG/BMP/GIF/WebP） |
| `image_fit` | 否 | `"stretch"`（默认）/ `"contain"` / `"cover"` / `"keep"` |

> 仅用于独立图标、Logo 或设备示意图，禁止整屏截图铺底。流程图中的设备边框、管线、文字和动态数值分别用原生对象绘制。将多设备合成一张 PNG 再叠数值会产生覆盖告警。参见 examples/microgrid/generate.py 中的 page_overview。

### 4.11 `alarm_bar` / `alarm_table`（原生报警条 / 报警浏览表）

- **`alarm_bar`**（单行滚动报警条）：
  ```json
  {"type": "alarm_bar", "rect": [20, 548, 760, 36], "fill": "#153E70",
   "bold": true, "scroll_interval_ms": 600, "scroll_step_chars": 1}
  ```
  > `fill` 必须为不透明 `#RRGGBB`（不能为 `"none"`）；若叠放无报警提示，请把 `alarm_bar` 放底层、无报警遮罩放上层。

- **`alarm_table`**（多行报警浏览表）：
  ```json
  {"type": "alarm_table", "rect": [20, 72, 984, 440], "font": "微软雅黑", "size": 13,
   "columns": {"日期": 96, "时间": 82, "对象名": 136, "报警事件": 86, "报警值": 70, "报警描述": 480},
   "look": {"row_height": 30, "head_bg": "#1B2A32", "head_color": "#C8DCE5",
            "odd_row": "#141D21", "even_row": "#182328", "grid": "#24343B",
            "text_new": "#F87171", "text_ack": "#60A5FA"}}
  ```

### 4.12 其他支持控件速览

`lamp`（指示灯：`var`/`off`/`on`）、`muldis`（动画显示：`var`/`states`/`points`）、`fill`（液位百分比填充：`var`/`fill`/`bg`/`show_text`）、`flow`（管道流动块：`var`/`points`/`pipe_color`/`block_color`/`width`）、`gauge`（仪表盘：`var`/`min`/`max`/`warn`/`alarm`）、`combo`（组合框：`var`/`items`/`index_var`）、`report`（自由报表：`cols`/`rows`/`cells`/`merge`）、`his_table` / `his_curve` / `xy`（历史表格/曲线/XY 曲线）、`qr`、`gif`、`keybtn`、`recipe`、`group`。

---

## 5. 时钟控件支持说明（重要）

**当前工具包暂不支持独立的原生 `clock` 控件类型**（`type: "clock"` 会被 `check spec` 拦截）。请按场景采用以下推荐做法：

1. **需要实时跳动时钟（推荐）**：
   - 在顶层 `variables` 声明字符串变量：`{"name": "SysTime", "type": "字符串", "init": "00:00:00"}`。
   - 在窗口 `window.scripts` 中定时写入系统变量 `$TIME`（或 `$DATE + " " + $TIME`）：
     ```json
     "scripts": {"open": "SysTime = $TIME", "loop": "SysTime = $TIME", "loop_ms": 1000}
     ```
   - 在画面中用 `edit`（加 `"enable": "0"` 禁输入）或 `report` 单元格（`{"var": "SysTime", "format": "string"}`）显示 `SysTime`。
   - **切勿**把字符串变量绑到 `display`（McgsPro 编译报类型不匹配）。
2. **仅需静态表头时间占位 / HTML 原型标注**：
   - 在 HTML 原型中务必给时间元素加上 `data-mcgs="label"`（静态）或 `data-mcgs="edit" data-mcgs-var="SysTime" data-mcgs-enable="0"`（动态），不要漏标 `data-mcgs`，否则时钟会被跳过。

---

## 6. 最小可运行多窗口工程 JSON 示例

将下面内容保存为 `pump_minimal.json`，依次执行 `.\mcgs.cmd check spec pump_minimal.json --json`、`.\mcgs.cmd project pump_minimal.json --json`、`.\mcgs.cmd check audit pump_minimal.MCP --json` 即可 0 错 0 警通过：

```json
{
  "base": "blank",
  "resolution": [1024, 600],
  "out": "pump_minimal.MCP",
  "overwrite": true,
  "startup": "主控总览",
  "variables": [
    {"name": "PumpRun", "type": "整数", "init": 1},
    {"name": "PressureMPa", "type": "浮点数", "init": 0.58,
     "alarms": [{"type": "上限", "value": 0.85, "desc": "出口压力过高"}]},
    {"name": "SetpointMPa", "type": "浮点数", "init": 0.60},
    {"name": "SysTime", "type": "字符串", "init": "00:00:00"}
  ],
  "windows": [
    {
      "window": {
        "name": "主控总览",
        "bg": "#0D1518",
        "size": [1024, 600],
        "scripts": {"open": "SysTime = $TIME", "loop": "SysTime = $TIME", "loop_ms": 1000}
      },
      "objects": [
        {"type": "rect", "rect": [0, 0, 1024, 52], "fill": "#142026", "line": "none"},
        {"type": "label", "rect": [20, 12, 260, 28], "text": "供水泵站主控总览",
         "font": "微软雅黑", "size": 18, "bold": true, "color": "#E6F1F5", "align": "left"},
        {"type": "edit", "rect": [880, 11, 124, 30], "var": "SysTime", "size": 14, "enable": "0"},

        {"type": "roundrect", "rect": [20, 72, 300, 180], "radius": 8, "fill": "#141D21", "line": "#24343B"},
        {"type": "label", "rect": [36, 86, 160, 24], "text": "出口压力 (MPa)",
         "font": "微软雅黑", "size": 14, "color": "#8DA3AD", "align": "left"},
        {"type": "display", "rect": [36, 116, 160, 42], "var": "PressureMPa", "decimals": 2,
         "fill": "#141D21", "line": "none", "color": "#22C5A5", "font": "微软雅黑", "size": 28, "bold": true},

        {"type": "label", "rect": [36, 174, 100, 24], "text": "压力设定",
         "font": "微软雅黑", "size": 14, "color": "#8DA3AD", "align": "left"},
        {"type": "display", "rect": [36, 202, 100, 34], "var": "SetpointMPa", "decimals": 2,
         "fill": "#1B2A32", "line": "#24343B", "color": "#E6F1F5", "font": "微软雅黑", "size": 18},
        {"type": "button", "rect": [146, 202, 48, 34], "text": "-", "bg": "#1B2E38", "color": "#E6F1F5",
         "font": "微软雅黑", "size": 16, "script": "SetpointMPa = SetpointMPa - 0.05"},
        {"type": "button", "rect": [202, 202, 48, 34], "text": "+", "bg": "#1B2E38", "color": "#E6F1F5",
         "font": "微软雅黑", "size": 16, "script": "SetpointMPa = SetpointMPa + 0.05"},

        {"type": "mulbtn", "rect": [20, 272, 160, 44], "var": "PumpRun", "op": "取反",
         "font": "微软雅黑", "size": 15, "bold": true,
         "states": [
           {"text": "1#泵 停止", "bg": "#3A2328", "color": "#F5A3AC"},
           {"text": "1#泵 运行", "bg": "#154D42", "color": "#62E8B4"}
         ]},
        {"type": "slider", "rect": [20, 336, 300, 34], "var": "SetpointMPa", "min": 0, "max": 1,
         "bg": "#141D21", "line": "none", "thumb_color": "#22C5A5", "track_color": "#24343B", "show_scale": false},

        {"type": "trend", "rect": [340, 72, 664, 420],
         "bg": "#141D21", "line": "#24343B", "grid": "#24343B", "minor_grid": "#1A262B", "axis_color": "#C8DCE5",
         "y_min": 0.0, "y_max": 1.0, "y_decimals": 2, "span_sec": 60,
         "pens": [{"var": "PressureMPa", "color": "#22C5A5", "width": 2}]},

        {"type": "alarm_bar", "rect": [20, 544, 820, 36], "fill": "#153E70", "bold": true},
        {"type": "button", "rect": [864, 544, 140, 36], "text": "报警记录",
         "bg": "#1B2E38", "color": "#E6F1F5", "font": "微软雅黑", "size": 15,
         "up": [{"open": "报警记录"}]}
      ]
    },
    {
      "window": {
        "name": "报警记录",
        "bg": "#0D1518",
        "size": [1024, 600],
        "scripts": {"open": "SysTime = $TIME", "loop": "SysTime = $TIME", "loop_ms": 1000}
      },
      "objects": [
        {"type": "rect", "rect": [0, 0, 1024, 52], "fill": "#142026", "line": "none"},
        {"type": "label", "rect": [20, 12, 220, 28], "text": "报警记录",
         "font": "微软雅黑", "size": 18, "bold": true, "color": "#E6F1F5", "align": "left"},
        {"type": "edit", "rect": [880, 11, 124, 30], "var": "SysTime", "size": 14, "enable": "0"},
        {"type": "alarm_table", "rect": [20, 72, 984, 444], "font": "微软雅黑", "size": 13,
         "columns": {"日期": 96, "时间": 82, "对象名": 140, "报警事件": 90, "报警值": 70, "报警描述": 480},
         "look": {"row_height": 30, "head_bg": "#1B2A32", "head_color": "#C8DCE5",
                  "odd_row": "#141D21", "even_row": "#182328", "grid": "#24343B"}},
        {"type": "button", "rect": [864, 544, 140, 36], "text": "主控总览",
         "bg": "#1B2E38", "color": "#E6F1F5", "font": "微软雅黑", "size": 15,
         "up": [{"open": "主控总览"}]}
      ]
    }
  ]
}
```
