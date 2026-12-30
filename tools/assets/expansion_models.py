"""第四批模型。沿用原版的台阶、楼梯、墙与柱子，拼毯旋转六种收边。"""
from collections import defaultdict

from expansion import CARPET_EDGES, COLORS, IDS, MOSAIC_WEIGHTS, NS
from porch_models import surfaces

DIRECTIONS = ('north', 'east', 'south', 'west')


def path(key):
    return f'{NS}:block/{key}'


def model(parent, **textures):
    return {'parent': 'minecraft:block/' + parent, 'textures': {slot: path(key) for slot, key in textures.items()}}


def variant(key, rotation=0, **values):
    entry = {'model': path(key), **values}
    if rotation:
        entry['y'] = rotation
    return entry


def wall(key, state, block):
    texture = key.removesuffix('_wall')
    parts = [{'when': {'up': 'true'}, 'apply': variant(key + '_post')}]
    block(key + '_post', model('template_wall_post', wall=texture))
    for height, part in [('low', 'side'), ('tall', 'side_tall')]:
        name = key + '_' + part
        block(name, model('template_wall_' + part, wall=texture))
        for i, facing in enumerate(DIRECTIONS):
            parts.append({'when': {facing: height}, 'apply': variant(name, i * 90, uvlock=True)})
    state(key, {'multipart': parts})
    block(key + '_inventory', model('wall_inventory', wall=texture))


def carpet(key, state, block):
    variants = {}
    for mask, suffix in CARPET_EDGES.items():
        name = key + suffix
        block(name, model('carpet', wool=name))
        for turn in range(4):
            bits = ((mask << turn) | (mask >> (4 - turn))) & 15
            props = ','.join(f'{side}={str(bool(bits & (1 << i))).lower()}' for i, side in enumerate(DIRECTIONS))
            variants.setdefault(props, variant(name, turn * 90))
    assert len(variants) == 16
    state(key, {'variants': variants})


def cushion():
    # 使用原作的九片轮廓。先在整像素网格合并外露面，再压薄上下滚边，剔除内部共面片。
    voxels = {}
    for y, inset in enumerate((2, 1, 1, 2)):
        for x in range(inset, 16 - inset):
            for z in range(inset, 16 - inset):
                if 3 <= x < 13 or 3 <= z < 13:
                    voxels[x, y, z] = (0, 0, 0)
    heights = (0, 0.5, 2, 3.5, 4)
    side_v = (16, 15, 13.5, 12, 11)
    boxes = defaultdict(dict)
    for face in surfaces(voxels, 0, False, False, '', ''):
        x, y, z = face.start
        u, v, w = face.end
        if face.name in ('up', 'down'):
            desc = {'uv': [x, z, u, w], 'texture': '#top'}
        else:
            a, b = (z, w) if face.name in ('west', 'east') else (x, u)
            desc = {'uv': [a, side_v[v], b, side_v[y]], 'texture': '#side'}
        if face.cull:
            desc['cullface'] = face.name
        boxes[(x, heights[y], z), (u, heights[v], w)][face.name] = desc
    return {'parent': 'minecraft:block/block', 'textures': {'particle': '#top'}, 'elements': [
        {'from': start, 'to': end, 'faces': faces} for (start, end), faces in boxes.items()
    ]}


def generate(state, block, item, stairs_state):
    block('cushion', cushion())
    for key in IDS:
        inventory = key
        if key.endswith('_stairs'):
            base = key.removesuffix('_stairs')
            stairs_state(key)
            for suffix, parent in [('', 'stairs'), ('_inner', 'inner_stairs'), ('_outer', 'outer_stairs')]:
                block(key + suffix, model(parent, side=base, bottom=base, top=base))
        elif key.endswith('_slab'):
            base = key.removesuffix('_slab')
            for suffix, parent in [('', 'slab'), ('_top', 'slab_top')]:
                block(key + suffix, model(parent, side=base, bottom=base, top=base))
            state(key, {'variants': {'type=bottom': variant(key), 'type=top': variant(key + '_top'),
                                     'type=double': variant(base)}})
        elif key.endswith('_wall'):
            wall(key, state, block)
            inventory += '_inventory'
        elif key.endswith('_pillar'):
            block(key, model('cube_column', end=key + '_end', side=key))
            block(key + '_horizontal', model('cube_column_horizontal', end=key + '_end', side=key))
            state(key, {'variants': {'axis=y': variant(key), 'axis=z': variant(key + '_horizontal', x=90),
                                     'axis=x': variant(key + '_horizontal', 90, x=90)}})
        elif key.endswith('_carpet'):
            carpet(key, state, block)
        elif key == 'mosaic_decor':
            variants = []
            for i, weight in enumerate(MOSAIC_WEIGHTS):
                name = f'{key}_{i}'
                block(name, model('cube_all', all=name))
                variants.append(variant(name, weight=weight))
            state(key, {'variants': {'': variants}})
            inventory += '_0'
        elif key == 'prismatic_tile':
            variants = {}
            for i in range(len(COLORS)):
                name = f'{key}_{i}'
                block(name, model('cube_all', all=name))
                variants[f'color={i}'] = variant(name)
            state(key, {'variants': variants})
            inventory += '_0'
        elif key == 'everflame_core':
            state(key, {'variants': {'enabled=true': variant(key), 'enabled=false': variant(key + '_off')}})
            for suffix in ('', '_off'):
                block(key + suffix, model('cube_bottom_top', side=key + '_side' + suffix,
                                          top=key + '_top' + suffix, bottom=key + '_bottom'))
        else:
            state(key, {'variants': {'': variant(key)}})
            if key.startswith('cushion_'):
                block(key, {'parent': path('cushion'), 'textures': {'top': path(key + '_top'), 'side': path(key + '_side')}})
            elif key == 'fake_bedrock':
                block(key, {'parent': 'minecraft:block/bedrock'})
            else:
                block(key, model('cube_all', all=key))
        item(key, {'parent': path(inventory)})
