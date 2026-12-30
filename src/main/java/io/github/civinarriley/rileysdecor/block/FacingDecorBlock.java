package io.github.civinarriley.rileysdecor.block;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.EnumMap;
import java.util.Map;

/** 模型在本地坐标中朝南，朝玩家的一面为正面。 */
abstract class FacingDecorBlock extends HorizontalDirectionalBlock {
    protected FacingDecorBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(FACING, Direction.SOUTH));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return !hasCollision && type != PathComputationType.WATER;
    }

    /** 与 blockstate 的 y 旋转一致，只在类加载时计算。 */
    protected static Map<Direction, VoxelShape> rotations(Direction original, VoxelShape shape) {
        Map<Direction, VoxelShape> result = new EnumMap<>(Direction.class);
        for (int angle = 0; angle < 4; angle++) {
            result.put(original, shape);
            if (angle == 3) break;
            var builder = new java.util.ArrayList<VoxelShape>();
            shape.forAllBoxes((x0, y0, z0, x1, y1, z1) ->
                    builder.add(Shapes.box(1 - z1, y0, x0, 1 - z0, y1, x1)));
            shape = Shapes.or(Shapes.empty(), builder.toArray(VoxelShape[]::new));
            original = original.getClockWise();
        }
        return result;
    }
}
