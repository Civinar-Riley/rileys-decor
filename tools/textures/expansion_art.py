"""第四批 16×16 像素画。石脉在环面取样，砖缝只占一边，毯面与釉砖共用纹样。"""
from math import cos, sin, tau
from pathlib import Path
from random import Random

from PIL import Image

from expansion import CARPET_EDGES, COLORS, PATTERNS, STONES


def rgb(color):
    return tuple(bytes.fromhex(color))


def shade(color, amount):
    return tuple(max(0, min(255, round(c + amount))) for c in color)


def pixels(fn):
    image = Image.new('RGB', (16, 16))
    image.putdata([fn(x, y) for y in range(16) for x in range(16)])
    return image


def noise(seed):
    rng = Random(seed)
    values = [rng.uniform(-1, 1) for _ in range(256)]
    return lambda x, y: values[(y % 16) * 16 + x % 16]


def quarter(rows, spin=False):
    # 左上角八行，镜像成团花 / 星纹 / 回纹，或顺时针旋转成风车。
    assert len(rows) == 8 and all(len(row) == 8 for row in rows)

    def read(x, y):
        if spin:
            while x > 7 or y > 7:
                x, y = y, 15 - x
        else:
            x, y = min(x, 15 - x), min(y, 15 - y)
        return rows[y][x]
    return read


# 边缘的半菱、花瓣和折线在相邻四角组成一朵完整的副花。
PATTERN = {
    'medallion': quarter((
        '*+t....o',
        '+t....oX',
        't.OO.oXO',
        '..OXoXO+',
        '...oX+oo',
        '..oX+oX*',
        '.oXOoX*o',
        'oXO+o*o+',
    )),
    'octagram': quarter((
        '*o.....X',
        'o.....XX',
        '..XX.XXO',
        '..XXXOO+',
        '...XO++o',
        '..XO+oX*',
        '.XXO+X*o',
        'XXO+o*o+',
    )),
    'greek_key': quarter((
        '*o...X..',
        'o.XXXX.X',
        '.X.....X',
        '.X.XXX.X',
        '.X.X...X',
        'XX.X.XXX',
        '.....X.o',
        '.XXXXXo*',
    )),
    'pinwheel': quarter((
        '*t.....+',
        't..ooXXO',
        '..oXXOX+',
        '.o.oXXO+',
        '.o..oXO+',
        '.X...oO+',
        '.X....o*',
        '+O++++*X',
    ), spin=True),
}
# 胎色、细线、主色、花瓣、留白、花蕊、叶片。织毯的亮丝与釉砖的深描边互换明暗。
TILE = {
    'medallion': 'e8dcc3 703835 9b4341 d57455 fff2ce dba75d 518477',
    'octagram': 'dce1dc 354664 395a84 638fb5 fbf0d2 d79e51 648989',
    'greek_key': 'e6e0c6 385950 397065 77a384 f8f1d6 cf9251 678772',
    'pinwheel': 'ede0d4 583c65 825080 b983a0 f9edca d4964a 4e8f8a',
}
RUG = {
    'medallion': '8e2934 551e30 e78b60 c54642 f7c576 ffe4a4 538e73',
    'octagram': '26395d 142741 e2a545 b86f3f f3d28e fff0c7 71b1b4',
    'greek_key': '21574e 113f3b edce87 b6894c 8bc1a0 ffe1a2 5e9582',
    'pinwheel': '583764 342046 eebc7c c48368 da93a4 fff0b5 5ba7a3',
}


def pattern(key, joined=None):
    rug = joined is not None
    palette = {k: rgb(v) for k, v in zip('.oXO+*t', (RUG if rug else TILE)[key].split())}
    symbol = PATTERN[key]
    fleck = noise(78)

    def pixel(x, y):
        color = palette[symbol(x, y)]
        if rug:
            # 纹样和织边均有四重旋转对称性，转动模型时不会在接缝处翻转经纬。
            distances = (y, 15 - x, 15 - y, x)
            depth = min((d for i, d in enumerate(distances) if not joined & (1 << i)), default=16)
            if depth == 0:
                return palette['*' if x in (0, 15) and y in (0, 15)
                               else 'X' if min(abs(x - 7.5), abs(y - 7.5)) % 2 < 1 else 'o']
            if depth == 1:
                color = shade(color, -16)
            u, v = sorted((min(x, 15 - x), min(y, 15 - y)))
            return shade(color, (3 if (u + v) % 2 else -3) + 2 * fleck(u, v))
        return shade(color, 4 * fleck(x, y))
    return pixels(pixel)


STONE_PALETTE = {
    'cloudstone': 'c8d0cd d9ddda 899ba0 9caca9 74898e eff1e6 b7aa86',
    'inkstone': '394150 343d49 19202d 27303b 171c29 748290 8c7955',
}


def stone_textures(key):
    cloud = key == 'cloudstone'
    base, polished, mortar, carved, shadow, highlight, brass = map(rgb, STONE_PALETTE[key].split())
    grain = noise(390 if cloud else 640)

    def veins(x, y, smooth=False):
        # 斜向的两股石脉都以整块为周期，跨边后仍沿同一方向延伸。
        u, v = tau * x / 16, tau * y / 16
        phase = u + (v if cloud else -v) + 0.65 * sin(2*v) + 0.44 * cos(u - 2*v)
        band = cos(phase) + 0.41 * sin(phase * 2 + u)
        grain_value = grain(x, y) + grain(x - 1, y) * 0.35 + grain(x, y - 1) * 0.45
        amount = (2.8 if smooth else 5.8) * grain_value + (3.2 if smooth else 6.0) * band
        if abs(band + 0.16) < 0.20:
            amount += (-10 if cloud else 11) if smooth else (-14 if cloud else 14)
        elif abs(band + 0.44) < 0.14:
            amount += 6
        return shade(polished if smooth else base, amount)

    yield key, pixels(veins)
    yield 'polished_' + key, pixels(lambda x, y: veins(x, y, True))

    def bricks(x, y):
        # 灰缝放在一块砖的右边和下边，楼梯、半砖与整块齐缝。
        u, v = (x + (8 if y >= 8 else 0)) % 16, y % 8
        if u == 15 or v == 7:
            return shade(mortar, grain(x, y) * 4)
        bevel = 13 if u == 0 or v == 0 else -11 if u == 14 or v == 6 else 0
        return shade(veins(x, y, True), bevel - 7 + 6 * grain(x // 3, y // 2))

    brick = pixels(bricks)
    yield key + '_bricks', brick
    cracked = brick.copy()
    for x, y in ((4, 0), (4, 1), (5, 2), (5, 3), (6, 4), (5, 5), (5, 6), (7, 4), (8, 3),
                 (12, 8), (11, 9), (11, 10), (12, 11), (12, 12), (13, 13), (13, 14), (10, 10), (9, 11)):
        cracked.putpixel((x, y), shade(shadow, grain(x, y) * 10))
        if cracked.getpixel((x+1, y)) == brick.getpixel((x+1, y)):
            cracked.putpixel((x+1, y), shade(brick.getpixel((x+1, y)), 9))
    yield 'cracked_' + key + '_bricks', cracked

    def flute(x, y):
        levels = (10, 3, -4, -18, 12, 0, -9, -24, 10, 2, -4, -18, 12, 0, -9, -24)
        return shade(base, levels[x] + 4 * grain(x, y) + 3 * grain(x, y // 4))

    yield key + '_pillar', pixels(flute)
    seal = quarter((
        'O+..XX..',
        '+.XX..XX',
        '.X.oOOo.',
        '.Xo.XX.o',
        'X.OX..X.',
        'X.OX.*X.',
        '.Xo.XX.*',
        '.X.o..**',
    ))
    scroll = quarter((
        'Xo+....*',
        'o+.XXXX.',
        '+.X++++X',
        '.X+....+',
        '.X+.XXX.',
        '.X+X++X.',
        '.X+X.XX.',
        '*.X+.o..',
    ))
    for name, read in ((key + '_pillar_end', seal), ('chiseled_' + key, scroll)):
        colors = {'.': base, 'o': shadow, 'X': carved, 'O': polished, '+': highlight, '*': brass}
        yield name, pixels(lambda x, y: shade(colors[read(x, y)], grain(x, y) * 4))


def floor_textures():
    grain = noise(42)

    def parquet(x, y):
        # 每组两块 4×8 榫片，邻组的木纹转九十度。
        bx, by = x // 8, y // 8
        u, v = (x % 8, y % 8) if bx == by else (y % 8, 7 - x % 8)
        tone = ('ae6b3f', '98532f', 'a96438', 'bd7b48', '985931', 'b16b3a', 'bc7a4a', '9e5e39')
        color = rgb(tone[(bx * 2 + by) * 2 + v // 4])
        if u == 7 or v % 4 == 3:
            return shade(color, -25)
        return shade(color, 7 * grain(x, y) + 5 * grain(u // 3, v) + (13 if v % 4 == 0 else 0))

    def wood_tile(x, y):
        # 釉面木纹：宽板错缝，深浅年轮带一枚节疤。
        u, v = (x + 8 * (y // 8)) % 16, y % 8
        if u == 15 or v == 7:
            return shade(rgb('786458'), 3 * grain(x, y))
        knot = abs((u - 5) * 0.5) + abs(v - 3)
        shade_by = 5 * sin(0.4 * u + 2 * v) + 4 * grain(x, y) + (2, 11, -7, 3, 9, -6, -14)[v]
        if y < 8 and knot < 2.5:
            shade_by = -25 if knot < 1 else 13 if knot < 2 else -6
        if u == 0 or v == 0:
            shade_by += 14
        return shade(rgb('c09973' if y < 8 else 'b78b68'), shade_by)

    def checker(x, y):
        color = rgb('e4e3da' if (x // 8 + y // 8) % 2 == 0 else '34343b')
        tone = 11 if min(x % 8, y % 8) == 0 else -13 if max(x % 8, y % 8) == 7 else 0
        return shade(color, tone + grain(x, y) * 3)

    yield 'parquet_floor', pixels(parquet)
    yield 'wood_grain_tile_floor', pixels(wood_tile)
    yield 'checker_tile_floor', pixels(checker)

    for i, (key, _, _, base) in enumerate(COLORS):
        color = rgb(base)

        def glow(x, y):
            # 柔和的横斜亮带跨越边缘，不加单块亮框，半砖与转角保持同样纹理。
            band = (x + y + round(1.7 * sin(tau * y / 16))) % 16
            value = (1, 2, 3, 4, 6, 7, 5, 3, 1, 0, -1, -3, -5, -4, -3, -1)[band]
            return shade(color, value + 2.5 * grain(x, y))

        def glaze(x, y):
            light = (x + y) % 16
            tone = 13 if light in (4, 5) else 5 if light in (3, 6, 9) else -3
            if x == 15 or y == 15:
                tone = -15
            elif x == 0 or y == 0:
                tone = 8
            return shade(color, tone + 2 * grain(x, y))

        yield key + '_decor_block', pixels(glow)
        yield 'prismatic_tile_' + str(i), pixels(glaze)


def cushion_textures():
    # 缎面中央的绣结、八角织带与四角包线共用同一像素密度。
    knot = quarter((
        '........',
        '...ooooo',
        '..o*X*X*',
        '.o*o::::',
        '.oX:OO:X',
        '.o*:O:XO',
        '.oX::Xo:',
        '.o*:XO:+',
    ))
    for key, cloth in [('red', '651f2a 892932 491a22 c14b43'), ('teal', '19454b 236465 14333e 36918b')]:
        colors = dict(zip('.:oOX*+', map(rgb, (cloth + ' c47838 e6ac58 ffda89').split())))

        def top(x, y):
            return shade(colors[knot(x, y)], 3 if (x + y) % 2 else -3)

        def side(x, y):
            if y < 11 or y == 15:
                return colors['o']
            symbol = ('X', 'O', ':', '.')[y - 11]
            if y == 11 and x % 2:
                symbol = '*'
            if y == 13 and x % 4 == 1:
                symbol = 'X'
            return shade(colors[symbol], (x % 3 - 1) * 4)

        yield f'cushion_{key}_top', pixels(top)
        yield f'cushion_{key}_side', pixels(side)


def core_textures():
    bronze = {'_': '302528', '.': '483639', 't': '745040', 'T': 'ae7653', 'b': 'e1ad68',
              'v': '325457', 'V': '53817a', 'a': '7caa90'}
    light = {'o': '237382', 'x': '2dbdc8', 'X': '74edf0', '*': 'dcfff6'}
    dark = {'o': '223c47', 'x': '34535e', 'X': '49666a', '*': '739490'}
    top = quarter((
        'tT.VV.Tb',
        'Tb.t.Ttt',
        '..VVT._o',
        'VtVt._ox',
        'V.T._oxX',
        '.T._oxX*',
        'Tt_oxX**',
        'btoxX***',
    ))
    bottom = quarter((
        'tT.VV.Tb',
        'Tb.t.Ttt',
        '..VVT...',
        'VtVt..tt',
        'V.T..tTT',
        '.T..tT..',
        'Tt.tT.tt',
        'bt.tT.tV',
    ))
    side = (
        'tT.VV.Tb',
        'Tb.t.Ttt',
        '..Ttt._o',
        'VtV._.ox',
        'V.V._oxX',
        '.Tt.oxXX',
        'Tt_oX*X*',
        'bt_oxX**',
        'Tt_ox***',
        '.T._oxX*',
        'V.V._oxX',
        'VtVt._ox',
        '..Ttt._o',
        'Tb.t.Ttt',
        'tT.VV.Tb',
        '________',
    )
    metal = noise(110)
    for suffix, glow in [('', light), ('_off', dark)]:
        palette = {k: rgb(v) for k, v in {**bronze, **glow}.items()}
        yield 'everflame_core_top' + suffix, pixels(lambda x, y: shade(palette[top(x, y)], metal(x, y) * 3))
        yield 'everflame_core_side' + suffix, pixels(lambda x, y: shade(palette[side[y][min(x, 15 - x)]], metal(x, y) * 3))
    yield 'everflame_core_bottom', pixels(lambda x, y: shade(palette[bottom(x, y)], metal(x, y) * 4))


def textures():
    for key in STONES:
        yield from stone_textures(key)
    yield from floor_textures()
    for key, *_ in PATTERNS:
        yield key + '_tile', pattern(key)
        for joined, suffix in CARPET_EDGES.items():
            yield key + '_carpet' + suffix, pattern(key, joined)
    yield from cushion_textures()
    yield from core_textures()


def save(directory):
    for key, image in textures():
        image.save(Path(directory) / (key + '.png'))
