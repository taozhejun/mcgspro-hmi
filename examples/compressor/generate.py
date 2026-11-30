#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""智能空压机群控站 1024x600 浅色工业风 —— McgsPro 工程描述生成器。

几何取自已验收的 HTML 原型 compressor-station-hmi.html，
全部用原生矩形/线/文字/数值框/趋势绘制，不使用任何整屏位图。
"""
import json
import os
import sys

W, H = 1024, 600

# 浅色工业风调色板（与原型 CSS 变量一一对应）
BG = "#EEF3F7"
CARD = "#FFFFFF"
CARD_SUB = "#F6F9FC"
LINE = "#CBD5E1"
LINE_SOFT = "#E2E8F0"
TXT = "#0F172A"
MUTED = "#52637A"
BLUE = "#0284C7"
BLUE_DEEP = "#0369A1"
BLUE_BG = "#E0F2FE"
GREEN = "#16A34A"
GREEN_TX = "#15803D"
GREEN_BG = "#DCFCE7"
AMBER = "#D97706"
AMBER_TX = "#B45309"
AMBER_BG = "#FEF3C7"
RED = "#DC2626"
BTN = "#F1F5F9"
GRAY_TX = "#64748B"
GRAY_LINE = "#94A3B8"
GRAY_FILL = "#F1F5F9"
GRAY_TX2 = "#334155"

FONT = "微软雅黑"

XP = [16, 215, 414, 613, 812]
KPI_Y, KPI_W, KPI_H = 62, 190, 64
# (标签, 变量, 单位, 字色, 色条色, 小数位)
KPI = [
    ("管网压力", "管网压力", "MPa", BLUE, BLUE, 2),
    ("总供气量", "总供气量", "m³/min", GREEN, GREEN, 1),
    ("压力露点", "压力露点", "°C", TXT, BLUE, 1),
    ("整站比功率", "整站比功率", "kW/m³", AMBER, AMBER, 2),
    ("在线机组", "在线台数", "/ 3 台", GREEN, GREEN, 0),
]
TAB_X = [16, 266, 516, 766]
TABS = [("总览", "总览"), ("机组", "机组"), ("趋势", "趋势"), ("报警", "报警")]

# 变量表顺序刻意把「压力露点(-42.5 浮点)」放在「整站比功率(6.12)」与
# 「在线台数(2 整数)」之间，用于验证负数 / 小数 / 相邻整数互不踩踏。
VARS = [
    ("管网压力", "浮点数", 0.74),
    ("总供气量", "浮点数", 48.6),
    ("压力露点", "浮点数", -42.5),
    ("整站比功率", "浮点数", 6.12),
    ("在线台数", "整数", 2),
    ("目标压力", "浮点数", 0.75),
    ("频率给定", "浮点数", 42.0),
    ("频率实际", "浮点数", 42.0),
    ("辅机频率", "整数", 50),
    ("运行状态", "整数", 1),
    ("群控模式", "整数", 0),
    ("报警确认", "整数", 0),
    ("滤芯压差", "浮点数", 0.058),
    ("压差上限", "浮点数", 0.050),
    ("系统时间", "字符串", "00:00:00"),
]


def R(r):
    x1, y1, x2, y2 = r
    return [x1, y1, x2 - x1, y2 - y1]


def label(r, text, size, color, align="left", bold=False):
    return {"type": "label", "rect": R(r), "text": text, "font": FONT, "size": size,
            "color": color, "align": align, "bold": bold,
            "fill": "none", "line": "none", "valign": "middle"}


def rr(r, fill, line, radius=10, lw=1):
    return {"type": "roundrect", "rect": R(r), "radius": radius, "fill": fill,
            "line": line, "line_width": lw}


def disp(var, r, dec, color, size, align="right", bold=True):
    return {"type": "display", "rect": R(r), "var": var, "decimals": dec,
            "fill": "none", "line": "none", "color": color, "font": FONT,
            "size": size, "bold": bold, "align": align, "valign": "middle"}


def hline(x1, x2, y, color=LINE_SOFT, lw=1):
    return {"type": "line", "points": [[x1, y], [x2, y]], "line": color, "line_width": lw}


def vline(x, y1, y2, color=LINE_SOFT, lw=1):
    return {"type": "line", "points": [[x, y1], [x, y2]], "line": color, "line_width": lw}


def seg(p1, p2, color, lw):
    return {"type": "line", "points": [list(p1), list(p2)], "line": color, "line_width": lw}


def btn(r, text, bg, fg, script=None, size=12, bold=True, border=LINE, up=None):
    b = {"type": "button", "rect": R(r), "text": text, "bg": bg, "color": fg,
         "line": border, "font": FONT, "size": size, "bold": bold}
    if script:
        b["script"] = script
    if up:
        b["up"] = up
    return b


def mulbtn(r, var, states, num_op=None, op=None, size=12, border=LINE):
    m = {"type": "mulbtn", "rect": R(r), "var": var, "font": FONT, "size": size,
         "bold": True, "states": states, "line": border}
    if num_op:
        m["num_op"] = num_op
    if op:
        m["op"] = op
    return m


def muldis(r, var, states, size=11, bold=True, align="center"):
    return {"type": "muldis", "rect": R(r), "var": var, "font": FONT, "size": size,
            "bold": bold, "states": states, "align": align,
            "fill": "none", "line": "none"}


def chrome(active, body):
    """顶栏 + 5 张 KPI 卡 + 右侧常驻群控面板 + 底部 4 页签。"""
    o = [{"type": "rect", "rect": [0, 0, W, 54], "fill": CARD, "line": "none"}]
    o.append(label((18, 3, 336, 21), "AIR COMPRESSOR STATION / HMI", 10, MUTED, bold=True))
    o.append(label((18, 19, 340, 46), "智能空压机群控站", 20, TXT, bold=True))
    # 联控状态药丸
    o.append(rr((778, 14, 888, 40), GREEN_BG, "none", 13))
    o.append(muldis((784, 15, 884, 39), "运行状态", [
        {"text": "●  全站停机", "bg": "#E2E8F0", "color": MUTED},
        {"text": "●  联控运行", "bg": "none", "color": GREEN_TX}], 12))
    o.append({"type": "edit", "rect": R((900, 15, 1008, 41)), "var": "系统时间",
              "size": 15, "color": TXT, "fill": "none", "line": "none", "bold": True,
              "font": FONT, "enable": "0"})
    o.append(hline(0, W, 53, LINE))

    for i, (lab, var, unit, color, accent, dec) in enumerate(KPI):
        x = XP[i]
        o.append(rr((x, KPI_Y, x + KPI_W, KPI_Y + KPI_H), CARD, LINE, 8))
        o.append(rr((x, KPI_Y + 10, x + 4, KPI_Y + 54), accent, "none", 2))
        o.append(label((x + 14, KPI_Y + 6, x + 170, KPI_Y + 24), lab, 11, MUTED, bold=True))
        o.append(disp(var, (x + 14, KPI_Y + 23, x + 128, KPI_Y + 55), dec, color, 24, "left"))
        o.append(label((x + 120, KPI_Y + 34, x + KPI_W - 12, KPI_Y + 52), unit, 10, MUTED,
                       "right", True))

    o += body

    # —— 右侧常驻群控面板 ——
    o.append(rr((668, 134, 1008, 518), CARD, LINE, 10))
    o.append(label((684, 142, 940, 164), "空压站群控操作", 14, TXT, bold=True))

    o.append(label((684, 171, 992, 189), "群控策略（3 态切换）", 11, MUTED, bold=True))
    o.append(mulbtn((684, 198, 992, 232), "群控模式", [
        {"text": "当前模式：节能联控", "bg": BLUE, "color": "#FFFFFF"},
        {"text": "当前模式：恒压优先", "bg": AMBER, "color": "#FFFFFF"},
        {"text": "当前模式：单机手动", "bg": BTN, "color": TXT},
    ], num_op={"op": "循环加", "value": 1, "min": 0, "max": 2}, size=12))

    o.append(label((684, 245, 992, 263), "管网目标压力（步进 0.05 MPa）", 11, MUTED, bold=True))
    o.append(btn((684, 272, 726, 306), "−", BTN, TXT, [
        "目标压力 = 目标压力 - 0.05",
        "IF 目标压力 < 0.50 THEN",
        "  目标压力 = 0.50",
        "ENDIF"], 18))
    o.append(rr((732, 272, 944, 306), CARD_SUB, LINE, 6))
    o.append(disp("目标压力", (742, 274, 846, 304), 2, BLUE, 16, "center"))
    o.append(label((848, 274, 906, 304), "MPa", 14, BLUE, "left", True))
    o.append(btn((950, 272, 992, 306), "＋", BTN, TXT, [
        "目标压力 = 目标压力 + 0.05",
        "IF 目标压力 > 1.00 THEN",
        "  目标压力 = 1.00",
        "ENDIF"], 18))
    o.append(hline(684, 992, 320))

    o.append(label((684, 329, 860, 347), "1# 变频机频率给定", 11, MUTED, bold=True))
    o.append(disp("频率给定", (888, 327, 952, 349), 0, BLUE, 12, "right"))
    o.append(label((952, 329, 992, 347), "Hz", 12, BLUE, bold=True))
    o.append({"type": "slider", "rect": R((684, 350, 992, 382)), "var": "频率给定",
              "min": 20, "max": 50, "bg": CARD_SUB, "line": LINE,
              "thumb_color": BLUE, "track_color": LINE, "show_scale": False,
              "show_numbers": False})
    o.append(label((684, 385, 992, 401), "联控模式下自动按管网压差 PID 调节频率", 10, MUTED))

    o.append(btn((684, 410, 832, 448), "一键群启", GREEN, "#FFFFFF", ["运行状态 = 1"], 13,
                 border=GREEN))
    o.append(btn((844, 410, 992, 448), "一键群停", RED, "#FFFFFF", ["运行状态 = 0"], 13,
                 border=RED))
    o.append(hline(684, 992, 462))

    o.append(label((684, 471, 800, 489), "1# 变频主机", 11, MUTED, bold=True))
    o.append(muldis((846, 471, 900, 489), "运行状态", [
        {"text": "停机", "bg": "none", "color": MUTED},
        {"text": "运行", "bg": "none", "color": GREEN}], 11, align="right"))
    o.append(disp("频率实际", (900, 469, 942, 489), 0, GREEN, 11, "right"))
    o.append(label((944, 471, 982, 489), "Hz", 11, GREEN, bold=True))

    o.append(label((684, 493, 800, 511), "2# 工频辅机", 11, MUTED, bold=True))
    o.append(muldis((846, 493, 900, 511), "运行状态", [
        {"text": "停机", "bg": "none", "color": MUTED},
        {"text": "运行", "bg": "none", "color": GREEN}], 11, align="right"))
    o.append(disp("辅机频率", (900, 491, 942, 511), 0, GREEN, 11, "right"))
    o.append(label((944, 493, 982, 511), "Hz", 11, GREEN, bold=True))

    for i, (text, target) in enumerate(TABS):
        act = target == active
        o.append(btn((TAB_X[i], 532, TAB_X[i] + 242, 574), text,
                     BLUE if act else CARD, "#FFFFFF" if act else TXT,
                     None, 13, border=BLUE if act else LINE, up=[{"open": target}]))
    return o


# ---------------------------------------------------------------- 工艺流程图
def flow_diagram():
    """620x194 流程区，原点 (26,172)。全部原生线/矩形/文字。"""
    o = [rr((26, 172, 646, 366), CARD_SUB, LINE_SOFT, 6)]
    OX, OY = 26, 172

    def P(x, y):
        return (OX + x, OY + y)

    # 灰色主管（线宽 8），坐标与原型 SVG path 一致
    pipes = [((136, 38), (186, 38)), ((186, 38), (186, 97)),
             ((136, 97), (242, 97)), ((136, 156), (186, 156)),
             ((186, 156), (186, 97)), ((312, 97), (368, 97)),
             ((462, 97), (506, 97)), ((566, 97), (608, 97))]
    for a, b in pipes:
        o.append(seg(P(*a), P(*b), GRAY_LINE, 8))
    # 蓝色气流中心线
    airs = [((136, 38), (186, 38)), ((186, 38), (186, 97)),
            ((136, 97), (242, 97)), ((312, 97), (368, 97)),
            ((462, 97), (608, 97))]
    for a, b in airs:
        o.append(seg(P(*a), P(*b), BLUE, 2))

    # 1# 变频空压机
    o.append(rr((42, 188, 162, 232), GREEN_BG, GREEN, 7, 2))
    o.append(label((44, 192, 160, 208), "1# 变频空压机", 11, TXT, "center", True))
    o.append(muldis((46, 211, 84, 229), "运行状态", [
        {"text": "停机", "bg": "none", "color": GRAY_TX},
        {"text": "运行", "bg": "none", "color": GREEN_TX}], 10, align="left"))
    o.append(label((82, 211, 96, 229), "·", 10, GRAY_TX, "center"))
    o.append(disp("频率实际", (96, 209, 122, 229), 0, GREEN_TX, 10, "left"))
    o.append(label((122, 211, 148, 229), "Hz", 10, GREEN_TX, bold=True))

    # 2# 工频空压机
    o.append(rr((42, 247, 162, 291), GREEN_BG, GREEN, 7, 2))
    o.append(label((44, 251, 160, 267), "2# 工频空压机", 11, TXT, "center", True))
    o.append(muldis((46, 270, 158, 288), "运行状态", [
        {"text": "停机", "bg": "none", "color": GRAY_TX},
        {"text": "运行 · 加载", "bg": "none", "color": GREEN_TX}], 10))

    # 3# 备用空压机
    o.append(rr((42, 306, 162, 350), GRAY_FILL, GRAY_LINE, 7, 2))
    o.append(label((44, 310, 160, 326), "3# 备用空压机", 11, GRAY_TX2, "center", True))
    o.append(label((44, 329, 160, 345), "热备待机", 10, GRAY_TX, "center"))

    # 储气罐
    o.append(rr((268, 204, 338, 334), BLUE_BG, BLUE, 22, 2))
    o.append(label((270, 238, 336, 254), "储气罐", 11, TXT, "center", True))
    o.append(disp("管网压力", (270, 262, 336, 288), 2, BLUE_DEEP, 15, "center"))
    o.append(label((268, 286, 338, 304), "MPa", 10, GRAY_TX2, "center"))

    # 组合干燥机
    o.append(rr((394, 228, 488, 310), CARD, BLUE, 8, 2))
    o.append(label((396, 241, 486, 257), "组合干燥机", 11, TXT, "center", True))
    o.append(disp("压力露点", (396, 261, 486, 283), 1, BLUE, 11, "center"))
    o.append(label((396, 283, 486, 303), "再生正常", 10, MUTED, "center"))

    # 精密过滤器
    o.append(rr((532, 236, 592, 302), AMBER_BG, AMBER, 6, 2))
    o.append(label((534, 245, 590, 261), "精密过滤", 10, TXT, "center", True))
    o.append(label((534, 265, 590, 279), "ΔP", 9, AMBER_TX, "center", True))
    o.append(disp("滤芯压差", (534, 277, 590, 295), 3, AMBER_TX, 11, "center"))

    o.append(label((592, 245, 644, 261), "至厂区", 10, BLUE_DEEP, "center", True))
    return o


def page_overview():
    o = [rr((16, 134, 656, 376), CARD, LINE, 10)]
    o.append(label((32, 142, 300, 164), "压缩空气站工艺流程", 14, TXT, bold=True))
    o.append(rr((522, 142, 642, 166), GREEN_BG, "none", 12))
    o.append(muldis((526, 143, 638, 165), "运行状态", [
        {"text": "0 台运行 · 全站待机", "bg": "#E2E8F0", "color": MUTED},
        {"text": "2 台运行 · 1 台热备", "bg": "none", "color": GREEN_TX}], 11))
    o += flow_diagram()

    # 左下：管网压力矮趋势
    o.append(rr((16, 386, 472, 518), CARD, LINE, 10))
    o.append(label((32, 394, 220, 414), "管网压力趋势", 14, TXT, bold=True))
    o.append(label((400, 396, 456, 412), "MPa", 11, MUTED, "right", True))
    o.append({"type": "trend", "rect": R((28, 422, 460, 506)),
              "bg": CARD_SUB, "line": LINE_SOFT, "grid": LINE_SOFT,
              "minor_grid": "#EFF4F8", "axis_color": MUTED,
              "y_min": 0.5, "y_max": 1.0, "y_decimals": 2, "span_sec": 60,
              "pens": [{"var": "管网压力", "color": BLUE, "width": 2}]})

    # 中下：滤芯压差预警
    o.append(rr((482, 386, 656, 518), CARD, LINE, 10))
    o.append(label((496, 394, 642, 414), "滤芯压差预警", 13, TXT, bold=True))
    o.append(label((494, 421, 548, 439), "当前值", 11, MUTED, bold=True))
    o.append(disp("滤芯压差", (548, 419, 592, 439), 3, AMBER, 11, "right"))
    o.append(label((592, 421, 642, 439), "MPa", 11, AMBER, bold=True))
    o.append(label((494, 443, 554, 461), "预警上限", 11, MUTED))
    o.append(disp("压差上限", (554, 441, 598, 461), 3, MUTED, 11, "right"))
    o.append(label((598, 443, 646, 461), "MPa", 11, MUTED))
    o.append(btn((496, 474, 642, 506), "确认报警", BTN, TXT, [
        "!AnswerAlm(滤芯压差,-1)", "报警确认 = 1"], 12))
    return o


def page_units():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 142, 340, 166), "空压机组与后处理状态", 15, TXT, bold=True))
    o.append(muldis((386, 144, 640, 164), "运行状态", [
        {"text": "全站停机 · 0/3 在线", "bg": "none", "color": MUTED},
        {"text": "联控运行 · 2/3 在线", "bg": "none", "color": GREEN}], 11, align="right"))

    rows = [188, 240, 292, 344, 396]
    for y in rows:
        o.append(hline(32, 640, y + 47))
    for y, text in zip(rows, ["1# 变频螺杆空压机", "2# 工频螺杆空压机", "3# 备用螺杆空压机",
                              "组合式干燥机", "精密除油过滤器"]):
        o.append(label((32, y + 12, 340, y + 36), text, 13, TXT))

    # 1# 变频
    o.append(muldis((392, 200, 448, 224), "运行状态", [
        {"text": "停机", "bg": "none", "color": MUTED},
        {"text": "运行", "bg": "none", "color": GREEN}], 13, align="right"))
    o.append(label((446, 202, 462, 222), "·", 13, GRAY_TX, "center"))
    o.append(disp("频率实际", (462, 200, 500, 224), 0, GREEN, 13, "right"))
    o.append(label((500, 202, 532, 222), "Hz", 13, GREEN, bold=True))
    o.append(label((534, 202, 640, 222), "· 78 °C", 13, GREEN, bold=True))

    # 2# 工频
    o.append(muldis((392, 252, 448, 276), "运行状态", [
        {"text": "停机", "bg": "none", "color": MUTED},
        {"text": "运行", "bg": "none", "color": GREEN}], 13, align="right"))
    o.append(label((446, 254, 462, 274), "·", 13, GRAY_TX, "center"))
    o.append(disp("辅机频率", (462, 252, 500, 276), 0, GREEN, 13, "right"))
    o.append(label((500, 254, 532, 274), "Hz", 13, GREEN, bold=True))
    o.append(label((534, 254, 640, 274), "· 81 °C", 13, GREEN, bold=True))

    # 3# 备用（静态）
    o.append(label((392, 304, 640, 328), "热备待机 · 32 °C", 13, MUTED, "right"))

    # 干燥机
    o.append(label((392, 356, 470, 380), "运行 · 露点", 13, BLUE, "right"))
    o.append(disp("压力露点", (470, 354, 512, 380), 1, BLUE, 13, "right"))
    o.append(label((512, 356, 556, 380), "°C", 13, BLUE, bold=True))

    # 过滤器
    o.append(label((392, 408, 470, 432), "压差预警 ·", 13, AMBER, "right"))
    o.append(disp("滤芯压差", (470, 406, 512, 432), 3, AMBER, 13, "right"))
    o.append(label((512, 408, 558, 432), "MPa", 13, AMBER, bold=True))

    o.append(label((32, 484, 300, 502),
                   "本月累计供气 142,800 m³ · 平均比功率", 11, MUTED))
    o.append(disp("整站比功率", (300, 482, 340, 502), 2, MUTED, 11, "right"))
    o.append(label((342, 484, 640, 502), "kW/m³ · 故障停机 0 次", 11, MUTED))
    return o


def page_trend():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 142, 430, 166), "管网压力与供气量趋势", 15, TXT, bold=True))
    o.append(label((440, 144, 640, 164), "最近 60 秒 · 采样 1 s", 11, MUTED, "right"))

    o.append(label((32, 172, 300, 190), "管网压力 · MPa", 11, MUTED, bold=True))
    o.append(label((420, 172, 640, 190), "0.50 – 1.00 MPa", 10, MUTED, "right"))
    o.append({"type": "trend", "rect": R((32, 192, 640, 322)),
              "bg": CARD_SUB, "line": LINE, "grid": LINE_SOFT,
              "minor_grid": "#EFF4F8", "axis_color": MUTED,
              "y_min": 0.5, "y_max": 1.0, "y_decimals": 2, "span_sec": 60,
              "pens": [{"var": "管网压力", "color": BLUE, "width": 2}]})

    o.append(label((32, 332, 300, 350), "总供气量 · m³/min", 11, MUTED, bold=True))
    o.append(label((420, 332, 640, 350), "0 – 80 m³/min", 10, MUTED, "right"))
    o.append({"type": "trend", "rect": R((32, 352, 640, 470)),
              "bg": CARD_SUB, "line": LINE, "grid": LINE_SOFT,
              "minor_grid": "#EFF4F8", "axis_color": MUTED,
              "y_min": 0, "y_max": 80, "y_decimals": 0, "span_sec": 60,
              "pens": [{"var": "总供气量", "color": GREEN, "width": 2}]})

    o.append(label((32, 484, 92, 502), "管网压力", 11, MUTED))
    o.append(disp("管网压力", (92, 482, 136, 502), 2, BLUE, 11, "right"))
    o.append(label((138, 484, 226, 502), "MPa（蓝）", 11, MUTED))
    o.append(label((228, 484, 272, 502), "目标", 11, MUTED))
    o.append(disp("目标压力", (272, 482, 316, 502), 2, TXT, 11, "right"))
    o.append(label((318, 484, 364, 502), "MPa", 11, MUTED))
    o.append(label((366, 484, 412, 502), "供气量", 11, MUTED))
    o.append(disp("总供气量", (412, 482, 456, 502), 1, GREEN, 11, "right"))
    o.append(label((458, 484, 524, 502), "m³/min", 11, MUTED))
    return o


def page_alarm():
    o = [rr((16, 134, 656, 518), CARD, LINE, 10)]
    o.append(label((32, 142, 300, 166), "报警与事件记录", 15, TXT, bold=True))
    o.append(muldis((380, 144, 640, 164), "报警确认", [
        {"text": "活动 1 · 已确认 0", "bg": "none", "color": MUTED},
        {"text": "活动 1 · 已确认 1", "bg": "none", "color": GREEN}], 11, align="right"))
    o.append({"type": "alarm_table", "rect": R((32, 178, 640, 446)),
              "columns": {"时间": 84, "对象名": 96, "报警事件": 90,
                          "响应时间": 140, "报警描述": 155},
              "font": FONT, "size": 12,
              "look": {"row_height": 30, "head_bg": CARD_SUB, "head_color": MUTED,
                       "odd_row": CARD, "even_row": "#FAFCFE", "grid": LINE_SOFT,
                       "text_new": AMBER, "text_ack": GREEN}})
    o.append(btn((32, 462, 182, 500), "确认报警", BLUE, "#FFFFFF", [
        "!AnswerAlm(滤芯压差,-1)", "报警确认 = 1"], 12, border=BLUE))
    o.append(btn((194, 462, 344, 500), "报警复位", BTN, TXT, ["报警确认 = 0"], 12))
    o.append(label((430, 470, 640, 490), "未确认 琥珀 · 已恢复 翠绿", 11, MUTED, "right"))
    return o


LOOP = [
    "系统时间 = $TIME",
    "IF 运行状态 = 0 THEN",
    "  频率实际 = 0",
    "  辅机频率 = 0",
    "  总供气量 = 0",
    "  在线台数 = 0",
    "ELSE",
    "  频率实际 = 频率给定",
    "  辅机频率 = 50",
    # 离线反馈保留初始 0.01 MPa 差值。真实工程由压力变送器提供测量值。
    "  管网压力 = 目标压力 - 0.01",
    "  总供气量 = 48.6",
    "  在线台数 = 2",
    "ENDIF",
]


def build():
    variables = [{"name": n, "type": t, "init": v} for n, t, v in VARS]
    dp = next(v for v in variables if v["name"] == "滤芯压差")
    dp["alarms"] = [{"type": "上限", "value": 0.050, "desc": "精密滤芯压差偏高"}]
    win = lambda name, body: {
        "window": {"name": name, "bg": BG, "size": [W, H],
                   "scripts": {"open": "系统时间 = $TIME", "loop": LOOP, "loop_ms": 1000}},
        "objects": chrome(name, body)}
    return {
        "base": "blank",
        "resolution": [W, H],
        "out": "智能空压机群控站.MCP",
        "overwrite": True,
        "startup": "总览",
        "variables": variables,
        "windows": [
            win("总览", page_overview()),
            win("机组", page_units()),
            win("趋势", page_trend()),
            win("报警", page_alarm()),
        ],
    }


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "spec.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(build(), f, ensure_ascii=False, indent=2)
    print("wrote", p)
