# -*- coding: utf-8 -*-
"""生成《莱利的装饰模组 / Riley's Décor》的 blockstates、方块模型與物品模型。

运行：python tools/assets/build_models.py
输出目录：src/main/resources/assets/rileys_decor/{blockstates,models/block,models/item}
规则对齐原版 1.21.1：楼梯 40 变体、门 32 变体、栏杆 multipart、柱 axis 3 变体、台阶 3 变体。
"""
import json
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
ASSETS = os.path.join(ROOT, "src", "main", "resources", "assets", "rileys_decor")
BS_DIR = os.path.join(ASSETS, "blockstates")
BLOCK_MODELS = os.path.join(ASSETS, "models", "block")
ITEM_MODELS = os.path.join(ASSETS, "models", "item")
NS = "rileys_decor"

for _d in (BS_DIR, BLOCK_MODELS, ITEM_MODELS):
    os.makedirs(_d, exist_ok=True)


def write_json(path, obj):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")


def blockstate(name, obj):
    write_json(os.path.join(BS_DIR, name + ".json"), obj)


def block_model(name, obj):
    write_json(os.path.join(BLOCK_MODELS, name + ".json"), obj)


def item_model(name, obj):
    write_json(os.path.join(ITEM_MODELS, name + ".json"), obj)


def tex(name):
    return f"{NS}:block/{name}"


# ---------------------------------------------------------------- 方块状态

SIMPLE_BLOCKS = ["copper_lantern", "stone_lantern", "lattice_window", "wooden_crate",
                 "copper_brick", "meander_stone_bricks"]

for _name in SIMPLE_BLOCKS:
    blockstate(_name, {"variants": {"": {"model": f"{NS}:block/{_name}"}}})

# 雕纹石柱：axis=y / z / x（对齐 oak_log）
blockstate("carved_pillar", {
    "variants": {
        "axis=y": {"model": f"{NS}:block/carved_pillar"},
        "axis=z": {"model": f"{NS}:block/carved_pillar_horizontal", "x": 90},
        "axis=x": {"model": f"{NS}:block/carved_pillar_horizontal", "x": 90, "y": 90},
    }
})

# 柱础：三态台阶
blockstate("stone_plinth", {
    "variants": {
        "type=bottom": {"model": f"{NS}:block/stone_plinth_slab"},
        "type=double": {"model": f"{NS}:block/stone_plinth"},
        "type=top": {"model": f"{NS}:block/stone_plinth_slab_top"},
    }
})

# 回纹石砖台阶：三态台阶
blockstate("meander_stone_bricks_slab", {
    "variants": {
        "type=bottom": {"model": f"{NS}:block/meander_stone_bricks_slab"},
        "type=double": {"model": f"{NS}:block/meander_stone_bricks"},
        "type=top": {"model": f"{NS}:block/meander_stone_bricks_slab_top"},
    }
})


def rotation_entry(model, x=None, y=None, uvlock=False):
    entry = {"model": model}
    if uvlock:
        entry["uvlock"] = True
    if x is not None:
        entry["x"] = x
    if y is not None and y != 0:
        entry["y"] = y
    return entry


# 回纹石砖楼梯：40 变体（facing x half x shape）
# 基准 y（straight / bottom）：east=0, south=90, west=180, north=270
Y_STRAIGHT = {"east": 0, "south": 90, "west": 180, "north": 270}
SHAPE_SUFFIX = {"straight": "", "inner_left": "_inner", "inner_right": "_inner",
                "outer_left": "_outer", "outer_right": "_outer"}
stairs_variants = {}
for _facing, _base in Y_STRAIGHT.items():
    for _half in ("bottom", "top"):
        for _shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
            if _half == "bottom":
                if _shape == "straight":
                    y = _base
                elif _shape in ("inner_left", "outer_left"):
                    y = (_base - 90) % 360
                else:
                    y = _base
                entry = rotation_entry(f"{NS}:block/meander_stone_bricks_stairs{SHAPE_SUFFIX[_shape]}",
                                       y=y, uvlock=(y != 0))
            else:
                if _shape == "straight":
                    y = _base
                elif _shape in ("inner_left", "outer_left"):
                    y = _base
                else:
                    y = (_base + 90) % 360
                entry = rotation_entry(f"{NS}:block/meander_stone_bricks_stairs{SHAPE_SUFFIX[_shape]}",
                                       x=180, y=y, uvlock=True)
            stairs_variants[f"facing={_facing},half={_half},shape={_shape}"] = entry
assert len(stairs_variants) == 40
blockstate("meander_stone_bricks_stairs", {"variants": stairs_variants})

# 木格门：32 变体（facing x half x hinge x open）
Y_BASE_DOOR = {"east": 0, "south": 90, "west": 180, "north": 270}
door_variants = {}
for _facing, _base in Y_BASE_DOOR.items():
    for _half, _half_model in (("lower", "bottom"), ("upper", "top")):
        for _hinge in ("left", "right"):
            for _open in (False, True):
                key = f"facing={_facing},half={_half},hinge={_hinge},open={'true' if _open else 'false'}"
                model = f"{NS}:block/lattice_door_{_half_model}_{_hinge}"
                if _open:
                    model += "_open"
                    y = (_base + (90 if _hinge == "left" else -90)) % 360
                else:
                    y = _base
                door_variants[key] = rotation_entry(model, y=y, uvlock=False)
assert len(door_variants) == 32
blockstate("lattice_door", {"variants": door_variants})

# 木栏杆：multipart（立柱 + 四向横臂）
blockstate("wooden_railing", {
    "multipart": [
        {"apply": {"model": f"{NS}:block/wooden_railing_post"}},
        {"apply": {"model": f"{NS}:block/wooden_railing_arm", "uvlock": True}, "when": {"north": "true"}},
        {"apply": {"model": f"{NS}:block/wooden_railing_arm", "uvlock": True, "y": 90}, "when": {"east": "true"}},
        {"apply": {"model": f"{NS}:block/wooden_railing_arm", "uvlock": True, "y": 180}, "when": {"south": "true"}},
        {"apply": {"model": f"{NS}:block/wooden_railing_arm", "uvlock": True, "y": 270}, "when": {"west": "true"}},
    ]
})

# ---------------------------------------------------------------- 方块模型

CUBE_BLOCKS = ["copper_lantern", "stone_lantern", "lattice_window", "wooden_crate",
               "copper_brick", "meander_stone_bricks"]

for _name in CUBE_BLOCKS:
    model = {
        "parent": "minecraft:block/cube",
        "textures": {
            "particle": tex(_name + "_side"),
            "down": tex(_name + "_top"),
            "up": tex(_name + "_top"),
            "north": tex(_name + "_side"),
            "south": tex(_name + "_side"),
            "east": tex(_name + "_side"),
            "west": tex(_name + "_side"),
        },
    }
    if _name == "lattice_window":
        model["render_type"] = "cutout_mipped"
    block_model(_name, model)

# 雕纹石柱（竖直 / 横放）
block_model("carved_pillar", {
    "parent": "minecraft:block/cube_column",
    "textures": {"end": tex("carved_pillar_top"), "side": tex("carved_pillar_side"),
                 "particle": tex("carved_pillar_side")},
})
block_model("carved_pillar_horizontal", {
    "parent": "minecraft:block/cube_column_horizontal",
    "textures": {"end": tex("carved_pillar_top"), "side": tex("carved_pillar_side"),
                 "particle": tex("carved_pillar_side")},
})

# 木格门：8 个子模型
for _half in ("bottom", "top"):
    for _hinge in ("left", "right"):
        for _open in (False, True):
            suffix = f"{_half}_{_hinge}" + ("_open" if _open else "")
            block_model("lattice_door_" + suffix, {
                "parent": f"minecraft:block/door_{suffix}",
                "render_type": "cutout_mipped",
                "textures": {
                    "bottom": tex("lattice_door_bottom"),
                    "top": tex("lattice_door_top"),
                },
            })

# 木栏杆：立柱（视觉 4x4 全高）
block_model("wooden_railing_post", {
    "parent": "minecraft:block/block",
    "render_type": "cutout_mipped",
    "textures": {
        "particle": tex("wooden_railing_side"),
        "side": tex("wooden_railing_side"),
        "top": tex("wooden_railing_top"),
    },
    "elements": [{
        "from": [6, 0, 6],
        "to": [10, 16, 10],
        "faces": {
            "down": {"uv": [6, 6, 10, 10], "texture": "#top", "cullface": "down"},
            "up": {"uv": [6, 6, 10, 10], "texture": "#top", "cullface": "up"},
            "north": {"uv": [6, 0, 10, 16], "texture": "#side"},
            "south": {"uv": [6, 0, 10, 16], "texture": "#side"},
            "west": {"uv": [6, 0, 10, 16], "texture": "#side"},
            "east": {"uv": [6, 0, 10, 16], "texture": "#side"},
        },
    }],
})

# 木栏杆：横臂（默认朝北，y 6..10 折中高度；其余方向由方块状态旋转）
block_model("wooden_railing_arm", {
    "parent": "minecraft:block/block",
    "render_type": "cutout_mipped",
    "textures": {
        "particle": tex("wooden_railing_side"),
        "side": tex("wooden_railing_side"),
        "top": tex("wooden_railing_top"),
    },
    "elements": [{
        "from": [6, 6, 0],
        "to": [10, 10, 8],
        "faces": {
            "down": {"uv": [6, 6, 10, 14], "texture": "#top"},
            "up": {"uv": [6, 6, 10, 14], "texture": "#top"},
            "north": {"uv": [6, 6, 10, 10], "texture": "#side", "cullface": "north"},
            "south": {"uv": [6, 6, 10, 10], "texture": "#side"},
            "west": {"uv": [0, 6, 8, 10], "texture": "#side"},
            "east": {"uv": [0, 6, 8, 10], "texture": "#side"},
        },
    }],
})

# 柱础：整块 + 下半砖 + 上半砖
block_model("stone_plinth", {
    "parent": "minecraft:block/cube",
    "textures": {
        "particle": tex("stone_plinth_side"),
        "down": tex("stone_plinth_top"),
        "up": tex("stone_plinth_top"),
        "north": tex("stone_plinth_side"),
        "south": tex("stone_plinth_side"),
        "east": tex("stone_plinth_side"),
        "west": tex("stone_plinth_side"),
    },
})
for _slab_model, _parent in (("stone_plinth_slab", "minecraft:block/slab"),
                             ("stone_plinth_slab_top", "minecraft:block/slab_top")):
    block_model(_slab_model, {
        "parent": _parent,
        "textures": {
            "particle": tex("stone_plinth_side"),
            "bottom": tex("stone_plinth_top"),
            "top": tex("stone_plinth_top"),
            "side": tex("stone_plinth_side"),
        },
    })

# 回纹石砖：楼梯三件 + 台阶两件（复用回纹石砖贴图）
for _suffix, _parent in (("", "minecraft:block/stairs"),
                         ("_inner", "minecraft:block/inner_stairs"),
                         ("_outer", "minecraft:block/outer_stairs")):
    block_model("meander_stone_bricks_stairs" + _suffix, {
        "parent": _parent,
        "textures": {
            "particle": tex("meander_stone_bricks_side"),
            "bottom": tex("meander_stone_bricks_top"),
            "top": tex("meander_stone_bricks_top"),
            "side": tex("meander_stone_bricks_side"),
        },
    })
for _slab_model, _parent in (("meander_stone_bricks_slab", "minecraft:block/slab"),
                             ("meander_stone_bricks_slab_top", "minecraft:block/slab_top")):
    block_model(_slab_model, {
        "parent": _parent,
        "textures": {
            "particle": tex("meander_stone_bricks_side"),
            "bottom": tex("meander_stone_bricks_top"),
            "top": tex("meander_stone_bricks_top"),
            "side": tex("meander_stone_bricks_side"),
        },
    })

# ---------------------------------------------------------------- 物品模型

# 直接继承方块模型（含三态台阶用下半砖形状、整块方块本身）
PARENT_BLOCK_ITEMS = {
    "copper_lantern": "copper_lantern",
    "stone_lantern": "stone_lantern",
    "lattice_window": "lattice_window",
    "carved_pillar": "carved_pillar",
    "wooden_crate": "wooden_crate",
    "copper_brick": "copper_brick",
    "stone_plinth": "stone_plinth_slab",
    "meander_stone_bricks": "meander_stone_bricks",
    "meander_stone_bricks_stairs": "meander_stone_bricks_stairs",
    "meander_stone_bricks_slab": "meander_stone_bricks_slab",
}
for _item, _block in PARENT_BLOCK_ITEMS.items():
    item_model(_item, {"parent": f"{NS}:block/{_block}"})

# 木格门：物品贴图（上格棂 + 下门板）
item_model("lattice_door", {
    "parent": "minecraft:item/generated",
    "textures": {"layer0": f"{NS}:item/lattice_door"},
})

# 木栏杆：栅栏式物品模型
item_model("wooden_railing", {
    "parent": "minecraft:block/fence_inventory",
    "textures": {"texture": tex("wooden_railing_side")},
})

print("ok: blockstates=%d block_models=%d item_models=%d" % (
    len(os.listdir(BS_DIR)), len(os.listdir(BLOCK_MODELS)), len(os.listdir(ITEM_MODELS))))
