package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;

import java.util.function.UnaryOperator;

import static net.minecraft.world.level.block.state.properties.BlockStateProperties.*;

/** 只在同款地毯的外轮廓保留织边。四向连接不改变原版薄毯的承托与碰撞。 */
public final class PatternCarpetBlock extends CarpetBlock {
    public static final MapCodec<PatternCarpetBlock> CODEC = simpleCodec(PatternCarpetBlock::new);

    public PatternCarpetBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(NORTH, false).setValue(EAST, false)
                .setValue(SOUTH, false).setValue(WEST, false));
    }

    @Override
    public MapCodec<PatternCarpetBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NORTH, EAST, SOUTH, WEST);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = defaultBlockState();
        for (Direction side : Direction.Plane.HORIZONTAL) {
            boolean joined = context.getLevel().getBlockState(context.getClickedPos().relative(side)).is(this);
            state = state.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(side), joined);
        }
        return state;
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState neighbor,
                                     LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        if (side.getAxis().isHorizontal()) {
            state = state.setValue(PipeBlock.PROPERTY_BY_DIRECTION.get(side), neighbor.is(this));
        }
        return super.updateShape(state, side, neighbor, level, pos, neighborPos);
    }

    private static BlockState transform(BlockState state, UnaryOperator<Direction> operation) {
        BlockState result = state;
        var properties = PipeBlock.PROPERTY_BY_DIRECTION;
        for (Direction side : Direction.Plane.HORIZONTAL) {
            result = result.setValue(properties.get(operation.apply(side)), state.getValue(properties.get(side)));
        }
        return result;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return transform(state, rotation::rotate);
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return transform(state, mirror::mirror);
    }
}
