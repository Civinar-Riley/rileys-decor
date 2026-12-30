package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.block.PlinthSlabBlock;
import io.github.civinarriley.rileysdecor.block.WoodenRailingBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.function.Function;

/**
 * 方块与方块物品注册。数值与 docs/方块属性.json 一一对应。
 * 挖掘标签/需求标签、战利品表、配方均以数据文件形式放在 src/main/resources/data 下。
 */
public final class ModBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(RileysDecor.ID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(RileysDecor.ID);

    private static final List<DeferredBlock<?>> ALL_LIST = new ArrayList<>();

    /** 铜绿宫灯：3.0/6.0，需石镐及以上（needs_stone_tool），亮度 15。 */
    public static final DeferredBlock<Block> COPPER_LANTERN = register("copper_lantern", Block::new,
            BlockBehaviour.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops()
                    .sound(SoundType.COPPER).lightLevel(state -> 15).mapColor(MapColor.COLOR_ORANGE)
                    .pushReaction(PushReaction.NORMAL));

    /** 石灯笼：2.0/6.0，任意镐挖掘，亮度 12。 */
    public static final DeferredBlock<Block> STONE_LANTERN = register("stone_lantern", Block::new,
            BlockBehaviour.Properties.of().strength(2.0F, 6.0F).sound(SoundType.STONE)
                    .lightLevel(state -> 12).mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 木格窗：2.0/3.0，斧类，不遮挡，镂空（cutout_mipped），可燃。 */
    public static final DeferredBlock<Block> LATTICE_WINDOW = register("lattice_window", Block::new,
            BlockBehaviour.Properties.of().strength(2.0F, 3.0F).sound(SoundType.WOOD).noOcclusion()
                    .mapColor(MapColor.WOOD).pushReaction(PushReaction.NORMAL));

    /** 雕纹石柱：1.5/6.0，任意镐，可绕轴（axis）旋转。 */
    public static final DeferredBlock<RotatedPillarBlock> CARVED_PILLAR = register("carved_pillar",
            RotatedPillarBlock::new, BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.STONE)
                    .mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 木箱：2.5/2.5，斧类，纯装饰，可燃。 */
    public static final DeferredBlock<Block> WOODEN_CRATE = register("wooden_crate", Block::new,
            BlockBehaviour.Properties.of().strength(2.5F, 2.5F).sound(SoundType.WOOD)
                    .mapColor(MapColor.WOOD).pushReaction(PushReaction.NORMAL));

    /** 铜绿雕砖：3.0/6.0，需石镐及以上，装饰铜纹砖。 */
    public static final DeferredBlock<Block> COPPER_BRICK = register("copper_brick", Block::new,
            BlockBehaviour.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops()
                    .sound(SoundType.COPPER).mapColor(MapColor.COLOR_ORANGE).pushReaction(PushReaction.NORMAL));

    /** 木格门：2×3 上半格棂 + 下半门板，原版橡木门集（BlockSetType.OAK），不遮挡，可燃。 */
    public static final DeferredBlock<DoorBlock> LATTICE_DOOR = register("lattice_door",
            props -> new DoorBlock(BlockSetType.OAK, props),
            BlockBehaviour.Properties.of().strength(3.0F, 3.0F).sound(SoundType.WOOD).noOcclusion()
                    .mapColor(MapColor.WOOD).pushReaction(PushReaction.DESTROY));

    /** 木栏杆：四向连接，视觉细杆，碰撞箱按 1 格高整块挡路，不遮挡，可燃。 */
    public static final DeferredBlock<WoodenRailingBlock> WOODEN_RAILING = register("wooden_railing",
            WoodenRailingBlock::new, BlockBehaviour.Properties.of().strength(2.0F, 3.0F).sound(SoundType.WOOD)
                    .noOcclusion().mapColor(MapColor.WOOD).pushReaction(PushReaction.NORMAL));

    /** 柱础：不可含水的三态台阶（bottom / top / double），可倒贴到天花板上作柱头。 */
    public static final DeferredBlock<PlinthSlabBlock> STONE_PLINTH = register("stone_plinth",
            PlinthSlabBlock::new, BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.STONE)
                    .mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 回纹石砖：1.5/6.0，任意镐。 */
    public static final DeferredBlock<Block> MEANDER_STONE_BRICKS = register("meander_stone_bricks", Block::new,
            BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.STONE)
                    .mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 回纹石砖楼梯：原版楼梯行为（可含水）。 */
    public static final DeferredBlock<StairBlock> MEANDER_STONE_BRICKS_STAIRS = register("meander_stone_bricks_stairs",
            props -> new StairBlock(MEANDER_STONE_BRICKS.get().defaultBlockState(), props),
            BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.STONE)
                    .mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 回纹石砖台阶：原版台阶行为（可含水）。 */
    public static final DeferredBlock<SlabBlock> MEANDER_STONE_BRICKS_SLAB = register("meander_stone_bricks_slab",
            SlabBlock::new, BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.STONE)
                    .mapColor(MapColor.STONE).pushReaction(PushReaction.NORMAL));

    /** 注册顺序快照（创造模式标签页按此顺序排列）。 */
    public static final List<DeferredBlock<?>> ALL = Collections.unmodifiableList(ALL_LIST);

    private ModBlocks() {
    }

    private static <B extends Block> DeferredBlock<B> register(
            String name,
            Function<BlockBehaviour.Properties, ? extends B> factory,
            BlockBehaviour.Properties properties) {
        DeferredBlock<B> holder = BLOCKS.registerBlock(name, factory, properties);
        ITEMS.registerSimpleBlockItem(holder);
        ALL_LIST.add(holder);
        return holder;
    }
}
