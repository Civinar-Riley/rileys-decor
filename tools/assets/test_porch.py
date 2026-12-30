"""从最终模型和 PNG 还原表面，检查 UV、模型旋转、拼缝、物品与两格屏风的分界。"""
import json
import unittest
from functools import lru_cache
from pathlib import Path

from PIL import Image

import porch_art as art


ASSETS = Path(__file__).resolve().parents[2] / 'src/main/resources/assets/rileys_decor'
FACES = {'west': (-1, 0, 0), 'east': (1, 0, 0), 'down': (0, -1, 0), 'up': (0, 1, 0),
         'north': (0, 0, -1), 'south': (0, 0, 1)}
ANGLES = {'south': 0, 'west': 90, 'north': 180, 'east': 270}
BLOCKS = {'cloud_bracket': art.bracket, 'copper_leaf_chime': art.chime, 'bamboo_blind': art.blind,
          'water_lily_basin': art.basin, 'mortise_bench': art.bench, 'mountain_screen': art.screen}


def read(path):
    return json.loads((ASSETS / path).read_text(encoding='utf-8'))


@lru_cache(None)
def texture(name):
    assert name.startswith('rileys_decor:block/')
    with Image.open(ASSETS / 'textures' / (name.split(':')[1] + '.png')) as png:
        assert png.size == (16, 16) and png.mode == 'RGB', name
        return png.copy()


def pixels(element, face, data, textures):
    x0, y0, z0 = element['from']
    x1, y1, z1 = element['to']
    u0, v0, u1, v1 = data['uv']
    assert all(0 <= c <= 16 for c in data['uv'])
    width, height = abs(u1 - u0), abs(v1 - v0)
    assert (width, height) == {
        'west': (z1 - z0, y1 - y0), 'east': (z1 - z0, y1 - y0),
        'up': (x1 - x0, z1 - z0), 'down': (x1 - x0, z1 - z0),
        'north': (x1 - x0, y1 - y0), 'south': (x1 - x0, y1 - y0),
    }[face], element
    image = texture(textures[data['texture'][1:]])
    for j in range(height):
        for i in range(width):
            pos = {
                'west': (x0, y1 - 1 - j, z0 + i), 'east': (x1 - 1, y1 - 1 - j, z1 - 1 - i),
                'up': (x0 + i, y1 - 1, z0 + j), 'down': (x0 + i, y0, z1 - 1 - j),
                'north': (x1 - 1 - i, y1 - 1 - j, z0), 'south': (x0 + i, y1 - 1 - j, z1 - 1),
            }[face]
            u = u0 + i if u1 > u0 else u0 - i - 1
            v = v0 + j if v1 > v0 else v0 - j - 1
            yield (*pos, *FACES[face]), image.getpixel((u, v))


@lru_cache(None)
def decode(name):
    model = read('models/' + name.split(':')[1] + '.json')
    if 'elements' not in model:
        return decode(model['parent'])
    assert model['parent'] == 'minecraft:block/block'
    texture(model['textures']['particle'])
    result = {}
    for e in model['elements']:
        assert all(0 <= a < b <= 16 for a, b in zip(e['from'], e['to']))
        if name == 'rileys_decor:item/mountain_screen':
            for key in ('from', 'to'):
                x, y, z = e[key]
                e[key] = [int(x * 2 - 8), int(y * 2), int(z * 2 - 8)]
        for face, data in e['faces'].items():
            assert data.get('cullface', face) == face
            for key, color in pixels(e, face, data, model['textures']):
                assert key not in result, (name, 'duplicate surface', key)
                result[key] = color
    return result


def expected(voxels):
    for (x, y, z), color in voxels.items():
        for dx, dy, dz in FACES.values():
            if (x + dx, y + dy, z + dz) not in voxels:
                yield (x, y, z, dx, dy, dz), color[0 if dx else 1 if dy else 2]


class PorchModels(unittest.TestCase):
    def test_all_tiles_are_drawn(self):
        for block in BLOCKS:
            tiles = {p.stem for p in (ASSETS / 'textures/block').glob(block + '_*.png')}
            used = set()
            for path in (ASSETS / 'models/block').glob(block + '*.json'):
                model = json.loads(path.read_text(encoding='utf-8'))
                for element in model['elements']:
                    for data in element['faces'].values():
                        name = model['textures'][data['texture'][1:]]
                        used.add(name.split('/')[-1])
            self.assertEqual(tiles, used, block)

    def test_landscape_across_both_seams(self):
        # 去掉每扇一像素木框后还原整幅画，画心首末行有压边的阴影。
        with Image.open(Path(__file__).with_name('landscape.png')) as source:
            for i, part in enumerate(('start', 'middle', 'end')):
                for section, rows in (('upper', range(14)), ('lower', range(14, 20))):
                    faces = decode(f'rileys_decor:block/mountain_screen_{part}_{section}')
                    for y in rows:
                        for x in range(14):
                            color = source.getpixel((i * 14 + x, y))
                            shade = .94 if y == 0 else .92 if y == 19 else 1
                            self.assertEqual(faces[x + 1, (29 - y) % 16, 8, 0, 0, 1],
                                             tuple(int(c * shade) for c in color))

    def test_blind_and_seat_edges(self):
        blind = decode('rileys_decor:block/bamboo_blind')
        for y in range(4, 16):
            for x in (0, 15):
                self.assertIn((x, y, 9 if y < 7 else 8 if y >= 14 else 7, 0, 0, 1), blind)
        for part, edge in [('start', 15), ('middle', 0), ('middle', 15), ('end', 0)]:
            bench = decode('rileys_decor:block/mortise_bench_' + part)
            for z in range(3, 13):
                color = bench[edge, 7, z, 0, 1, 0]
                self.assertEqual(color in art.WOOD[2:5], z in (6, 9), '凳面板缝应贯穿拼接处')

    def compare(self, actual, source):
        for face, color in expected(source):
            self.assertEqual(actual.pop(face, None), color, f'Missing or miscolored {face}')
        self.assertFalse(len(actual), f'Extra surface {next(iter(actual), None)}')

    def test_items(self):
        for block, factory in BLOCKS.items():
            with self.subTest(block=block):
                self.compare(dict(decode('rileys_decor:item/' + block)), factory())

    def test_rows(self):
        for block, factory in BLOCKS.items():
            variants = read(f'blockstates/{block}.json')['variants']
            joined = block in ('mortise_bench', 'mountain_screen')
            screen = block == 'mountain_screen'
            seen = set()
            for length in range(1, 5 if joined else 2):
                for facing, angle in ANGLES.items():
                    with self.subTest(block=block, length=length, facing=facing):
                        actual, source = {}, {}
                        for i in range(length):
                            key = 'facing=' + facing
                            left, right = i > 0, i < length - 1
                            if joined:
                                key += f',left={str(left).lower()},right={str(right).lower()}'
                            voxels = factory(left, right) if joined else factory()
                            source.update({(x + i * 16, y, z): c for (x, y, z), c in voxels.items()})
                            for h, suffix in enumerate((',half=lower', ',half=upper') if screen else ('',)):
                                entry = variants[key + suffix]
                                seen.add(key + suffix)
                                self.assertEqual(entry.get('y', 0), (angle + (90 if block == 'cloud_bracket' else 0)) % 360)
                                self.assertFalse(entry.get('uvlock') or entry.get('x'))
                                for (x, y, z, *normal), color in decode(entry['model']).items():
                                    actual[x + 16 * i, y + 16 * h, z, *normal] = color
                        self.compare(actual, source)
            self.assertEqual(seen, set(variants))


if __name__ == '__main__':
    unittest.main()
