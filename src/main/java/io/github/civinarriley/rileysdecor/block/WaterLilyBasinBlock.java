package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Map;

/** 水面是模型的一部分。钵沿承重，花朵只参与选取。 */
public final class WaterLilyBasinBlock extends FacingDecorBlock {
    public static final MapCodec<WaterLilyBasinBlock> CODEC = simpleCodec(WaterLilyBasinBlock::new);
    private static final VoxelShape STONE = Shapes.or(
            box(3, 0, 3, 13, 1, 13), box(2, 1, 2, 14, 4, 14),
            box(1, 4, 3, 15, 7, 13), box(3, 4, 1, 13, 7, 15), box(2, 4, 2, 14, 7, 14),
            box(0, 7, 3, 16, 9, 13), box(1, 7, 2, 15, 9, 14),
            box(2, 7, 1, 14, 9, 15), box(3, 7, 0, 13, 9, 16));
    private static final Map<Direction, VoxelShape> SHAPES = rotations(Direction.SOUTH, Shapes.or(STONE,
            box(8, 9, 5, 13, 11, 8), box(9, 9, 4, 12, 11, 9), box(9, 11, 5, 12, 12, 8)));

    public WaterLilyBasinBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<WaterLilyBasinBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return STONE;
    }
}
