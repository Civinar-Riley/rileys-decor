package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.entity.CushionSeatEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import static io.github.civinarriley.rileysdecor.DecorGameTests.use;
import static io.github.civinarriley.rileysdecor.ModBlocks.CUSHION_RED;
import static io.github.civinarriley.rileysdecor.ModBlocks.CUSHION_TEAL;

@GameTestHolder(RileysDecor.ID)
@PrefixGameTestTemplate(false)
public final class CushionGameTests {
    private static final BlockPos POS = new BlockPos(3, 2, 3);

    // NeoForge 的 FakePlayer 会拒绝所有 startRiding，须用有连接的测试玩家。
    @SuppressWarnings("removal")
    private static ServerPlayer rider(GameTestHelper test) {
        ServerPlayer player = test.makeMockServerPlayerInLevel();
        player.setPos(test.absolutePos(POS.south(2)).getCenter());
        return player;
    }

    private static void place(GameTestHelper test, Block block) {
        test.setBlock(POS.below(), Blocks.STONE);
        test.setBlock(POS, block);
    }

    private static CushionSeatEntity sit(GameTestHelper test, ServerPlayer player) {
        var level = test.getLevel();
        var pos = test.absolutePos(POS);
        double top = pos.getY() + level.getBlockState(pos).getCollisionShape(level, pos).max(Direction.Axis.Y);
        test.assertTrue(top == pos.getY() + 0.25, "Cushion top must match the four-pixel model");
        test.assertTrue(use(test, player, POS, Direction.UP).consumesAction(), "Main hand click did not sit");
        test.assertTrue(player.getVehicle() instanceof CushionSeatEntity, "Missing seat after useItemOn");
        var seat = (CushionSeatEntity) player.getVehicle();
        test.assertTrue(!seat.shouldBeSaved() && seat.isInvisible() && seat.isNoGravity(), "Seat must be transient");
        seat.positionRider(player);
        test.assertTrue(Math.abs(player.getBoundingBox().minY - top) < 1.0E-6,
                "Rider feet crossed the seat surface: " + player.getY() + " expected " + top);
        test.assertTrue(Math.abs(player.getX() - pos.getX() - 0.5) < 1.0E-6
                && Math.abs(player.getZ() - pos.getZ() - 0.5) < 1.0E-6, "Rider did not center on cushion");
        test.assertTrue(level.noCollision(player, player.getBoundingBox()), "Seated player intersects terrain");
        double eye = (player.getEyeY() - top) / player.getScale();
        test.assertTrue(eye > 1.0 && eye < 1.12, "Seated eye height is wrong: " + eye);
        test.assertTrue(player.getBbHeight() < 1.3 * player.getScale(), "Standing hitbox retained");
        return seat;
    }

    @GameTest(template = "empty")
    public static void cushionSitAndLeave(GameTestHelper test) {
        for (var block : new Block[]{CUSHION_RED.get(), CUSHION_TEAL.get()}) {
            place(test, block);
            var player = rider(test);
            float eye = player.getEyeHeight(), height = player.getBbHeight();
            var seat = sit(test, player);
            seat.tick();
            test.assertTrue(!seat.isRemoved(), "Occupied seat disappeared");
            player.stopRiding();
            test.assertTrue(!player.isPassenger() && eye == player.getEyeHeight() && height == player.getBbHeight(),
                    "Dismount did not restore normal dimensions");
            test.assertTrue(Math.abs(player.getY() - test.absolutePos(POS).getY() - 0.25) < 1.0E-6,
                    "Dismount did not return player to cushion surface");
            seat.tick();
            test.assertTrue(seat.isRemoved(), "Orphan seat after dismount");
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void cushionInteractions(GameTestHelper test) {
        place(test, CUSHION_TEAL.get());
        var one = rider(test);
        one.setShiftKeyDown(true);
        use(test, one, POS, Direction.UP);
        test.assertTrue(!one.isPassenger(), "Sneaking player sat down");
        one.setShiftKeyDown(false);
        var seat = sit(test, one);
        var two = rider(test);
        use(test, two, POS, Direction.UP);
        var seats = test.getLevel().getEntitiesOfClass(CushionSeatEntity.class, new AABB(test.absolutePos(POS)));
        test.assertTrue(one.getVehicle() == seat && !two.isPassenger() && seats.size() == 1,
                "A second player displaced the rider or spawned a duplicate seat");
        test.setBlock(POS.below(), Blocks.AIR);
        test.assertBlockNotPresent(CUSHION_TEAL.get(), POS);
        test.assertTrue(!one.isPassenger() && seat.isRemoved(), "Lost support left a mounted player");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void cushionHeadroomAndDismount(GameTestHelper test) {
        place(test, CUSHION_RED.get());
        var player = rider(test);
        test.setBlock(POS.above(), Blocks.STONE);
        use(test, player, POS, Direction.UP);
        test.assertTrue(!player.isPassenger(), "Sat through a solid block");
        test.setBlock(POS.above(), Blocks.AIR);
        test.setBlock(POS.above(2), Blocks.STONE);
        for (Direction side : Direction.Plane.HORIZONTAL) test.setBlock(POS.relative(side).below(), Blocks.STONE);
        sit(test, player);
        player.stopRiding();
        test.assertTrue(!player.blockPosition().equals(test.absolutePos(POS)) && player.hasPose(Pose.STANDING)
                && test.getLevel().noCollision(player, player.getBoundingBox()), "Dismount under a low ceiling was unsafe");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void cushionScaleAndReplacement(GameTestHelper test) {
        place(test, CUSHION_RED.get());
        var player = rider(test);
        player.getAttribute(Attributes.SCALE).setBaseValue(0.75);
        player.refreshDimensions();
        var seat = sit(test, player);
        test.setBlock(POS, CUSHION_TEAL.get());
        test.assertTrue(!player.isPassenger() && seat.isRemoved(), "Seat survived cushion replacement");
        test.assertTrue(Math.abs(player.getEyeHeight() - 1.62 * 0.75) < 0.001, "Scaled eye height did not reset");
        test.succeed();
    }
}
