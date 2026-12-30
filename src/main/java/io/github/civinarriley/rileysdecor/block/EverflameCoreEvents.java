package io.github.civinarriley.rileysdecor.block;

import static io.github.civinarriley.rileysdecor.DecorConfig.CORE;
import static io.github.civinarriley.rileysdecor.DecorConfig.value;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.raid.Raider;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.LevelEvent;

// 长明晶核的世界事件：交互、禁刷与索引清理。Side: SERVER。
//
// 禁刷走 NeoForge 公开的 FinalizeSpawnEvent#setSpawnCancelled，不需要 mixin；
// 只处理自然、区块生成、结构、巡逻队与增援，刷怪笼/试炼刷怪笼由配置决定，
// 袭击队永远放行。
public final class EverflameCoreEvents {
    private EverflameCoreEvents() {
    }

    // Side: BOTH。潜行持物默认跳过方块交互，仅对晶核放行，保留其他监听器的明确判定。
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() == InteractionHand.MAIN_HAND && event.getEntity().isShiftKeyDown()
                && event.getUseBlock().isDefault()
                && event.getLevel().getBlockState(event.getPos()).getBlock() instanceof EverflameCoreBlock) {
            event.setUseBlock(TriState.TRUE);
        }
    }

    public static void onFinalizeSpawn(FinalizeSpawnEvent event) {
        ServerLevel level = event.getLevel().getLevel();
        if (level == null) {
            return;
        }
        BlockPos spawnPos = BlockPos.containing(event.getX(), event.getY(), event.getZ());
        if (blocksSpawn(level, event.getEntity(), event.getSpawnType(), spawnPos)) {
            event.setSpawnCancelled(true);
        }
    }

    private static boolean blocksSpawn(ServerLevel level, Mob mob, MobSpawnType type, BlockPos pos) {
        if (!EverflameCoreAura.isHostile(mob)) {
            return false;
        }
        if (mob instanceof Raider raider && raider.getCurrentRaid() != null) {
            return false;
        }
        if (value(CORE.protectNamedMobs) && mob.hasCustomName()) {
            return false;
        }
        if (!isBlockedSpawnType(type)) {
            return false;
        }
        int radius = value(CORE.spawnBlockRadius);
        return radius > 0 && EverflameCoreIndex.isBlocked(level, pos, radius);
    }

    private static boolean isBlockedSpawnType(MobSpawnType type) {
        return switch (type) {
            case NATURAL, CHUNK_GENERATION, STRUCTURE, PATROL, REINFORCEMENT -> true;
            case SPAWNER, TRIAL_SPAWNER -> value(CORE.blockSpawnerSpawns);
            default -> false;
        };
    }

    public static void onLevelUnload(LevelEvent.Unload event) {
        if (event.getLevel() instanceof ServerLevel server) EverflameCoreIndex.clear(server);
    }
}
