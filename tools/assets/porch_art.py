"""檐下小坐的像素雕刻。每格 16 像素，+X 向右，+Y 向上，+Z 朝向观者。

一个像素分别保存侧面、顶面、正面的颜色。先画形体，再刻木纹、镶铜和上色。
屏风的画心直接取自同目录的 42×20 原画，每扇 14×20，剩余宽度留给木框。
"""
from functools import lru_cache
from pathlib import Path
import random

from PIL import Image


def palette(colors):
    return [tuple(bytes.fromhex(rgb)) for rgb in colors.split()]


WOOD = palette("42291c 4e331e 644328 76502d 885e35 986f42 a87d4b bc9057 cca366 e2b978")
STONE = palette("393a3d 48484b 58595b 666769 727376 808184 8e8e8f 9d9d9c afaeac c7c6bf")
JADE = palette("193f39 245448 2e6659 377669 438675 509581 5da68e 6cb59b 82c5a8 a6d8ba")
COPPER = palette("61371d 814323 a2562c ab632f c47b3c d8984f e5af62 edc47d fbd993 ffe2ae")
RED = palette("77302d 963936 b44332 cc5640 e7714a f59563")
PETAL = palette("9a3c50 c75160 e56c74 f58e8d ffa8a2 ffc5b7 ffdfd1 fff5df")
LEAF = palette("304f32 406331 527d38 6c933f 82a64e 9ab858 afc96e cfe297")
WATER = palette("193f42 245661 2a6571 357a84 4b9396 6eaea8 91cbc0 c0e3d4")
BAMBOO = palette("614021 7b5428 94682f a67b37 b78b45 c79a52 d8ae64 e6c07c f1cf92 fbda9b")


@lru_cache(None)
def grain(seed, axis):
    rng = random.Random(seed)
    values = [[0] * 16 for _ in range(16)]
    for _ in range(48):
        u, v = rng.randrange(16), rng.randrange(16)
        length = rng.randrange(2, 7) if axis else rng.randrange(1, 4)
        shade = rng.choice([-1, 1])
        for i in range(1 if axis == 'v' else length):
            for j in range(length if axis == 'v' else (1 if axis else rng.randint(1, 2))):
                values[(u + i) % 16][(v + j) % 16] = shade
    return values


def texture(colors, tone, axis='', seed=23):
    layers = [grain(seed + n, axis) for n in range(3)]

    def sample(x, y, z):
        return [colors[tone + layer[u % 16][v % 16]]
                for layer, (u, v) in zip(layers, ((z, y), (x, z), (x, y)))]
    return sample


def wood(tone=4, axis='h', seed=73):
    return texture(WOOD, tone, axis, seed)


def stone(tone, seed=135):
    return texture(STONE, tone, seed=seed)


def jade(tone):
    return texture(JADE, tone, seed=86)


class Sculpture(dict):
    def pixel(self, x, y, z, color):
        self[x, y, z] = [color] * 3

    def box(self, x0, y0, z0, x1, y1, z1, color, top=None, side=None):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1):
                    faces = color(x, y, z) if callable(color) else [color] * 3
                    if top is not None:
                        faces[1] = top
                    if side is not None:
                        faces[0] = side
                    self[x, y, z] = faces

    def rim(self, inset, y, height, cut, color, thickness=None):
        """从正方形四角切掉等腰三角形，可选中空。"""
        for x in range(inset, 16 - inset):
            for z in range(inset, 16 - inset):
                dx, dz = min(x, 15 - x) - inset, min(z, 15 - z) - inset
                if dx + dz < cut:
                    continue
                if thickness and min(dx, dz) >= thickness and dx + dz >= cut + thickness * 3 // 2:
                    continue
                self.box(x, y, z, x + 1, y + height, z + 1, color)

    def layer(self, x, y, z, rows, colors):
        for j, row in enumerate(rows):
            for i, key in enumerate(row):
                if key != ' ':
                    self.pixel(x + i, y, z + j, colors[int(key)])


def bracket():
    v = Sculpture()
    v.box(0, 13, 5, 16, 16, 11, wood(5, 'h', 12))
    v.box(0, 0, 5, 3, 13, 11, wood(5, 'v', 98))
    v.box(0, 15, 4, 16, 16, 12, wood(7, 'h', 81))
    v.box(0, 13, 5, 15, 14, 11, wood(3))
    v.box(0, 0, 4, 1, 15, 12, wood(6, 'v', 61))
    v.box(2, 1, 5, 3, 13, 11, wood(3, 'v'))
    ends = [14, 14, 14, 14, 13, 10, 9, 9, 9, 8, 7, 5, 4]
    for row, end in enumerate(ends[:-1]):
        y = 12 - row
        for x in range(3, end):
            edge = x == end - 1 or x >= ends[row + 1]
            tone = 3 if edge else (4 if (17 * x + 3 * y) % 5 == 0 else 5)
            v.box(x, y, 6, x + 1, y + 1, 10, WOOD[tone])

    # 卷云的坐标从左上角计数。阴线留在木芯上，阳线在两面各浮起一像素。
    def curve(points, tone, raised=True):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                for row in range(min(y0, y1), max(y0, y1) + 1):
                    y = 15 - row
                    if (x, y, 8) not in v:
                        continue
                    if raised:
                        v.box(x, y, 5, x + 1, y + 1, 11, WOOD[tone], top=WOOD[8], side=WOOD[5])
                    else:
                        for z in range(6, 10):
                            v[x, y, z][2] = WOOD[tone]

    curve([(4, 12), (4, 9), (7, 9), (7, 11), (6, 11)], 1, False)
    curve([(8, 7), (8, 4), (12, 4), (12, 6), (10, 6)], 1, False)
    curve([(4, 8), (7, 8), (7, 5)], 2, False)
    curve([(3, 13), (5, 13), (5, 12), (7, 12)], 7)
    curve([(8, 11), (8, 9)], 7)
    curve([(4, 10), (4, 12)], 7)
    curve([(9, 8), (10, 7), (12, 7)], 7)
    curve([(13, 6), (13, 4)], 7)
    curve([(8, 3), (12, 3)], 6)
    curve([(5, 10), (6, 10)], 7)
    curve([(9, 5), (11, 5)], 7)
    for x, y in ((4, 9), (4, 11), (3, 10), (5, 10)):
        v.box(x, y, 5, x + 1, y + 1, 11, WOOD[2])
        for z in (5, 10):
            v[x, y, z][2] = COPPER[6]
    v.box(4, 10, 4, 5, 11, 12, JADE[5], top=JADE[8], side=JADE[2])
    for z in (4, 11):
        v.box(0, 1, z, 1, 3, z + 1, JADE[4], top=JADE[7])
        v.box(13, 15, z, 15, 16, z + 1, JADE[4], top=JADE[6])
    return v


def chime():
    v = Sculpture()
    v.box(6, 15, 7, 10, 16, 9, COPPER[5], COPPER[7])
    v.box(6, 13, 7, 7, 15, 9, COPPER[4])
    v.box(9, 13, 7, 10, 15, 9, COPPER[5])
    v.box(6, 12, 6, 10, 13, 10, JADE[4], JADE[7])
    v.rim(5, 11, 1, 1, jade(5))
    v.rim(5, 9, 2, 0, jade(4))
    v.rim(4, 8, 1, 1, JADE[2])
    v.rim(3, 7, 1, 2, COPPER[4])
    v.rim(3, 6, 1, 2, jade(5), thickness=2)
    for t in (5, 10):
        for x in (5, 10):
            v.pixel(x, 10, t, JADE[6])
            v.pixel(x, 9, t, JADE[3])
        for z in (3, 12):
            v.pixel(t, 7, z, COPPER[7])
            v.pixel(z, 7, t, COPPER[7])
        for x in (7, 8):
            for u, w in ((x, t), (t, x)):
                v.pixel(u, 9, w, COPPER[6])
                v.pixel(u, 10, w, JADE[7])
        for z in (4, 11):
            v.pixel(t, 8, z, JADE[4])
            v.pixel(z, 8, t, JADE[4])
    for z in (3, 12):
        for x in (7, 8):
            v.pixel(x, 6, z, JADE[2])
            v.pixel(z, 6, x, JADE[2])
    v.box(7, 5, 7, 9, 7, 9, COPPER[3])
    v.box(7, 4, 7, 9, 5, 9, RED[3], RED[5])
    v.box(7, 3, 7, 9, 4, 9, RED[1])
    for y, row in enumerate(['  4  ', ' 354 ', '23654', ' 475 ']):
        v.layer(6, y, 8, [row], JADE)
    v.pixel(8, 3, 8, COPPER[7])
    v.pixel(7, 3, 8, RED[4])
    v.pixel(8, 4, 8, RED[4])
    return v


def blind():
    v = Sculpture()
    v.box(0, 14, 7, 16, 16, 9, wood(4), WOOD[6])
    for y in range(6, 14):
        v.box(0, y, 7, 16, y + 1, 8, texture(BAMBOO, 6 if y % 2 else 4, 'h', y + 15))
    for x in (2, 13):
        for y in range(7, 16):
            color = WOOD[4 if y % 2 else 2] if y < 14 else JADE[4]
            v.box(x, y, 7, x + 1, y + 1, 9, color)
        v.pixel(x, 14, 8, COPPER[6])
        v.pixel(x, 15, 8, JADE[6])
        v.pixel(x, 13, 8, JADE[1])
    for x in (5, 10):
        for y in (8, 10, 12):
            v.pixel(x, y, 7, BAMBOO[2])
    v.box(0, 4, 6, 16, 7, 10, texture(BAMBOO, 5, 'h', 151))
    v.box(0, 6, 7, 16, 7, 9, texture(BAMBOO, 7, 'h', 152))
    v.box(0, 4, 6, 16, 5, 10, texture(BAMBOO, 3, 'h', 84))
    for x in (0, 15):
        v.box(x, 4, 6, x + 1, 7, 10, jade(4), JADE[6])
        v.box(x, 5, 7, x + 1, 6, 9, COPPER[5])
    for x in (2, 13):
        v.box(x, 4, 6, x + 1, 7, 10, WOOD[2], WOOD[4])
        v.pixel(x, 5, 9, COPPER[5])
    return v


def bench(left=False, right=False):
    v = Sculpture()
    v.box(0, 6, 3, 16, 7, 13, wood(5, 'h', 31))
    v.box(0, 7, 3, 16, 8, 13, wood(6, 'h', 164))
    for z in (6, 9):
        v.box(0, 7, z, 16, 8, z + 1, wood(3, 'h', 71 + z))
    v.box(0, 5, 4, 16, 6, 12, wood(2))
    for z in (4, 11):
        v.box(0, 4, z, 16, 5, z + 1, wood(5))
    for x, joined in ((0, left), (15, right)):
        if not joined:
            v.box(x, 6, 3, x + 1, 8, 13, wood(5, 'v', 140), WOOD[5])
        if x == 0:
            start, end = (0, 1) if joined else (1, 3)
            brace = end
        else:
            start, end = (15, 16) if joined else (13, 15)
            brace = start - 1
        for z in (4, 10):
            v.box(start, 0, z, end, 1, z + 2, WOOD[2])
            v.box(start, 1, z, end, 4, z + 2, wood(4, 'v', 36 + start))
            v.box(start, 4, z, end, 5, z + 2, JADE[3])
            v.box(start, 5, z, end, 6, z + 2, JADE[5])
        v.box(start, 2, 6, end, 3, 10, wood(4))
        for z in (4, 11):
            if not joined:
                v[2 if x == 0 else 13, 7, z][1] = WOOD[2]
            v.pixel(brace, 3, z, WOOD[4])
    return v


def basin():
    v = Sculpture()
    v.rim(3, 0, 1, 1, stone(4))
    v.rim(2, 1, 1, 2, stone(6))
    v.rim(2, 2, 2, 1, stone(4, 76))
    v.rim(1, 4, 3, 2, stone(5, 31))
    v.rim(1, 6, 1, 2, stone(3))
    v.rim(0, 7, 2, 3, stone(6, 65), thickness=2)
    v.rim(2, 7, 1, 2, texture(WATER, 3, 'h', 9))
    for x, z in [(2, 6), (3, 6), (8, 12), (9, 12), (11, 10), (12, 10),
                 (8, 4), (9, 4), (11, 5), (5, 11), (7, 2), (9, 8)]:
        v.pixel(x, 7, z, WATER[5])
    for t in (1, 14):
        for z in (4, 11):
            v.pixel(z, 5, t, STONE[6])
            v.pixel(t, 5, z, STONE[6])
        for z in (6, 7, 8, 9):
            color = {7: JADE[4], 8: JADE[3]}.get(z, STONE[2])
            for y in (4, 5):
                v.pixel(z, y, t, color)
                v.pixel(t, y, z, color)
        for z in (7, 8):
            for y, k in ((3, 2 if t == 1 else 13), (6, t)):
                v.pixel(z, y, k, STONE[2])
                v.pixel(k, y, z, STONE[2])

    v.layer(3, 8, 7, [' 344 ', '34543', '43612', '443  ', ' 23  '], LEAF)
    v.layer(8, 8, 4, [' 345 ', '35554', '34453', ' 23  '], LEAF)
    v.layer(3, 8, 3, [' 33 ', '3443', ' 23 '], LEAF)
    blossom = PETAL + [COPPER[7], COPPER[8]]
    v.layer(8, 9, 4, ['  3  ', ' 313 ', '31013', ' 313 ', '  3  '], blossom)
    v.layer(8, 10, 4, ['  5  ', ' 484 ', '58985', ' 484 ', '  5  '], blossom)
    v.layer(8, 11, 4, ['     ', ' 6 5 ', '  8  ', ' 5 6 '], blossom)
    return v


def screen(left=False, right=False):
    v = Sculpture()
    for x in (0, 15):
        v.box(x, 1, 7, x + 1, 32, 9, wood(4, 'v', 18 + x))
    for x0, x1 in ((0, 2 if left else 3), (14 if right else 13, 16)):
        v.box(x0, 0, 4, x1, 1, 12, wood(3))
        v.box(x0, 1, 5, x1, 2, 11, wood(5))
        v.box(x0, 2, 6, x1, 3, 10, wood(4))
        v.box(x0, 3, 7, x1, 4, 9, wood(3))
    v.box(0, 30, 7, 16, 32, 9, wood(5, 'h', 189))
    v.box(0, 9, 7, 16, 10, 9, wood(4))
    v.box(0, 4, 7, 16, 5, 9, wood(5))
    panel = 0 if not left else (1 if right else 2)
    with Image.open(Path(__file__).with_name('landscape.png')) as art:
        assert art.size == (42, 20)
        for y in range(20):
            for x in range(14):
                color = art.getpixel((panel * 14 + x, y))
                shade = .94 if y == 0 else .92 if y == 19 else 1
                v.pixel(x + 1, 29 - y, 8, tuple(int(c * shade) for c in color))
    v.box(1, 5, 8, 15, 9, 9, wood(3, 'v', 66))
    for x in (1, 4, 7, 8, 11, 14):
        v.box(x, 5, 7, x + 1, 9, 9, wood(5, 'v', 77))
    for x in (2, 5, 9, 12):
        v.box(x, 6, 8, x + 2, 8, 9, wood(2))
    for start, end in ((0, 0), (13, 15)):
        for y in (9, 30):
            v.box(start, y, 7, start + 3, y + 1, 9, JADE[3])
        v.box(end, 28, 7, end + 1, 31, 9, jade(4))
        v.box(end, 9, 7, end + 1, 11, 9, JADE[4])
        for y in (30, 9):
            for z in (7, 8):
                v[end, y, z][2] = COPPER[6]
    return v
