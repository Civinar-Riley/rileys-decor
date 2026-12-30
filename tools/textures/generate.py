# -*- coding: utf-8 -*-
"""《莱利的装饰模组 / Riley's Décor》16x16 贴图生成脚本（两批共 12 个方块）。

运行：python tools/textures/generate.py
输出：
  src/main/resources/assets/rileys_decor/textures/block/<id>_top/_side.png   方块贴图（16x16 RGBA）
  src/main/resources/assets/rileys_decor/textures/item/lattice_door.png    木格门物品图标（16x16）
  previews/textures/batch1/preview_sheet.png + <id>.png                   第一批预览
  previews/textures/batch2/preview_sheet_batch2.png + <id>.png            第二批预览
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
TEXDIR = os.path.join(ROOT, "src", "main", "resources", "assets", "rileys_decor", "textures", "block")
ITEMDIR = os.path.join(ROOT, "src", "main", "resources", "assets", "rileys_decor", "textures", "item")
PREVDIR_B1 = os.path.join(ROOT, "previews", "textures", "batch1")
PREVDIR_B2 = os.path.join(ROOT, "previews", "textures", "batch2")
for _d in (TEXDIR, ITEMDIR, PREVDIR_B1, PREVDIR_B2):
    os.makedirs(_d, exist_ok=True)

BLOCKS = [
    ("copper_lantern", "铜绿宫灯"),
    ("stone_lantern", "石灯笼"),
    ("lattice_window", "木格窗"),
    ("carved_pillar", "雕纹石柱"),
    ("wooden_crate", "木箱"),
    ("copper_brick", "铜绿雕砖"),
]

# ---------------------------------------------------------------- helpers

def hex2rgba(h):
    if h is None:
        return (0, 0, 0, 0)
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def grid_from_rows(rows, pal):
    assert len(rows) == 16, (len(rows), rows)
    g = []
    for row in rows:
        assert len(row) == 16, (len(row), row)
        g.append([pal[ch] for ch in row])
    return g


def noise_pick(rnd, pairs):
    """pairs: [(char, weight), ...]"""
    total = sum(w for _, w in pairs)
    t = rnd.random() * total
    acc = 0
    for ch, w in pairs:
        acc += w
        if t < acc:
            return ch
    return pairs[-1][0]


# ---------------------------------------------------------------- 1. 铜绿宫灯

def copper_lantern_top():
    pal = {
        "K": "#1E3B33", "D": "#2F6354", "M": "#4A907C", "L": "#68B79C", "H": "#93D2BA",
        "X": "#3A2112", "1": "#5F351C", "2": "#82502B", "3": "#A56B3C", "4": "#C98D52", "5": "#E3B173",
    }
    rnd = random.Random(1101)

    def in_cross(r, c):
        return (6 <= c <= 9 and 2 <= r <= 13) or (6 <= r <= 9 and 2 <= c <= 13)

    cross = {(r, c) for r in range(16) for c in range(16) if in_cross(r, c)}
    outline = set()
    for (r, c) in cross:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if 0 <= rr < 16 and 0 <= cc < 16 and (rr, cc) not in cross:
                    outline.add((rr, cc))

    g = [[None] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            edge = r in (0, 15) or c in (0, 15)
            if (r, c) in outline:
                ch = "K"
            elif edge:
                ch = "K" if rnd.random() < 0.72 else "D"
            elif r in (1, 14) or c in (1, 14):
                ch = "D" if rnd.random() < 0.78 else "M"
            else:
                ch = noise_pick(rnd, [("M", 56), ("L", 26), ("D", 13), ("H", 5)])
            g[r][c] = ch

    # 四角铜绿晕染
    for (r, c) in [(2, 2), (2, 13), (13, 2), (13, 13)]:
        g[r][c] = "H"
    for (r, c) in [(3, 3), (3, 12), (12, 3), (12, 12), (2, 3), (3, 2), (2, 12), (3, 13), (12, 2), (13, 3), (12, 13), (13, 12)]:
        g[r][c] = "L"

    # 铜十字
    for (r, c) in cross:
        up = (r - 1, c) not in cross
        left = (r, c - 1) not in cross
        down = (r + 1, c) not in cross
        right = (r, c + 1) not in cross
        if up and left:
            ch = "5"
        elif down and right:
            ch = "1"
        elif up or left:
            ch = "4"
        elif down or right:
            ch = "2"
        else:
            ch = "3"
        g[r][c] = ch

    # 四臂铆钉（2x2）
    for (r0, c0) in [(3, 7), (11, 7), (7, 3), (7, 11)]:
        for dr in (0, 1):
            for dc in (0, 1):
                g[r0 + dr][c0 + dc] = "1"
        g[r0][c0] = "4"
        g[r0][c0 + 1] = "3"

    # 中心凸起 4x4
    for r in range(6, 10):
        for c in range(6, 10):
            if r in (6, 9) or c in (6, 9):
                g[r][c] = "4" if (r == 6 or c == 6) else "2"
            else:
                g[r][c] = "5"
    g[6][6] = "5"
    g[9][9] = "2"

    return grid_from_rows(["".join(row) for row in g], pal)


def copper_lantern_side():
    pal = {
        "K": "#1E3B33", "D": "#2F6354", "M": "#4A907C", "L": "#68B79C", "H": "#93D2BA",
        "X": "#3A2112", "1": "#5F351C", "2": "#82502B", "3": "#A56B3C", "4": "#C98D52",
        "y": "#FFEFA8", "Y": "#FFD166", "G": "#F0A43A", "O": "#C46A24", "o": "#8F4517",
    }
    rnd = random.Random(1102)
    g = [[" "] * 16 for _ in range(16)]

    # 发光底：中心最亮向外衰减
    for r in range(2, 14):
        for c in range(2, 14):
            d = max(abs(r - 7.5), abs(c - 7.5))
            if d <= 1.5:
                ch = "y"
            elif d <= 2.5:
                ch = "Y"
            elif d <= 3.5:
                ch = noise_pick(rnd, [("Y", 60), ("G", 40)])
            elif d <= 4.5:
                ch = noise_pick(rnd, [("G", 70), ("Y", 15), ("O", 15)])
            else:
                ch = "O"
            g[r][c] = ch

    # 格棂（2px）：竖 cols 5-6, 9-10；横 rows 5-6, 9-10
    for c in (5, 6, 9, 10):
        for r in range(2, 14):
            g[r][c] = "2" if c in (5, 9) else "1"
    for r in (5, 6, 9, 10):
        for c in range(2, 14):
            if g[r][c] in "yYGOo":
                g[r][c] = "2" if r in (5, 9) else "1"
    # 格棂内缘压暗，灯芯更透
    for r in range(2, 14):
        for c in range(2, 14):
            if g[r][c] in "yYGO":
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    rr, cc = r + dr, c + dc
                    if 2 <= rr < 14 and 2 <= cc < 14 and g[rr][cc] in "12":
                        if g[r][c] in "Yy":
                            g[r][c] = "G"
                        elif g[r][c] == "G":
                            g[r][c] = "O"

    # 外框 2px
    for i in range(16):
        g[0][i] = "K" if rnd.random() < 0.8 else "D"
        g[15][i] = "K" if rnd.random() < 0.8 else "D"
        g[i][0] = "K" if rnd.random() < 0.8 else "D"
        g[i][15] = "K" if rnd.random() < 0.8 else "D"
    for i in range(1, 15):
        g[1][i] = noise_pick(rnd, [("D", 60), ("M", 35), ("L", 5)])
        g[14][i] = noise_pick(rnd, [("D", 65), ("M", 30), ("K", 5)])
        g[i][1] = noise_pick(rnd, [("D", 60), ("M", 35), ("L", 5)])
        g[i][14] = noise_pick(rnd, [("D", 65), ("M", 30), ("K", 5)])
    # 四角铜钉
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "4"
    for (r, c) in [(1, 2), (1, 13), (14, 2), (14, 13), (2, 1), (2, 14), (13, 1), (13, 14)]:
        g[r][c] = "2"

    return grid_from_rows(["".join(row) for row in g], pal)


# ---------------------------------------------------------------- 2. 石灯笼

def stone_lantern_top():
    pal = {"k": "#3D3D3D", "d": "#575757", "m": "#787878", "l": "#8D8D8D", "h": "#A2A2A2", "w": "#B4B4B4"}
    rnd = random.Random(2101)
    ring_map = {8: "d", 7: "l", 6: "d", 5: "m", 4: "h", 3: "d", 2: "l", 1: "h"}
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            R = int(max(abs(c - 7.5), abs(r - 7.5)) + 0.5)
            ch = ring_map[R]
            if R in (7, 5):
                ch = noise_pick(rnd, [(ch, 72), ("h" if ch == "l" else "l", 18), ("d" if ch == "m" else "m", 10)])
            g[r][c] = ch
    # 四角崩口
    for (r, c) in [(0, 0), (0, 15), (15, 0), (15, 15)]:
        g[r][c] = "k"
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "d"
    # 裂纹
    for (r, c) in [(0, 4), (1, 4), (1, 5), (2, 5), (2, 4)]:
        g[r][c] = "k"
    for (r, c) in [(0, 3), (1, 3)]:
        g[r][c] = "h"
    for (r, c) in [(15, 11), (14, 11), (14, 10), (13, 10)]:
        g[r][c] = "k"
    for (r, c) in [(15, 12)]:
        g[r][c] = "h"
    for (r, c) in [(7, 0), (8, 0), (8, 1), (9, 1)]:
        g[r][c] = "k"
    for (r, c) in [(6, 0), (9, 2)]:
        g[r][c] = "h"
    for (r, c) in [(4, 15), (5, 15), (5, 14)]:
        g[r][c] = "k"
    for (r, c) in [(3, 15), (6, 14)]:
        g[r][c] = "h"
    return grid_from_rows(["".join(row) for row in g], pal)


def stone_lantern_side():
    pal = {"k": "#3A3A3A", "d": "#555555", "m": "#767676", "l": "#8C8C8C", "h": "#A1A1A1", "z": "#1E1E1E"}
    rnd = random.Random(2102)
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            g[r][c] = noise_pick(rnd, [("m", 58), ("l", 24), ("d", 15), ("h", 3)])
    # 外框：上亮下暗
    for i in range(16):
        g[0][i] = "k" if i not in (0, 15) else "k"
        g[15][i] = "k"
        g[i][0] = "k"
        g[i][15] = "k"
    for c in range(1, 15):
        g[1][c] = noise_pick(rnd, [("l", 60), ("h", 25), ("m", 15)])
        g[2][c] = noise_pick(rnd, [("m", 60), ("l", 25), ("d", 15)])
        g[14][c] = noise_pick(rnd, [("d", 65), ("m", 30), ("k", 5)])
    for r in range(1, 15):
        g[r][1] = noise_pick(rnd, [("m", 50), ("l", 35), ("d", 15)])
        g[r][14] = noise_pick(rnd, [("m", 50), ("d", 35), ("l", 15)])

    # 灯窗凹槽 5..10
    for r in range(5, 11):
        for c in range(5, 11):
            g[r][c] = "z"
    # 窗沿倒角
    for c in range(4, 12):
        g[4][c] = "h"
        g[11][c] = "k"
    for r in range(4, 12):
        g[r][4] = "h"
        g[r][11] = "k"
    # 窗内暗部细节：底部一点反光
    for c in range(6, 10):
        g[9][c] = "k"
    g[8][5] = "k"
    g[8][10] = "k"
    # 窗台
    for c in range(4, 12):
        g[12][c] = noise_pick(rnd, [("l", 60), ("h", 25), ("m", 15)])

    # 柱子裂纹
    for (r, c) in [(3, 3), (4, 3), (4, 2), (3, 2)]:
        g[r][c] = "k" if r != 3 else "d"
    for (r, c) in [(12, 13), (11, 13), (12, 12), (13, 13)]:
        g[r][c] = "d" if c == 12 else "k"
    for (r, c) in [(6, 13), (7, 13), (8, 13)]:
        g[r][c] = "d"
    for (r, c) in [(1, 3), (14, 11), (2, 12), (13, 4)]:
        g[r][c] = "k"

    return grid_from_rows(["".join(row) for row in g], pal)


# ---------------------------------------------------------------- 3. 木格窗

WOOD_PAL = {
    "0": None, "x": "#2C1D0D", "q": "#4C3419", "g": "#63492A",
    "o": "#7E5F35", "p": "#9E7D49", "a": "#B9945C", "k": "#3B3B3B", "n": "#8E8E8E",
}


def _wood_noise(rnd, base="o"):
    return noise_pick(rnd, [(base, 50), ("p", 22), ("g", 18), ("a", 7), ("q", 3)])


def _window_frame(rnd, g):
    for r in range(16):
        for c in range(16):
            if r in (0, 15) or c in (0, 15):
                g[r][c] = "x" if rnd.random() < 0.82 else "q"
            elif r in (1, 14) or c in (1, 14):
                g[r][c] = _wood_noise(rnd, "p")
    # 四角榫头
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "q"
    for (r, c) in [(1, 2), (1, 13), (14, 2), (14, 13), (2, 1), (3, 1), (2, 14), (3, 14), (13, 1), (12, 1), (13, 14), (12, 14)]:
        g[r][c] = "a" if rnd.random() < 0.5 else "q"


def lattice_window_top():
    rnd = random.Random(3101)
    g = [["0"] * 16 for _ in range(16)]
    _window_frame(rnd, g)
    for r in range(2, 14):
        for c in range(2, 14):
            vbar = c in (7, 8)
            hbar = r in (7, 8)
            if vbar:
                ch = "p" if c == 7 else "o"
                if c == 7 and r % 5 == 1:
                    ch = "a"
                if c == 8 and r % 5 == 4:
                    ch = "q"
                g[r][c] = ch
            elif hbar:
                ch = "p" if r == 7 else "o"
                if r == 7 and c % 5 == 1:
                    ch = "a"
                if r == 8 and c % 5 == 4:
                    ch = "q"
                g[r][c] = ch
            else:
                g[r][c] = "0"
    # 十字中心交点高光
    g[7][7] = "a"
    g[8][8] = "q"
    return grid_from_rows(["".join(row) for row in g], WOOD_PAL)


def lattice_window_side():
    rnd = random.Random(3102)
    g = [["0"] * 16 for _ in range(16)]
    _window_frame(rnd, g)
    for r in range(2, 14):
        for c in range(2, 14):
            if c in (5, 6):
                g[r][c] = "p" if c == 5 else "o"
            elif c in (9, 10):
                g[r][c] = "p" if c == 9 else "o"
            elif r in (5, 6):
                g[r][c] = "p" if r == 5 else "o"
            elif r in (9, 10):
                g[r][c] = "p" if r == 9 else "o"
            else:
                g[r][c] = "0"
    # 让竖棂的横向节奏有点明暗
    for c in (5, 9):
        for r in range(2, 14):
            if r in (4, 8, 12):
                g[r][c] = "a" if r in (4, 12) else "p"
    # 中心交点锈点/高光
    g[5][5] = "a"
    g[9][10] = "q"
    g[9][5] = "a"
    g[5][10] = "q"
    return grid_from_rows(["".join(row) for row in g], WOOD_PAL)


# ---------------------------------------------------------------- 4. 雕纹石柱

def carved_pillar_top():
    pal = {"k": "#3B3B3B", "d": "#565656", "m": "#777777", "l": "#8E8E8E", "h": "#A6A6A6"}
    rnd = random.Random(4101)
    ring = {8: "k", 7: "h", 6: "d", 5: "l", 4: "m", 3: "d", 2: "h", 1: "l"}
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            R = int(max(abs(c - 7.5), abs(r - 7.5)) + 0.5)
            ch = ring[R]
            if R in (7, 5, 4, 2):
                ch = noise_pick(rnd, [(ch, 78), ("h" if ch == "l" else "l", 12), ("m", 10)])
            g[r][c] = ch
    # 回纹断口：R=5 右侧中段断开，R=2 左侧中段断开
    for r in (7, 8):
        g[r][12] = "d"
        g[r][6] = "d"
    # 回纹挂钩：把断口旁的横行延伸一格
    g[6][11] = "h"
    g[9][11] = "d"
    g[6][5] = "h"
    g[9][5] = "d"
    # 四角切角
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "d"
    for (r, c) in [(2, 2), (2, 13), (13, 2), (13, 13)]:
        g[r][c] = "k"
    # 崩口
    for (r, c) in [(0, 5), (0, 6), (1, 6)]:
        g[r][c] = "k"
    for (r, c) in [(15, 10), (15, 11), (14, 10)]:
        g[r][c] = "k"
    for (r, c) in [(8, 15), (9, 15)]:
        g[r][c] = "k"
    return grid_from_rows(["".join(row) for row in g], pal)


def carved_pillar_side():
    pal = {"k": "#3A3A3A", "d": "#545454", "m": "#757575", "l": "#8B8B8B", "h": "#A2A2A2"}
    rnd = random.Random(4102)
    g = [["m"] * 16 for _ in range(16)]
    # 边框
    for i in range(16):
        g[0][i] = "k"
        g[15][i] = "k"
        g[i][0] = "k"
        g[i][15] = "k"
    # 上下齿带（2 亮 1 暗）
    for c in range(1, 15):
        ch = "d" if (c - 1) % 3 == 2 else "h"
        g[1][c] = ch
        g[14][c] = ch
    for c in range(1, 15):
        g[2][c] = "l" if rnd.random() < 0.72 else "h"
        g[13][c] = "l" if rnd.random() < 0.72 else "m"
    # 中段竖向凹槽：3 组，每组 4 列 [l, h, l, d]
    pat = ["l", "h", "l", "d"]
    for r in range(3, 13):
        for c in range(2, 14):
            ch = pat[(c - 2) % 4]
            if rnd.random() < 0.06:
                ch = "l" if ch == "h" else ("h" if ch == "l" else ch)
            g[r][c] = ch
    for r in range(3, 13):
        g[r][1] = "m" if rnd.random() < 0.7 else "l"
        g[r][14] = "d" if rnd.random() < 0.5 else "m"
    # 三组菱花刻饰（凹刻：外圈 d，中心 m）
    for c0 in (3, 7, 11):
        cells = []
        for cc in (c0, c0 + 1):
            cells += [(6, cc), (9, cc)]
        for cc in (c0 - 1, c0, c0 + 1, c0 + 2):
            cells += [(7, cc), (8, cc)]
        for (r, c) in cells:
            g[r][c] = "d"
        for (r, c) in [(7, c0), (7, c0 + 1), (8, c0), (8, c0 + 1)]:
            g[r][c] = "m"
        # 菱形上缘受光
        g[6][c0] = "l"
        g[6][c0 + 1] = "l"
    # 边角崩口
    for (r, c) in [(0, 3), (0, 4), (1, 4), (15, 11), (15, 12), (14, 11)]:
        g[r][c] = "k"
    return grid_from_rows(["".join(row) for row in g], pal)


# ---------------------------------------------------------------- 5. 木箱

def wooden_crate_top():
    pal = {
        "x": "#2B1C0C", "q": "#4E3519", "g": "#63492A", "o": "#7E5F35",
        "p": "#9E7D49", "a": "#B9945C", "k": "#3B3B3B", "n": "#9A9A9A",
    }
    rnd = random.Random(5101)
    g = [[" "] * 16 for _ in range(16)]
    planks = [(1, 4), (6, 9), (11, 14)]
    for (r0, r1) in planks:
        for r in range(r0, r1 + 1):
            for c in range(1, 15):
                if r == r0:
                    ch = noise_pick(rnd, [("p", 55), ("a", 25), ("o", 20)])
                elif r == r1:
                    ch = noise_pick(rnd, [("g", 55), ("o", 30), ("q", 15)])
                else:
                    ch = noise_pick(rnd, [("o", 58), ("p", 22), ("g", 15), ("a", 5)])
                g[r][c] = ch
    # 木纹条
    for _ in range(26):
        r = rnd.randint(2, 13)
        c = rnd.randint(2, 12)
        if 5 < r < 10 and rnd.random() < 0.5:
            continue
        ch = "g" if rnd.random() < 0.6 else "p"
        g[r][c] = ch
        if rnd.random() < 0.5 and c + 1 < 15:
            g[r][c + 1] = ch
    # 板缝与外框
    for c in range(16):
        g[0][c] = "x" if rnd.random() < 0.85 else "q"
        g[5][c] = "x" if rnd.random() < 0.85 else "q"
        g[10][c] = "x" if rnd.random() < 0.85 else "q"
        g[15][c] = "x" if rnd.random() < 0.85 else "q"
    for r in range(16):
        g[r][0] = "x" if rnd.random() < 0.85 else "q"
        g[r][15] = "x" if rnd.random() < 0.85 else "q"
    # 一枚斜裂
    for (r, c) in [(7, 6), (7, 7), (8, 8), (8, 9)]:
        g[r][c] = "q"
    # 铁钉
    for (r, c) in [(2, 2), (2, 13), (7, 2), (7, 13), (12, 2), (12, 13)]:
        g[r][c] = "k"
        g[r][c - 1 if c > 8 else c + 1] = "a"
    return grid_from_rows(["".join(row) for row in g], pal)


def wooden_crate_side():
    pal = {
        "x": "#2B1C0C", "q": "#4E3519", "g": "#63492A", "o": "#7E5F35",
        "p": "#9E7D49", "a": "#B9945C", "v": "#6A4F2D", "k": "#3B3B3B", "n": "#9A9A9A",
    }
    rnd = random.Random(5102)
    g = [[" "] * 16 for _ in range(16)]
    # 外框 2px（上、左亮；下、右暗）
    for r in range(16):
        for c in range(16):
            if r in (0, 15) or c in (0, 15):
                g[r][c] = "x" if rnd.random() < 0.86 else "q"
            elif r in (1, 14) or c in (1, 14):
                if r == 14 or c == 14:
                    g[r][c] = noise_pick(rnd, [("o", 55), ("p", 20), ("g", 25)])
                else:
                    g[r][c] = noise_pick(rnd, [("p", 50), ("o", 30), ("a", 15), ("g", 5)])
    # 内嵌板 2..13：深色竖板，每 4 列一条板缝
    for r in range(2, 14):
        for c in range(2, 14):
            if c in (6, 10):
                g[r][c] = "q"
            else:
                g[r][c] = noise_pick(rnd, [("v", 62), ("q", 16), ("g", 16), ("o", 6)])
    # 凹槽上/左内阴影
    for c in range(2, 14):
        g[2][c] = "x" if c in (6, 10) else "q"
    for r in range(2, 14):
        g[r][2] = "x" if r in (6, 10) else "q"
    # X 斜撑：2px 宽（a 为受光边，p 为背光边）
    def brace(r, c, ch):
        if 2 <= r <= 13 and 2 <= c <= 13:
            g[r][c] = ch
    for r in range(2, 14):
        for c in range(2, 14):
            if c == r:
                brace(r, c, "a")
            elif c == r - 1:
                brace(r, c, "p")
            if r + c == 15:
                brace(r, c, "a")
            elif r + c == 16:
                brace(r, c, "p")
    # 四角铁钉
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "k"
    for (r, c) in [(1, 2), (2, 1), (1, 13), (2, 14), (14, 2), (13, 1), (14, 13), (13, 14)]:
        g[r][c] = "n"
    return grid_from_rows(["".join(row) for row in g], pal)


# ---------------------------------------------------------------- 6. 铜绿雕砖

def copper_brick_top():
    pal = {
        "K": "#1E3B33", "D": "#2F6354", "M": "#4A907C", "L": "#68B79C", "H": "#93D2BA",
        "X": "#3A2112", "1": "#5F351C", "2": "#82502B", "3": "#A56B3C", "4": "#C98D52", "5": "#E3B173",
    }
    rnd = random.Random(6101)
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            dc = abs(c - 7.5)
            dr = abs(r - 7.5)
            s = dc + dr
            ch = noise_pick(rnd, [("M", 55), ("L", 24), ("D", 16), ("H", 5)])
            # 四角切角
            if s >= 13.0:
                ch = "K"
            elif s >= 12.0:
                ch = "D"
            # 外菱环
            elif 5.5 <= s <= 6.5:
                ch = "H" if (dc < 1 or dr < 1) else "L"
            elif 7.5 <= s <= 8.5:
                ch = "D" if (dc > 4 and dr > 4) else ch
            # 对角线（从中心方到四角）
            if abs(dc - dr) < 0.1 and s >= 4.5 and s <= 11.5:
                ch = "L" if int(dc + dr) % 2 == 0 else "H"
            # 中心铜方块
            if dc <= 2.5 and dr <= 2.5:
                if dc == 2.5 or dr == 2.5:
                    ch = "X"
                elif dc == 1.5 and dr == 1.5:
                    ch = "4"
                elif dc == 1.5 or dr == 1.5:
                    ch = "3"
                else:
                    ch = "5" if (r < 8 and c < 8) else "2"
                if dc == 2.5 and dr == 2.5:
                    ch = "X"
            g[r][c] = ch
    # 中心小方核心
    g[7][7] = "5"
    g[7][8] = "4"
    g[8][7] = "4"
    g[8][8] = "2"
    # 四边中点铜钉
    for (r, c) in [(0, 7), (0, 8), (15, 7), (15, 8), (7, 0), (8, 0), (7, 15), (8, 15)]:
        g[r][c] = "2"
    for (r, c) in [(0, 7), (7, 0)]:
        g[r][c] = "4"
    return grid_from_rows(["".join(row) for row in g], pal)


def copper_brick_side():
    pal = {
        "K": "#1E3B33", "D": "#2F6354", "M": "#4A907C", "L": "#68B79C", "H": "#93D2BA",
        "X": "#3A2112", "1": "#4E2E1A", "2": "#7A4A28", "3": "#A56B3C", "4": "#C98D52",
    }
    rnd = random.Random(6102)
    unit = [
        "HLLLLLLD",
        "LD2222L2",
        "L2HLL2L2",
        "L2L222L2",
        "L2LLLLL2",
    ]
    g = [[" "] * 16 for _ in range(16)]
    for c in range(16):
        g[0][c] = "K" if rnd.random() < 0.8 else "D"
        g[1][c] = noise_pick(rnd, [("H", 55), ("L", 40), ("M", 5)])
        g[2][c] = noise_pick(rnd, [("D", 70), ("M", 30)])
        g[14][c] = noise_pick(rnd, [("D", 70), ("M", 30)])
        g[15][c] = "K" if rnd.random() < 0.8 else "D"
        g[8][c] = "K" if rnd.random() < 0.6 else "D"
    for band_top in (3, 9):
        for i in range(5):
            line = unit[i] * 2
            for c in range(16):
                ch = line[c]
                if ch == "2":
                    ch = noise_pick(rnd, [("2", 60), ("1", 30), ("X", 10)])
                elif ch == "L" and rnd.random() < 0.15:
                    ch = "H"
                elif ch == "H" and rnd.random() < 0.3:
                    ch = "L"
                g[band_top + i][c] = ch
    # 左右边框压暗
    for r in range(3, 14):
        if r == 8:
            continue
        g[r][0] = "K" if g[r][0] not in "12" else "X"
        g[r][15] = "K" if g[r][15] not in "12" else "X"
    # 铜绿斑点
    for _ in range(12):
        r = rnd.randint(3, 13)
        c = rnd.randint(1, 14)
        if g[r][c] in "12X":
            g[r][c] = "3" if rnd.random() < 0.5 else "L"
    return grid_from_rows(["".join(row) for row in g], pal)


# ================================================================ 第二批（已审）

WOOD_BASIC = {
    "0": None, "x": "#2C1D0D", "q": "#4C3419", "g": "#63492A",
    "o": "#7E5F35", "p": "#9E7D49", "a": "#B9945C", "k": "#3B3B3B", "n": "#8E8E8E",
}
STONE_BASIC = {"k": "#3A3A3A", "d": "#555555", "m": "#767676", "l": "#8C8C8C", "h": "#A1A1A1"}


def lattice_door_top():
    rnd = random.Random(7101)
    g = [["0"] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            if r in (0, 15) or c in (0, 15):
                g[r][c] = "x" if rnd.random() < 0.82 else "q"
            elif r in (1, 14) or c in (1, 14):
                g[r][c] = _wood_noise(rnd, "p")
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "q"
    for r in range(2, 14):
        for c in range(2, 14):
            if c in (5, 6):
                g[r][c] = "p" if c == 5 else "o"
            elif c in (9, 10):
                g[r][c] = "p" if c == 9 else "o"
            elif r in (5, 6):
                g[r][c] = "p" if r == 5 else "o"
            elif r in (9, 10):
                g[r][c] = "p" if r == 9 else "o"
            else:
                g[r][c] = "0"
    for (r, c) in [(5, 5), (9, 9), (5, 9), (9, 5)]:
        g[r][c] = "a"
    for (r, c) in [(6, 6), (10, 10), (6, 10), (10, 6)]:
        g[r][c] = "q"
    return grid_from_rows(["".join(row) for row in g], WOOD_BASIC)


def lattice_door_bottom():
    rnd = random.Random(7102)
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            if r in (0, 15) or c in (0, 15):
                g[r][c] = "x" if rnd.random() < 0.82 else "q"
            elif r in (1, 14) or c in (1, 14):
                g[r][c] = _wood_noise(rnd, "p")
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "q"
    # 内板：三块竖板，板缝 cols 5、10
    seams = (5, 10)
    for r in range(2, 14):
        for c in range(2, 14):
            if c in seams:
                g[r][c] = "q"
            else:
                g[r][c] = noise_pick(rnd, [("o", 60), ("p", 24), ("g", 16)])
    for c in (3, 7, 8, 12):
        for r in range(2, 14):
            if rnd.random() < 0.55:
                g[r][c] = "p" if g[r][c] != "p" else "a"
    # 两条横档 rows 4-5 / 10-11（上亮下暗 2px，上下再压一道线）
    for r0 in (4, 10):
        for c in range(2, 14):
            g[r0][c] = "a" if rnd.random() < 0.7 else "p"
            g[r0 + 1][c] = "q" if rnd.random() < 0.7 else "g"
            g[r0 - 1][c] = "g"
            g[r0 + 2][c] = "g"
    # 横档铁钉
    for (r, c) in [(4, 3), (4, 12), (10, 3), (10, 12)]:
        g[r][c] = "k"
        g[r][c + 1 if c < 8 else c - 1] = "n"
    # 铁门环 rows 7..9 cols 11..13
    for (r, c) in [(7, 11), (7, 12), (7, 13), (8, 11), (8, 13), (9, 11), (9, 12), (9, 13)]:
        g[r][c] = "k"
    g[8][12] = "n"
    return grid_from_rows(["".join(row) for row in g], WOOD_BASIC)


def wooden_railing_top():
    rnd = random.Random(7201)
    ring = {8: "x", 7: "o", 6: "p", 5: "g", 4: "p", 3: "o", 2: "g", 1: "a"}
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            R = int(max(abs(c - 7.5), abs(r - 7.5)) + 0.5)
            ch = ring[R]
            if R in (3, 4, 5, 6):
                ch = noise_pick(rnd, [(ch, 74), ("p" if ch != "p" else "a", 14), ("o" if ch != "o" else "g", 12)])
            g[r][c] = ch
    return grid_from_rows(["".join(row) for row in g], WOOD_BASIC)


def wooden_railing_side():
    rnd = random.Random(7202)
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            if r in (0, 15) or c in (0, 15):
                g[r][c] = "x" if rnd.random() < 0.86 else "q"
            elif r in (1, 14) or c in (1, 14):
                if r == 14 or c == 14:
                    g[r][c] = noise_pick(rnd, [("q", 55), ("o", 35), ("g", 10)])
                else:
                    g[r][c] = noise_pick(rnd, [("p", 55), ("a", 20), ("o", 25)])
    # 竖向木纹条：整列取色，少量断续
    cols = {}
    for c in range(2, 14):
        cols[c] = rnd.choice(["o", "p", "o", "g", "p", "o"])
    for c in range(2, 14):
        base = cols[c]
        for r in range(2, 14):
            ch = base
            if r % 6 == 0 and rnd.random() < 0.5:
                ch = "g" if base in "op" else "o"
            g[r][c] = ch
    # 中段箍带（两道细线）
    for c in range(2, 14):
        g[7][c] = "a"
        g[8][c] = "q"
    return grid_from_rows(["".join(row) for row in g], WOOD_BASIC)


def stone_plinth_top():
    rnd = random.Random(7301)
    ring = {8: "k", 7: "l", 6: "d", 5: "h", 4: "m", 3: "d", 2: "l", 1: "h"}
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            R = int(max(abs(c - 7.5), abs(r - 7.5)) + 0.5)
            ch = ring[R]
            if R in (7, 4, 2):
                ch = noise_pick(rnd, [(ch, 78), ("l" if ch != "l" else "h", 12), ("m", 10)])
            g[r][c] = ch
    # 回纹断口（外圈四边中点）
    for (r, c) in [(3, 7), (3, 8), (12, 7), (12, 8), (7, 3), (8, 3), (7, 12), (8, 12)]:
        g[r][c] = "d"
    # 四角切角 + 崩口
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "d"
    for (r, c) in [(0, 5), (0, 6), (1, 6), (15, 10), (15, 11), (14, 10)]:
        g[r][c] = "k"
    return grid_from_rows(["".join(row) for row in g], STONE_BASIC)


def stone_plinth_side():
    rnd = random.Random(7302)
    g = [["m"] * 16 for _ in range(16)]
    for c in range(16):
        g[0][c] = "k"
        g[1][c] = noise_pick(rnd, [("h", 60), ("l", 40)])
        g[2][c] = noise_pick(rnd, [("l", 55), ("m", 45)])
        g[3][c] = "d"
        g[12][c] = "d"
        g[13][c] = noise_pick(rnd, [("l", 55), ("m", 45)])
        g[14][c] = "d"
        g[15][c] = "k"
    pat = ["m", "l", "m", "d"]
    for r in range(4, 12):
        for c in range(1, 15):
            ch = pat[(c - 1) % 4]
            if rnd.random() < 0.08:
                ch = "m" if ch != "m" else "l"
            g[r][c] = ch
    for r in range(4, 12):
        g[r][0] = "k"
        g[r][15] = "k"
    for c in range(1, 15):
        g[5][c] = noise_pick(rnd, [("h", 50), ("l", 40), ("m", 10)])
    for (r, c) in [(0, 4), (0, 5), (1, 5), (15, 11), (15, 12), (14, 11)]:
        g[r][c] = "k"
    return grid_from_rows(["".join(row) for row in g], STONE_BASIC)


def meander_stone_bricks_top():
    rnd = random.Random(7401)
    ring = {8: "k", 7: "h", 6: "d", 5: "l", 4: "m", 3: "d", 2: "l", 1: "h"}
    g = [[" "] * 16 for _ in range(16)]
    for r in range(16):
        for c in range(16):
            R = int(max(abs(c - 7.5), abs(r - 7.5)) + 0.5)
            ch = ring[R]
            if R in (7, 5, 4, 2):
                ch = noise_pick(rnd, [(ch, 78), ("h" if ch != "h" else "l", 12), ("d", 10)])
            g[r][c] = ch
    # 回纹断口：外圈上下、内圈左右
    for (r, c) in [(3, 7), (3, 8), (12, 7), (12, 8)]:
        g[r][c] = "d"
    for (r, c) in [(7, 6), (8, 6), (7, 9), (8, 9)]:
        g[r][c] = "d"
    # 断口挂钩小尾巴
    for (r, c) in [(2, 7), (1, 7), (13, 8), (14, 8)]:
        if g[r][c] in "md":
            g[r][c] = "h"
    # 四角切角 + 崩口
    for (r, c) in [(1, 1), (1, 14), (14, 1), (14, 14)]:
        g[r][c] = "d"
    for (r, c) in [(2, 2), (2, 13), (13, 2), (13, 13)]:
        g[r][c] = "k"
    for (r, c) in [(0, 4), (0, 5), (1, 5), (15, 10), (15, 11), (14, 10)]:
        g[r][c] = "k"
    return grid_from_rows(["".join(row) for row in g], STONE_BASIC)


def meander_stone_bricks_side():
    rnd = random.Random(7402)
    g = [["m"] * 16 for _ in range(16)]
    spans_by_course = [
        [(0, 6), (8, 14)],   # 偶数列缝 7、15
        [(4, 10)],          # 奇数列缝 3、11（两端 0-2 / 12-15 为跨格半砖，不画纹）
        [(0, 6), (8, 14)],
        [(4, 10)],
    ]
    joints_by_course = [[7, 15], [3, 11], [7, 15], [3, 11]]
    for i in range(4):
        r0 = i * 4
        # 砖面 3 行
        for (cs, ce) in spans_by_course[i]:
            for c in range(cs, ce + 1):
                g[r0][c] = noise_pick(rnd, [("h", 18), ("l", 45), ("m", 36), ("d", 1)])
                g[r0 + 1][c] = noise_pick(rnd, [("m", 68), ("l", 22), ("d", 10)])
                g[r0 + 2][c] = noise_pick(rnd, [("d", 42), ("m", 44), ("k", 14)])
            # 砖面中央小回纹（3×3 方环）
            if ce - cs + 1 >= 5:
                cc = (cs + ce) // 2
                g[r0][cc - 1] = g[r0][cc] = g[r0][cc + 1] = "h"
                g[r0 + 1][cc - 1] = "h"
                g[r0 + 1][cc] = "d"
                g[r0 + 1][cc + 1] = "h"
                g[r0 + 2][cc - 1] = g[r0 + 2][cc] = g[r0 + 2][cc + 1] = "h"
        # 横灰缝
        for c in range(16):
            g[r0 + 3][c] = noise_pick(rnd, [("k", 52), ("d", 48)])
        # 竖灰缝
        for jc in joints_by_course[i]:
            for rr in (r0, r0 + 1, r0 + 2):
                g[rr][jc] = noise_pick(rnd, [("d", 55), ("k", 45)])
    # 奇数列跨格半砖的砖面补齐（0-2、12-15 已由上面的 spans 漏掉，这里按砖面补上）
    for i in (1, 3):
        r0 = i * 4
        for c in list(range(0, 3)) + list(range(12, 16)):
            g[r0][c] = noise_pick(rnd, [("h", 16), ("l", 42), ("m", 41), ("d", 1)])
            g[r0 + 1][c] = noise_pick(rnd, [("m", 68), ("l", 22), ("d", 10)])
            g[r0 + 2][c] = noise_pick(rnd, [("d", 42), ("m", 44), ("k", 14)])
    return grid_from_rows(["".join(row) for row in g], STONE_BASIC)


TEXTURES = {
    "copper_lantern_top": copper_lantern_top,
    "copper_lantern_side": copper_lantern_side,
    "stone_lantern_top": stone_lantern_top,
    "stone_lantern_side": stone_lantern_side,
    "lattice_window_top": lattice_window_top,
    "lattice_window_side": lattice_window_side,
    "carved_pillar_top": carved_pillar_top,
    "carved_pillar_side": carved_pillar_side,
    "wooden_crate_top": wooden_crate_top,
    "wooden_crate_side": wooden_crate_side,
    "copper_brick_top": copper_brick_top,
    "copper_brick_side": copper_brick_side,
    # 第二批
    "lattice_door_top": lattice_door_top,
    "lattice_door_bottom": lattice_door_bottom,
    "wooden_railing_top": wooden_railing_top,
    "wooden_railing_side": wooden_railing_side,
    "stone_plinth_top": stone_plinth_top,
    "stone_plinth_side": stone_plinth_side,
    "meander_stone_bricks_top": meander_stone_bricks_top,
    "meander_stone_bricks_side": meander_stone_bricks_side,
}


def save_textures():
    for name, fn in TEXTURES.items():
        grid = fn()
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        px = img.load()
        for r in range(16):
            for c in range(16):
                px[c, r] = hex2rgba(grid[r][c])
        img.save(os.path.join(TEXDIR, name + ".png"))
    # 木格门物品图标：上格格棂 + 下格门板上下拼成 16x16
    if "lattice_door_top" in TEXTURES and "lattice_door_bottom" in TEXTURES:
        top = Image.open(os.path.join(TEXDIR, "lattice_door_top.png")).convert("RGBA")
        bottom = Image.open(os.path.join(TEXDIR, "lattice_door_bottom.png")).convert("RGBA")
        icon = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        icon.paste(top.resize((16, 8), Image.Resampling.NEAREST), (0, 0))
        icon.paste(bottom.resize((16, 8), Image.Resampling.NEAREST), (0, 8))
        icon.save(os.path.join(ITEMDIR, "lattice_door.png"))
    return True


# ---------------------------------------------------------------- 预览：等距渲染

def render_iso(top_name, side_name, w=10, bg=None, shade=(1.0, 0.84, 0.64)):
    top = Image.open(os.path.join(TEXDIR, top_name + ".png")).convert("RGBA")
    side = Image.open(os.path.join(TEXDIR, side_name + ".png")).convert("RGBA")
    top_px = top.load()
    side_px = side.load()
    size = 32 * w  # 画布边长
    ox = 16 * w
    oy = 16 * w
    h = 16 * w
    if bg is None:
        bg = (0, 0, 0, 0)
    out = Image.new("RGBA", (size, size), bg)
    outp = out.load()
    for py in range(size):
        Y = py - oy
        for px in range(size):
            X = px - ox
            col = None
            # top face
            a = X / w
            b = 2.0 * (Y + h) / w
            u = (a + b) / 2.0
            v = (b - a) / 2.0
            if 0 <= u < 16 and 0 <= v < 16:
                c = int(u)
                r = int(v)
                col = top_px[c, r]
                k = shade[0]
                col = (int(col[0] * k), int(col[1] * k), int(col[2] * k), col[3])
            else:
                # left face: u = X/w + 16
                u2 = X / w + 16
                if 0 <= u2 < 16:
                    z = ((u2 + 16) * (w / 2.0) - Y) / w
                    if 0 <= z < 16:
                        c = int(u2)
                        r = 15 - int(z)
                        col = side_px[c, r]
                        k = shade[1]
                        col = (int(col[0] * k), int(col[1] * k), int(col[2] * k), col[3])
                if col is None:
                    # right face: v = 16 - X/w
                    v2 = 16 - X / w
                    if 0 <= v2 < 16:
                        z = ((16 + v2) * (w / 2.0) - Y) / w
                        if 0 <= z < 16:
                            c = int(v2)
                            r = 15 - int(z)
                            col = side_px[c, r]
                            k = shade[2]
                            col = (int(col[0] * k), int(col[1] * k), int(col[2] * k), col[3])
            if col is not None and col[3] > 0:
                outp[px, py] = col
    return out


def checker(size, a=(52, 55, 60, 255), b=(44, 47, 52, 255), step=10):
    im = Image.new("RGBA", (size, size), a)
    d = ImageDraw.Draw(im)
    for y in range(0, size, step):
        for x in range(0, size, step):
            if ((x // step) + (y // step)) % 2 == 0:
                d.rectangle([x, y, x + step - 1, y + step - 1], fill=b)
    return im


def upscale(img, factor):
    return img.resize((16 * factor, 16 * factor), Image.Resampling.NEAREST)


def load_font(size):
    for p in [
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


CARD_BG = (32, 35, 40, 255)
SHEET_BG = (20, 22, 26, 255)
TXT_MAIN = (232, 234, 238)
TXT_SUB = (150, 156, 166)
TXT_ACCENT = (126, 200, 176)


def build_card(block_id, cn_name, font_title, font_small, font_cap):
    # 卡片：左侧等距预览 320 + 右侧顶/侧大图各 176
    W, H = 760, 400
    card = Image.new("RGBA", (W, H), CARD_BG)
    d = ImageDraw.Draw(card)
    # 等距图
    iso = render_iso(block_id + "_top", block_id + "_side", w=10, bg=None)
    chk = checker(320)
    chk.alpha_composite(iso)
    card.paste(chk, (14, 56))
    # 顶面 / 侧面
    top = Image.open(os.path.join(TEXDIR, block_id + "_top.png")).convert("RGBA")
    side = Image.open(os.path.join(TEXDIR, block_id + "_side.png")).convert("RGBA")
    top_big = upscale(top, 11)   # 176
    side_big = upscale(side, 11)
    tchk = checker(176, step=8)
    tchk.alpha_composite(top_big)
    schk = checker(176, step=8)
    schk.alpha_composite(side_big)
    card.paste(tchk, (352, 78))
    card.paste(schk, (352 + 176 + 18, 78))
    # 文本
    d.text((18, 12), cn_name, font=font_title, fill=TXT_MAIN)
    d.text((352, 52), "顶面 top · 16×16", font=font_small, fill=TXT_ACCENT)
    d.text((352 + 176 + 18, 52), "侧面 side · 16×16", font=font_small, fill=TXT_ACCENT)
    d.text((18, 378 - 24), block_id, font=font_small, fill=TXT_SUB)
    d.text((352, 78 + 176 + 10), f"{block_id}_top.png", font=font_cap, fill=TXT_SUB)
    d.text((352 + 176 + 18, 78 + 176 + 10), f"{block_id}_side.png", font=font_cap, fill=TXT_SUB)
    return card


def build_previews():
    font_title = load_font(24)
    font_small = load_font(15)
    font_cap = load_font(13)
    cards = [build_card(bid, cn, font_title, font_small, font_cap) for bid, cn in BLOCKS]
    # 单块预览
    for (bid, cn), card in zip(BLOCKS, cards):
        card.save(os.path.join(PREVDIR_B1, bid + ".png"))
    # 总览
    cols, rows = 2, 3
    gap = 20
    sheet_w = cols * 760 + (cols + 1) * gap
    sheet_h = rows * 400 + (rows + 1) * gap
    sheet = Image.new("RGBA", (sheet_w, sheet_h), SHEET_BG)
    for i, card in enumerate(cards):
        rr, cc = divmod(i, cols)
        x = gap + cc * (760 + gap)
        y = gap + rr * (400 + gap)
        sheet.paste(card, (x, y))
    sheet.save(os.path.join(PREVDIR_B1, "preview_sheet.png"))
    return True


BATCH2 = [
    ("lattice_door", "木格门", "door"),
    ("wooden_railing", "木栏杆", "sidehero"),
    ("stone_plinth", "柱础", "sidehero"),
    ("meander_stone_bricks", "回纹石砖", "iso"),
]


def build_batch2_previews():
    font_title = load_font(24)
    font_small = load_font(15)
    font_cap = load_font(13)
    font_cap_s = load_font(11)
    cards = []
    for bid, cn, kind in BATCH2:
        card = Image.new("RGBA", (760, 400), CARD_BG)
        d = ImageDraw.Draw(card)
        hero = checker(320)
        if kind == "door":
            top = Image.open(os.path.join(TEXDIR, bid + "_top.png")).convert("RGBA")
            bot = Image.open(os.path.join(TEXDIR, bid + "_bottom.png")).convert("RGBA")
            hero.alpha_composite(top.resize((128, 128), Image.Resampling.NEAREST), (96, 32))
            hero.alpha_composite(bot.resize((128, 128), Image.Resampling.NEAREST), (96, 160))
        elif kind == "iso":
            iso = render_iso(bid + "_top", bid + "_side", w=10, bg=None)
            hero.alpha_composite(iso)
        else:
            side = Image.open(os.path.join(TEXDIR, bid + "_side.png")).convert("RGBA")
            hero.alpha_composite(side.resize((320, 320), Image.Resampling.NEAREST))
        card.paste(hero, (14, 56))
        if kind == "door":
            names = [bid + "_top.png", bid + "_bottom.png"]
            labels = ["上格 top · 16×16", "下格 bottom · 16×16"]
        else:
            names = [bid + "_top.png", bid + "_side.png"]
            labels = ["顶面 top · 16×16", "侧面 side · 16×16"]
        for i, (nm, lab) in enumerate(zip(names, labels)):
            img = Image.open(os.path.join(TEXDIR, nm)).convert("RGBA")
            big = img.resize((176, 176), Image.Resampling.NEAREST)
            ch = checker(176, step=8)
            ch.alpha_composite(big)
            x = 352 + i * (176 + 18)
            card.paste(ch, (x, 78))
            d.text((x, 52), lab, font=font_small, fill=TXT_ACCENT)
            d.text((x, 78 + 176 + 10), nm, font=font_cap_s if len(nm) > 22 else font_cap, fill=TXT_SUB)
        d.text((18, 12), cn, font=font_title, fill=TXT_MAIN)
        d.text((18, 378 - 24), bid, font=font_small, fill=TXT_SUB)
        cards.append(card)
    gap = 20
    sheet = Image.new("RGBA", (2 * 760 + 3 * gap, 2 * 400 + 3 * gap), SHEET_BG)
    for i, card in enumerate(cards):
        rr, cc = divmod(i, 2)
        sheet.paste(card, (gap + cc * (760 + gap), gap + rr * (400 + gap)))
    sheet.save(os.path.join(PREVDIR_B2, "preview_sheet_batch2.png"))
    for (bid, cn, kind), card in zip(BATCH2, cards):
        card.save(os.path.join(PREVDIR_B2, bid + ".png"))
    return True


if __name__ == "__main__":
    save_textures()
    build_previews()
    build_batch2_previews()
    print("done:", TEXDIR)
