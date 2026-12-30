package io.github.civinarriley.rileysdecor.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/** 左右以站在正面看向家具的人为准。连接仅取决于相邻方块的类型和朝向。 */
public abstract class JoinedDecorBlock extends FacingDecorBlock {
    public static final BooleanProperty LEFT = BooleanProperty.create("left");
    public static final BooleanProperty RIGHT = BooleanProperty.create("right");

    protected JoinedDecorBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(LEFT, false).setValue(RIGHT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LEFT, RIGHT);
    }

    protected boolean connectsTo(BlockState state, BlockState neighbor) {
        return neighbor.is(this) && state.getValue(FACING) == neighbor.getValue(FACING);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockState state = super.getStateForPlacement(context);
        Direction left = state.getValue(FACING).getClockWise();
        BlockPos pos = context.getClickedPos();
        return state.setValue(LEFT, connectsTo(state, context.getLevel().getBlockState(pos.relative(left))))
                .setValue(RIGHT, connectsTo(state, context.getLevel().getBlockState(pos.relative(left.getOpposite()))));
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor,
                                     LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        Direction left = state.getValue(FACING).getClockWise();
        if (direction == left) return state.setValue(LEFT, connectsTo(state, neighbor));
        if (direction == left.getOpposite()) return state.setValue(RIGHT, connectsTo(state, neighbor));
        return state;
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        if (mirror == Mirror.NONE) return state;
        return super.mirror(state, mirror).setValue(LEFT, state.getValue(RIGHT)).setValue(RIGHT, state.getValue(LEFT));
    }
}
