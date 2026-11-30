#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""McgsPro 工程描述生成器：与前两平台共用 1024x600 几何与变量语义。"""
import json, os, sys

W, H = 1024, 600
BG, CARD, CARD_DEEP = "#0B1218", "#15202B", "#101922"
LINE, LINE_SOFT, TXT, MUTED = "#2B3B4B", "#1E2C3A", "#E8F1F5", "#8FA6B8"
EMER, AMBER, BLUE = "#38E8B0", "#F5B841", "#4DA8FF"
BTN, STOP_BG, STOP_TX = "#21303F", "#4D252B", "#FFC4C4"
PILL_BG, PILL_OFF, TRACK, SUBTXT = "#14382D", "#26323D", "#223344", "#9BB0C1"
FONT = "微软雅黑"
XP = [16, 215, 414, 613, 812]
KPI_Y, KPI_W, KPI_H = 62, 190, 64
KPI = [("光伏发电", "光伏功率", "kW", AMBER, 1), ("储能放电", "储能功率", "kW", EMER, 1),
       ("储能 SOC", "储能SOC", "%", EMER, 1), ("负载功率", "负载功率", "kW", BLUE, 1),
       ("母线频率", "母线频率", "Hz", EMER, 2)]
TAB_X = [16, 266, 516, 766]
TABS = [("总览", "总览"), ("储能", "储能"), ("趋势", "趋势"), ("报警", "报警")]

VARS = [
    ("光伏功率", "浮点数", 248.6), ("负载功率", "浮点数", 186.2),
    ("储能功率", "浮点数", 62.4), ("储能SOC", "浮点数", 78.5),
    ("母线频率", "浮点数", 50.02), ("目标功率", "浮点数", 180.0),
    ("PCS限幅", "浮点数", 180.0), ("PCS输出", "浮点数", 180.0),
    ("电池温度", "浮点数", 43.2), ("温度上限", "浮点数", 40.0),
    ("备用SOC", "浮点数", 82.0), ("最高电压", "浮点数", 3.342),
    ("最低电压", "浮点数", 3.318), ("运行模式", "整数", 0),
    ("停机位", "整数", 0), 
    ("系统时间", "字符串", "00:00:00"),
]

def R(r):
    x1, y1, x2, y2 = r
    return [x1, y1, x2 - x1, y2 - y1]

def label(r, text, size, color, align="left", bold=False):
    return {"type": "label", "rect": R(r), "text": text, "font": FONT, "size": size,
            "color": color, "align": align, "bold": bold}

def rr(r, fill, line, radius=10, lw=1):
    return {"type": "roundrect", "rect": R(r), "radius": radius, "fill": fill,
            "line": line, "line_width": lw}

def disp(var, r, dec, color, size, align="right", bold=True):
    return {"type": "display", "rect": R(r), "var": var, "decimals": dec,
            "fill": "none", "line": "none", "color": color, "font": FONT,
            "size": size, "bold": bold, "align": align, "valign": "middle"}

def hline(x1, x2, y, color=LINE_SOFT):
    return {"type": "line", "points": [[x1, y], [x2, y]], "line": color, "line_width": 1}

def btn(r, text, bg, fg, script=None, size=12, bold=True, border=LINE, up=None):
    b = {"type": "button", "rect": R(r), "text": text, "bg": bg, "color": fg,
         "line": border, "font": FONT, "size": size, "bold": bold}
    if script:
        b["script"] = script
    if up:
        b["up"] = up
    return b

def mul(r, var, states, op=None, num_op=None, size=12):
    m = {"type": "mulbtn", "rect": R(r), "var": var, "font": FONT, "size": size,
         "bold": True, "states": states}
    if op:
        m["op"] = op
    if num_op:
        m["num_op"] = num_op
    return m

def muldis(r, var, states, size=11, bold=True):
    return {"type": "muldis", "rect": R(r), "var": var, "font": FONT, "size": size,
            "bold": bold, "states": states}

def chrome(active, body):
    o = []
    o.append(label((18, 3, 300, 20), "MICROGRID EMS / HMI", 10, MUTED))
    o.append(label((18, 15, 360, 48), "光储微电网监控", 21, TXT, bold=True))
    o.append(muldis((762, 16, 892, 40), "停机位", [
        {"text": "● 并网运行", "bg": "none", "color": EMER},
        {"text": "● 停机待命", "bg": "none", "color": MUTED}], 12))
    o.append({"type": "edit", "rect": R((898, 12, 1006, 40)), "var": "系统时间",
              "size": 14, "color": TXT, "fill": "none", "line": "none", "enable": "0"})
    o.append(hline(16, 1008, 53, LINE))
    for i, (lab, var, unit, color, dec) in enumerate(KPI):
        x = XP[i]
        o.append(rr((x, KPI_Y, x + KPI_W, KPI_Y + KPI_H), CARD, LINE, 8))
        o.append(label((x + 12, KPI_Y + 6, x + 150, KPI_Y + 24), lab, 11, MUTED))
        o.append(disp(var, (x + 10, KPI_Y + 24, x + 142, KPI_Y + 54), dec, color, 24, "left"))
        o.append(label((x + 148, KPI_Y + 34, x + KPI_W - 10, KPI_Y + 54), unit, 10, MUTED, "right"))
    o += body
    o.append(rr((668, 134, 1008, 518), CARD, LINE, 10))
    o.append(label((684, 143, 900, 165), "微网调度控制", 14, TXT, bold=True))
    o.append(label((684, 171, 940, 189), "运行策略（3 态切换）", 11, MUTED))
    o.append(mul((684, 195, 992, 229), "运行模式", [
        {"text": "当前策略：削峰填谷", "bg": EMER, "color": "#09261D"},
        {"text": "当前策略：离网备电", "bg": "#3D2F14", "color": AMBER},
        {"text": "当前策略：手动调度", "bg": BTN, "color": TXT}],
        num_op={"op": "循环加", "value": 1, "min": 0, "max": 2}, size=12))
    o.append(label((684, 245, 960, 263), "并网目标功率（步进 10 kW）", 11, MUTED))
    o.append(btn((684, 269, 726, 303), "－", BTN, TXT, [
        "目标功率 = 目标功率 - 10",
        "IF 目标功率 < 0 THEN",
        "  目标功率 = 0",
        "ENDIF"], 18))
    o.append({"type": "roundrect", "rect": R((732, 269, 908, 303)), "radius": 6,
              "fill": CARD_DEEP, "line": LINE_SOFT, "line_width": 1})
    o.append(disp("目标功率", (740, 271, 900, 301), 0, TXT, 16, "center"))
    o.append(label((908, 271, 946, 301), "kW", 14, TXT))
    o.append(btn((950, 269, 992, 303), "＋", BTN, TXT, [
        "目标功率 = 目标功率 + 10",
        "IF 目标功率 > 300 THEN",
        "  目标功率 = 300",
        "ENDIF"], 18))
    o.append(hline(684, 992, 320))
    o.append(label((684, 327, 860, 345), "PCS 输出限幅", 11, MUTED))
    o.append(disp("PCS限幅", (902, 325, 958, 345), 0, TXT, 12))
    o.append(label((958, 327, 992, 345), "kW", 11, MUTED, "right"))
    o.append({"type": "slider", "rect": R((684, 350, 992, 380)), "var": "PCS限幅",
              "min": 0, "max": 300, "bg": CARD_DEEP, "line": "none",
              "thumb_color": EMER, "track_color": TRACK, "show_scale": False})
    o.append(label((684, 383, 992, 401), "手动调度模式按滑块直接给定变流器出力", 10, MUTED))
    o.append(btn((684, 407, 832, 445), "PCS 并网", EMER, "#09261D", ["停机位 = 0"], 13))
    o.append(btn((844, 407, 992, 445), "PCS 停机", STOP_BG, STOP_TX, ["停机位 = 1"], 13,
                 border="#7A3841"))
    o.append(hline(684, 992, 460))
    o.append(label((684, 465, 800, 485), "PCS-01 变流器", 11, MUTED))
    o.append(muldis((802, 465, 866, 485), "停机位", [
        {"text": "运行", "bg": "none", "color": EMER},
        {"text": "停机", "bg": "none", "color": MUTED}], 11))
    o.append(disp("PCS输出", (862, 465, 938, 485), 0, EMER, 11))
    o.append(label((944, 466, 992, 484), "kW", 11, EMER))
    o.append(label((684, 487, 800, 507), "BESS 电池簇", 11, MUTED))
    o.append(muldis((802, 487, 866, 507), "停机位", [
        {"text": "放电", "bg": "none", "color": EMER},
        {"text": "待机", "bg": "none", "color": MUTED}], 11))
    o.append(disp("储能SOC", (862, 487, 938, 507), 1, EMER, 11))
    o.append(label((940, 488, 992, 506), "%", 11, EMER))
    for i, (text, target) in enumerate(TABS):
        act = target == active
        o.append(btn((TAB_X[i], 532, TAB_X[i] + 242, 574), text,
                     EMER if act else BTN, "#09261D" if act else TXT,
                     None, 13,
                     border=EMER if act else LINE, up=[{"open": target}]))
    return o

def page_overview():
    o = [rr((16, 134, 656, 376), CARD, LINE, 10)]
    o.append(label((32, 143, 300, 165), "光储能量流图", 14, TXT, bold=True))
    o.append(rr((546, 143, 642, 167), PILL_BG, "#235C49", 11))
    o.append(muldis((554, 145, 636, 165), "停机位", [
        {"text": "● PCS-01 运行", "bg": "none", "color": EMER},
        {"text": "● PCS-01 停机", "bg": "none", "color": MUTED}], 11))
    # —— 工艺流程图：全部用原生矩形/线/文字绘制（3 平台中本平台禁止大块位图铺底）——
    for pts in [((152, 230), (284, 230)), ((284, 230), (284, 269)),
                ((284, 269), (388, 269)), ((388, 269), (388, 230)),
                ((388, 230), (516, 230)), ((152, 314), (284, 314)),
                ((284, 314), (284, 269)), ((388, 269), (388, 314)),
                ((388, 314), (516, 314))]:
        o.append({"type": "line", "points": [list(pts[0]), list(pts[1])],
                  "line": "#394C5E", "line_width": 8})
    for pts, color in [(((152, 230), (274, 230)), AMBER), (((152, 314), (274, 314)), EMER),
                       (((398, 230), (516, 230)), BLUE)]:
        o.append({"type": "line", "points": [list(pts[0]), list(pts[1])],
                  "line": color, "line_width": 2})
    o.append(rr((44, 196, 152, 264), "#1B2836", AMBER, 8, 2))
    o.append({"type": "line", "points": [[62, 196], [62, 264]], "line": "#3C5268", "line_width": 1})
    o.append({"type": "line", "points": [[98, 196], [98, 264]], "line": "#3C5268", "line_width": 1})
    o.append({"type": "line", "points": [[134, 196], [134, 264]], "line": "#3C5268", "line_width": 1})
    o.append(label((44, 206, 152, 226), "光伏阵列 PV", 12, TXT, "center", True))
    o.append(rr((44, 278, 152, 348), "#172430", EMER, 8, 2))
    o.append(rr((50, 294, 146, 342), "#0D1720", "#0D1720", 4, 1))
    o.append(label((46, 283, 150, 299), "电池簇 BESS", 10, "#9BB0C1", "center"))
    o.append(rr((278, 228, 394, 310), "#1B2B3A", EMER, 10, 2))
    o.append(label((278, 244, 394, 266), "PCS 变流器", 13, TXT, "center", True))
    o.append(rr((516, 196, 628, 264), "#172430", BLUE, 8, 2))
    o.append(label((516, 208, 628, 230), "公共电网", 12, TXT, "center", True))
    o.append(label((516, 232, 628, 252), "10kV 并网点", 11, BLUE, "center"))
    o.append(rr((516, 278, 628, 348), "#172430", "#64748B", 8, 2))
    o.append(label((516, 292, 628, 312), "厂区重要负载", 12, TXT, "center", True))
    o.append({"type": "fill", "rect": R((50, 296, 146, 342)), "var": "储能SOC",
              "fill": EMER, "bg": "#0D1720", "show_text": False})
    o.append(disp("光伏功率", (48, 237, 108, 259), 1, AMBER, 11))
    o.append(label((108, 239, 140, 257), "kW", 11, AMBER))
    o.append(disp("储能SOC", (51, 318, 114, 342), 1, TXT, 16))
    o.append(label((114, 320, 142, 342), "%", 16, TXT, bold=True))
    o.append(muldis((282, 267, 390, 289), "运行模式", [
        {"text": "削峰填谷", "bg": "none", "color": EMER},
        {"text": "离网备电", "bg": "none", "color": AMBER},
        {"text": "手动调度", "bg": "none", "color": TXT}], 11))
    o.append(disp("PCS输出", (282, 289, 362, 309), 0, SUBTXT, 11))
    o.append(label((362, 291, 392, 309), "kW", 11, SUBTXT))
    o.append(disp("负载功率", (520, 320, 574, 340), 1, SUBTXT, 11))
    o.append(label((574, 322, 606, 340), "kW", 11, SUBTXT))
    o.append(rr((16, 386, 472, 518), CARD, LINE, 10))
    o.append(label((32, 395, 200, 415), "光伏功率趋势", 14, TXT, bold=True))
    o.append(label((400, 397, 456, 415), "kW", 11, MUTED, "right"))
    o.append({"type": "trend", "rect": R((28, 422, 460, 506)),
              "bg": CARD_DEEP, "line": LINE_SOFT, "grid": LINE_SOFT, "minor_grid": LINE_SOFT,
              "axis_color": MUTED, "y_min": 0, "y_max": 350, "y_decimals": 0, "span_sec": 60,
              "pens": [{"var": "光伏功率", "color": AMBER, "width": 2}]})
    o.append(rr((482, 386, 656, 518), CARD, LINE, 10))
    o.append(label((494, 395, 640, 415), "电池簇温度预警", 13, TXT, bold=True))
    o.append(label((492, 421, 536, 439), "当前值", 11, MUTED))
    o.append(disp("电池温度", (540, 419, 598, 441), 1, AMBER, 11))
    o.append(label((602, 421, 638, 439), "°C", 11, AMBER))
    o.append(label((492, 443, 548, 461), "预警上限", 11, MUTED))
    o.append(disp("温度上限", (550, 441, 596, 463), 1, MUTED, 11))
    o.append(label((598, 443, 640, 461), "°C", 11, MUTED))
    o.append(btn((494, 472, 642, 506), "确认报警", BTN, TXT, ["!AnswerAlm(电池温度,-1)"], 12))
    return o

def page_bess():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 143, 340, 167), "储能与变流设备状态", 15, TXT, bold=True))
    o.append(label((386, 145, 486, 165), "PCS-01 ·", 11, EMER, "right"))
    o.append(muldis((486, 145, 566, 165), "停机位", [
        {"text": "并网运行", "bg": "none", "color": EMER},
        {"text": "停机", "bg": "none", "color": MUTED}], 11))
    o.append(label((566, 145, 580, 165), "·", 11, EMER))
    o.append(disp("PCS输出", (580, 145, 620, 165), 0, EMER, 11))
    o.append(label((616, 146, 648, 164), "kW", 11, EMER))
    rows = [("PCS-01 双向变流器", 188), ("BESS-01 磷酸铁锂电池簇", 240),
            ("BESS-02 备用电池簇", 292), ("单体最高 / 最低电压", 344),
            ("并网断路器 QF-01", 396)]
    for text, y in rows:
        o.append(label((32, y + 12, 340, y + 36), text, 13, TXT))
        o.append(hline(32, 640, y + 47))
    o.append(muldis((452, 200, 518, 224), "停机位", [
        {"text": "运行", "bg": "none", "color": EMER},
        {"text": "停机", "bg": "none", "color": MUTED}], 13))
    o.append(label((520, 202, 542, 222), "·", 13, EMER))
    o.append(disp("PCS输出", (546, 200, 604, 224), 0, EMER, 13))
    o.append(label((606, 202, 638, 222), "kW", 13, EMER))
    o.append(label((424, 252, 466, 276), "SOC", 13, EMER))
    o.append(disp("储能SOC", (466, 252, 504, 276), 1, EMER, 13))
    o.append(label((502, 252, 532, 276), "%", 13, EMER))
    o.append(label((528, 252, 550, 276), "·", 13, EMER))
    o.append(disp("电池温度", (554, 252, 604, 276), 1, EMER, 13))
    o.append(label((606, 252, 638, 276), "°C", 13, EMER))
    o.append(label((424, 304, 556, 328), "热备待机 · SOC", 13, MUTED))
    o.append(disp("备用SOC", (552, 304, 602, 328), 1, MUTED, 13))
    o.append(label((606, 304, 636, 328), "%", 13, MUTED))
    o.append(disp("最高电压", (440, 356, 506, 380), 3, TXT, 13))
    o.append(label((508, 356, 544, 380), "V /", 13, TXT))
    o.append(disp("最低电压", (546, 356, 606, 380), 3, TXT, 13))
    o.append(label((608, 356, 630, 380), "V", 13, TXT))
    o.append(muldis((452, 408, 514, 432), "停机位", [
        {"text": "合闸", "bg": "none", "color": BLUE},
        {"text": "分闸", "bg": "none", "color": MUTED}], 13))
    o.append(label((516, 410, 538, 430), "·", 13, BLUE))
    o.append(disp("母线频率", (542, 408, 602, 432), 2, BLUE, 13))
    o.append(label((604, 410, 638, 430), "Hz", 13, BLUE))
    o.append(label((32, 484, 640, 504),
                   "今日光伏发电 1,642 kWh · 储能累计放电 428 kWh · 故障 0 次", 11, MUTED))
    return o

def page_trend():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 143, 420, 167), "光伏与负载功率趋势 · kW", 15, TXT, bold=True))
    o.append(label((430, 145, 640, 165), "最近 60 秒 · 采样 1 s", 11, MUTED, "right"))
    o.append({"type": "trend", "rect": R((32, 178, 640, 478)),
              "bg": CARD_DEEP, "line": LINE_SOFT, "grid": LINE_SOFT, "minor_grid": LINE_SOFT,
              "axis_color": MUTED, "y_min": 0, "y_max": 350, "y_decimals": 0, "span_sec": 60,
              "pens": [{"var": "光伏功率", "color": AMBER, "width": 2},
                       {"var": "负载功率", "color": BLUE, "width": 2}]})
    o.append(label((32, 490, 66, 508), "光伏", 11, MUTED))
    o.append(disp("光伏功率", (66, 490, 112, 508), 1, AMBER, 11))
    o.append(label((112, 491, 190, 508), "kW · 负载", 11, MUTED))
    o.append(disp("负载功率", (190, 490, 236, 508), 1, BLUE, 11))
    o.append(label((232, 491, 316, 508), "kW · 设定", 11, MUTED))
    o.append(disp("目标功率", (314, 490, 354, 508), 0, TXT, 11))
    o.append(label((348, 491, 380, 508), "kW", 11, MUTED))
    return o

def page_alarm():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 143, 300, 167), "报警与事件记录", 15, TXT, bold=True))
    o.append({"type": "alarm_table", "rect": R((32, 180, 640, 446)),
              "columns": {"时间": 82, "对象名": 90, "报警事件": 88,
                          "响应时间": 130, "报警描述": 194}, "font": FONT, "size": 12})
    o.append(btn((32, 462, 182, 500), "确认报警", BTN, TXT, ["!AnswerAlm(电池温度,-1)"], 12))
    return o

LOOP = ["系统时间 = $TIME",
        "IF 停机位 = 0 THEN",
        "  PCS输出 = PCS限幅",
        "ELSE",
        "  PCS输出 = 0",
        "ENDIF"]

def build():
    variables = [{"name": n, "type": t, "init": v} for n, t, v in VARS]
    temperature = next(v for v in variables if v["name"] == "电池温度")
    temperature["alarms"] = [{"type": "上限", "value": 40, "desc": "BESS-01 电池簇温度偏高"}]
    return {
        "base": "blank",
        "resolution": [W, H],
        "out": "光储微电网监控.MCP",
        "overwrite": False,
        "startup": "总览",
        "variables": variables,
        "windows": [
            {"window": {"name": "总览", "bg": BG, "size": [W, H],
                        "scripts": {"open": "系统时间 = $TIME", "loop": LOOP, "loop_ms": 1000}},
             "objects": chrome("总览", page_overview())},
            {"window": {"name": "储能", "bg": BG, "size": [W, H],
                        "scripts": {"open": "系统时间 = $TIME", "loop": LOOP, "loop_ms": 1000}},
             "objects": chrome("储能", page_bess())},
            {"window": {"name": "趋势", "bg": BG, "size": [W, H],
                        "scripts": {"open": "系统时间 = $TIME", "loop": LOOP, "loop_ms": 1000}},
             "objects": chrome("趋势", page_trend())},
            {"window": {"name": "报警", "bg": BG, "size": [W, H],
                        "scripts": {"open": "系统时间 = $TIME", "loop": LOOP, "loop_ms": 1000}},
             "objects": chrome("报警", page_alarm())},
        ],
    }

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "spec.json"), "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=False, indent=2)
    print("wrote", os.path.join(out, "spec.json"))
