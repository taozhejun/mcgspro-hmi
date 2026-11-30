# HTML 原型 `data-mcgs` 标注速查（proto-annotations）

给 HTML 原型加上 `data-mcgs` 标注后，运行：

```powershell
.\mcgs.cmd html2spec <原型.html> <输出目录> --build
```

工具会在无界面 Chrome/Edge 中读取各元素的真实坐标、背景、边框、圆角、字号和文字，自动生成工程描述 JSON 并执行 `check spec` 与 `project`。

---

## 1. 核心标注规则

| 属性 | 作用 | 示例 |
| --- | --- | --- |
| `data-mcgs-stage` | 画面根容器（须为固定像素宽高，决定工程分辨率） | `<div id="stage" data-mcgs-stage>` |
| `data-mcgs-auto` | 加在 stage 上，自动把未标注的块转为矩形、文字转为 `label` | `<div data-mcgs-stage data-mcgs-auto>` |
| `data-mcgs-window="窗口名"` | 标记多窗口容器；不在窗口内的顶栏/底栏元素每个窗口共享一份 | `<section data-mcgs-window="主画面">` |
| `data-mcgs="类型"` | 控件类型，取值同 [spec-format.md](spec-format.md)（另支持 `panel` 按圆角自动选 `rect`/`roundrect`、`ignore` 整块跳过） | `data-mcgs="button"` |
| `data-mcgs-<键名>="值"` | 透传控件字段：`-` 自动转 `_`，合法 JSON 自动解析，否则按字符串 | `data-mcgs-up='[{"open":"趋势"}]'` |
| `<script type="application/json" id="mcgs-project">` | 声明工程顶层配置（`base`、`resolution`、`startup`、`variables`、`device`、`out` 等） | 见下方示例 |

---

## 2. 高频避坑清单（已内置静态防呆提醒）

1. **不要在同一个元素上重复写 `data-mcgs` 或 `data-mcgs-*`**（浏览器 DOM 会静默丢弃后写项，`html2spec` 会直接提示行号和冲突属性）。
2. **不要漏标可见文本元素（如顶栏时钟 `02:21:40`）**：未启用 `--auto` 时，舞台内漏标 `data-mcgs` 的独立可见文本元素会被跳过，`html2spec` 会在报告里列出漏标清单。
   - 时钟当前无原生 `clock` 控件：静态占位请标 `data-mcgs="label"`；需要运行期实时跳动请标 `data-mcgs="edit" data-mcgs-var="SysTime" data-mcgs-enable="0"`，并在窗口脚本写 `SysTime = $TIME`。
3. **不要给 `button` 写 `data-mcgs-visible`**：McgsPro 按钮不支持 `visible`，请改用 `data-mcgs-enable='{"expr":"...","style":"隐藏"}'`。
4. **`mulbtn` 必须带点击操作**：必须写 `data-mcgs-op` / `data-mcgs-set-const` / `data-mcgs-num-op` 之一（且三者互斥）；若仅需状态显示请用 `data-mcgs="muldis"`。
5. **变量名保持统一**：按钮 `data-mcgs-script` 写入的变量必须与 `display` / `trend` 绑定的 `data-mcgs-var` 一致；所有多窗口共享变量统一放在 `<script id="mcgs-project">` 的 `variables` 中。
6. **原生控件优先**：面板、卡片、顶栏用 `panel` / `rect` / `roundrect` 原生绘制，不要把整屏或容器截成背景图；只有独立小图标/示意图才用 `bitmap`。

---

## 3. 带 `data-mcgs` 标注的 HTML 原型片段示例

下面片段可直接保存为 `pump_proto.html` 并执行 `.\mcgs.cmd html2spec pump_proto.html out_dir --build`：

```html
<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  body { margin: 0; background: #000; font-family: "Microsoft YaHei", sans-serif; }
  #stage { position: relative; width: 1024px; height: 600px; background: #0D1518; color: #E6F1F5; overflow: hidden; }
  .win { position: absolute; left: 0; top: 0; width: 1024px; height: 600px; }
  .topbar { position: absolute; left: 0; top: 0; width: 1024px; height: 52px; background: #142026; }
  .title { position: absolute; left: 20px; top: 12px; width: 260px; height: 28px; font-size: 18px; font-weight: 700; }
  .clock { position: absolute; left: 880px; top: 12px; width: 120px; height: 28px; font-size: 15px; color: #8DA3AD; text-align: right; }
  .card { position: absolute; left: 20px; top: 72px; width: 300px; height: 180px; background: #141D21; border: 1px solid #24343B; border-radius: 8px; }
  .val { position: absolute; left: 36px; top: 116px; width: 160px; height: 42px; background: #141D21; color: #22C5A5; font-size: 28px; font-weight: 700; }
  .btn { position: absolute; width: 52px; height: 34px; background: #1B2E38; color: #E6F1F5; border: 1px solid #2D4754; font-size: 16px; }
  .nav { position: absolute; left: 864px; top: 544px; width: 140px; height: 36px; background: #1B2E38; color: #E6F1F5; border: 1px solid #2D4754; font-size: 15px; }
  .pump { position: absolute; left: 20px; top: 272px; width: 160px; height: 44px; background: #154D42; color: #62E8B4; font-size: 15px; font-weight: 700; border: 0; }
  .trend { position: absolute; left: 340px; top: 72px; width: 664px; height: 420px; background: #141D21; border: 1px solid #24343B; }
  .alarm { position: absolute; left: 20px; top: 544px; width: 820px; height: 36px; background: #153E70; }
</style>
</head>
<body>
<div id="stage" data-mcgs-stage>
  <!-- 共享顶栏：每个窗口自动带一份 -->
  <div class="topbar" data-mcgs="rect"></div>
  <div class="title" data-mcgs="label">供水泵站监控</div>
  <!-- 时钟：静态用 label；如需运行期实时刷新，改为 data-mcgs="edit" data-mcgs-var="SysTime" data-mcgs-enable="0" -->
  <span class="clock" data-mcgs="label">02:21:40</span>

  <!-- 窗口 1：主画面（注意 data-mcgs-window 容器需有非零宽高，如 .win 铺满舞台） -->
  <section class="win" data-mcgs-window="主画面">
    <div class="card" data-mcgs="panel"></div>
    <div class="val" data-mcgs="display" data-mcgs-var="SetpointMPa" data-mcgs-decimals="2">0.60</div>
    <button class="btn" style="left:36px;top:180px" data-mcgs="button"
            data-mcgs-script="SetpointMPa = SetpointMPa - 0.05">-</button>
    <button class="btn" style="left:98px;top:180px" data-mcgs="button"
            data-mcgs-script="SetpointMPa = SetpointMPa + 0.05">+</button>
    <button class="pump" data-mcgs="mulbtn" data-mcgs-var="PumpRun" data-mcgs-op="取反"
            data-mcgs-states='[{"text":"1#泵 停止","bg":"#3A2328","color":"#F5A3AC"},{"text":"1#泵 运行","bg":"#154D42","color":"#62E8B4"}]'>1#泵 运行</button>
    <div class="trend" data-mcgs="trend" data-mcgs-y-min="0" data-mcgs-y-max="1"
         data-mcgs-pens='[{"var":"PressureMPa","color":"#22C5A5","width":2}]'></div>
    <div class="alarm" data-mcgs="alarm_bar"></div>
    <button class="nav" data-mcgs="button" data-mcgs-up='[{"open":"报警页"}]'>报警页</button>
  </section>

  <!-- 窗口 2：报警页 -->
  <section class="win" data-mcgs-window="报警页" style="display:none">
    <div data-mcgs="alarm_table" style="position:absolute;left:20px;top:72px;width:984px;height:444px"></div>
    <button class="nav" data-mcgs="button" data-mcgs-up='[{"open":"主画面"}]'>主画面</button>
  </section>
</div>

<script type="application/json" id="mcgs-project">
{
  "base": "blank",
  "resolution": [1024, 600],
  "out": "pump_proto.MCP",
  "overwrite": true,
  "startup": "主画面",
  "variables": [
    {"name": "PumpRun", "type": "整数", "init": 1},
    {"name": "PressureMPa", "type": "浮点数", "init": 0.58},
    {"name": "SetpointMPa", "type": "浮点数", "init": 0.60}
  ]
}
</script>
</body>
</html>
```

---

## 4. 常用选项

- `--setup <映射.js>`：不改动原始 HTML，通过本地 JS 给原型元素动态添加 `data-mcgs-*` 标注。
- `--model TPC1570 --stretch-width`：将 800×480 流式原型按比例直出 1920×1080 高清工程。
- `--shots none`（默认，全原生控件）/ `--shots auto`（保留显式局部状态素材）。
- `--build`：转换后自动执行 `check spec` 与 `project` 生成 `.MCP`。
