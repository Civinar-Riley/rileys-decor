package io.github.civinarriley.preview;

import io.github.civinarriley.rileysdecor.RileysDecor;
import io.github.civinarriley.rileysdecor.block.EverflameCoreBlock;
import io.github.civinarriley.rileysdecor.block.JoinedDecorBlock;
import io.github.civinarriley.rileysdecor.block.PrismaticTileBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;

import java.util.Random;

import static io.github.civinarriley.rileysdecor.ModBlocks.*;

/** 只在预览世界搭建四座展台。所有坐标都相对于超平坦草地。 */
final class Gallery {
    static final int Y = -60;
    private static final String[] DYES = {"red", "orange", "yellow", "lime", "green", "cyan", "light_blue", "blue",
            "purple", "magenta", "pink", "brown", "black", "gray", "light_gray", "white"};
    private final ServerLevel level;

    Gallery(ServerLevel level) {
        this.level = level;
    }

    static BlockPos pos(int x, int y, int z) {
        return new BlockPos(x, Y + y, z);
    }

    private static Block block(String key) {
        return BuiltInRegistries.BLOCK.getOptional(ResourceLocation.fromNamespaceAndPath(RileysDecor.ID, key)).orElseThrow();
    }

    private void put(int x, int y, int z, BlockState state) {
        level.setBlock(pos(x, y, z), state, Block.UPDATE_CLIENTS);
    }

    private void put(int x, int y, int z, Block block) {
        put(x, y, z, block.defaultBlockState());
    }

    private void fill(int x, int y, int z, int endX, int endY, int endZ, BlockState state) {
        for (int i = x; i <= endX; i++) for (int j = y; j <= endY; j++) for (int k = z; k <= endZ; k++) put(i, j, k, state);
    }

    private void fill(int x, int y, int z, int endX, int endY, int endZ, Block block) {
        fill(x, y, z, endX, endY, endZ, block.defaultBlockState());
    }

    private void connected(int x, int y, int z, Block block) {
        BlockPos pos = pos(x, y, z);
        level.setBlockAndUpdate(pos, Block.updateFromNeighbourShapes(block.defaultBlockState(), level, pos));
    }

    private static BlockState beam(Block wood) {
        return wood.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.X);
    }

    private static BlockState north(Block stairs) {
        return stairs.defaultBlockState().setValue(StairBlock.FACING, Direction.NORTH);
    }

    private void tree(int x, int z, int h, Block leaves, long seed) {
        Random random = new Random(seed);
        fill(x, 0, z, x, h, z, leaves == Blocks.CHERRY_LEAVES ? Blocks.CHERRY_LOG : Blocks.OAK_LOG);
        for (int n = 0; n < 8; n++) {
            int bx = x + random.nextInt(5) - 2, by = h - 1 + random.nextInt(3), bz = z + random.nextInt(5) - 2;
            for (int i = -3; i <= 3; i++) for (int j = -2; j <= 2; j++) for (int k = -3; k <= 3; k++) {
                if (i*i + 2*j*j + k*k < 6 + random.nextInt(4)) put(bx+i, by+j, bz+k, leaves.defaultBlockState()
                        .setValue(LeavesBlock.PERSISTENT, true));
            }
        }
    }

    void build() {
        for (int x = -43; x <= 70; x += 4) tree(x, -9, 5 + Math.floorMod(x, 4),
                x % 3 == 0 ? Blocks.CHERRY_LEAVES : Blocks.OAK_LEAVES, 150L + x);
        house();
        paving();
        masonry();
        lights();
    }

    private void house() {
        var post = Blocks.STRIPPED_SPRUCE_LOG;
        var dark = beam(Blocks.STRIPPED_DARK_OAK_LOG);
        fill(-10, 0, -2, 10, 0, 12, PARQUET_FLOOR.get());
        fill(-9, 1, -1, 9, 4, -1, WALLPAPER_STRIPE.get());
        fill(-10, 1, 0, 10, 1, 0, dark);
        fill(-10, 5, 0, 10, 5, 0, dark);
        fill(-10, 5, 1, 10, 5, 1, dark);
        fill(-10, 6, -1, 10, 6, 3, Blocks.DEEPSLATE_TILES);
        fill(-10, 5, 3, 10, 5, 3, beam(post));
        fill(-10, 6, 4, 10, 6, 4, north(block("inkstone_bricks_stairs")));
        for (int side : new int[]{-1, 1}) {
            int center = side * 4;
            fill(center - 1, 2, -1, center + 1, 4, -1, Blocks.AIR);
            fill(center - 1, 2, 0, center + 1, 4, 0, LATTICE_WINDOW.get());
            put(side * 3, 1, 1, WATER_LILY_BASIN.get());
            put(side * 2, 4, 1, COPPER_LANTERN.get());
            put(side * 4, 4, 1, BAMBOO_BLIND.get().defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.SOUTH));
            put(side * 5, 4, 1, COPPER_LEAF_CHIME.get());
            fill(side * 7, 1, 1, side * 7, 1, 8, block("polished_inkstone_slab"));
            for (int z = 2; z < 10; z += 3) tree(side * 10, z, 4, Blocks.FLOWERING_AZALEA_LEAVES, z + 16);
        }
        for (int x : new int[]{-9, -6, -2, 2, 6, 9}) {
            fill(x, 1, 0, x, 4, 0, post);
            put(x, 1, 0, block("chiseled_inkstone"));
        }
        for (int x = -1; x <= 1; x++) {
            var panel = MOUNTAIN_SCREEN.get().defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.SOUTH)
                    .setValue(JoinedDecorBlock.LEFT, x != -1).setValue(JoinedDecorBlock.RIGHT, x != 1);
            put(x, 1, 1, panel);
            put(x, 2, 1, panel.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER));
        }
        for (int x = -1; x <= 1; x++) for (int z = 3; z <= 6; z++) connected(x, 1, z, GREEK_KEY_CARPET.get());
        put(-2, 1, 4, CUSHION_RED.get());
        put(2, 1, 4, CUSHION_TEAL.get());
        for (int x : new int[]{-6, 6}) {
            fill(x, 1, 2, x, 4, 2, block("cloudstone_pillar"));
            put(x, 1, 2, block("chiseled_cloudstone"));
        }
        for (int x = -10; x <= 10; x++) put(x, 0, 9, block("polished_inkstone"));
    }

    private void paving() {
        fill(11, 0, -3, 37, 0, 16, PARQUET_FLOOR.get());
        fill(11, 0, 0, 37, 0, 5, block("polished_inkstone"));
        var patterns = new String[]{"medallion", "octagram", "greek_key", "pinwheel"};
        for (int i = 0; i < 4; i++) {
            int x = 15 + i * 5;
            fill(x, 0, 1, x + 3, 0, 4, block(patterns[i] + "_tile"));
            for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) connected(x+a, 1, 7+b, block(patterns[i] + "_carpet"));
        }
        fill(14, 0, 12, 34, 0, 16, WOOD_GRAIN_TILE_FLOOR.get());
        for (int x = 14; x <= 34; x += 5) {
            put(x, 0, 0, block("chiseled_cloudstone"));
            put(x, 0, 5, block("chiseled_cloudstone"));
        }
    }

    private void masonry() {
        fill(-38, 0, -1, -12, 0, 11, block("polished_inkstone"));
        fill(-37, 0, 6, -13, 0, 11, CHECKER_TILE_FLOOR.get());
        for (int side : new int[]{-1, 1}) {
            int c = -25 + 5 * side;
            String key = side < 0 ? "cloudstone" : "inkstone";
            fill(c - 4, 1, 0, c + 4, 5, 0, block(key + "_bricks"));
            fill(c - 4, 1, 0, c + 4, 1, 0, block("polished_" + key));
            fill(c - 4, 5, 0, c + 4, 5, 0, block(key));
            fill(c - 4, 6, 0, c + 4, 6, 0, beam(block(key + "_pillar")));
            fill(c - 4, 0, 1, c + 4, 0, 5, block(key));
            fill(c - 2, 1, 1, c + 2, 1, 2, block("polished_" + key));
            fill(c - 2, 1, 3, c + 2, 1, 3, north(block(key + "_bricks_stairs")));
            for (int edge : new int[]{-1, 1}) {
                int x = c + edge * 3;
                fill(x, 1, 1, x, 5, 1, block(key + "_pillar"));
                put(x, 1, 1, block("chiseled_" + key));
                put(x, 5, 1, block("chiseled_" + key));
                put(x, 6, 1, block("polished_" + key + "_slab"));
                put(c + edge, edge > 0 ? 4 : 2, 0, block("cracked_" + key + "_bricks"));
                for (int z = 2; z <= 5; z++) connected(x, 1, z, block(key + "_bricks_wall"));
                put(x, 2, 5, Blocks.LANTERN);
            }
            put(c, 3, 0, block("chiseled_" + key));
            put(c, 5, 1, COPPER_LANTERN.get());
        }
        fill(-25, 1, 0, -25, 5, 0, Blocks.STRIPPED_SPRUCE_LOG);
        fill(-25, 0, 1, -25, 0, 5, MEANDER_STONE_BRICKS.get());
        for (int x : new int[]{-38, -12}) tree(x, -1, 5, Blocks.CHERRY_LEAVES, x + 50);
    }

    private void lights() {
        fill(37, 0, -2, 60, 0, 12, block("polished_inkstone"));
        fill(37, 1, 0, 60, 5, 0, block("inkstone_bricks"));
        for (int x = 41; x <= 56; x++) {
            String base = DYES[x - 41] + "_decor_block";
            fill(x, 1, 0, x, 3, 0, block(base));
            put(x, 1, 1, north(block(base + "_stairs")));
            put(x, 1, 2, block(base + "_slab"));
            put(x, 4, 0, MOSAIC_DECOR.get());
            for (int z = 4; z <= 6; z++) put(x, 0, z, PRISMATIC_TILE.get().defaultBlockState()
                    .setValue(PrismaticTileBlock.COLOR, (x + z * 5) % 16));
        }
        for (int x : new int[]{40, 57}) fill(x, 1, 0, x, 4, 0, block("cloudstone_pillar"));
        fill(66, 0, -2, 78, 0, 9, WOOD_GRAIN_TILE_FLOOR.get());
        fill(66, 1, 0, 78, 4, 0, WALLPAPER_PLAID.get());
        fill(71, 1, 0, 73, 4, 0, WALLPAPER_STRIPE.get());
        for (int x : new int[]{68, 70, 74, 76}) fill(x, 1, 0, x, 4, 0, Blocks.STRIPPED_DARK_OAK_LOG);
        fill(68, 1, 2, 76, 1, 2, block("polished_inkstone"));
        for (int x : new int[]{71, 73}) {
            put(x, 1, 2, block("chiseled_inkstone"));
            put(x, 2, 2, EVERFLAME_CORE.get().defaultBlockState().setValue(EverflameCoreBlock.ENABLED, x == 71));
        }
        put(69, 2, 2, Blocks.POTTED_BAMBOO);
        put(75, 2, 2, Blocks.POTTED_FLOWERING_AZALEA);
    }
}
