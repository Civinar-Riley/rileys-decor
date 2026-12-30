# 莱利的装饰模组 · Riley's Décor

**0.1.2** 适用于 Minecraft **1.21.1**、NeoForge **21.1.268** 和 Java 21。模组 ID 为 `rileys_decor`，包名为 `io.github.civinarriley.rileysdecor`。

采用原版 16×16 像素画风与主色（石头灰、木棕、铜绿），共 12 个方块，全部为纯装饰/建筑向，无方块实体、无新物品栏。

![白天的庭院，木格窗和铜绿宫灯两侧是雕纹石柱，门前铺设回纹石砖](previews/in-game/courtyard-day.png)

[庭院夜景](previews/in-game/courtyard-night.png) · [门窗与横梁](previews/in-game/joinery.png) · [门前铺地与台阶](previews/in-game/paving.png)

## 连铺效果

四块回纹石砖的角能拼成完整花纹，侧面石砖上下错开半砖。木格窗相邻两边各留一像素，拼起来和窗内的格棂一样宽。可在游戏截图中查看[整面窗墙](previews/in-game/wall.png)和[石砖与铜砖铺地](previews/in-game/tiles.png)。

![从游戏贴图拼出的 4×3 连铺样片，展示回纹石砖、雕纹石柱、铜绿雕砖与木格窗](previews/textures/tiling.png)

单块贴图见[第一批预览](previews/textures/batch1/preview_sheet.png)和[第二批预览](previews/textures/batch2/preview_sheet_batch2.png)。

## 方块一览

| # | 方块 ID | 中文名 | English | 注册类 | 硬度 / 抗性 | 亮度 | 备注 |
|---|---|---|---|---|---|---|---|
| 1 | `copper_lantern` | 铜绿宫灯 | Copper Lantern | `Block` | 3.0 / 6.0 | 15 | 需石镐及以上 |
| 2 | `stone_lantern` | 石灯笼 | Stone Lantern | `Block` | 2.0 / 6.0 | 12 | 任意镐 |
| 3 | `lattice_window` | 木格窗 | Lattice Window | `TransparentBlock` | 2.0 / 3.0 | 0 | 镂空 `cutout_mipped`，可燃 |
| 4 | `carved_pillar` | 雕纹石柱 | Carved Pillar | `RotatedPillarBlock` | 1.5 / 6.0 | 0 | `axis`，可横放 |
| 5 | `wooden_crate` | 木箱 | Wooden Crate | `Block` | 2.5 / 2.5 | 0 | 纯装饰，可燃 |
| 6 | `copper_brick` | 铜绿雕砖 | Verdigris Brick | `Block` | 3.0 / 6.0 | 0 | 需石镐及以上 |
| 7 | `lattice_door` | 木格门 | Lattice Door | `DoorBlock` | 3.0 / 3.0 | 0 | `BlockSetType.OAK`，镂空，可燃 |
| 8 | `wooden_railing` | 木栏杆 | Wooden Railing | `WoodenRailingBlock` | 2.0 / 3.0 | 0 | 四向连接；细杆外观，碰撞箱整格 1 格高挡路 |
| 9 | `stone_plinth` | 柱础 | Stone Plinth | `PlinthSlabBlock` | 1.5 / 6.0 | 0 | 不可含水的三态台阶（bottom/top/double） |
| 10 | `meander_stone_bricks` | 回纹石砖 | Meander Stone Bricks | `Block` | 1.5 / 6.0 | 0 | 任意镐 |
| 11 | `meander_stone_bricks_stairs` | 回纹石砖楼梯 | Meander Stone Brick Stairs | `StairBlock` | 1.5 / 6.0 | 0 | 可含水，复用回纹石砖贴图 |
| 12 | `meander_stone_bricks_slab` | 回纹石砖台阶 | Meander Stone Brick Slab | `SlabBlock` | 1.5 / 6.0 | 0 | 可含水，双格掉 2 |

详见[方块属性与合成配方](docs/方块属性与合成配方.md)、[第二批方块设计](docs/第二批方块设计.md)和[方块属性 JSON](docs/方块属性.json)。

## 目录结构

```
├─ docs/                  设计文档与方块属性 JSON
├─ previews/              概念稿（concepts/）、贴图预览（textures/）与实机截图（in-game/）
├─ tools/
│  ├─ textures/generate.py   生成 20 张 16×16 方块贴图、门物品图标、单块及连铺预览
│  ├─ textures/test_tiling.py 检查边缘亮度、窗棂宽度、回纹接缝和砖缝错位
│  ├─ data/build_data.py     生成配方、战利品表、标签、语言与 docs/方块属性.json
│  └─ assets/build_models.py 生成 blockstates、方块模型与物品模型
├─ src/gametest/          游戏测试及测试结构
└─ src/main/
   ├─ java/io/github/civinarriley/rileysdecor/
   │  ├─ RileysDecor.java            主类：注册、创造标签页、可燃登记
   │  ├─ ModBlocks.java              12 个方块与方块物品注册
   │  └─ block/WoodenRailingBlock.java, block/PlinthSlabBlock.java
   └─ resources/
      ├─ META-INF/neoforge.mods.toml, pack.mcmeta
      ├─ assets/rileys_decor/         贴图、语言、blockstates、方块/物品模型
      └─ data/                        配方、解锁进度、战利品表、方块与物品标签
```

## 重新生成资源

贴图生成与连铺测试需要 Python 3 和 Pillow。单独运行测试会直接检查游戏使用的 PNG。

```powershell
python tools/textures/generate.py   # 贴图 + 预览
python tools/textures/test_tiling.py # 连铺检查
python tools/data/build_data.py     # 配方/战利品表/标签/语言/属性
python tools/assets/build_models.py # blockstates + 模型
```

## 构建与游戏测试

项目使用 Java 21 和 Gradle 8.12.1。构建机已缓存依赖时，可离线构建并运行游戏测试。

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
/data/gradle-8.12.1/bin/gradle --offline build runGameTestServer --max-workers=2
```

产物位于 `build/libs/rileys-decor-1.21.1-0.1.2.jar`。游戏测试使用独立的源码和资源目录，不会打入成品。

## 版本

- `0.1.2` 更新 20 张方块贴图和木格门物品图标，改善窗棂、雕纹和砖缝的连铺效果，新增 4 项贴图检查。
- `0.1.1` 完善方块交互、配方解锁和掉落，加入 17 项游戏测试与庭院实机预览。
- `0.1.0` 加入 12 个装饰方块及其方块物品、数据和模型资源。
