package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

/** 静态风铃，挂环可以接在锁链下方。 */
public final class CopperLeafChimeBlock extends HangingDecorBlock {
    public static final MapCodec<CopperLeafChimeBlock> CODEC = simpleCodec(CopperLeafChimeBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = rotations(Direction.SOUTH, Shapes.or(
            box(6, 13, 7, 10, 16, 9), box(6, 12, 6, 10, 13, 10),
            box(5, 9, 5, 11, 12, 11), box(4, 8, 4, 12, 9, 12),
            box(3, 6, 5, 13, 8, 11), box(5, 6, 3, 11, 8, 13), box(4, 6, 4, 12, 8, 12),
            box(7, 3, 7, 9, 6, 9), box(6, 2, 8, 11, 3, 9),
            box(7, 1, 8, 10, 4, 9), box(8, 0, 8, 9, 1, 9)));

    public CopperLeafChimeBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<CopperLeafChimeBlock> codec() {
        return CODEC;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return canSupportCenter(level, pos.above(), Direction.DOWN);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }
}
