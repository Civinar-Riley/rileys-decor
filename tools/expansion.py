"""第四批共用的注册名和顺序。生成器不需要另一个仓库或外部素材目录。"""

NS = 'rileys_decor'
STONES = ('cloudstone', 'inkstone')
# 顺序对应 DyeColor.getId()，也是流彩地砖的 color 属性。末列为发光釉面的主色。
COLORS = (
    ('white', '白', 'SNOW', 'e8eeec'), ('orange', '橙', 'COLOR_ORANGE', 'f98729'),
    ('magenta', '品红', 'COLOR_MAGENTA', 'd855ca'), ('light_blue', '淡蓝', 'COLOR_LIGHT_BLUE', '40b6e4'),
    ('yellow', '黄', 'COLOR_YELLOW', 'ffda46'), ('lime', '亮绿', 'COLOR_LIGHT_GREEN', '92d427'),
    ('pink', '粉', 'COLOR_PINK', 'ff91c1'), ('gray', '灰', 'COLOR_GRAY', '575a60'),
    ('light_gray', '淡灰', 'COLOR_LIGHT_GRAY', 'b5bbba'), ('cyan', '青', 'COLOR_CYAN', '25a4ab'),
    ('purple', '紫', 'COLOR_PURPLE', '924bc5'), ('blue', '蓝', 'COLOR_BLUE', '434abe'),
    ('brown', '棕', 'COLOR_BROWN', '885935'), ('green', '绿', 'COLOR_GREEN', '708e36'),
    ('red', '红', 'COLOR_RED', 'c3373b'), ('black', '黑', 'COLOR_BLACK', '191c26'),
)
PATTERNS = (
    ('medallion', '团花', 'Medallion', 'red'), ('octagram', '八角星', 'Octagram', 'blue'),
    ('greek_key', '回纹', 'Greek Key', 'green'), ('pinwheel', '风车', 'Pinwheel', 'purple'),
)
# 位：北东南西（1、2、4、8），1 为同款相邻。旋转六种基本织边覆盖十六种连接。
CARPET_EDGES = {0: '', 1: '_end', 3: '_corner', 5: '_strip', 7: '_edge', 15: '_center'}
MOSAIC_WEIGHTS = (30, 20, 20, 15, 10, 5)


def shape_sets():
    for key in STONES:
        yield from (key, 'polished_' + key, key + '_bricks')
    for color, *_ in COLORS:
        yield color + '_decor_block'


def names():
    def shapes(key, zh, en, wall):
        yield key, zh, en
        base = en.removesuffix('s').removesuffix(' Block')
        yield key + '_stairs', zh + '楼梯', base + ' Stairs'
        yield key + '_slab', zh + '台阶', base + ' Slab'
        if wall:
            yield key + '_wall', zh + '墙', base + ' Wall'

    for key, zh in zip(STONES, ('云纹', '墨纹')):
        en = key.title()
        yield from shapes(key, zh + '石', en, True)
        yield from shapes('polished_' + key, '抛光' + zh + '石', 'Polished ' + en, True)
        yield from shapes(key + '_bricks', zh + '砖', en + ' Bricks', True)
        yield key + '_pillar', zh + '石柱', en + ' Pillar'
        yield 'cracked_' + key + '_bricks', '碎纹' + zh + '砖', 'Cracked ' + en + ' Bricks'
        yield 'chiseled_' + key, '凿制' + zh + '石', 'Chiseled ' + en
    for color, zh, *_ in COLORS:
        yield from shapes(color + '_decor_block', zh + '色饰块', color.replace('_', ' ').title() + ' Decor Block', False)
    yield 'parquet_floor', '拼花木地板', 'Parquet Floor'
    yield 'wood_grain_tile_floor', '仿木纹瓷砖地板', 'Wood Grain Tile Floor'
    yield 'checker_tile_floor', '黑白格地砖', 'Checker Tile Floor'
    for key, zh, en, _ in PATTERNS:
        yield key + '_tile', zh + '地砖', en + ' Tile'
    yield 'prismatic_tile', '流彩地砖', 'Prismatic Tile'
    for key, zh, en, _ in PATTERNS:
        yield key + '_carpet', zh + '地毯', en + ' Carpet'
    yield 'wallpaper_stripe', '条纹墙纸', 'Striped Wallpaper'
    yield 'wallpaper_plaid', '格纹墙纸', 'Plaid Wallpaper'
    yield 'mosaic_decor', '马赛克饰块', 'Mosaic Decor'
    yield 'cushion_red', '绯红蒲团', 'Red Cushion'
    yield 'cushion_teal', '黛青蒲团', 'Teal Cushion'
    yield 'fake_bedrock', '伪基岩', 'Fake Bedrock'
    yield 'missing_texture_block', '纹理丢失方块', 'Missing Texture Block'
    yield 'everflame_core', '长明晶核', 'Everflame Core'


NAMES = tuple(names())
IDS = tuple(key for key, _, _ in NAMES)
assert len(set(IDS)) == len(IDS) == 98
