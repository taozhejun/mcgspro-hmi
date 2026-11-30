# 智能空压机群控站

在解压后的工具包根目录执行以下命令。请使用新的输出目录；示例规格允许覆盖该目录内的同名工程。

```powershell
py -3.14 examples/compressor/generate.py work/compressor
.\mcgs.cmd check spec work/compressor/spec.json
.\mcgs.cmd project work/compressor/spec.json
.\mcgs.cmd check audit work/compressor/智能空压机群控站.MCP
```

## 原厂模拟器验收

交付 MCP 的原厂组态检查为 0 错误、0 警告。页面按总览 → 机组 → 趋势 → 报警 → 总览切换。

| 操作 | 原厂模拟器实测 | 证据 |
| --- | --- | --- |
| 压力加减 | 目标 0.75 → 0.80 → 0.75 MPa，反馈 0.74 → 0.79 → 0.74 MPa，压力曲线记录上升和回落 | [增加](screenshots/04-压力加.png)、[减少](screenshots/05-压力减.png) |
| 群停群启 | 在线 2 → 0 → 2 台，供气量 48.6 → 0 → 48.6 m³/min，两台频率 42/50 → 0/0 → 42/50 Hz | [停机](screenshots/06-群停.png)、[启动](screenshots/07-群启.png) |
| 确认滤芯压差报警 | 同一条 22:49:00 记录由“报警产生”变为“报警响应”，响应时间更新为 22:49:25 | [确认前](screenshots/08-报警确认前.png)、[确认后](screenshots/09-报警确认后.png) |

此工程使用本地演示变量。运行时管网压力取目标压力减 0.01 MPa，停机时保持最后的压力值。现场 PLC 与传感器未参与验收。
