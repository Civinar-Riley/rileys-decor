package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.block.BambooBlindBlock;
import io.github.civinarriley.rileysdecor.block.CloudBracketBlock;
import io.github.civinarriley.rileysdecor.block.CopperLeafChimeBlock;
import io.github.civinarriley.rileysdecor.block.MortiseBenchBlock;
import io.github.civinarriley.rileysdecor.block.MountainScreenBlock;
import io.github.civinarriley.rileysdecor.block.PlinthSlabBlock;
import io.github.civinarriley.rileysdecor.block.WaterLilyBasinBlock;
import io.github.civinarriley.rileysdecor.block.WoodenRailingBlock;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TransparentBlock;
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
            stone(2.0F).lightLevel(state -> 12));

    /** 木格窗：2.0/3.0，斧类，不遮挡，镂空（cutout_mipped），可燃。 */
    public static final DeferredBlock<TransparentBlock> LATTICE_WINDOW = register("lattice_window",
            TransparentBlock::new, openworkWood());

    /** 雕纹石柱：1.5/6.0，任意镐，可绕轴（axis）旋转。 */
    public static final DeferredBlock<RotatedPillarBlock> CARVED_PILLAR = register("carved_pillar",
            RotatedPillarBlock::new, stone(1.5F));

    /** 木箱：2.5/2.5，斧类，纯装饰，可燃。 */
    public static final DeferredBlock<Block> WOODEN_CRATE = register("wooden_crate", Block::new,
            BlockBehaviour.Properties.of().strength(2.5F, 2.5F).sound(SoundType.WOOD).ignitedByLava()
                    .mapColor(MapColor.WOOD).pushReaction(PushReaction.NORMAL));

    /** 铜绿雕砖：3.0/6.0，需石镐及以上，装饰铜纹砖。 */
    public static final DeferredBlock<Block> COPPER_BRICK = register("copper_brick", Block::new,
            BlockBehaviour.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops()
                    .sound(SoundType.COPPER).mapColor(MapColor.COLOR_ORANGE).pushReaction(PushReaction.NORMAL));

    /** 木格门：2×3 上半格棂 + 下半门板，原版橡木门集（BlockSetType.OAK），不遮挡，可燃。 */
    public static final DeferredBlock<DoorBlock> LATTICE_DOOR = register("lattice_door",
            props -> new DoorBlock(BlockSetType.OAK, props),
            BlockBehaviour.Properties.of().strength(3.0F, 3.0F).sound(SoundType.WOOD).noOcclusion().ignitedByLava()
                    .mapColor(MapColor.WOOD).pushReaction(PushReaction.DESTROY));

    /** 木栏杆：四向连接，视觉细杆，碰撞箱按 1 格高整块挡路，不遮挡，可燃。 */
    public static final DeferredBlock<WoodenRailingBlock> WOODEN_RAILING = register("wooden_railing",
            WoodenRailingBlock::new, openworkWood());

    /** 柱础：不可含水的三态台阶（bottom / top / double），可倒贴到天花板上作柱头。 */
    public static final DeferredBlock<PlinthSlabBlock> STONE_PLINTH = register("stone_plinth",
            PlinthSlabBlock::new, stone(1.5F));

    /** 回纹石砖：1.5/6.0，任意镐。 */
    public static final DeferredBlock<Block> MEANDER_STONE_BRICKS = register("meander_stone_bricks", Block::new,
            stone(1.5F));

    /** 回纹石砖楼梯：原版楼梯行为（可含水）。 */
    public static final DeferredBlock<StairBlock> MEANDER_STONE_BRICKS_STAIRS = register("meander_stone_bricks_stairs",
            props -> new StairBlock(MEANDER_STONE_BRICKS.get().defaultBlockState(), props), stone(1.5F));

    /** 回纹石砖台阶：原版台阶行为（可含水）。 */
    public static final DeferredBlock<SlabBlock> MEANDER_STONE_BRICKS_SLAB = register("meander_stone_bricks_slab",
            SlabBlock::new, stone(1.5F));

    // 檐下小坐。依附梁柱或占两格的装饰遇活塞时整体拆下。
    public static final DeferredBlock<CloudBracketBlock> CLOUD_BRACKET = register("cloud_bracket",
            CloudBracketBlock::new, openworkWood().pushReaction(PushReaction.DESTROY));

    public static final DeferredBlock<CopperLeafChimeBlock> COPPER_LEAF_CHIME = register("copper_leaf_chime",
            CopperLeafChimeBlock::new, BlockBehaviour.Properties.of().strength(3.0F, 6.0F).requiresCorrectToolForDrops()
                    .sound(SoundType.COPPER).mapColor(MapColor.COLOR_ORANGE).noCollission().pushReaction(PushReaction.DESTROY));

    public static final DeferredBlock<BambooBlindBlock> BAMBOO_BLIND = register("bamboo_blind",
            BambooBlindBlock::new, openworkWood().noCollission().pushReaction(PushReaction.DESTROY));

    public static final DeferredBlock<MortiseBenchBlock> MORTISE_BENCH = register("mortise_bench",
            MortiseBenchBlock::new, openworkWood());

    public static final DeferredBlock<WaterLilyBasinBlock> WATER_LILY_BASIN = register("water_lily_basin",
            WaterLilyBasinBlock::new, stone(1.5F).noOcclusion());

    public static final DeferredBlock<MountainScreenBlock> MOUNTAIN_SCREEN = register("mountain_screen",
            MountainScreenBlock::new, openworkWood().pushReaction(PushReaction.DESTROY));

    /** 注册顺序快照（创造模式标签页按此顺序排列）。 */
    public static final List<DeferredBlock<?>> ALL = Collections.unmodifiableList(ALL_LIST);

    private ModBlocks() {
    }

    private static BlockBehaviour.Properties stone(float hardness) {
        return BlockBehaviour.Properties.of().strength(hardness, 6.0F).requiresCorrectToolForDrops()
                .sound(SoundType.STONE).mapColor(MapColor.STONE);
    }

    // 窗和栏杆都保留整格碰撞，但不应被当成实心墙遮挡视线或传导红石。
    private static BlockBehaviour.Properties openworkWood() {
        return BlockBehaviour.Properties.of().strength(2.0F, 3.0F).sound(SoundType.WOOD).mapColor(MapColor.WOOD)
                .noOcclusion().ignitedByLava()
                .isValidSpawn((state, level, pos, type) -> false)
                .isRedstoneConductor((state, level, pos) -> false)
                .isSuffocating((state, level, pos) -> false)
                .isViewBlocking((state, level, pos) -> false);
    }

    private static <B extends Block> DeferredBlock<B> register(
            String name,
            Function<BlockBehaviour.Properties, ? extends B> factory,
            BlockBehaviour.Properties properties) {
        DeferredBlock<B> holder = BLOCKS.registerBlock(name, factory, properties);
        ITEMS.registerItem(name, props -> {
            B block = holder.get();
            return block instanceof DoorBlock || block instanceof MountainScreenBlock
                    ? new DoubleHighBlockItem(block, props) : new BlockItem(block, props);
        });
        ALL_LIST.add(holder);
        return holder;
    }
}
