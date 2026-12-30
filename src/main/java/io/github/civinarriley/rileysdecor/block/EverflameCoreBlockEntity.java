package io.github.civinarriley.rileysdecor.block;

import static io.github.civinarriley.rileysdecor.DecorConfig.CORE;
import static io.github.civinarriley.rileysdecor.DecorConfig.value;
import io.github.civinarriley.rileysdecor.RileysDecor;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.AABB;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

// 长明晶核的方块实体：服务端按位置错峰结算光环，不保存额外数据，也不向客户端同步。
// Side: SERVER（客户端不创建 ticker，也不需要 update packet）
//
// 性能：每个晶核按 20 tick（默认）查一次自己周围的实体；治疗/饱食按更长的
// 独立计时器触发，持续压制按 1 秒触发。多个晶核按位置哈希错峰到不同 tick，
// 避免同一 tick 集中查询。位置索引在加载/卸载时维护，供禁刷事件做局部查询。
public class EverflameCoreBlockEntity extends BlockEntity {
    private long nextHealTick;
    private long nextSatietyTick;
    private long nextSuppressionTick;

    public EverflameCoreBlockEntity(BlockPos pos, BlockState state) {
        super(RileysDecor.EVERFLAME_CORE.get(), pos, state);
    }

    void serverTick(ServerLevel level, BlockState state) {
        if (burning != null && level.getGameTime() >= fireEndsAt) burning = null;
        if (!state.getValue(EverflameCoreBlock.ENABLED)) {
            return;
        }

        int interval = value(CORE.tickIntervalTicks);
        int tickOffset = Math.floorMod(worldPosition.hashCode(), interval);
        long now = level.getGameTime();
        if (Math.floorMod(now, interval) != tickOffset) {
            return;
        }

        boolean heal = now >= nextHealTick;
        boolean satiety = now >= nextSatietyTick;
        boolean suppress = now >= nextSuppressionTick;
        if (!heal && !satiety && !suppress) {
            return;
        }

        if (heal) {
            nextHealTick = now + value(CORE.healIntervalTicks);
        }
        if (satiety) {
            nextSatietyTick = now + value(CORE.satietyIntervalTicks);
        }
        if (suppress) {
            nextSuppressionTick = now + value(CORE.suppressionIntervalTicks);
        }

        EverflameCoreAura.tick(level, worldPosition, heal, satiety, suppress);
    }

    // 灼烧仅在落成时触发，不覆盖已有火源。记录按晶核归属，到期即释放。
    private Set<UUID> burning;
    private long fireEndsAt;

    void ignite(ServerLevel server) {
        int radius = value(CORE.burnRadius);
        int ticks = value(CORE.burnSeconds) * 20;
        if (radius == 0 || ticks == 0) return;
        var center = worldPosition.getCenter();
        for (Mob mob : server.getEntitiesOfClass(Mob.class, new AABB(worldPosition).inflate(radius))) {
            if (!mob.isAlive() || !EverflameCoreAura.isHostile(mob) || mob.isOnFire() || mob.fireImmune()
                    || mob.distanceToSqr(center) > radius * radius
                    || (value(CORE.protectNamedMobs) && mob.hasCustomName())) continue;
            if (burning == null) burning = new HashSet<>();
            mob.setRemainingFireTicks(ticks);
            burning.add(mob.getUUID());
            fireEndsAt = server.getGameTime() + ticks;
        }
    }

    void extinguish(ServerLevel server) {
        if (burning == null) return;
        long remaining = fireEndsAt - server.getGameTime();
        for (UUID id : burning) {
            // 怪物可能已离开光环。只结束仍与本次灼烧倒计时相符的火焰。
            if (remaining > 0 && server.getEntity(id) instanceof Mob mob
                    && Math.abs(mob.getRemainingFireTicks() - remaining) <= 1) mob.clearFire();
        }
        burning = null;
    }

    private void updateIndex(boolean loaded) {
        if (level instanceof ServerLevel server) {
            EverflameCoreIndex.set(server, worldPosition, loaded && getBlockState().getValue(EverflameCoreBlock.ENABLED));
        }
    }

    @Override
    public void onLoad() {
        super.onLoad();
        updateIndex(!isRemoved());
    }

    @Override
    public void clearRemoved() {
        super.clearRemoved();
        updateIndex(true);
    }

    @Override
    public void setBlockState(BlockState state) {
        super.setBlockState(state);
        updateIndex(!isRemoved());
    }

    @Override
    public void setRemoved() {
        updateIndex(false);
        super.setRemoved();
    }

    @Override
    public void onChunkUnloaded() {
        updateIndex(false);
        super.onChunkUnloaded();
    }
}
