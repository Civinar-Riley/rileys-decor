# 莱利的装饰模组 · Riley's Décor

Minecraft **1.21.1** / **NeoForge**（Java 21）装饰方块模组，modid `rileys_decor`，包名 `io.github.civinarriley.rileysdecor`。

采用原版 16×16 像素画风与主色（石头灰、木棕、铜绿），共 12 个方块，全部为纯装饰/建筑向，无方块实体、无新物品栏。

| # | 方块 ID | 中文名 | English | 注册类 | 硬度 / 抗性 | 亮度 | 备注 |
|---|---|---|---|---|---|---|---|
| 1 | `copper_lantern` | 铜绿宫灯 | Copper Lantern | `Block` | 3.0 / 6.0 | 15 | 需石镐及以上 |
| 2 | `stone_lantern` | 石灯笼 | Stone Lantern | `Block` | 2.0 / 6.0 | 12 | 任意镐 |
| 3 | `lattice_window` | 木格窗 | Lattice Window | `Block` | 2.0 / 3.0 | 0 | 镂空 `cutout_mipped`，可燃 |
| 4 | `carved_pillar` | 雕纹石柱 | Carved Pillar | `RotatedPillarBlock` | 1.5 / 6.0 | 0 | `axis`，可横放 |
| 5 | `wooden_crate` | 木箱 | Wooden Crate | `Block` | 2.5 / 2.5 | 0 | 纯装饰，可燃 |
| 6 | `copper_brick` | 铜绿雕砖 | Verdigris Brick | `Block` | 3.0 / 6.0 | 0 | 需石镐及以上 |
| 7 | `lattice_door` | 木格门 | Lattice Door | `DoorBlock` | 3.0 / 3.0 | 0 | `BlockSetType.OAK`，镂空，可燃 |
| 8 | `wooden_railing` | 木栏杆 | Wooden Railing | `WoodenRailingBlock` | 2.0 / 3.0 | 0 | 四向连接；细杆外观，碰撞箱整格 1 格高挡路 |
| 9 | `stone_plinth` | 柱础 | Stone Plinth | `PlinthSlabBlock` | 1.5 / 6.0 | 0 | 不可含水的三态台阶（bottom/top/double） |
| 10 | `meander_stone_bricks` | 回纹石砖 | Meander Stone Bricks | `Block` | 1.5 / 6.0 | 0 | 任意镐 |
| 11 | `meander_stone_bricks_stairs` | 回纹石砖楼梯 | Meander Stone Brick Stairs | `StairBlock` | 1.5 / 6.0 | 0 | 可含水，复用回纹石砖贴图 |
| 12 | `meander_stone_bricks_slab` | 回纹石砖台阶 | Meander Stone Brick Slab | `SlabBlock` | 1.5 / 6.0 | 0 | 可含水，双格掉 2 |

完整的属性数值、配方与数据说明见 `docs/`：`方块属性与合成配方.md`、`第二批方块设计.md`、`方块属性.json`。

## 目录结构

```
├─ docs/                  设计文档与方块属性 JSON
├─ previews/              两批概念稿（concepts/）与贴图预览（textures/）
├─ tools/
│  ├─ textures/generate.py   生成 20 张 16×16 方块贴图、门物品图标与两批预览图
│  ├─ data/build_data.py     生成配方、战利品表、标签、语言与 docs/方块属性.json
│  └─ assets/build_models.py 生成 blockstates、方块模型与物品模型
└─ src/main/
   ├─ java/io/github/civinarriley/rileysdecor/
   │  ├─ RileysDecor.java            主类：注册、创造标签页、可燃登记
   │  ├─ ModBlocks.java              12 个方块与方块物品注册
   │  └─ block/WoodenRailingBlock.java, block/PlinthSlabBlock.java
   └─ resources/
      ├─ META-INF/neoforge.mods.toml, pack.mcmeta
      ├─ assets/rileys_decor/         贴图、语言、blockstates、方块/物品模型
      └─ data/                        配方、战利品表、方块标签
```

## 重新生成资源

```powershell
python tools/textures/generate.py   # 贴图 + 预览
python tools/data/build_data.py     # 配方/战利品表/标签/语言/属性
python tools/assets/build_models.py # blockstates + 模型
```

## 构建

使用 `mc-instabox` 技能在远端构建机 `instabox` 上离线构建（Linux / Java 21 / Gradle 8.12.1）：

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
/data/gradle-8.12.1/bin/gradle --offline build --max-workers=2
```

产物位于 `build/libs/rileys-decor-1.21.1-<version>.jar`。

## 版本

- `0.1.0`：12 个装饰方块可编译版本入库（方块/物品注册、数据与模型资源齐全）。
