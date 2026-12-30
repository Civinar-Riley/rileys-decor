"""将像素雕刻烘焙成普通方块模型。只输出外露的面，同一平面上相邻像素共用矩形。

主视图和俯视图保留原来的像素位置。其余外露面按大小拼入 16×16 的细节贴图，
不同变体之间复用相同纹理。游戏端只需原版模型，无方块实体或额外渲染器。
"""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

import porch_art as art


# 从负方向到正方向。正面朝南，雀替的 facing 单独表示伸出的方向。
FACES = (('west', 'east'), ('down', 'up'), ('north', 'south'))
FACING = ('south', 'west', 'north', 'east')
JOINS = {'single': (False, False), 'start': (False, True), 'middle': (True, True), 'end': (True, False)}


def rectangles(pixels):
    """从左上角开始，寻找能完全覆盖且不跨空隙的最大矩形。"""
    while pixels:
        u, v = min(pixels, key=lambda p: (p[1], p[0]))
        area = 0
        width = 16 - u
        for y in range(v, 16):
            if (u, y) not in pixels:
                break
            width = next((x for x in range(width) if (u + x, y) not in pixels), width)
            if width * (y + 1 - v) > area:
                w, h = width, y + 1 - v
                area = w * h
        colors = tuple(pixels.pop((x, y)) for y in range(v, v + h) for x in range(u, u + w))
        yield u, v, w, h, colors


@dataclass(frozen=True)
class Surface:
    name: str
    start: tuple
    end: tuple
    cull: bool
    uv: tuple
    colors: tuple
    view: str

    def face(self, tile, u, v):
        w, h = self.uv[2:]
        x1, y1 = u + w, v + h
        # 原版东西面、南北面和上下面的 UV 展开方向不同。
        if self.name in ('east', 'north'):
            u, x1 = x1, u
        if self.name == 'down':
            v, y1 = y1, v
        result = {'uv': [u, v, x1, y1], 'texture': '#' + tile}
        if self.cull:
            result['cullface'] = self.name
        return result


def surfaces(voxels, half, left, right, front, top):
    planes = defaultdict(dict)
    for pos, colors in voxels.items():
        x, y, z = pos
        if y // 16 != half:
            continue
        for axis, coord in enumerate(pos):
            for sign in (-1, 1):
                neighbor = list(pos)
                neighbor[axis] += sign
                if tuple(neighbor) in voxels:
                    continue
                # 拼缝两侧形状一致，去掉接触面。上下扇在拆分前已经剔除了共同边界。
                if axis == 0 and ((neighbor[0] < 0 and left) or (neighbor[0] > 15 and right)):
                    continue
                uv = ((z, 15 - y % 16), (x, z), (x, 15 - y % 16))[axis]
                planes[axis, sign, coord % 16][uv] = colors[axis]

    for (axis, sign, d), pixels in sorted(planes.items()):
        name = FACES[axis][int(sign > 0)]
        cull = d == (15 if sign == 1 else 0)
        for u, v, w, h, colors in rectangles(pixels):
            start = ((d, 16 - v - h, u), (u, d, v), (u, 16 - v - h, d))[axis]
            end = ((d + 1, 16 - v, u + w), (u + w, d + 1, v + h), (u + w, 16 - v, d + 1))[axis]
            yield Surface(name, start, end, cull, (u, v, w, h), colors, ('', top, front)[axis])


class Tiles:
    def __init__(self):
        self.views = {}
        self.details = []
        self.patches = {}

    def project(self, voxels, half, name, top=False):
        pixels = {}
        for (x, y, z), colors in sorted(voxels.items()):
            if y // 16 == half:
                if top:
                    pixels[x, z] = colors[1]
                else:
                    pixels[x, 15 - y % 16] = colors[2]
        for other, image in self.views.items():
            if pixels == image:
                return other
        self.views[name] = pixels
        return name

    def bind(self, face):
        u, v, w, h = face.uv
        # 每个变体只使用自己的正面与俯视图，避免碰巧同色的像素跨部件引用。
        if face.view:
            pixels = self.views[face.view]
            if all(pixels.get((u + i % w, v + i // w)) == c for i, c in enumerate(face.colors)):
                return face.view, u, v
        key = w, h, face.colors
        if key not in self.patches:
            self.patches[key] = self.pack(w, h, face.colors)
        return self.patches[key]

    def pack(self, w, h, colors):
        for index in range(len(self.details) + 1):
            if index == len(self.details):
                self.details.append({})
            page = self.details[index]
            for v in range(17 - h):
                for u in range(17 - w):
                    if any((u + i % w, v + i // w) in page for i in range(w * h)):
                        continue
                    for i, color in enumerate(colors):
                        page[u + i % w, v + i // w] = color
                    return 'detail_' + str(index + 1), u, v

    def save(self, directory, block):
        pages = dict(self.views)
        for i, page in enumerate(self.details, 1):
            pages[f'detail_{i}'] = page
        for name, pixels in pages.items():
            # 延展边色，缩小采样时避免黑边。所有几何均为实体，贴图无需透明通道。
            while len(pixels) < 256:
                border = {}
                for (x, y), color in pixels.items():
                    for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= u < 16 and 0 <= v < 16 and (u, v) not in pixels:
                            border[u, v] = color
                pixels.update(border)
            image = Image.new('RGB', (16, 16))
            for point, color in pixels.items():
                image.putpixel(point, color)
            image.save(directory / f'{block}_{name}.png')


def bake(block, parts, tiles):
    # 优先打包长条、大面，随后用小面补空位。
    ordered = sorted((face for group in parts.values() for face in group),
                     key=lambda f: (max(f.uv[2:]), len(f.colors)), reverse=True)
    bound = {face: tiles.bind(face) for face in ordered}
    for name, group in parts.items():
        boxes = defaultdict(dict)
        textures = {'particle': f'rileys_decor:block/{block}_front'}
        for face in group:
            tile, u, v = bound[face]
            textures[tile] = f'rileys_decor:block/{block}_{tile}'
            boxes[face.start, face.end][face.name] = face.face(tile, u, v)
        yield name, {'parent': 'minecraft:block/block', 'textures': textures, 'elements': [
            {'from': start, 'to': end, 'faces': faces} for (start, end), faces in boxes.items()
        ]}


def screen_item(models):
    # 在物品模型中把完整的两格屏风等比缩小到一格，背包和手持都能看见脚与顶框。
    result = {'parent': 'minecraft:block/block', 'textures': {}, 'elements': []}
    for half, section in enumerate(('lower', 'upper')):
        model = models[f'mountain_screen_single_{section}']
        result['textures'].update(model['textures'])
        for element in model['elements']:
            copy = {'faces': element['faces']}
            for key in ('from', 'to'):
                x, y, z = element[key]
                copy[key] = [4 + x / 2, 8 * half + y / 2, 4 + z / 2]
            result['elements'].append(copy)
    return result


def generate(assets, blockstate, block_model, item_model):
    directory = Path(assets) / 'textures' / 'block'
    directory.mkdir(parents=True, exist_ok=True)
    # 模型、背包俯角、水平旋转、尺寸、垂直居中偏移。
    specs = {
        'cloud_bracket': (art.bracket, 18, -23, .76, 0),
        'copper_leaf_chime': (art.chime, 16, -24, .88, 0),
        'bamboo_blind': (art.blind, 17, -23, .88, -1.6),
        'mortise_bench': (art.bench, 28, -26, .78, 2.6),
        'water_lily_basin': (art.basin, 36, -28, .76, 1.5),
        'mountain_screen': (art.screen, 10, -17, .92, 0),
    }
    for block, (factory, pitch, yaw, scale, offset) in specs.items():
        joined = block in ('mortise_bench', 'mountain_screen')
        screen = block == 'mountain_screen'
        tiles = Tiles()
        variants = {}
        parts = {}
        for join, (left, right) in (JOINS.items() if joined else [('', (False, False))]):
            voxels = factory(left, right) if joined else factory()
            for half, section in enumerate(('lower', 'upper') if screen else ('',)):
                suffix = '' if join in ('', 'single') else '_' + join
                front = tiles.project(voxels, half, ('upper' if half else 'front') + suffix)
                top = ''
                if block in ('mortise_bench', 'water_lily_basin'):
                    top = tiles.project(voxels, half, 'top' + suffix, top=True)
                model = '_'.join(s for s in (block, join, section) if s)
                parts[model] = list(surfaces(voxels, half, left, right, front, top))
                for index, facing in enumerate(FACING):
                    key = f'facing={facing}'
                    if joined:
                        key += f',left={str(left).lower()},right={str(right).lower()}'
                    if screen:
                        key += f',half={section}'
                    angle = (90 * index + (90 if block == 'cloud_bracket' else 0)) % 360
                    variants[key] = {'model': f'rileys_decor:block/{model}'}
                    if angle:
                        variants[key]['y'] = angle
        models = dict(bake(block, parts, tiles))
        tiles.save(directory, block)
        blockstate(block, {'variants': variants})
        for model, data in models.items():
            block_model(model, data)
        item = screen_item(models) if screen else {'parent': 'rileys_decor:block/' + next(iter(models))}
        item['display'] = {'gui': {'rotation': [pitch, yaw, 0], 'translation': [0, offset, 0], 'scale': [scale] * 3}}
        item_model(block, item)
