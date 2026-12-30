package io.github.civinarriley.rileysdecor;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import java.util.List;

import static io.github.civinarriley.rileysdecor.DecorGameTests.*;
import static io.github.civinarriley.rileysdecor.ModBlocks.*;
import static io.github.civinarriley.rileysdecor.block.JoinedDecorBlock.LEFT;
import static io.github.civinarriley.rileysdecor.block.JoinedDecorBlock.RIGHT;
import static io.github.civinarriley.rileysdecor.block.MountainScreenBlock.HALF;
import static net.minecraft.world.level.block.state.properties.BlockStateProperties.HORIZONTAL_FACING;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER;

@GameTestHolder(RileysDecor.ID)
@PrefixGameTestTemplate(false)
public final class PorchGameTests {
    private static final BlockPos CENTER = new BlockPos(3, 2, 3);

    private static void place(GameTestHelper test, ServerPlayer player, Block block, BlockPos pos, Direction front) {
        player.setYRot(front.getOpposite().toYRot());
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(block));
        test.assertTrue(use(test, player, pos.below(), Direction.UP).consumesAction(), "Placement failed for " + block);
        test.assertTrue(player.getMainHandItem().isEmpty(), "Expected one item consumed");
        test.assertBlockPresent(block, pos);
        test.assertBlockProperty(pos, HORIZONTAL_FACING, front);
    }

    private static void checkJoin(GameTestHelper test, BlockPos pos, boolean left, boolean right) {
        test.assertBlockProperty(pos, LEFT, left);
        test.assertBlockProperty(pos, RIGHT, right);
        BlockState state = test.getBlockState(pos);
        if (state.is(MOUNTAIN_SCREEN.get())) {
            test.assertBlockProperty(pos, HALF, LOWER);
            test.assertTrue(test.getBlockState(pos.above()) == state.setValue(HALF, UPPER), "Screen halves disagree at " + pos);
        }
    }

    private static boolean contains(VoxelShape shape, int x, int y, int z) {
        return Shapes.joinIsNotEmpty(shape, Block.box(x, y, z, x + 1, y + 1, z + 1), BooleanOp.AND);
    }

    @GameTest(template = "empty")
    public static void hangingPiecesNeedSupport(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(CENTER.below(), Blocks.STONE);
        for (Block block : List.<Block>of(BAMBOO_BLIND.get(), COPPER_LEAF_CHIME.get(), CLOUD_BRACKET.get())) {
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(block));
            test.assertTrue(!use(test, player, CENTER.below(), Direction.UP).consumesAction(), "Unsupported " + block);
            test.assertTrue(player.getMainHandItem().getCount() == 1, "Unsupported placement consumed item");
            test.setBlock(CENTER.above(), block == COPPER_LEAF_CHIME.get() ? Blocks.CHAIN : CARVED_PILLAR.get());
            use(test, player, CENTER.above(), Direction.DOWN);
            test.assertBlockPresent(block, CENTER);
            var state = test.getBlockState(CENTER);
            var level = test.getLevel();
            var world = test.absolutePos(CENTER);
            test.assertTrue(!state.getShape(level, world).isEmpty(), "Unselectable " + block);
            test.assertTrue(state.getCollisionShape(level, world).isEmpty() == (block != CLOUD_BRACKET.get()),
                    "Unexpected collision for " + block);
            test.setBlock(CENTER.above(), Blocks.AIR);
            test.assertBlockNotPresent(block, CENTER);
            test.assertItemEntityCountIs(block.asItem(), CENTER, 1, 1);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void bracketFacesOpening(GameTestHelper test) {
        var player = survival(test);
        var bracket = CLOUD_BRACKET.get();
        for (var arm : Direction.Plane.HORIZONTAL) {
            BlockPos column = CENTER.relative(arm.getOpposite());
            test.setBlock(column, CARVED_PILLAR.get());
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(bracket, 2));
            use(test, player, column, arm);
            test.assertBlockProperty(CENTER, HORIZONTAL_FACING, arm);
            test.setBlock(CENTER, Blocks.AIR);
            test.setBlock(CENTER.above(), Blocks.OAK_PLANKS);
            player.setYRot(arm.getClockWise().toYRot());
            use(test, player, CENTER.above(), Direction.DOWN);
            test.assertBlockProperty(CENTER, HORIZONTAL_FACING, arm);
            test.setBlock(CENTER.above(), Blocks.AIR);
            test.assertBlockPresent(bracket, CENTER);
            test.setBlock(column, Blocks.AIR);
            test.assertBlockNotPresent(bracket, CENTER);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void bracketUsesHitSideWithoutColumn(GameTestHelper test) {
        var player = survival(test);
        player.setYRot(Direction.NORTH.toYRot());
        test.setBlock(CENTER.above(), Blocks.OAK_PLANKS);
        var beam = test.absolutePos(CENTER.above());
        for (int sign : new int[]{-1, 1}) {
            var hit = new BlockHitResult(beam.getCenter().add(sign * .32, -.5, 0), Direction.DOWN, beam, false);
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CLOUD_BRACKET.get()));
            player.gameMode.useItemOn(player, test.getLevel(), player.getMainHandItem(), InteractionHand.MAIN_HAND, hit);
            test.assertBlockProperty(CENTER, HORIZONTAL_FACING, sign < 0 ? Direction.EAST : Direction.WEST);
            test.setBlock(CENTER, Blocks.AIR);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void endsJoinAndSplitInEveryDirection(GameTestHelper test) {
        var player = survival(test);
        for (var block : List.of(MORTISE_BENCH.get(), MOUNTAIN_SCREEN.get())) {
            for (var front : Direction.Plane.HORIZONTAL) {
                BlockPos left = CENTER.relative(front.getClockWise());
                BlockPos right = CENTER.relative(front.getCounterClockWise());
                for (var pos : List.of(left, CENTER, right)) test.setBlock(pos.below(), Blocks.STONE);
                place(test, player, block, right, front);
                checkJoin(test, right, false, false);
                place(test, player, block, CENTER, front);
                checkJoin(test, CENTER, false, true);
                checkJoin(test, right, true, false);
                place(test, player, block, left, front);
                checkJoin(test, left, false, true);
                checkJoin(test, CENTER, true, true);
                checkJoin(test, right, true, false);
                test.setBlock(CENTER, Blocks.AIR);
                checkJoin(test, left, false, false);
                checkJoin(test, right, false, false);
                place(test, player, block, CENTER, front.getOpposite());
                checkJoin(test, left, false, false);
                checkJoin(test, CENTER, false, false);
                checkJoin(test, right, false, false);
                test.setBlock(CENTER, Blocks.AIR);
                place(test, player, block, CENTER, front);
                checkJoin(test, CENTER, true, true);
                for (var pos : List.of(left, CENTER, right)) test.setBlock(pos, Blocks.AIR);
            }
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void benchHasSharedFeet(GameTestHelper test) {
        var player = survival(test);
        var bench = MORTISE_BENCH.get();
        for (var pos : List.of(CENTER, CENTER.east())) {
            test.setBlock(pos.below(), Blocks.STONE);
            place(test, player, bench, pos, Direction.SOUTH);
        }
        for (var pos : List.of(CENTER, CENTER.east())) {
            var state = test.getBlockState(pos);
            var shape = state.getCollisionShape(test.getLevel(), test.absolutePos(pos));
            int leg = pos.equals(CENTER) ? 15 : 0;
            test.assertTrue(shape.max(Direction.Axis.Y) == .5 && !contains(shape, 8, 0, 8), "Bad seat height or filled void");
            test.assertTrue(contains(shape, leg, 0, 4) && !contains(shape, leg == 0 ? 1 : 14, 0, 4), "Doubled leg at joint");
        }
        mine(test, player, CENTER.east(), Items.AIR, bench, 1);
        checkJoin(test, CENTER, false, false);
        var standalone = test.getBlockState(CENTER).getShape(test.getLevel(), test.absolutePos(CENTER));
        test.assertTrue(contains(standalone, 14, 0, 4) && !contains(standalone, 15, 0, 4), "End leg did not return");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void basinTurnsFlowerWithoutAddingFluid(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(CENTER.below(), Blocks.STONE);
        for (var front : Direction.Plane.HORIZONTAL) {
            place(test, player, WATER_LILY_BASIN.get(), CENTER, front);
            var state = test.getBlockState(CENTER);
            var world = test.absolutePos(CENTER);
            var shape = state.getShape(test.getLevel(), world);
            var solid = state.getCollisionShape(test.getLevel(), world);
            int x = 8 + front.getCounterClockWise().getStepX() * 2 - front.getStepX() * 2;
            int z = 8 + front.getCounterClockWise().getStepZ() * 2 - front.getStepZ() * 2;
            test.assertTrue(shape.max(Direction.Axis.Y) == .75 && contains(shape, x, 10, z), "Wrong flower corner " + front);
            test.assertTrue(solid.max(Direction.Axis.Y) == 9.0 / 16 && !contains(solid, 0, 8, 0), "Bad rim");
            test.assertTrue(state.getFluidState().isEmpty(), "Basin leaked water");
            test.setBlock(CENTER, Blocks.AIR);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void screenReservesBothSpaces(GameTestHelper test) {
        var player = survival(test);
        var screen = MOUNTAIN_SCREEN.get();
        test.setBlock(CENTER.below(), Blocks.OAK_SLAB);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(screen));
        test.assertTrue(!use(test, player, CENTER.below(), Direction.UP).consumesAction(), "Placed on lower slab");
        test.setBlock(CENTER.below(), Blocks.DIRT);
        test.setBlock(CENTER.above(), Blocks.STONE);
        test.assertTrue(!use(test, player, CENTER.below(), Direction.UP).consumesAction(), "Replaced occupied upper space");
        test.assertTrue(player.getMainHandItem().getCount() == 1, "Refused placement lost item");
        test.assertBlockPresent(Blocks.STONE, CENTER.above());
        test.assertBlockPresent(Blocks.AIR, CENTER);
        test.setBlock(CENTER.above(), Blocks.AIR);
        test.setBlock(CENTER, Blocks.TALL_GRASS);
        test.setBlock(CENTER.above(), Blocks.TALL_GRASS.defaultBlockState().setValue(HALF, UPPER));
        use(test, player, CENTER.below(), Direction.UP);
        test.assertBlockPresent(screen, CENTER);
        checkJoin(test, CENTER, false, false);
        test.setBlock(CENTER.below(), Blocks.AIR);
        test.assertBlockNotPresent(screen, CENTER);
        test.assertBlockNotPresent(screen, CENTER.above());
        test.assertItemEntityCountIs(screen.asItem(), CENTER, 1, 1);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void screenBreakEitherHalf(GameTestHelper test) {
        var player = survival(test);
        var screen = MOUNTAIN_SCREEN.get();
        for (var side : List.of(Direction.WEST, Direction.EAST)) {
            BlockPos pos = CENTER.relative(side, 2);
            var target = side == Direction.WEST ? pos : pos.above();
            test.setBlock(pos.below(), Blocks.STONE);
            place(test, player, screen, pos, Direction.SOUTH);
            player.setGameMode(GameType.CREATIVE);
            mine(test, player, target, Items.AIR, screen, 0);
            test.assertBlockNotPresent(screen, pos);
            test.assertBlockNotPresent(screen, pos.above());
            player.setGameMode(GameType.SURVIVAL);
            place(test, player, screen, pos, Direction.SOUTH);
            mine(test, player, target, Items.AIR, screen, 1);
            test.assertBlockNotPresent(screen, pos);
            test.assertBlockNotPresent(screen, pos.above());
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void joinedTransforms(GameTestHelper test) {
        for (Block block : List.of(MORTISE_BENCH.get(), MOUNTAIN_SCREEN.get())) {
            for (BlockState s : block.getStateDefinition().getPossibleStates()) {
                for (Mirror mirror : Mirror.values()) {
                    BlockState mirrored = s.mirror(mirror);
                    test.assertTrue(mirrored.getValue(HORIZONTAL_FACING) == mirror.mirror(s.getValue(HORIZONTAL_FACING))
                            && mirrored.getValue(LEFT) == s.getValue(mirror == Mirror.NONE ? LEFT : RIGHT)
                            && mirrored.mirror(mirror) == s, "Bad mirror on " + s);
                }
                for (Rotation rotation : Rotation.values()) {
                    BlockState rotated = s.rotate(test.getLevel(), test.absolutePos(CENTER), rotation);
                    test.assertTrue(rotated == s.setValue(HORIZONTAL_FACING, rotation.rotate(s.getValue(HORIZONTAL_FACING))),
                            "Bad rotation on " + s);
                }
            }
        }
        test.succeed();
    }
}
