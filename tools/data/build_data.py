# -*- coding: utf-8 -*-
"""生成《莱利的装饰模组 / Riley's Décor》数据文件：配方、战利品表、标签、语言、方块属性 JSON 与打包 zip。
运行：python build_data.py
"""
import json
import os
import zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
NS = "rileys_decor"


def w(rel, obj):
    path = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def item(i):
    return {"item": i}


def tag(t):
    return {"tag": t}


def shaped(category, pattern, key, result, count):
    return {
        "type": "minecraft:crafting_shaped",
        "category": category,
        "pattern": pattern,
        "key": key,
        "result": {"id": f"{NS}:{result}", "count": count},
    }


def stonecut(ingredient, result, count):
    return {
        "type": "minecraft:stonecutting",
        "ingredient": {"item": ingredient},
        "result": {"id": f"{NS}:{result}", "count": count},
    }


# ---------------------------------------------------------------- 配方（16 条：12 有序 + 4 切石机）
RECIPES = {
    # ===== 第一批 =====
    "copper_lantern.json": shaped(
        "building",
        ["AAA", "ABA", "AAA"],
        {"A": item("minecraft:copper_ingot"), "B": item("minecraft:glowstone")},
        "copper_lantern", 1,
    ),
    "stone_lantern.json": shaped(
        "building",
        ["ABA", "BCB", "ABA"],
        {"A": item("minecraft:stone_brick_slab"), "B": item("minecraft:stone_bricks"), "C": item("minecraft:torch")},
        "stone_lantern", 1,
    ),
    "lattice_window.json": shaped(
        "building",
        ["ABA", "B B", "ABA"],
        {"A": tag("minecraft:planks"), "B": item("minecraft:stick")},
        "lattice_window", 4,
    ),
    "carved_pillar.json": shaped(
        "building",
        ["ABA", "ABA", "ABA"],
        {"A": item("minecraft:stone_bricks"), "B": item("minecraft:stone_brick_slab")},
        "carved_pillar", 3,
    ),
    "wooden_crate.json": shaped(
        "building",
        ["AAA", "B B", "AAA"],
        {"A": tag("minecraft:planks"), "B": item("minecraft:stick")},
        "wooden_crate", 2,
    ),
    "copper_brick.json": shaped(
        "building",
        ["AA", "AA"],
        {"A": item("minecraft:oxidized_cut_copper")},
        "copper_brick", 4,
    ),
    "carved_pillar_from_stonecutting.json": stonecut("minecraft:stone_bricks", "carved_pillar", 1),
    "copper_brick_from_stonecutting.json": stonecut("minecraft:oxidized_cut_copper", "copper_brick", 1),
    # ===== 第二批 =====
    "lattice_door.json": shaped(
        "redstone",
        ["PS", "PS", "PS"],
        {"P": tag("minecraft:planks"), "S": item("minecraft:stick")},
        "lattice_door", 3,
    ),
    "wooden_railing.json": shaped(
        "building",
        ["SPS", "SPS", "SPS"],
        {"S": item("minecraft:stick"), "P": tag("minecraft:planks")},
        "wooden_railing", 3,
    ),
    "stone_plinth.json": shaped(
        "building",
        ["CCC"],
        {"C": item(f"{NS}:carved_pillar")},
        "stone_plinth", 6,
    ),
    "meander_stone_bricks.json": shaped(
        "building",
        ["CC", "CC"],
        {"C": item(f"{NS}:carved_pillar")},
        "meander_stone_bricks", 4,
    ),
    "meander_stone_bricks_stairs.json": shaped(
        "building",
        ["M  ", "MM ", "MMM"],
        {"M": item(f"{NS}:meander_stone_bricks")},
        "meander_stone_bricks_stairs", 4,
    ),
    "meander_stone_bricks_slab.json": shaped(
        "building",
        ["MMM"],
        {"M": item(f"{NS}:meander_stone_bricks")},
        "meander_stone_bricks_slab", 6,
    ),
    "meander_stone_bricks_stairs_from_stonecutting.json": stonecut(f"{NS}:meander_stone_bricks", "meander_stone_bricks_stairs", 1),
    "meander_stone_bricks_slab_from_stonecutting.json": stonecut(f"{NS}:meander_stone_bricks", "meander_stone_bricks_slab", 2),
}

for name, data in RECIPES.items():
    w(os.path.join("data", NS, "recipe", name), data)


# ---------------------------------------------------------------- 战利品表（12 个方块）
def loot_self(block):
    return {
        "type": "minecraft:block",
        "random_sequence": f"{NS}:blocks/{block}",
        "pools": [
            {
                "rolls": 1,
                "bonus_rolls": 0,
                "conditions": [{"condition": "minecraft:survives_explosion"}],
                "entries": [{"type": "minecraft:item", "name": f"{NS}:{block}"}],
            }
        ],
    }


def loot_door(block):
    return {
        "type": "minecraft:block",
        "random_sequence": f"{NS}:blocks/{block}",
        "pools": [
            {
                "rolls": 1,
                "bonus_rolls": 0,
                "conditions": [{"condition": "minecraft:survives_explosion"}],
                "entries": [
                    {
                        "type": "minecraft:item",
                        "name": f"{NS}:{block}",
                        "conditions": [
                            {
                                "condition": "minecraft:block_state_property",
                                "block": f"{NS}:{block}",
                                "properties": {"half": "lower"},
                            }
                        ],
                    }
                ],
            }
        ],
    }


def loot_slab(block):
    return {
        "type": "minecraft:block",
        "random_sequence": f"{NS}:blocks/{block}",
        "pools": [
            {
                "rolls": 1,
                "bonus_rolls": 0,
                "conditions": [{"condition": "minecraft:survives_explosion"}],
                "entries": [
                    {
                        "type": "minecraft:item",
                        "name": f"{NS}:{block}",
                        "functions": [
                            {
                                "function": "minecraft:set_count",
                                "add": False,
                                "count": 2,
                                "conditions": [
                                    {
                                        "condition": "minecraft:block_state_property",
                                        "block": f"{NS}:{block}",
                                        "properties": {"type": "double"},
                                    }
                                ],
                            },
                            {"function": "minecraft:explosion_decay"},
                        ],
                    }
                ],
            }
        ],
    }


LOOT = {
    "copper_lantern": loot_self("copper_lantern"),
    "stone_lantern": loot_self("stone_lantern"),
    "lattice_window": loot_self("lattice_window"),
    "carved_pillar": loot_self("carved_pillar"),
    "wooden_crate": loot_self("wooden_crate"),
    "copper_brick": loot_self("copper_brick"),
    "lattice_door": loot_door("lattice_door"),
    "wooden_railing": loot_self("wooden_railing"),
    "stone_plinth": loot_slab("stone_plinth"),
    "meander_stone_bricks": loot_self("meander_stone_bricks"),
    "meander_stone_bricks_stairs": loot_self("meander_stone_bricks_stairs"),
    "meander_stone_bricks_slab": loot_slab("meander_stone_bricks_slab"),
}
for block, data in LOOT.items():
    w(os.path.join("data", NS, "loot_table", "blocks", block + ".json"), data)


# ---------------------------------------------------------------- 方块标签
def btag(values):
    return {"replace": False, "values": [f"{NS}:{v}" for v in values]}


TAGS = {
    "mineable/pickaxe": ["copper_lantern", "stone_lantern", "carved_pillar", "copper_brick",
                         "stone_plinth", "meander_stone_bricks", "meander_stone_bricks_stairs", "meander_stone_bricks_slab"],
    "mineable/axe": ["lattice_window", "wooden_crate", "lattice_door", "wooden_railing"],
    "needs_stone_tool": ["copper_lantern", "copper_brick"],
    "doors": ["lattice_door"],
    "wooden_doors": ["lattice_door"],
    "fences": ["wooden_railing"],
    "wooden_fences": ["wooden_railing"],
    "slabs": ["stone_plinth", "meander_stone_bricks_slab"],
    "stairs": ["meander_stone_bricks_stairs"],
}
for name, values in TAGS.items():
    w(os.path.join("data", "minecraft", "tags", "block", name + ".json"), btag(values))


# ---------------------------------------------------------------- 语言文件
NAMES = [
    ("copper_lantern", "铜绿宫灯", "Copper Lantern"),
    ("stone_lantern", "石灯笼", "Stone Lantern"),
    ("lattice_window", "木格窗", "Lattice Window"),
    ("carved_pillar", "雕纹石柱", "Carved Pillar"),
    ("wooden_crate", "木箱", "Wooden Crate"),
    ("copper_brick", "铜绿雕砖", "Verdigris Brick"),
    ("lattice_door", "木格门", "Lattice Door"),
    ("wooden_railing", "木栏杆", "Wooden Railing"),
    ("stone_plinth", "柱础", "Stone Plinth"),
    ("meander_stone_bricks", "回纹石砖", "Meander Stone Bricks"),
    ("meander_stone_bricks_stairs", "回纹石砖楼梯", "Meander Stone Brick Stairs"),
    ("meander_stone_bricks_slab", "回纹石砖台阶", "Meander Stone Brick Slab"),
]
w(os.path.join("assets", NS, "lang", "zh_cn.json"), {f"block.{NS}.{i}": zh for i, zh, _ in NAMES})
w(os.path.join("assets", NS, "lang", "en_us.json"), {f"block.{NS}.{i}": en for i, _, en in NAMES})


# ---------------------------------------------------------------- 方块属性.json
def tex(name):
    return {k: f"{NS}:block/{name}{v}" for k, v in [("top", "_top"), ("side", "_side")]}


BLOCKS = [
    # ===== 第一批 =====
    {
        "id": "copper_lantern", "zh_cn": "铜绿宫灯", "en_us": "Copper Lantern", "batch": 1,
        "block_class": "Block（满格光源；不做悬挂）",
        "hardness": 3.0, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": True},
        "sound": "COPPER", "light_level": 15,
        "flammable": False, "map_color": "COLOR_ORANGE",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("copper_lantern"),
        "drops": "自身 ×1（石镐及以上才掉落）",
        "recipe": "有序 3×3：铜锭 ×8 围萤石 ×1 → 1",
        "notes": "固定铜绿外观，不参与氧化/涂蜡。",
    },
    {
        "id": "stone_lantern", "zh_cn": "石灯笼", "en_us": "Stone Lantern", "batch": 1,
        "block_class": "Block（满格光源）",
        "hardness": 2.0, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 12,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("stone_lantern"),
        "drops": "自身 ×1（任意镐即可掉落）",
        "recipe": "有序 3×3：四角石砖台阶 ×4 + 四边石砖 ×4 + 中心火把 ×1 → 1",
        "notes": "亮度比宫灯低一档，庭院氛围光源。",
    },
    {
        "id": "lattice_window", "zh_cn": "木格窗", "en_us": "Lattice Window", "batch": 1,
        "block_class": "Block（noOcclusion，cutout_mipped）",
        "hardness": 2.0, "explosion_resistance": 3.0,
        "tool": {"preferred": "axe", "mineable_tag": "minecraft:mineable/axe", "requires_correct_tool_for_drops": False, "needs_stone_tool": False},
        "sound": "WOOD", "light_level": 0,
        "flammable": {"spread": 5, "burn": 20, "api": "FireBlock.setFlammable(block, 5, 20)"},
        "map_color": "WOOD",
        "render_layer": "cutout_mipped", "occludes": False, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("lattice_window"),
        "drops": "自身 ×1（空手也掉落）",
        "recipe": "有序 3×3：四角 #minecraft:planks ×4 + 四边木棍 ×4（中心空）→ 4",
        "notes": "贴图含透明镂空（顶面 100 像素、侧面 64 像素）。",
    },
    {
        "id": "carved_pillar", "zh_cn": "雕纹石柱", "en_us": "Carved Pillar", "batch": 1,
        "block_class": "RotatedPillarBlock（axis = x/y/z，默认 y）",
        "hardness": 1.5, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 0,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {"axis": ["x", "y", "z"]},
        "textures": {"end": f"{NS}:block/carved_pillar_top", "side": f"{NS}:block/carved_pillar_side"},
        "drops": "自身 ×1（任意镐即可掉落）",
        "recipe": "有序 3×3：石砖 ×6 + 中列石砖台阶 ×3 → 3；切石机：石砖 ×1 → 1",
        "notes": "顶/底端面用 _top，柱身四面用 _side；横放时柱端贴图跟随 axis。",
    },
    {
        "id": "wooden_crate", "zh_cn": "木箱", "en_us": "Wooden Crate", "batch": 1,
        "block_class": "Block（纯装饰，无物品栏/无方块实体）",
        "hardness": 2.5, "explosion_resistance": 2.5,
        "tool": {"preferred": "axe", "mineable_tag": "minecraft:mineable/axe", "requires_correct_tool_for_drops": False, "needs_stone_tool": False},
        "sound": "WOOD", "light_level": 0,
        "flammable": {"spread": 5, "burn": 20, "api": "FireBlock.setFlammable(block, 5, 20)"},
        "map_color": "WOOD",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("wooden_crate"),
        "drops": "自身 ×1（空手也掉落）",
        "recipe": "有序 3×3：上下行 #minecraft:planks ×6 + 中行两侧木棍 ×2 → 2",
        "notes": "中间留空，不与原版箱子配方重叠。",
    },
    {
        "id": "copper_brick", "zh_cn": "铜绿雕砖", "en_us": "Verdigris Brick", "batch": 1,
        "block_class": "Block",
        "hardness": 3.0, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": True},
        "sound": "COPPER", "light_level": 0,
        "flammable": False, "map_color": "COLOR_ORANGE",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("copper_brick"),
        "drops": "自身 ×1（石镐及以上才掉落）",
        "recipe": "有序 2×2：氧化切制铜块 ×4 → 4；切石机：氧化切制铜块 ×1 → 1",
        "notes": "固定铜绿外观，不参与氧化/涂蜡。",
    },
    # ===== 第二批 =====
    {
        "id": "lattice_door", "zh_cn": "木格门", "en_us": "Lattice Door", "batch": 2,
        "block_class": "DoorBlock（两格高，可开关）",
        "hardness": 3.0, "explosion_resistance": 3.0,
        "tool": {"preferred": "axe", "mineable_tag": "minecraft:mineable/axe", "requires_correct_tool_for_drops": False, "needs_stone_tool": False},
        "sound": "WOOD", "light_level": 0,
        "flammable": {"spread": 5, "burn": 20, "api": "FireBlock.setFlammable(block, 5, 20)"},
        "map_color": "WOOD",
        "render_layer": "cutout_mipped", "occludes": False, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {
            "facing": ["north", "east", "south", "west"],
            "half": ["lower", "upper"],
            "open": [True, False],
            "hinge": ["left", "right"],
        },
        "textures": {"bottom": f"{NS}:block/lattice_door_bottom", "top": f"{NS}:block/lattice_door_top"},
        "drops": "自身 ×1（仅 half=lower 时掉落；空手也掉落）",
        "recipe": "有序 2×3：左列 #minecraft:planks ×3 + 右列木棍 ×3 → 3",
        "notes": "下格实心木板+横档+铁钉+门环（不透明）；上格格棂带透明镂空（7 色含透明）。",
    },
    {
        "id": "wooden_railing", "zh_cn": "木栏杆", "en_us": "Wooden Railing", "batch": 2,
        "block_class": "自定义连接类（仿 FenceBlock：north/east/south/west）",
        "hardness": 2.0, "explosion_resistance": 3.0,
        "tool": {"preferred": "axe", "mineable_tag": "minecraft:mineable/axe", "requires_correct_tool_for_drops": False, "needs_stone_tool": False},
        "sound": "WOOD", "light_level": 0,
        "flammable": {"spread": 5, "burn": 20, "api": "FireBlock.setFlammable(block, 5, 20)"},
        "map_color": "WOOD",
        "render_layer": "cutout_mipped", "occludes": False, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {
            "north": [True, False], "east": [True, False], "south": [True, False], "west": [True, False],
        },
        "collision": {"height": 1.0, "unit": "格", "note": "碰撞箱 1 格高（16/16）挡路/挡怪，不能直接跳过；连接段仿栅栏向相邻栏杆/实心方块延伸"},
        "textures": {"top": f"{NS}:block/wooden_railing_top", "side": f"{NS}:block/wooden_railing_side"},
        "drops": "自身 ×1（空手也掉落）",
        "recipe": "有序 2×3：两侧木棍 ×6 + 中列 #minecraft:planks ×3 → 3",
        "notes": "与原生栅栏配方形状对调（栅栏两侧木板、中列木棍），不撞配方。",
    },
    {
        "id": "stone_plinth", "zh_cn": "柱础", "en_us": "Stone Plinth", "batch": 2,
        "block_class": "SlabBlock（type = bottom/top/double 三态：贴地 / 倒贴天花板 / 叠成整块）",
        "hardness": 1.5, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 0,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": False, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {"type": ["bottom", "top", "double"]},
        "textures": tex("stone_plinth"),
        "drops": "type=double 掉 2 个，其余掉 1 个（战利品表已实现）",
        "recipe": "有序 1×3：雕纹石柱 ×3 → 6",
        "notes": "slab 模型高度 8px，贴图整体 16×16 铺底/盖顶；垫在雕纹石柱下即完整柱础。",
    },
    {
        "id": "meander_stone_bricks", "zh_cn": "回纹石砖", "en_us": "Meander Stone Bricks", "batch": 2,
        "block_class": "Block（满方块）",
        "hardness": 1.5, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 0,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": True, "waterlogged": False, "push_reaction": "NORMAL",
        "state_properties": {},
        "textures": tex("meander_stone_bricks"),
        "drops": "自身 ×1（任意镐即可掉落）",
        "recipe": "有序 2×2：雕纹石柱 ×4 → 4",
        "notes": "顶面回纹拼花方砖，侧面错缝石砖 + 每砖小回纹。",
    },
    {
        "id": "meander_stone_bricks_stairs", "zh_cn": "回纹石砖楼梯", "en_us": "Meander Stone Brick Stairs", "batch": 2,
        "block_class": "StairBlock（状态材质引用 meander_stone_bricks 的 BlockState）",
        "hardness": 1.5, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 0,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": False, "waterlogged": True, "push_reaction": "NORMAL",
        "state_properties": {
            "facing": ["north", "east", "south", "west"],
            "half": ["bottom", "top"],
            "shape": ["straight", "inner_left", "inner_right", "outer_left", "outer_right"],
            "waterlogged": [True, False],
        },
        "textures": {"top": f"{NS}:block/meander_stone_bricks_top", "side": f"{NS}:block/meander_stone_bricks_side"},
        "drops": "自身 ×1（任意镐即可掉落）",
        "recipe": "有序 3×3：回纹石砖 ×6 排成楼梯形 → 4；切石机：回纹石砖 ×1 → 1",
        "notes": "复用回纹石砖贴图，不新增贴图；模型用原版 stairs 模板。",
    },
    {
        "id": "meander_stone_bricks_slab", "zh_cn": "回纹石砖台阶", "en_us": "Meander Stone Brick Slab", "batch": 2,
        "block_class": "SlabBlock（type = bottom/top/double，可含水）",
        "hardness": 1.5, "explosion_resistance": 6.0,
        "tool": {"preferred": "pickaxe", "mineable_tag": "minecraft:mineable/pickaxe", "requires_correct_tool_for_drops": True, "needs_stone_tool": False},
        "sound": "STONE", "light_level": 0,
        "flammable": False, "map_color": "STONE",
        "render_layer": "solid", "occludes": False, "waterlogged": True, "push_reaction": "NORMAL",
        "state_properties": {"type": ["bottom", "top", "double"], "waterlogged": [True, False]},
        "textures": {"top": f"{NS}:block/meander_stone_bricks_top", "side": f"{NS}:block/meander_stone_bricks_side"},
        "drops": "type=double 掉 2 个，其余掉 1 个（战利品表已实现）",
        "recipe": "有序 1×3：回纹石砖 ×3 → 6；切石机：回纹石砖 ×1 → 2",
        "notes": "复用回纹石砖贴图，不新增贴图；模型用原版 slab 模板。",
    },
]

w("方块属性.json", {
    "mod": {
        "zh_cn": "莱利的装饰模组", "en_us": "Riley's Décor", "modid": NS,
        "minecraft": "1.21.1", "loader": "NeoForge",
        "note": "1.21 起目录为单数：recipe / loot_table / tags/block；配方 result 用 {id, count}。",
    },
    "blocks": BLOCKS,
})

# ---------------------------------------------------------------- README
readme = """# 莱利的装饰模组 · 数据文件（Riley's Décor · `rileys_decor`）

目标版本：Minecraft 1.21.1 / NeoForge。本目录是**可直接拷进模组工程**的数据与资源包（配方 / 战利品表 / 标签 / 语言），
配套贴图在 `..\\装饰方块贴图\\textures\\block\\`（20 张 16×16 PNG）。

## 目录

```
数据文件/
├─ data/
│  ├─ minecraft/tags/block/          # 往原版标签追加（pickaxe/axe/needs_stone_tool/doors/wooden_doors/fences/wooden_fences/slabs/stairs）
│  └─ rileys_decor/
│     ├─ recipe/                     # 16 条：12 条有序合成 + 4 条切石机
│     └─ loot_table/blocks/          # 12 个方块战利品表
├─ assets/rileys_decor/lang/         # zh_cn.json / en_us.json
├─ 方块属性.json                      # 12 个方块的完整数值属性（硬度/抗性/工具/音效/亮度/可燃/渲染层/状态等）
└─ README.md
```

## 安装到模组工程

1. `data/` 和 `assets/` 拷到 `src/main/resources/` 下（若已有同名标签文件，把 `values` 合并即可）。
2. 把 `..\\装饰方块贴图\\textures\\block\\*.png` 拷到 `src/main/resources/assets/rileys_decor/textures/block/`。
3. 代码侧按 `方块属性.json` 注册方块（Block 类 / 硬度 / 音效 / 亮度 / `noOcclusion()` / `requiresCorrectToolForDrops()` 等）。

## 代码侧要点

| 方块 | 注册类 | 关键设置 |
|---|---|---|
| copper_lantern / stone_lantern | `Block` | `lightLevel` 15 / 12，`strength(3.0,6.0)` / `(2.0,6.0)` |
| lattice_window | `Block` | `noOcclusion()`；客户端渲染层 `cutout_mipped`；`FireBlock.setFlammable(5,20)` |
| carved_pillar | `RotatedPillarBlock` | `axis` x/y/z，默认 y |
| wooden_crate | `Block` | 无方块实体；`FireBlock.setFlammable(5,20)` |
| copper_brick | `Block` | `strength(3.0,6.0)`，`requiresCorrectToolForDrops()` |
| lattice_door | `DoorBlock` | 需 `BlockSetType`/`WoodType`；`noOcclusion()`，`cutout_mipped`；`FireBlock.setFlammable(5,20)` |
| wooden_railing | 仿 `FenceBlock` | `north/east/south/west` 连接；碰撞箱 1 格高挡路；`noOcclusion()`，`cutout_mipped`；可燃(5,20) |
| stone_plinth | `SlabBlock` | `type` 三态；不可含水；`noOcclusion()` |
| meander_stone_bricks | `Block` | 满方块 `solid` |
| meander_stone_bricks_stairs | `StairBlock` | 构造参数传 `meander_stone_bricks` 的默认状态；可含水 |
| meander_stone_bricks_slab | `SlabBlock` | 可含水（`waterlogged`） |

## 配方一览（产物 @ rileys_decor）

| 配方文件 | 形状 / 原料 | 产物 |
|---|---|---|
| copper_lantern | 3×3：8 铜锭围 1 萤石 | 铜绿宫灯 ×1 |
| stone_lantern | 3×3：四角石砖台阶 + 四边石砖 + 中心火把 | 石灯笼 ×1 |
| lattice_window | 3×3：四角 #planks + 四边木棍，中心空 | 木格窗 ×4 |
| carved_pillar | 3×3：左右列石砖、中列石砖台阶 | 雕纹石柱 ×3 |
| carved_pillar_from_stonecutting | 切石机：石砖 | 雕纹石柱 ×1 |
| wooden_crate | 3×3：上下行 #planks、中行两侧木棍 | 木箱 ×2 |
| copper_brick | 2×2：氧化切制铜块 | 铜绿雕砖 ×4 |
| copper_brick_from_stonecutting | 切石机：氧化切制铜块 | 铜绿雕砖 ×1 |
| lattice_door | 2×3：左列 #planks、右列木棍 | 木格门 ×3 |
| wooden_railing | 2×3：两侧木棍、中列 #planks | 木栏杆 ×3 |
| stone_plinth | 1×3：雕纹石柱 | 柱础 ×6 |
| meander_stone_bricks | 2×2：雕纹石柱 | 回纹石砖 ×4 |
| meander_stone_bricks_stairs | 3×3 楼梯形：回纹石砖 ×6 | 回纹石砖楼梯 ×4 |
| meander_stone_bricks_stairs_from_stonecutting | 切石机：回纹石砖 | 回纹石砖楼梯 ×1 |
| meander_stone_bricks_slab | 1×3：回纹石砖 | 回纹石砖台阶 ×6 |
| meander_stone_bricks_slab_from_stonecutting | 切石机：回纹石砖 | 回纹石砖台阶 ×2 |

## 战利品表要点

- 普通满块 / 楼梯 / 栏杆 / 窗 / 箱 / 灯：`survives_explosion` 下掉落自身 ×1；石/铜类是否掉落由代码侧 `requiresCorrectToolForDrops()` 控制。
- `lattice_door`：仅 `half=lower` 时掉落 1 扇（防双格重复掉落）。
- `stone_plinth` / `meander_stone_bricks_slab`：`type=double` 时 `set_count=2`，单层掉 1，带 `explosion_decay`。

## 待办（未随本包提供）

- `blockstates/*.json` 与 `models/block/*.json`、`models/item/*.json`（贴图映射：`cube` 顶/底= `_top`，四侧= `_side`；木格门上下格、栏杆/柱础沿用对应模型）。
- Java 注册代码（`DeferredRegister.Blocks` 等）与创造模式标签页。
- 建议用 `runData` 或直接拷入本包验证配方与掉落。
"""
with open(os.path.join(BASE, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

# ---------------------------------------------------------------- 打包 zip
zpath = os.path.join(os.path.dirname(BASE), "莱利的装饰模组_数据文件.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(BASE):
        for fn in files:
            if fn in ("build_data.py",) or fn.endswith(".zip"):
                continue
            full = os.path.join(root, fn)
            z.write(full, arcname=os.path.relpath(full, BASE))
print("ok:", len(RECIPES), "recipes,", len(LOOT), "loot,", len(TAGS), "tags ->", zpath)
