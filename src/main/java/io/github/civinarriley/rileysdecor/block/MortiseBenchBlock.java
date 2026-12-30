package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.List;
import java.util.Map;

public final class MortiseBenchBlock extends JoinedDecorBlock {
    public static final MapCodec<MortiseBenchBlock> CODEC = simpleCodec(MortiseBenchBlock::new);
    private static final List<Map<Direction, VoxelShape>> SHAPES = List.of(
            bench(1, 3, 13, 15), bench(0, 1, 13, 15), bench(1, 3, 15, 16), bench(0, 1, 15, 16));

    public MortiseBenchBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected MapCodec<MortiseBenchBlock> codec() {
        return CODEC;
    }

    private static VoxelShape legs(int start, int end) {
        return Shapes.or(box(start, 0, 4, end, 5, 6), box(start, 0, 10, end, 5, 12), box(start, 2, 6, end, 3, 10));
    }

    // 两侧拼合时各贡献一像素的脚，撤去相邻长凳后恢复两像素宽的独立脚。
    private static Map<Direction, VoxelShape> bench(int x0, int x1, int x2, int x3) {
        return rotations(Direction.SOUTH, Shapes.or(box(0, 6, 3, 16, 8, 13), box(0, 5, 4, 16, 6, 12),
                box(0, 4, 4, 16, 5, 5), box(0, 4, 11, 16, 5, 12), legs(x0, x1), legs(x2, x3),
                box(x1, 3, 4, x1 + 1, 4, 5), box(x1, 3, 11, x1 + 1, 4, 12),
                box(x2 - 1, 3, 4, x2, 4, 5), box(x2 - 1, 3, 11, x2, 4, 12)));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        int index = (state.getValue(LEFT) ? 1 : 0) + (state.getValue(RIGHT) ? 2 : 0);
        return SHAPES.get(index).get(state.getValue(FACING));
    }
}
