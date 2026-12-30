package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

/** 雀替两面均有雕花，facing 表示从柱子伸向开间的方向。 */
public final class CloudBracketBlock extends HangingDecorBlock {
    public static final MapCodec<CloudBracketBlock> CODEC = simpleCodec(CloudBracketBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = rotations(Direction.EAST, Shapes.or(
            box(0, 15, 4, 16, 16, 12), box(0, 13, 5, 16, 15, 11),
            box(0, 0, 4, 1, 15, 12), box(1, 0, 5, 3, 13, 11),
            box(3, 9, 5, 14, 13, 11), box(3, 8, 5, 13, 9, 11),
            box(3, 7, 5, 10, 8, 11), box(3, 4, 5, 9, 7, 11),
            box(3, 2, 5, 8, 4, 11), box(3, 1, 6, 5, 2, 10),
            box(4, 10, 4, 5, 11, 12)));

    public CloudBracketBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<CloudBracketBlock> codec() {
        return CODEC;
    }

    private static boolean hasPillar(LevelReader level, BlockPos pos, Direction arm) {
        BlockPos pillar = pos.relative(arm.getOpposite());
        return level.getBlockState(pillar).isFaceSturdy(level, pillar, arm);
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return super.canSurvive(state, level, pos) || hasPillar(level, pos, state.getValue(FACING));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction arm = context.getClickedFace();
        if (arm.getAxis().isVertical()) {
            // 从梁下放置时先找左右的柱子。两侧条件相同则让立边靠近点击处。
            Direction right = context.getHorizontalDirection().getClockWise();
            BlockPos pos = context.getClickedPos();
            boolean leftPillar = hasPillar(context.getLevel(), pos, right);
            boolean rightPillar = hasPillar(context.getLevel(), pos, right.getOpposite());
            Vec3 hit = context.getClickLocation().subtract(pos.getCenter());
            boolean onLeft = hit.x * right.getStepX() + hit.z * right.getStepZ() <= 0;
            arm = (leftPillar == rightPillar ? onLeft : leftPillar) ? right : right.getOpposite();
        }
        return defaultBlockState().setValue(FACING, arm);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }
}
