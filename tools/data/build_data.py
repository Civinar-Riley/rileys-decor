# -*- coding: utf-8 -*-
"""生成《莱利的装饰模组 / Riley's Decor》数据资源：配方、战利品表、标签、语言（写入 src/main/resources）
以及 docs/方块属性.json。
运行：python tools/data/build_data.py
"""
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
RES = os.path.join(ROOT, "src", "main", "resources")
DOCS = os.path.join(ROOT, "docs")
NS = "rileys_decor"
sys.path.insert(0, os.path.dirname(SCRIPT_DIR))
import expansion
import expansion_data


def w(rel, obj):
    rel = rel.replace("\\", "/")
    if rel.startswith("data/") or rel.startswith("assets/"):
        path = os.path.join(RES, *rel.split("/"))
    else:
        path = os.path.join(DOCS, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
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


# ---------------------------------------------------------------- 配方（18 有序 + 4 切石机）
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
    # ===== 第三批 =====
    "cloud_bracket.json": shaped(
        "building", ["PPP", "PC ", "P  "],
        {"P": tag("minecraft:planks"), "C": item("minecraft:copper_ingot")}, "cloud_bracket", 2,
    ),
    "copper_leaf_chime.json": shaped(
        "building", [" S ", "CCC", " R "],
        {"S": item("minecraft:string"), "C": item("minecraft:copper_ingot"), "R": item("minecraft:red_dye")},
        "copper_leaf_chime", 2,
    ),
    "bamboo_blind.json": shaped(
        "building", ["BBB", "S S", "BBB"],
        {"B": item("minecraft:bamboo"), "S": item("minecraft:string")}, "bamboo_blind", 2,
    ),
    "mortise_bench.json": shaped(
        "building", ["PPP", "SCS"],
        {"P": tag("minecraft:planks"), "S": item("minecraft:stick"), "C": item("minecraft:copper_ingot")},
        "mortise_bench", 2,
    ),
    "water_lily_basin.json": shaped(
        "building", [" LP", "SWS", "SSS"],
        {"L": item("minecraft:lily_pad"), "P": item("minecraft:pink_dye"),
         "S": item("minecraft:stone_bricks"), "W": item("minecraft:water_bucket")}, "water_lily_basin", 1,
    ),
    "mountain_screen.json": shaped(
        "building", ["PAP", "PIP", "S S"],
        {"P": tag("minecraft:planks"), "A": item("minecraft:paper"),
         "I": item("minecraft:ink_sac"), "S": item("minecraft:stick")}, "mountain_screen", 3,
    ),
}

# 每个成品的主要原料。切石机与工作台使用相同的解锁条件。
UNLOCK_MATERIAL = {
    "copper_lantern": "minecraft:copper_ingot",
    "stone_lantern": "minecraft:stone_bricks",
    "lattice_window": "#minecraft:planks",
    "carved_pillar": "minecraft:stone_bricks",
    "wooden_crate": "#minecraft:planks",
    "copper_brick": "minecraft:oxidized_cut_copper",
    "lattice_door": "#minecraft:planks",
    "wooden_railing": "#minecraft:planks",
    "stone_plinth": f"{NS}:carved_pillar",
    "meander_stone_bricks": f"{NS}:carved_pillar",
    "meander_stone_bricks_stairs": f"{NS}:meander_stone_bricks",
    "meander_stone_bricks_slab": f"{NS}:meander_stone_bricks",
    "cloud_bracket": "#minecraft:planks",
    "copper_leaf_chime": "minecraft:copper_ingot",
    "bamboo_blind": "minecraft:bamboo",
    "mortise_bench": "#minecraft:planks",
    "water_lily_basin": "minecraft:lily_pad",
    "mountain_screen": "minecraft:paper",
}


def recipe_unlock(recipe_id, material):
    return {
        "parent": "minecraft:recipes/root",
        "criteria": {
            "has_material": {
                "trigger": "minecraft:inventory_changed",
                "conditions": {"items": [{"items": material}]},
            },
            "has_the_recipe": {
                "trigger": "minecraft:recipe_unlocked",
                "conditions": {"recipe": recipe_id},
            },
        },
        "requirements": [["has_material", "has_the_recipe"]],
        "rewards": {"recipes": [recipe_id]},
    }


new_recipes, new_unlocks = expansion_data.recipes(shaped, stonecut)
assert RECIPES.keys().isdisjoint(new_recipes)
RECIPES.update(new_recipes)
for name, data in RECIPES.items():
    w(os.path.join("data", NS, "recipe", name), data)
    recipe_id = f"{NS}:{os.path.splitext(name)[0]}"
    material = new_unlocks.get(name) or UNLOCK_MATERIAL[data["result"]["id"].split(":")[1]]
    category = "redstone" if data.get("category") == "redstone" else "building_blocks"
    w(os.path.join("data", NS, "advancement", "recipes", category, name), recipe_unlock(recipe_id, material))


# ---------------------------------------------------------------- 战利品表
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


def loot_lower_half(block):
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
    # 先决定掉落数量，再逐件应用 explosion_decay，避免用 survives_explosion 重复判定。
    return {
        "type": "minecraft:block",
        "random_sequence": f"{NS}:blocks/{block}",
        "pools": [
            {
                "rolls": 1,
                "bonus_rolls": 0,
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
    "lattice_door": loot_lower_half("lattice_door"),
    "wooden_railing": loot_self("wooden_railing"),
    "stone_plinth": loot_slab("stone_plinth"),
    "meander_stone_bricks": loot_self("meander_stone_bricks"),
    "meander_stone_bricks_stairs": loot_self("meander_stone_bricks_stairs"),
    "meander_stone_bricks_slab": loot_slab("meander_stone_bricks_slab"),
    "cloud_bracket": loot_self("cloud_bracket"),
    "copper_leaf_chime": loot_self("copper_leaf_chime"),
    "bamboo_blind": loot_self("bamboo_blind"),
    "mortise_bench": loot_self("mortise_bench"),
    "water_lily_basin": loot_self("water_lily_basin"),
    "mountain_screen": loot_lower_half("mountain_screen"),
}
for block in expansion.IDS:
    LOOT[block] = loot_slab(block) if block.endswith("_slab") else loot_self(block)
for block, data in LOOT.items():
    w(os.path.join("data", NS, "loot_table", "blocks", block + ".json"), data)


# ---------------------------------------------------------------- 方块标签
def btag(values):
    return {"replace": False, "values": [f"{NS}:{v}" for v in values]}


TAGS = {
    "mineable/pickaxe": ["copper_lantern", "stone_lantern", "carved_pillar", "copper_brick",
                         "stone_plinth", "meander_stone_bricks", "meander_stone_bricks_stairs", "meander_stone_bricks_slab",
                         "copper_leaf_chime", "water_lily_basin"],
    "mineable/axe": ["lattice_window", "wooden_crate", "lattice_door", "wooden_railing",
                     "cloud_bracket", "bamboo_blind", "mortise_bench", "mountain_screen"],
    "needs_stone_tool": ["copper_lantern", "copper_brick", "copper_leaf_chime"],
    "doors": ["lattice_door"],
    "wooden_doors": ["lattice_door"],
    "fences": ["wooden_railing"],
    "wooden_fences": ["wooden_railing"],
    "slabs": ["stone_plinth", "meander_stone_bricks_slab"],
    "stairs": ["meander_stone_bricks_stairs"],
}
expansion_data.tags(TAGS, btag, w)
expansion_data.worldgen(w)
for name, values in TAGS.items():
    w(os.path.join("data", "minecraft", "tags", "block", name + ".json"), btag(values))

# 原版 doors / fences 物品标签已包含对应的 wooden_* 子标签。
ITEM_TAGS = ("wooden_doors", "wooden_fences", "slabs", "stairs", "walls", "wool_carpets")
for name in ITEM_TAGS:
    w(os.path.join("data", "minecraft", "tags", "item", name + ".json"), btag(TAGS[name]))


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
    ("cloud_bracket", "云头雀替", "Cloud Bracket"),
    ("copper_leaf_chime", "铜叶风铃", "Copper Leaf Wind Chime"),
    ("bamboo_blind", "半卷竹帘", "Half-Rolled Bamboo Blind"),
    ("mortise_bench", "榫接长凳", "Mortise and Tenon Bench"),
    ("water_lily_basin", "睡莲石钵", "Water Lily Basin"),
    ("mountain_screen", "远山屏风", "Distant Mountains Screen"),
]
NAMES.extend(expansion.NAMES)
text = [(f"block.{NS}.{i}", zh, en) for i, zh, en in NAMES]
text.extend(expansion_data.extra_text())
text.append((f"itemGroup.{NS}", "莱利的装饰模组", "Riley's Decor"))
w(os.path.join("assets", NS, "lang", "zh_cn.json"), {k: zh for k, zh, _ in text})
w(os.path.join("assets", NS, "lang", "en_us.json"), {k: en for k, _, en in text})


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
        "block_class": "TransparentBlock（noOcclusion，cutout_mipped）",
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
        "notes": "顶面镂空 144 像素，侧面镂空 100 像素。连铺时两边各一像素，合成两像素宽的格棂。",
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
        "render_layer": "cutout_mipped", "occludes": False, "waterlogged": False, "push_reaction": "DESTROY",
        "state_properties": {
            "facing": ["north", "east", "south", "west"],
            "half": ["lower", "upper"],
            "open": [True, False],
            "powered": [True, False],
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
        "collision": {"height": 1.0, "unit": "格", "note": "整格碰撞，高度 16/16。横档连接木栏杆、木栅栏、方向匹配的栅栏门和可连接的实心面。"},
        "textures": {"top": f"{NS}:block/wooden_railing_top", "side": f"{NS}:block/wooden_railing_side"},
        "drops": "自身 ×1（空手也掉落）",
        "recipe": "有序 3×3：两侧木棍 ×6 + 中列 #minecraft:planks ×3 → 3",
        "notes": "使用三行材料，避开原版两行的栅栏门配方。",
    },
    {
        "id": "stone_plinth", "zh_cn": "柱础", "en_us": "Stone Plinth", "batch": 2,
        "block_class": "PlinthSlabBlock（type = bottom/top/double 三态：贴地 / 倒贴天花板 / 叠成整块）",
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
        "notes": "顶面四角相接拼成回纹，侧面上下两排石砖错开半砖。",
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

# 第三批的材质、工具和可燃性沿用同材质的首批方块。
def porch_block(block, material, recipe, notes, *, joined=False, double=False, hanging=False, collision=True):
    template = next(b for b in BLOCKS if b["id"] == material)
    _, zh, en = next(entry for entry in NAMES if entry[0] == block)
    states = {"facing": ["north", "east", "south", "west"]}
    if joined:
        states.update(left=[True, False], right=[True, False])
    if double:
        states["half"] = ["lower", "upper"]
    BLOCKS.append({
        "id": block, "zh_cn": zh, "en_us": en, "batch": 3,
        "block_class": "".join(word.title() for word in block.split("_")) + "Block",
        **{k: template[k] for k in ("hardness", "explosion_resistance", "tool", "sound", "flammable", "map_color")},
        "light_level": 0, "render_layer": "solid", "occludes": False, "waterlogged": False,
        "push_reaction": "DESTROY" if hanging or double else "NORMAL", "state_properties": states,
        "collision": collision, "textures": {"front": f"{NS}:block/{block}_front"},
        "drops": "自身 ×1（仅下半扇掉落）" if double else template["drops"], "recipe": recipe, "notes": notes,
    })


porch_block("cloud_bracket", "lattice_window", "木板 ×5、铜锭 ×1 → 2",
            "贴柱或挂梁，facing 为伸出方向。", hanging=True)
porch_block("copper_leaf_chime", "copper_lantern", "线 ×1、铜锭 ×3、红色染料 ×1 → 2",
            "挂在梁底或锁链下方，静音。", hanging=True, collision=False)
porch_block("bamboo_blind", "lattice_window", "竹子 ×6、线 ×2 → 2",
            "固定半卷，从梁底垂下 12 像素。", hanging=True, collision=False)
porch_block("mortise_bench", "lattice_window", "木板 ×3、木棍 ×2、铜锭 ×1 → 2",
            "同向并排时共用一副凳脚，坐板高半格。", joined=True)
porch_block("water_lily_basin", "carved_pillar", "睡莲 ×1、粉红色染料 ×1、水桶 ×1、石砖 ×5 → 1（返还桶）",
            "花随朝向旋转，水面固定，碰撞至钵沿。")
porch_block("mountain_screen", "lattice_window", "木板 ×4、纸 ×1、墨囊 ×1、木棍 ×2 → 3",
            "每扇两格高，单幅日出，右端松崖，中间行舟。", joined=True, double=True)

BLOCKS.extend(expansion_data.properties(new_recipes, TAGS))
assert len(BLOCKS) == len(LOOT) == len(NAMES) == 116
w("方块属性.json", {
    "mod": {
        "zh_cn": "莱利的装饰模组", "en_us": "Riley's Decor", "modid": NS,
        "minecraft": "1.21.1", "loader": "NeoForge",
        "note": "1.21 起目录为单数：recipe / loot_table / tags/block；配方 result 用 {id, count}。",
    },
    "blocks": BLOCKS,
})

print("ok:", len(RECIPES), "recipes and unlocks,", len(LOOT), "loot,", len(TAGS), "block tags,", len(ITEM_TAGS), "item tags")
