# 莱利的装饰模组 · Riley's Decor

**0.3.1** 适用于 Minecraft **1.21.1**、NeoForge **21.1.268** 和 Java 21。模组 ID 为 `rileys_decor`，包名为 `io.github.civinarriley.rileysdecor`。

共 116 个建筑和装饰方块，均使用 16×16 贴图。创造模式下可在独立的「莱利的装饰模组」页找到全部方块，标签使用铜绿宫灯图标，位于原版标签之后，通过背包上方的翻页箭头切换。英文名称统一为 `Riley's Decor`。生存模式提供 190 条配方，获得对应材料后解锁。

[下载 0.3.1 JAR](https://github.com/Civinar-Riley/rileys-decor/releases/download/v0.3.1/rileys-decor-1.21.1-0.3.1.jar) · [发布说明与校验值](https://github.com/Civinar-Riley/rileys-decor/releases/tag/v0.3.1) · [第四批方块与配方](docs/第四批方块与配方.md) · [构建与游戏测试](#构建与游戏测试)

![独立的创造模式标签页，集中展示本模组方块](previews/in-game/creative-tab.png)

[英文标签页](previews/in-game/creative-tab-en.png) · [使用 ASCII 模组 ID 搜索全部方块](previews/in-game/creative-search.png) · [0.3.1 验证记录](docs/验证记录-0.3.1.md)

将 JAR 放进游戏实例的 `mods` 文件夹。升级时请移出旧版 JAR。联机时，服务端和客户端都要安装相同版本。

## 石材、织物与长明晶核

![拼花木地板上铺着回纹地毯，两侧各放一只蒲团，屏风后是条纹墙纸](previews/in-game/room.png)

把同款地毯并排铺开，织边会沿外轮廓收口。右键点击[绯红蒲团](previews/in-game/cushion-red.png)或[黛青蒲团](previews/in-game/cushion-teal.png)坐下，按潜行键起身。团花、八角星、回纹和风车四种图案各有[地砖与地毯](previews/in-game/rugs.png)两种做法。

![云纹石和墨纹石砌成的两座门台，前方铺着黑白格地砖](previews/in-game/stonework.png)

在主世界新生成的区块中开采云纹石、墨纹石和伪基岩。用切石机加工石材，或用染料给云纹石上色，制作[十六色发光饰块、楼梯和台阶](previews/in-game/luminescence.png)。[长明晶核](previews/in-game/core.png)可照明、恢复饥饿值并限制敌对生物生成。空手右键或潜行持物右键切换开关。

[查看 98 个新增方块的游戏内物品模型](previews/models/expansion.png) · [开采高度、合成方法与晶核设置](docs/第四批方块与配方.md)

## 檐下小坐

![梁下的云头雀替、铜叶风铃和半卷竹帘，台阶两侧摆放远山屏风、睡莲石钵和榫接长凳](previews/in-game/porch.png)

从梁底挂上风铃和竹帘，点柱子侧面装雀替。站在同一侧横向摆放长凳，凳脚会在接缝处合成一副。屏风每扇两格高，一扇画日出，两扇添松崖，三扇在中间多一叶小舟。转向放置石钵，让粉莲朝向小径。

[工作台配方与摆放说明](docs/第三批方块设计.md) · [梁下细节](previews/in-game/porch-eaves.png) · [石钵近景](previews/in-game/porch-basin.png) · [六款模型](previews/models/porch.png)

![游戏中一至三段长凳与一至三扇屏风的拼接效果](previews/in-game/porch-rows.png)

近看[长凳的接缝与凳脚](previews/in-game/porch-bench.png)和[三扇屏风连成的山水画](previews/in-game/porch-screen.png)。

## 门庭与铺地

![白天的庭院，木格窗和铜绿宫灯两侧是雕纹石柱，门前铺设回纹石砖](previews/in-game/courtyard-day.png)

[庭院夜景](previews/in-game/courtyard-night.png) · [门窗与横梁](previews/in-game/joinery.png) · [门前铺地与台阶](previews/in-game/paving.png)

## 连铺效果

四块回纹石砖的角能拼成完整花纹，侧面石砖上下错开半砖。木格窗相邻两边各留一像素，拼起来和窗内的格棂一样宽。可在游戏截图中查看[整面窗墙](previews/in-game/wall.png)和[石砖与铜砖铺地](previews/in-game/tiles.png)。

![从游戏贴图拼出的 4×3 连铺样片，展示回纹石砖、雕纹石柱、铜绿雕砖与木格窗](previews/textures/tiling.png)

单块贴图见[第一批预览](previews/textures/batch1/preview_sheet.png)和[第二批预览](previews/textures/batch2/preview_sheet_batch2.png)。

## 前三批方块一览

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
| 13 | `cloud_bracket` | 云头雀替 | Cloud Bracket | `CloudBracketBlock` | 2.0 / 3.0 | 0 | 贴柱或挂梁，可燃 |
| 14 | `copper_leaf_chime` | 铜叶风铃 | Copper Leaf Wind Chime | `CopperLeafChimeBlock` | 3.0 / 6.0 | 0 | 石镐及以上，静音，可穿过 |
| 15 | `bamboo_blind` | 半卷竹帘 | Half-Rolled Bamboo Blind | `BambooBlindBlock` | 2.0 / 3.0 | 0 | 固定半卷，可穿过，可燃 |
| 16 | `mortise_bench` | 榫接长凳 | Mortise and Tenon Bench | `MortiseBenchBlock` | 2.0 / 3.0 | 0 | 半格高，可拼接，可燃，不可坐下 |
| 17 | `water_lily_basin` | 睡莲石钵 | Water Lily Basin | `WaterLilyBasinBlock` | 1.5 / 6.0 | 0 | 任意镐，花和水面为固定造型 |
| 18 | `mountain_screen` | 远山屏风 | Distant Mountains Screen | `MountainScreenBlock` | 2.0 / 3.0 | 0 | 两格高，同向连画，可燃，整扇掉落 |

详见[方块属性与合成配方](docs/方块属性与合成配方.md)、[第二批方块设计](docs/第二批方块设计.md)和[方块属性 JSON](docs/方块属性.json)。

## 目录结构

```
├─ docs/                  设计文档与方块属性 JSON
├─ previews/              贴图总览与连铺图（textures/）、成品模型（models/）与实机截图（in-game/）
├─ tools/
│  ├─ expansion.py           第四批方块 ID、颜色、纹样和注册顺序
│  ├─ textures/generate.py   生成方块贴图、门物品图标、贴图总览及连铺预览
│  ├─ textures/test_tiling.py 检查边缘亮度、窗棂宽度、回纹接缝和砖缝错位
│  ├─ data/build_data.py     生成配方、战利品表、标签、语言与 docs/方块属性.json
│  ├─ assets/build_models.py 生成 blockstates、方块模型与物品模型
│  ├─ assets/porch_art.py    第三批像素造型，画心取自同目录 landscape.png
│  ├─ assets/porch_models.py 生成第三批外露面、连接变体与 33 张贴图
│  └─ assets/test_porch.py   从模型与 PNG 校验表面、朝向、接缝与物品
├─ src/gametest/          游戏测试及测试结构
├─ src/preview/           成品加载、模型检查、交互测试与实机截图
└─ src/main/
   ├─ java/io/github/civinarriley/rileysdecor/
   │  ├─ RileysDecor.java            注册、创造标签页、可燃登记与事件
   │  ├─ ModBlocks.java              116 个方块及其方块物品
   │  ├─ DecorConfig.java            晶核与流彩地砖的服务端设置
   │  ├─ client/、entity/            蒲团坐姿渲染与临时座位
   │  └─ block/                      家具、拼接装饰、流彩地砖与长明晶核
   └─ resources/
      ├─ META-INF/neoforge.mods.toml, pack.mcmeta
      ├─ assets/rileys_decor/         贴图、语言、blockstates、方块/物品模型
      └─ data/                        配方、解锁进度、战利品表、标签与世界生成
```

构建产物、测试世界和临时文件不纳入版本控制。传输包与调试截图放在 `build/`，本地留存的正式 JAR 放在 `releases/`。`previews/` 保留文档引用的成品展示图。

## 重新生成资源

贴图生成与连铺测试需要 Python 3 和 Pillow。单独运行测试会直接检查游戏使用的 PNG。两张墙纸、六张马赛克和「纹理丢失方块」的贴图直接保存在资源目录，重新生成前请保留这九张原图。

```powershell
python tools/textures/generate.py   # 贴图 + 预览
python tools/data/build_data.py     # 配方/战利品表/标签/语言/属性
python tools/assets/build_models.py # 全部方块状态、模型和第三批贴图
python tools/textures/test_tiling.py # 贴图格式和连铺检查
python tools/assets/test_porch.py   # 第三批模型与实际贴图检查
```

## 构建与游戏测试

项目使用 Java 21 和 Gradle 8.12.1。在仓库根目录运行以下命令，Windows 下可将 `bash gradlew` 换成 `.\gradlew.bat`。依赖已缓存时可以追加 `--offline`。

```bash
bash gradlew build runGameTestServer
bash gradlew runPreview
bash gradlew runPreview -PcreativePreview # 创造标签页、取物、滚动、搜索和中英文名称
```

产物位于 `build/libs/rileys-decor-1.21.1-0.3.1.jar`。41 项游戏测试覆盖配方与解锁、掉落、方块拼接、蒲团交互、晶核效果和世界生成配置。测试和预览代码均独立于成品。

`runPreview` 需要图形环境。它在 `build/preview/` 创建独立世界，加载刚构建的 JAR，检查 4,206 个方块状态和 116 个物品模型，实测两款蒲团并保存截图。日志出现 `DECOR PREVIEW PASS` 后客户端自动退出。

加上 `-PcreativePreview` 可单独检查创造背包与名称；它仍会遍历方块和物品模型，并通过实际点击、取物、滚动、ASCII 模组 ID 搜索及语言切换保存三张界面截图，成功后输出 `DECOR CREATIVE PREVIEW PASS`。

## 版本

- `0.3.1` 加入独立的创造模式标签页，集中展示全部 116 个方块；英文模组名称统一为 `Riley's Decor`。
- `0.3.0` 新增 98 个方块和 168 条配方，加入两套石材、十六色发光饰块、图案地砖与地毯、可坐的蒲团和长明晶核。
- [`0.2.0`](https://github.com/Civinar-Riley/rileys-decor/releases/tag/v0.2.0) 加入「檐下小坐」六款装饰、六条合成配方、自动拼接和对应的游戏测试。
- `0.1.2` 更新 20 张方块贴图和木格门物品图标，改善窗棂、雕纹和砖缝的连铺效果，新增 4 项贴图检查。
- `0.1.1` 完善方块交互、配方解锁和掉落，加入 17 项游戏测试与庭院实机预览。
- `0.1.0` 加入 12 个装饰方块及其方块物品、数据和模型资源。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。发布的 JAR 在 `META-INF/LICENSE` 中附有协议全文。
