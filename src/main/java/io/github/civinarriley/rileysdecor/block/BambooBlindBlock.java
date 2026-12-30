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

public final class BambooBlindBlock extends HangingDecorBlock {
    public static final MapCodec<BambooBlindBlock> CODEC = simpleCodec(BambooBlindBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = rotations(Direction.SOUTH, Shapes.or(
            box(0, 14, 7, 16, 16, 9), box(0, 7, 7, 16, 14, 8),
            box(2, 7, 8, 3, 14, 9), box(13, 7, 8, 14, 14, 9),
            box(0, 4, 6, 16, 7, 10)));

    public BambooBlindBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<BambooBlindBlock> codec() {
        return CODEC;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }
}
