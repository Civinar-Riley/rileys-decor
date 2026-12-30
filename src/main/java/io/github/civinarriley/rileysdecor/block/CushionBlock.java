package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import io.github.civinarriley.rileysdecor.entity.CushionSeatEntity;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.List;

/** 绯红与黛青共用三层轮廓，坐面、碰撞箱和模型均高四像素。 */
public final class CushionBlock extends CarpetBlock {
    public static final MapCodec<CushionBlock> CODEC = simpleCodec(CushionBlock::new);
    private static final VoxelShape SHAPE = Shapes.or(
            layer(2, 0, 0.5), layer(1, 0.5, 3.5), layer(2, 3.5, 4)).optimize();
    public static final double HEIGHT = SHAPE.max(Direction.Axis.Y);

    private static VoxelShape layer(int inset, double minY, double maxY) {
        return Shapes.or(box(3, minY, inset, 13, maxY, 16 - inset),
                box(inset, minY, 3, 16 - inset, maxY, 13));
    }

    public CushionBlock(Properties properties) {
        super(properties);
    }

    @Override
    public MapCodec<CushionBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return canSupportCenter(level, pos.below(), Direction.UP);
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("block.rileys_decor.cushion.use").withStyle(ChatFormatting.GRAY));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player.isShiftKeyDown() || player.isPassenger() || player.isSleeping() || player.isSpectator()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide) return InteractionResult.SUCCESS;

        Vec3 surface = Vec3.upFromBottomCenterOf(pos, HEIGHT);
        var seated = CushionSeatEntity.seatedSize(player, player.getDimensions(Pose.STANDING));
        if (!level.noCollision(player, seated.makeBoundingBox(surface))) return InteractionResult.FAIL;
        for (var seat : level.getEntitiesOfClass(CushionSeatEntity.class, new AABB(pos))) {
            if (seat.isVehicle()) return InteractionResult.FAIL;
            seat.discard();
        }
        var seat = new CushionSeatEntity(level, surface);
        if (!level.addFreshEntity(seat) || !player.startRiding(seat)) {
            seat.discard();
            return InteractionResult.FAIL;
        }
        seat.positionRider(player);
        return InteractionResult.CONSUME;
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState replacement, boolean moved) {
        if (!level.isClientSide && !replacement.is(this)) {
            for (var seat : level.getEntitiesOfClass(CushionSeatEntity.class, new AABB(pos))) {
                seat.ejectPassengers();
                seat.discard();
            }
        }
        super.onRemove(state, level, pos, replacement, moved);
    }
}
