"""移植自 Riley Expansion 3.2.2 的石材、饰块、织物和晶核。入口为 build_data.py。"""
from expansion import COLORS, IDS, MOSAIC_WEIGHTS, NAMES, NS, PATTERNS, STONES, shape_sets


def resource(key):
    return f'{NS}:{key}' if key in IDS else f'minecraft:{key}'


def ingredient(key):
    return {'tag': f'{NS}:{key[1:]}'} if key.startswith('#') else {'item': resource(key)}


def recipes(shaped, stonecut):
    data, unlocks = {}, {}

    def save(name, recipe, material):
        filename = name + '.json'
        assert filename not in data
        data[filename] = recipe
        unlocks[filename] = f'#{NS}:{material[1:]}' if material.startswith('#') else resource(material)

    def craft(block, count, rows, materials, *, name=None, category='building', unlock=None):
        keys = {letter: ingredient(key) for letter, key in materials.items()}
        save(name or block, shaped(category, rows, keys, block, count), unlock or next(iter(materials.values())))

    def cut(base, block, count=1):
        save(f'{block}_from_{base}_stonecutting', stonecut(resource(base), block, count), base)

    for base in STONES:
        polished, brick, pillar = 'polished_' + base, base + '_bricks', base + '_pillar'
        craft(polished, 4, ['SS', 'SS'], {'S': base})
        craft(brick, 4, ['SS', 'SS'], {'S': polished})
        craft(pillar, 2, ['S', 'S'], {'S': polished})
        for result in (polished, brick, pillar, 'chiseled_' + base):
            cut(base, result)
        cracked = 'cracked_' + brick
        save(cracked, {'type': 'minecraft:smelting', 'category': 'blocks', 'cookingtime': 200,
                       'experience': 0.1, 'ingredient': ingredient(brick),
                       'result': {'id': resource(cracked), 'count': 1}}, brick)

    for base in shape_sets():
        craft(base + '_stairs', 4, ['#  ', '## ', '###'], {'#': base})
        craft(base + '_slab', 6, ['###'], {'#': base})
        cut(base, base + '_stairs')
        cut(base, base + '_slab', 2)
        if not base.endswith('_decor_block'):
            craft(base + '_wall', 6, ['###', '###'], {'#': base}, category='misc')
            cut(base, base + '_wall')

    for color, *_ in COLORS:
        block = color + '_decor_block'
        for suffix, base in [('dyeing', 'cloudstone'), ('recolor', '#decor_cubes')]:
            save(block + '_from_' + suffix, {
                'type': 'minecraft:crafting_shapeless', 'category': 'building',
                'ingredients': [ingredient(base)] * 8 + [ingredient(color + '_dye')],
                'result': {'id': resource(block), 'count': 8},
            }, base)

    craft('parquet_floor', 4, ['P P', 'P P'], {'P': 'oak_planks'})
    craft('wood_grain_tile_floor', 4, ['TT', 'TT'], {'T': 'brown_glazed_terracotta'})
    for suffix, material in [('decor', 'decor_block'), ('concrete', 'concrete')]:
        craft('checker_tile_floor', 4, ['WB', 'BW'], {'W': 'white_' + material, 'B': 'black_' + material},
              name='checker_tile_floor_from_' + suffix)
    craft('missing_texture_block', 4, ['PB', 'BP'], {'P': 'purple_concrete', 'B': 'black_concrete'})
    for pattern, _, _, dye in PATTERNS:
        craft(pattern + '_carpet', 3, ['WWD'], {'W': 'white_wool', 'D': dye + '_dye'}, category='misc')
        craft(pattern + '_tile', 4, ['CC', 'CC'], {'C': pattern + '_carpet'})
    for style, color in [('stripe', 'brown'), ('plaid', 'red')]:
        craft('wallpaper_' + style, 4, ['PP', 'PD'], {'P': 'paper', 'D': color + '_dye'}, category='misc')
    craft('mosaic_decor', 4, ['D D', 'D D'], {'D': '#decor_blocks'})
    craft('prismatic_tile', 4, ['MM', 'MM'], {'M': 'mosaic_decor'})
    for style, color in [('red', 'red'), ('teal', 'cyan')]:
        craft('cushion_' + style, 2, ['D ', 'WW'], {'W': 'white_wool', 'D': color + '_dye'}, category='misc')
    craft('everflame_core', 1, ['I I', 'ICI', ' A '], {'I': 'iron_ingot', 'C': 'campfire', 'A': 'amethyst_shard'},
          category='misc', unlock='campfire')
    assert len(data) == 168
    return data, unlocks


def tags(block_tags, btag, write):
    soft = [key for key in IDS if key.endswith('_carpet') or key.startswith(('wallpaper_', 'cushion_'))]
    block_tags['mineable/hoe'] = soft
    block_tags['mineable/axe'].append('parquet_floor')
    block_tags['mineable/pickaxe'].extend(key for key in IDS if key not in soft and key != 'parquet_floor')
    block_tags['needs_stone_tool'].append('everflame_core')
    block_tags['needs_diamond_tool'] = ['fake_bedrock']
    for shape in ('stairs', 'slab', 'wall'):
        tag = shape if shape == 'stairs' else shape + 's'
        block_tags.setdefault(tag, []).extend(key for key in IDS if key.endswith('_' + shape))
    block_tags['wool_carpets'] = [key for key in IDS if key.endswith('_carpet')]
    cubes = [color + '_decor_block' for color, *_ in COLORS]
    decor = ['parquet_floor', 'wood_grain_tile_floor', 'checker_tile_floor', 'missing_texture_block']
    decor += [key for key in IDS if '_decor_block' in key]
    for kind in ('block', 'item'):
        write(f'data/{NS}/tags/{kind}/decor_blocks.json', btag(decor))
    write(f'data/{NS}/tags/item/decor_cubes.json', btag(cubes))


# 原仓库只对这三种无合成配方的原料设置自定义 EMC。区间指矿团起点，边缘可越界。
DEPOSITS = {
    'cloudstone': ('stone_ore_replaceables', 24, 5, -16, 96),
    'inkstone': ('deepslate_ore_replaceables', 20, 7, -64, 16),
    'fake_bedrock': (None, 24, 1, -58, -50),
}


def worldgen(write):
    for key, (replaceable, size, chance, low, high) in DEPOSITS.items():
        feature = key + '_ore'
        target = ({'predicate_type': 'minecraft:tag_match', 'tag': 'minecraft:' + replaceable} if replaceable else
                  {'predicate_type': 'minecraft:blockstate_match', 'block_state': {'Name': 'minecraft:deepslate'}})
        write(f'data/{NS}/worldgen/configured_feature/{feature}.json', {
            'type': 'minecraft:ore', 'config': {'size': size, 'discard_chance_on_air_exposure': 0.0,
                'targets': [{'state': {'Name': resource(key)}, 'target': target}]},
        })
        write(f'data/{NS}/worldgen/placed_feature/{feature}.json', {
            'feature': f'{NS}:{feature}', 'placement': [
                {'type': 'minecraft:rarity_filter', 'chance': chance}, {'type': 'minecraft:in_square'},
                {'type': 'minecraft:height_range', 'height': {'type': 'minecraft:uniform',
                    'min_inclusive': {'absolute': low}, 'max_inclusive': {'absolute': high}}},
                {'type': 'minecraft:biome'},
            ],
        })
        write(f'data/{NS}/tags/worldgen/biome/has_{key}.json', {'replace': False, 'values': ['#minecraft:is_overworld']})
        modifier = key if key == 'fake_bedrock' else feature
        write(f'data/{NS}/neoforge/biome_modifier/add_{modifier}.json', {
            'type': 'neoforge:add_features', 'biomes': f'#{NS}:has_{key}',
            'features': f'{NS}:{feature}', 'step': 'underground_ores',
        })
    write(f'data/{NS}/pe_custom_conversions/{NS}.json', {'values': {'before': [
        {'type': 'projecte:item', 'emc_value': 16, 'id': resource(key)} for key in DEPOSITS
    ]}})


def extra_text():
    yield f'entity.{NS}.cushion_seat', '蒲团座位', 'Cushion Seat'
    yield f'block.{NS}.cushion.use', '右键坐下，按潜行键起身', 'Use to sit. Sneak to stand up.'
    yield (f'item.{NS}.everflame_core.desc', '治疗与饱食 %s 格 · 敌对禁刷 %s 格 · 持续压制 %s 格',
           'Healing and food %s blocks · Spawn protection %s · Suppression %s')
    yield (f'item.{NS}.everflame_core.toggle', '空手右键，或潜行持物右键切换开关',
           'Use with an empty hand or sneak-use with an item to toggle.')
    prefix = f'{NS}.config.gameplay'
    yield prefix, '玩法设置', 'Gameplay'
    yield prefix + '.prismatic_tile', '流彩地砖', 'Prismatic Tile'
    yield prefix + '.prismatic_tile.change_chance', '随机刻变色概率', 'Chance to change color per random tick'
    yield prefix + '.everflame_core', '长明晶核', 'Everflame Core'
    for key, zh, en in [
        ('tick_interval_ticks', '光环检查间隔（刻）', 'Aura check interval (ticks)'),
        ('heal_interval_ticks', '治疗间隔（刻）', 'Healing interval (ticks)'),
        ('satiety_interval_ticks', '饱食回复间隔（刻）', 'Food interval (ticks)'),
        ('suppression_interval_ticks', '压制间隔（刻）', 'Suppression interval (ticks)'),
        ('heal_radius', '治疗与饱食半径（格）', 'Healing and food radius (blocks)'),
        ('spawn_block_radius', '禁刷半径（格）', 'Spawn protection radius (blocks)'),
        ('suppression_radius', '压制半径（格）', 'Suppression radius (blocks)'),
        ('burn_radius', '落成灼烧半径（格）', 'Ignition radius on placement (blocks)'),
        ('burn_seconds', '落成灼烧时长（秒）', 'Burn time on placement (seconds)'),
        ('regeneration_seconds', '再生时长（秒）', 'Regeneration duration (seconds)'),
        ('regeneration_amplifier', '再生增幅（0 为 I 级）', 'Regeneration amplifier (0 for level I)'),
        ('satiety_amount', '每次回复饥饿值', 'Food points restored'),
        ('suppression_damage', '每次压制伤害', 'Damage per pulse'),
        ('heal_passive_mobs', '治疗被动生物', 'Heal passive mobs'),
        ('block_spawner_spawns', '阻止刷怪笼和试炼刷怪笼生成敌人', 'Block spawners and trial spawners'),
        ('protect_named_mobs', '保护命名生物', 'Protect named mobs'),
    ]:
        yield prefix + '.everflame_core.' + key, zh, en


def properties(recipes, tags):
    colors = {color + '_decor_block': value for color, _, value, _ in COLORS}
    hues = {key: 'COLOR_' + dye.upper() for key, _, _, dye in PATTERNS}
    maps = {'parquet_floor': 'WOOD', 'wood_grain_tile_floor': 'TERRACOTTA_BROWN', 'fake_bedrock': 'COLOR_BLACK',
            'missing_texture_block': 'COLOR_MAGENTA', 'wallpaper_stripe': 'SAND', 'wallpaper_plaid': 'COLOR_RED',
            'cushion_red': 'COLOR_RED', 'cushion_teal': 'COLOR_CYAN', 'everflame_core': 'COLOR_CYAN',
            'prismatic_tile': '随 color 属性变化'}
    for key, zh, en in NAMES:
        form, states = 'Block', {}
        base = key.removesuffix('_slab').removesuffix('_stairs').removesuffix('_wall')
        material = maps.get(key, colors.get(base, 'STONE'))
        if 'cloudstone' in key or 'inkstone' in key:
            material = 'QUARTZ' if 'cloudstone' in key else 'DEEPSLATE'
        if key.removesuffix('_tile') in hues:
            material = hues[key[:-5]].replace('COLOR_', 'TERRACOTTA_')
        textures = {'all': base}
        if key.endswith('_pillar'):
            form, states = 'RotatedPillarBlock', {'axis': list('xyz')}
            textures = {'side': key, 'end': key + '_end'}
        elif key.endswith('_slab'):
            form, states = 'SlabBlock', {'type': ['top', 'bottom', 'double']}
        elif key.endswith('_stairs'):
            form, states = 'StairBlock', {'facing': ['north', 'east', 'south', 'west'], 'half': ['top', 'bottom'],
                                         'shape': ['straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right']}
        elif key.endswith('_wall'):
            form, states = 'WallBlock', {side: ['none', 'low', 'tall'] for side in ('north', 'south', 'east', 'west')}
            states['up'] = [False, True]
        elif key.endswith('_carpet'):
            form = 'PatternCarpetBlock'
            states = {side: [False, True] for side in ('north', 'south', 'east', 'west')}
            material = hues[key.removesuffix('_carpet')]
        elif key.startswith('cushion_'):
            form = 'CushionBlock'
            textures = {'top': key + '_top', 'side': key + '_side'}
        elif key == 'prismatic_tile':
            form, states = 'PrismaticTileBlock', {'color': list(range(16))}
            textures = {str(i): f'{key}_{i}' for i in range(16)}
        elif key == 'mosaic_decor':
            textures = {str(i): f'{key}_{i}' for i in range(len(MOSAIC_WEIGHTS))}
        elif key == 'everflame_core':
            form, states = 'EverflameCoreBlock', {'enabled': [False, True]}
            textures = {face: key + '_' + face for face in ('top', 'side', 'bottom', 'top_off', 'side_off')}
        water = form in ('StairBlock', 'SlabBlock', 'WallBlock')
        if water:
            states['waterlogged'] = [False, True]
        tool = next(tool for tool in ('pickaxe', 'axe', 'hoe') if key in tags['mineable/' + tool])
        hardness, resistance, sound = 1.5, 6.0, 'STONE'
        if tool == 'hoe':
            hardness = resistance = 0.8 if key.startswith('wallpaper') else 0.1
            sound = 'WOOL'
        elif tool == 'axe':
            hardness, resistance, sound = 2.0, 3.0, 'WOOD'
        elif key == 'everflame_core':
            hardness, sound = 3.5, 'METAL'
        elif key == 'fake_bedrock':
            hardness, resistance = 55.0, 1200.0
        yield {
            'id': key, 'zh_cn': zh, 'en_us': en, 'batch': 4, 'block_class': form,
            'hardness': hardness, 'explosion_resistance': resistance,
            'tool': {'preferred': tool, 'mineable_tag': 'minecraft:mineable/' + tool,
                     'requires_correct_tool_for_drops': tool == 'pickaxe', 'needs_stone_tool': key == 'everflame_core',
                     'needs_diamond_tool': key == 'fake_bedrock'},
            'sound': sound, 'light_level': {'enabled': 15, 'disabled': 4} if key == 'everflame_core' else 5 if base in colors else 0,
            'flammable': tool == 'axe' or form in ('CushionBlock', 'PatternCarpetBlock'), 'map_color': material,
            'render_layer': 'solid', 'occludes': not water and form not in ('CushionBlock', 'PatternCarpetBlock'),
            'waterlogged': water, 'push_reaction': 'DESTROY' if form == 'CushionBlock' else 'NORMAL', 'state_properties': states,
            'textures': {'all': 'minecraft:block/bedrock'} if key == 'fake_bedrock' else
                        {face: f'{NS}:block/{tex}' for face, tex in textures.items()},
            'drops': '双层掉落 2 个，单层掉落 1 个' if form == 'SlabBlock' else '自身 ×1',
            'recipe': [name[:-5] for name, rec in recipes.items() if rec['result']['id'] == resource(key)] or '主世界自然生成',
        }
