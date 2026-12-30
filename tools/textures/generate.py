# -*- coding: utf-8 -*-
"""《莱利的装饰模组 / Riley's Décor》16x16 贴图生成脚本（两批共 12 个方块）。

运行：python tools/textures/generate.py
输出：
  src/main/resources/assets/rileys_decor/textures/block/<id>_top/_side.png   方块贴图（16x16 RGBA）
  src/main/resources/assets/rileys_decor/textures/item/lattice_door.png    木格门物品图标（16x16）
  previews/textures/batch1/preview_sheet.png + <id>.png                   第一批预览
  previews/textures/batch2/preview_sheet_batch2.png + <id>.png            第二批预览
  previews/textures/tiling.png                                          4×3 连铺预览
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


# 材质在 16 像素周期内取样。石斑、木纹和雕槽可以直接延伸到相邻方块。
STONE = ["#48484B", "#58595B", "#666769", "#727376", "#808184", "#8E8E8F", "#9D9D9C", "#AFAEAC"]
WOOD = ["#4E331E", "#644328", "#76502D", "#885E35", "#986F42", "#A87D4B", "#BC9057", "#CCA366"]
JADE = ["#245448", "#2E6659", "#377669", "#438675", "#509581", "#5DA68E", "#6CB59B", "#82C5A8"]


def surface(seed, grain=None):
    """在可平铺的画布上画短色斑，也可沿一个方向拉长木纹或石纹。"""
    rnd = random.Random(seed)
    relief = [[0] * 16 for _ in range(16)]
    for _ in range(54):
        y, x = rnd.randrange(16), rnd.randrange(16)
        n = rnd.randint(2, 6) if grain else rnd.randint(1, 3)
        if grain == "vertical":
            width, height = 1, n
        elif grain == "horizontal":
            width, height = n, 1
        else:
            width, height = n, rnd.randint(1, 2)
        tone = rnd.choice((-1, 1))
        for dy in range(height):
            for dx in range(width):
                relief[(y + dy) % 16][(x + dx) % 16] = tone
    return relief


def material(palette, seed, shade, grain=None):
    variation = surface(seed, grain)
    return [[palette[max(0, min(len(palette) - 1, shade(x, y) + variation[y][x]))]
             for x in range(16)] for y in range(16)]


def carving(seed, lines, depth=2):
    """线条坐标可以跨越画布，凹槽及其单像素亮沿都按同一周期回绕。"""
    cuts = set()
    for line in lines:
        for (x, y), (u, v) in zip(line, line[1:]):
            assert x == u or y == v
            for r in range(min(y, v), max(y, v) + 1):
                for c in range(min(x, u), max(x, u) + 1):
                    cuts.add((c % 16, r % 16))

    g = material(STONE, seed, lambda x, y: 4)
    for y in range(16):
        for x in range(16):
            if (x, y) in cuts:
                g[y][x] = STONE[4 - depth]
            elif ((x - 1) % 16, y) in cuts or (x, (y - 1) % 16) in cuts:
                g[y][x] = STONE[6] if g[y][x] == STONE[5] else STONE[5]
    return g


# ---------------------------------------------------------------- 1. 铜绿宫灯

def copper_lantern_top():
    pal = {
        "K": "#1E3B33", "D": "#2F6354", "M": "#4A907C", "L": "#68B79C", "H": "#93D2BA",
        "1": "#5F351C", "2": "#82502B", "3": "#A56B3C", "4": "#C98D52", "5": "#E3B173",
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
            if (r, c) in outline:
                ch = "K"
            elif min(r, c, 15 - r, 15 - c) < 2:
                ch = "M" if rnd.random() < 0.75 else "D"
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
        "1": "#5F351C", "2": "#82502B", "4": "#C98D52",
        "y": "#FFEFA8", "Y": "#FFD166", "G": "#F0A43A", "O": "#C46A24",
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
            if g[r][c] in "yYGO":
                g[r][c] = "2" if r in (5, 9) else "1"
    # 同一格像素只压暗一次。中心 2×2 四角都紧贴两条格棂，保留灯芯高光。
    for r in range(2, 14):
        for c in range(2, 14):
            if g[r][c] in "YG" and any(g[r + dr][c + dc] in "12"
                                        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[r][c] = "G" if g[r][c] == "Y" else "O"

    # 灯罩四周铺铜绿底色，黄铜钉只钉在内框上。
    rim = material(JADE, 1103, lambda x, y: 3 if min(x, y, 15 - x, 15 - y) == 0 else 2)
    for r in range(2, 14):
        for c in range(2, 14):
            rim[r][c] = pal[g[r][c]]
    for r in (1, 14):
        for c in (1, 14):
            rim[r][c] = pal["4"]
    return rim


# ---------------------------------------------------------------- 2. 石灯笼

def stone_lantern_top():
    # 顶盖为阶梯式浮雕，最外两圈恢复石质本色。
    rings = (6, 5, 2, 4, 5, 2, 4, 4)
    return material(STONE, 2101, lambda x, y: rings[int(max(abs(x - 7.5), abs(y - 7.5)))])


def stone_lantern_side():
    # 沿石窗内沿刻出明暗，外壳留连续的石纹。
    g = material(STONE, 2102, lambda x, y: 4)
    for y in range(4, 12):
        for x in range(4, 12):
            if x == 4 or y == 4:
                g[y][x] = STONE[1]
            elif x == 11 or y == 11:
                g[y][x] = STONE[6]
            else:
                g[y][x] = "#302A27"
    for x in range(3, 13):
        g[3][x], g[12][x] = STONE[5], STONE[2]
    for x in range(5, 11):
        g[10][x] = "#62402B"
    for x in (7, 8):
        g[7][x], g[8][x], g[9][x] = "#B7632D", "#F2A440", "#FFDB7C"
    for x in (6, 9):
        g[8][x], g[9][x] = "#744120", "#AA5522"
    return g


# ---------------------------------------------------------------- 3. 木格窗

def lattice(seed, inner_bars):
    # 每条边仅保留半根棂条。两侧相接后，宽度与内部棂条同为 2 像素。
    lights = {15, *inner_bars}
    shadows = {(i + 1) % 16 for i in lights}
    bars = lights | shadows
    g = material(WOOD, seed, lambda x, y: 5 if x in lights else 2, grain="vertical")
    rails = material(WOOD, seed + 10, lambda x, y: 5 if y in lights else 2, grain="horizontal")
    for y in range(16):
        for x in range(16):
            if x not in bars:
                g[y][x] = rails[y][x] if y in bars else None
            elif y in lights and x in lights:
                g[y][x] = WOOD[6]
            elif y in shadows and x in shadows:
                g[y][x] = WOOD[1]
    return g


def lattice_window_top():
    return lattice(3101, (7,))


def lattice_window_side():
    return lattice(3102, (4, 10))


# ---------------------------------------------------------------- 4. 雕纹石柱

def carved_pillar_top():
    # 端面保留方形回纹，收口在内部，外围留作连续的石面。
    return carving(4101, [
        [(2, 9), (2, 2), (13, 2), (13, 13), (2, 13), (2, 11), (10, 11),
         (10, 5), (5, 5), (5, 8), (7, 8)],
    ], depth=3)


def carved_pillar_side():
    # 凹槽沿整根柱轴贯通。菱花交错分布，横放当梁时也不会出现一圈圈接头。
    g = material(STONE, 4102, lambda x, y: (4, 5, 4, 2)[x % 4], grain="vertical")
    for cx, cy in ((3, 4), (11, 12)):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = abs(dx) + abs(dy)
                if d <= 2:
                    g[cy + dy][cx + dx] = STONE[(6, 4, 1)[d]]
                elif d == 3:
                    g[cy + dy][cx + dx] = STONE[5 if dy >= 0 else 3]
    return g


# ---------------------------------------------------------------- 5. 木箱

def wooden_crate_top():
    # 四道木板缝等距铺开，纹理横贯箱盖。
    g = material(WOOD, 5101, lambda x, y: (5, 4, 3, 1)[y % 4], grain="horizontal")
    for y in (1, 5, 9, 13):
        for x in (2, 13):
            g[y][x] = "#5D5142"
    return g


def wooden_crate_side():
    # 斜撑和铁钉勾出箱体，框料保持木色。
    def shade(x, y):
        if min(x, y, 15 - x, 15 - y) < 2:
            return 4 if x in (0, 15) or y in (0, 15) else 3
        if x == y or x + y == 15:
            return 6
        if x == y - 1 or x + y == 16:
            return 5
        if x in (2, 6, 10) or y == 2:
            return 1
        return 2

    g = material(WOOD, 5102, shade, grain="vertical")
    for y in (1, 14):
        for x in (1, 14):
            g[y][x] = "#51473B"
            g[y][x + (1 if x == 1 else -1)] = "#969084"
    return g


# ---------------------------------------------------------------- 6. 铜绿雕砖

def copper_brick_top():
    # 两种大小的菱花交替排列，四个角各贡献一瓣，交界处拼成一枚小铜钉。
    def shade(x, y):
        d = int(abs(x - 7.5) + abs(y - 7.5))
        return {6: 5, 7: 2, 8: 3, 9: 5, 12: 2}.get(d, 4)

    g = material(JADE, 6101, shade)
    for y in range(16):
        for x in range(16):
            u, v = abs(x - 7.5), abs(y - 7.5)
            if max(u, v) == 2.5 and u + v < 5:
                g[y][x] = JADE[1]
            if max(u, v) <= 1.5:
                g[y][x] = ("#D79757" if x == 6 or y == 6 else
                           "#8D5636" if x == 9 or y == 9 else "#BD7848")
            if u + v >= 14:
                g[y][x] = "#BA7745" if u + v == 15 else JADE[2]
    return g


def copper_brick_side():
    # 两层错开的铜绿回纹。铜丝、凹槽、亮沿均以八像素为周期，不再单独包边。
    unit = (
        "........",
        "..+++++.",
        "..+---+.",
        "..+-+.+.",
        "..+-+++.",
        "--+-----",
        "+++.....",
        "........",
    )
    g = material(JADE, 6102, lambda x, y: 2 if y % 8 == 7 else 3)
    rnd = random.Random(6112)
    for y in range(16):
        for x in range(16):
            mark = unit[y % 8][(x + 4 * (y // 8)) % 8]
            if mark == "+":
                g[y][x] = rnd.choice(JADE[6:8])
            elif mark == "-":
                g[y][x] = rnd.choice(("#794631", "#915436", "#804B32"))
    return g


# ================================================================ 第二批（已审）

def door_frame():
    # 上下两格共享两根通长门梃，中缝是一根水平横档。侧面采样的 3 列保持实心。
    return material(WOOD, 7101, lambda x, y: (3, 5, 2)[min(x, 15 - x) % 3], grain="vertical")


def lattice_door_top():
    g = door_frame()
    for y in range(16):
        for x in range(3, 13):
            if y < 3 or y == 15:
                g[y][x] = WOOD[(5, 4, 2)[y] if y < 3 else 5]
            elif x in (5, 6, 9, 10):
                g[y][x] = WOOD[5 if x in (5, 9) else 2]
            elif y in (6, 7, 10, 11):
                g[y][x] = WOOD[5 if y in (6, 10) else 2]
            else:
                g[y][x] = None
    return g


def lattice_door_bottom():
    g = door_frame()
    boards = material(WOOD, 7102, lambda x, y: 1 if x in (5, 10) else 3, grain="vertical")
    rails = material(WOOD, 7103, lambda x, y: 5 if y in (3, 11) else 2, grain="horizontal")
    for y in range(16):
        for x in range(3, 13):
            if y <= 1 or y >= 14:
                g[y][x] = WOOD[{0: 4, 1: 1, 14: 4, 15: 3}[y]]
            elif y in (3, 4, 11, 12):
                g[y][x] = rails[y][x]
            else:
                g[y][x] = boards[y][x]
    for y in (3, 11):
        for x in (3, 12):
            g[y][x] = "#504638"
    for y in range(6, 9):
        for x in range(10, 13):
            g[y][x] = "#453C31" if (x, y) != (11, 7) else "#A69B85"
    return g


def wooden_railing_top():
    return material(WOOD, 7201, lambda x, y: (5, 3, 4, 3)[int(max(abs(x - 7.5), abs(y - 7.5))) % 4])


def wooden_railing_side():
    # 横档侧面采样 y=1..3 与 7..9。中间四列供立柱使用。
    def shade(x, y):
        if 6 <= x <= 9:
            return (4, 5, 3, 2)[x - 6]
        return {1: 5, 2: 4, 3: 2, 7: 5, 8: 4, 9: 2}.get(y, 3)
    return material(WOOD, 7202, shade, grain="horizontal")


# 柱础与回纹砖共享纹路。以四块砖的交点为中心，画出一朵横跨四角的花。
STONE_INLAY = [
    [(-3, 6), (2, 6), (2, 2), (6, 2), (6, -3), (2, -3), (2, -7), (-3, -7),
     (-3, -3), (-7, -3), (-7, 2), (-3, 2), (-3, 6)],
    [(5, 5), (10, 5), (10, 10), (5, 10), (5, 5)],
]


def stone_plinth_top():
    return carving(7301, STONE_INLAY)


def stone_plinth_side():
    # 上、下半砖分别采样八行；压线贯通，半砖外缘和柱身使用相同的纵槽。
    def shade(x, y):
        y = min(y, 15 - y)
        if 2 <= y < 6:
            return (4, 5, 4, 2)[x % 4]
        return {0: 4, 1: 2, 6: 2, 7: 5}[y]
    return material(STONE, 7302, shade)


def meander_stone_bricks_top():
    return carving(7401, STONE_INLAY, depth=3)


def meander_stone_bricks_side():
    # 两皮砖错开半砖。先在完整砖内画灰缝和刻纹，跨格的部分自然绕至另一侧。
    def shade(x, y):
        u, v = (x + 4 + (y // 8) * 8) % 16, y % 8
        if v == 7 or u == 15:
            return 0
        if v == 0 or u == 0:
            return 5
        if u == 14 or v == 6:
            return 3
        if (u, v) == (7, 3):
            return 5
        if v == 4 and 6 <= u <= 8:
            return 5
        return 4

    g = material(STONE, 7402, shade)
    for cx, cy in ((3, 3), (11, 11)):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if max(abs(dx), abs(dy)) == 2:
                    g[cy + dy][cx + dx] = STONE[2]
    return g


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
    # 卡片：左侧等距预览 300 + 右侧顶/侧大图各 176
    W, H = 760, 400
    card = Image.new("RGBA", (W, H), CARD_BG)
    d = ImageDraw.Draw(card)
    # 等距图
    iso = render_iso(block_id + "_top", block_id + "_side", w=9, bg=None)
    chk = checker(300)
    chk.alpha_composite(iso, (6, 6))
    card.paste(chk, (24, 56))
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
    d.text((18, 365), block_id, font=font_small, fill=TXT_SUB)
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
        hero = checker(300)
        if kind == "door":
            top = Image.open(os.path.join(TEXDIR, bid + "_top.png")).convert("RGBA")
            bot = Image.open(os.path.join(TEXDIR, bid + "_bottom.png")).convert("RGBA")
            hero.alpha_composite(top.resize((128, 128), Image.Resampling.NEAREST), (86, 22))
            hero.alpha_composite(bot.resize((128, 128), Image.Resampling.NEAREST), (86, 150))
        elif kind == "iso":
            iso = render_iso(bid + "_top", bid + "_side", w=9, bg=None)
            hero.alpha_composite(iso, (6, 6))
        else:
            side = Image.open(os.path.join(TEXDIR, bid + "_side.png")).convert("RGBA")
            hero.alpha_composite(side.resize((288, 288), Image.Resampling.NEAREST), (6, 6))
        card.paste(hero, (24, 56))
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
        d.text((18, 365), bid, font=font_small, fill=TXT_SUB)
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


def build_tiling_preview():
    """从实际游戏贴图拼接，图中每块样片都是 4×3 格，块间不加留白。"""
    panels = [
        ("meander_stone_bricks_top", "回纹石砖 · 铺地"),
        ("meander_stone_bricks_side", "回纹石砖 · 砌墙"),
        ("carved_pillar_side", "雕纹石柱 · 柱身"),
        ("copper_brick_top", "铜绿雕砖 · 铺地"),
        ("copper_brick_side", "铜绿雕砖 · 砌墙"),
        ("lattice_window_side", "木格窗 · 窗墙"),
    ]
    gap, title, side = 24, 40, 96
    width, height = 4 * side, 3 * side
    sheet = Image.new("RGB", (3 * width + 4 * gap, 2 * (title + height) + 3 * gap), SHEET_BG[:3])
    draw = ImageDraw.Draw(sheet)
    font = load_font(21)
    for i, (name, label) in enumerate(panels):
        x = gap + (i % 3) * (width + gap)
        y = gap + (i // 3) * (height + title + gap)
        draw.text((x, y), label, fill=TXT_MAIN, font=font)
        with Image.open(os.path.join(TEXDIR, name + ".png")) as src:
            tile = src.resize((side, side), Image.Resampling.NEAREST)
        y += title
        draw.rectangle((x, y, x + width - 1, y + height - 1), fill="#E3D3AF")
        for j in range(4):
            for k in range(3):
                sheet.paste(tile, (x + j * side, y + k * side), tile)
    sheet.save(os.path.join(ROOT, "previews", "textures", "tiling.png"))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import expansion_art

    save_textures()
    expansion_art.save(TEXDIR)
    build_previews()
    build_batch2_previews()
    build_tiling_preview()
    print("done:", TEXDIR)
