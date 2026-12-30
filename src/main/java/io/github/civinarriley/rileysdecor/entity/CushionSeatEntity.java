package io.github.civinarriley.rileysdecor.entity;

import io.github.civinarriley.rileysdecor.RileysDecor;
import io.github.civinarriley.rileysdecor.block.CushionBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.DismountHelper;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.event.entity.EntityEvent;

/** 无需存档的隐形单人座位。世界坐标始终位于蒲团顶面。 */
public final class CushionSeatEntity extends Entity {
    public CushionSeatEntity(EntityType<? extends CushionSeatEntity> type, Level level) {
        super(type, level);
        setNoGravity(true);
        setInvulnerable(true);
        setSilent(true);
        setInvisible(true);
    }

    public CushionSeatEntity(Level level, Vec3 surface) {
        this(RileysDecor.CUSHION_SEAT.get(), level);
        setPos(surface);
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity rider, EntityDimensions dimensions, float scale) {
        // 原版 positionRider 会减去乘客的骑乘偏移（普通玩家为 0.6 格）。
        // 用同一个偏移抵消，避免碰撞箱底面进入地板，也支持缩放过的玩家。
        return rider.getVehicleAttachmentPoint(this);
    }

    // 原版玩家模型屈腿后髋部下沿比站立时的脚底高约 9 像素。渲染、视线和头顶同步降低。
    public static float sittingOffset(Player player) {
        return 9.0F / 16.0F * player.getScale();
    }

    public static EntityDimensions seatedSize(Player player, EntityDimensions size) {
        float delta = Math.min(sittingOffset(player), size.eyeHeight() * 0.5F);
        return new EntityDimensions(size.width(), size.height() - delta, size.eyeHeight() - delta,
                size.attachments(), size.fixed());
    }

    public static void onSize(EntityEvent.Size event) {
        if (event.getEntity() instanceof Player player && player.getVehicle() instanceof CushionSeatEntity
                && event.getPose() == Pose.STANDING) {
            event.setNewSize(seatedSize(player, event.getNewSize()));
        }
    }

    @Override
    protected void addPassenger(Entity passenger) {
        super.addPassenger(passenger);
        passenger.refreshDimensions();
    }

    @Override
    protected void removePassenger(Entity passenger) {
        super.removePassenger(passenger);
        passenger.refreshDimensions();
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity rider) {
        BlockPos origin = blockPosition();
        // 优先站回坐面。两格高的房间里，站在垫面上会顶头，改在邻格落脚。
        if (DismountHelper.canDismountTo(level(), position(), rider, Pose.STANDING)) return position();
        for (int[] offset : DismountHelper.offsetsForDirection(rider.getDirection())) {
            BlockPos pos = origin.offset(offset[0], 0, offset[1]);
            Vec3 floor = DismountHelper.findSafeDismountLocation(rider.getType(), level(), pos, true);
            if (floor != null && DismountHelper.canDismountTo(level(), floor, rider, Pose.STANDING)) return floor;
        }
        if (DismountHelper.canDismountTo(level(), position(), rider, Pose.CROUCHING)) {
            rider.setPose(Pose.CROUCHING);
            return position();
        }
        Vec3 above = Vec3.atBottomCenterOf(origin.above());
        return DismountHelper.canDismountTo(level(), above, rider, Pose.STANDING) ? above : position();
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide && (!isVehicle()
                || !(level().getBlockState(blockPosition()).getBlock() instanceof CushionBlock))) {
            ejectPassengers();
            discard();
        }
    }

    @Override public boolean shouldBeSaved() { return false; }
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void defineSynchedData(SynchedEntityData.Builder builder) {}
}
