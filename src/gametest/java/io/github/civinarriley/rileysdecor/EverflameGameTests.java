package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.block.EverflameCoreBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.event.EventHooks;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import static io.github.civinarriley.rileysdecor.DecorGameTests.*;
import static io.github.civinarriley.rileysdecor.ModBlocks.EVERFLAME_CORE;

/** 不同晶核测试各自使用独立批次，避免 32 格禁刷范围互相干扰。 */
@GameTestHolder(RileysDecor.ID)
@PrefixGameTestTemplate(false)
public final class EverflameGameTests {
    private static final BlockPos POS = new BlockPos(3, 2, 3);

    private static boolean denied(GameTestHelper test, int distance, MobSpawnType reason, boolean named) {
        var level = test.getLevel();
        var pos = test.absolutePos(POS).east(distance);
        var mob = EntityType.HUSK.create(level);
        mob.setPos(pos.getCenter());
        if (named) mob.setCustomName(Component.literal("Keeper"));
        EventHooks.finalizeMobSpawn(mob, level, level.getCurrentDifficultyAt(pos), reason, null);
        return mob.isSpawnCancelled();
    }

    @GameTest(template = "empty", batch = "core_toggle")
    public static void coreSwitchAndIndex(GameTestHelper test) {
        var player = survival(test);
        var pos = test.absolutePos(POS);
        var level = test.getLevel();
        test.setBlock(POS, EVERFLAME_CORE.get());
        var state = test.getBlockState(POS);
        test.assertTrue(state.getValue(EverflameCoreBlock.ENABLED) && state.getLightEmission(level, pos) == 15,
                "Newly placed core should be lit");
        test.assertTrue(denied(test, 32, MobSpawnType.NATURAL, false)
                && denied(test, 1, MobSpawnType.STRUCTURE, false)
                && !denied(test, 33, MobSpawnType.NATURAL, false), "Spawn radius or chunk boundary mismatch");
        test.assertTrue(!denied(test, 1, MobSpawnType.SPAWNER, false)
                && !denied(test, 1, MobSpawnType.TRIAL_SPAWNER, false)
                && !denied(test, 1, MobSpawnType.NATURAL, true)
                && !denied(test, 1, MobSpawnType.COMMAND, false), "Core blocked an exempt spawn");
        use(test, player, POS, Direction.UP);
        state = test.getBlockState(POS);
        test.assertTrue(!state.getValue(EverflameCoreBlock.ENABLED) && state.getLightEmission(level, pos) == 4
                && !denied(test, 1, MobSpawnType.NATURAL, false), "Disabling core did not disable protection");
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.STICK));
        use(test, player, POS, Direction.UP);
        test.assertBlockProperty(POS, EverflameCoreBlock.ENABLED, false);
        player.setShiftKeyDown(true);
        use(test, player, POS, Direction.UP);
        player.setShiftKeyDown(false);
        test.assertBlockProperty(POS, EverflameCoreBlock.ENABLED, true);
        var core = level.getBlockEntity(pos);
        test.assertTrue(denied(test, 1, MobSpawnType.PATROL, false), "Restored core missing from index");
        core.onChunkUnloaded();
        test.assertTrue(!denied(test, 1, MobSpawnType.NATURAL, false), "Unloaded core still active");
        core.onLoad();
        test.assertTrue(denied(test, 1, MobSpawnType.REINFORCEMENT, false), "Reloaded core not active");
        mine(test, player, POS, Items.STONE_PICKAXE, EVERFLAME_CORE.get(), 1);
        test.assertTrue(!denied(test, 1, MobSpawnType.NATURAL, false), "Broken core still active");
        test.succeed();
    }

    @GameTest(template = "empty", batch = "core_fire")
    public static void coreIgnitionAndRemoval(GameTestHelper test) {
        test.setBlock(POS.below(), Blocks.STONE);
        var target = test.spawn(EntityType.HUSK, POS.north(2));
        var protectedMob = test.spawn(EntityType.HUSK, POS.east(2));
        protectedMob.setCustomName(Component.literal("Keep"));
        var burning = test.spawn(EntityType.HUSK, POS.west(2));
        burning.setRemainingFireTicks(800);
        var player = survival(test);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(EVERFLAME_CORE.get()));
        use(test, player, POS.below(), Direction.UP);
        test.assertBlockPresent(EVERFLAME_CORE.get(), POS);
        test.assertTrue(target.getRemainingFireTicks() == 600 && !protectedMob.isOnFire()
                && burning.getRemainingFireTicks() == 800, "Wrong placement burn targets");
        test.setBlock(POS, Blocks.AIR);
        test.assertTrue(!target.isOnFire() && burning.getRemainingFireTicks() == 800,
                "Removal failed to distinguish ignition sources");
        test.succeed();
    }

    @GameTest(template = "empty", batch = "core_aura", timeoutTicks = 140)
    @SuppressWarnings("removal")
    public static void coreAura(GameTestHelper test) {
        var player = test.makeMockServerPlayerInLevel();
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) test.setBlock(new BlockPos(x, 1, z), Blocks.STONE);
        player.setPos(test.absolutePos(POS.south(2)).getCenter());
        player.getFoodData().setFoodLevel(10);
        player.getFoodData().setSaturation(0);
        var cow = test.spawn(EntityType.COW, POS.north(2));
        cow.setNoAi(true);
        cow.setHealth(4);
        var hostile = test.spawn(EntityType.HUSK, POS.east(2));
        hostile.setNoAi(true);
        var named = test.spawn(EntityType.HUSK, POS.west(2));
        named.setNoAi(true);
        named.setCustomName(Component.literal("Keep"));
        test.setBlock(POS, EVERFLAME_CORE.get().defaultBlockState().setValue(EverflameCoreBlock.ENABLED, false));
        test.runAfterDelay(23, () -> {
            test.assertTrue(!cow.hasEffect(MobEffects.REGENERATION) && hostile.getHealth() == hostile.getMaxHealth()
                    && player.getFoodData().getFoodLevel() == 10, "Disabled core applied its aura");
            use(test, player, POS, Direction.UP);
            test.assertBlockProperty(POS, EverflameCoreBlock.ENABLED, true);
        });
        test.succeedWhen(() -> {
            test.assertTrue(cow.hasEffect(MobEffects.REGENERATION) && player.hasEffect(MobEffects.REGENERATION),
                    "Missing player or passive regeneration");
            test.assertTrue(player.getFoodData().getFoodLevel() == 11 && player.getFoodData().getSaturationLevel() == 0,
                    "Expected one food point without saturation");
            test.assertTrue(hostile.getHealth() < hostile.getMaxHealth() && !hostile.isOnFire()
                    && named.getHealth() == named.getMaxHealth(), "Suppression or named mob exception failed");
            test.setBlock(POS, Blocks.AIR);
        });
    }
}
