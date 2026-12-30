package io.github.civinarriley.rileysdecor.block;

import static io.github.civinarriley.rileysdecor.DecorConfig.CORE;
import static io.github.civinarriley.rileysdecor.DecorConfig.value;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.phys.AABB;

// 长明晶核的光环结算。Side: SERVER。
//
// 性能：一次 AABB 实体查询同时处理治疗、饱食度与持续压制；两种半径不同，
// 用生成前算好的平方距离过滤，不做逐方块扫描。查询频率由方块实体的计时器
// 控制（默认每 20 tick 一次，治疗/饱食每 40 tick，压制每 20 tick）。
public final class EverflameCoreAura {
    private EverflameCoreAura() {
    }
    static void tick(ServerLevel level, BlockPos pos, boolean healDue, boolean satietyDue, boolean suppressDue) {
        int healRadius = value(CORE.healRadius);
        int suppressionRadius = value(CORE.suppressionRadius);
        int queryRadius = Math.max(healDue || satietyDue ? healRadius : 0, suppressDue ? suppressionRadius : 0);
        if (queryRadius <= 0) {
            return;
        }

        double centerX = pos.getX() + 0.5D;
        double centerY = pos.getY() + 0.5D;
        double centerZ = pos.getZ() + 0.5D;
        AABB area = new AABB(
                centerX - queryRadius, centerY - queryRadius, centerZ - queryRadius,
                centerX + queryRadius, centerY + queryRadius, centerZ + queryRadius);
        double healDistanceSq = (double) healRadius * healRadius;
        double suppressionDistanceSq = (double) suppressionRadius * suppressionRadius;

        for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, area)) {
            if (!entity.isAlive() || entity.isRemoved()) {
                continue;
            }
            double distanceSq = entity.distanceToSqr(centerX, centerY, centerZ);

            if (entity instanceof Player player) {
                if (healRadius > 0 && !player.isSpectator() && distanceSq <= healDistanceSq) {
                    if (healDue) {
                        applyRegeneration(player);
                    }
                    if (satietyDue) {
                        applySatiety(player);
                    }
                }
                continue;
            }

            if (isHostile(entity)) {
                if (suppressDue && suppressionRadius > 0 && distanceSq <= suppressionDistanceSq) {
                    applySuppression(level, entity);
                }
            } else if (healDue && healRadius > 0 && value(CORE.healPassiveMobs)
                    && distanceSq <= healDistanceSq) {
                applyRegeneration(entity);
            }
        }
    }

    static boolean isHostile(Entity entity) {
        return entity instanceof Enemy || entity.getType().getCategory() == MobCategory.MONSTER;
    }

    private static void applyRegeneration(LivingEntity entity) {
        int duration = value(CORE.regenerationSeconds) * 20;
        if (duration <= 0) {
            return;
        }
        int amplifier = value(CORE.regenerationAmplifier);
        MobEffectInstance current = entity.getEffect(MobEffects.REGENERATION);
        // 剩余时长过半才续：避免每 2 秒重复覆盖，也让离开范围后效果自然结束。
        if (current == null || !current.isInfiniteDuration() && current.getDuration() <= duration / 2) {
            entity.addEffect(new MobEffectInstance(MobEffects.REGENERATION, duration, amplifier,
                    false, false, true));
        }
    }

    private static void applySatiety(Player player) {
        int amount = value(CORE.satietyAmount);
        if (amount <= 0) {
            return;
        }
        FoodData food = player.getFoodData();
        if (food.getFoodLevel() >= 20) {
            return;
        }
        // 饱和度传 0：只补饥饿值，不额外提供饱和度。
        food.eat(amount, 0.0F);
    }

    private static void applySuppression(ServerLevel level, LivingEntity entity) {
        if (value(CORE.protectNamedMobs) && entity.hasCustomName()) {
            return;
        }
        double damage = value(CORE.suppressionDamage);
        if (damage <= 0.0D) {
            return;
        }
        // 守护伤害：魔法伤害源，不点燃、不受火焰免疫影响；无攻击者，不会引发仇恨。
        entity.hurt(level.damageSources().magic(), (float) damage);
    }
}
