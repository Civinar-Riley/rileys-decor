package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * 木栏杆（四向连接、细杆视觉、1 格高挡路）。
 * <ul>
 *   <li>状态：仅 north / east / south / west 四个连接布尔值（不含 waterlogged）。</li>
 *   <li>选取和视线形状：中央立柱与两道横档，对齐栅栏模型。</li>
 *   <li>实体碰撞：始终为一格高的完整方块。</li>
 *   <li>连接木栅栏、方向匹配的栅栏门和可连接的实心面。</li>
 * </ul>
 */
public class WoodenRailingBlock extends Block {
    public static final MapCodec<WoodenRailingBlock> CODEC = simpleCodec(WoodenRailingBlock::new);

    public static final BooleanProperty NORTH = BlockStateProperties.NORTH;
    public static final BooleanProperty EAST = BlockStateProperties.EAST;
    public static final BooleanProperty SOUTH = BlockStateProperties.SOUTH;
    public static final BooleanProperty WEST = BlockStateProperties.WEST;

    private static final VoxelShape POST = Block.box(6.0D, 0.0D, 6.0D, 10.0D, 16.0D, 10.0D);
    private static final VoxelShape ARM_NORTH = rails(7, 0, 9, 6);
    private static final VoxelShape ARM_EAST = rails(10, 7, 16, 9);
    private static final VoxelShape ARM_SOUTH = rails(7, 10, 9, 16);
    private static final VoxelShape ARM_WEST = rails(0, 7, 6, 9);

    private static VoxelShape rails(int x1, int z1, int x2, int z2) {
        return Shapes.or(Block.box(x1, 6, z1, x2, 9, z2), Block.box(x1, 12, z1, x2, 15, z2));
    }

    /** 以 north=1, east=2, south=4, west=8 的位掩码缓存 16 种视觉形状。 */
    private static final VoxelShape[] SHAPES = new VoxelShape[16];

    static {
        for (int mask = 0; mask < 16; mask++) {
            VoxelShape shape = POST;
            if ((mask & 1) != 0) shape = Shapes.or(shape, ARM_NORTH);
            if ((mask & 2) != 0) shape = Shapes.or(shape, ARM_EAST);
            if ((mask & 4) != 0) shape = Shapes.or(shape, ARM_SOUTH);
            if ((mask & 8) != 0) shape = Shapes.or(shape, ARM_WEST);
            SHAPES[mask] = shape.optimize();
        }
    }

    public WoodenRailingBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any()
                .setValue(NORTH, false).setValue(EAST, false).setValue(SOUTH, false).setValue(WEST, false));
    }

    @Override
    protected MapCodec<WoodenRailingBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NORTH, EAST, SOUTH, WEST);
    }

    private static BooleanProperty propertyFor(Direction direction) {
        return switch (direction) {
            case NORTH -> NORTH;
            case EAST -> EAST;
            case SOUTH -> SOUTH;
            case WEST -> WEST;
            default -> throw new IllegalArgumentException("Not a horizontal direction: " + direction);
        };
    }

    private static int mask(BlockState state) {
        return (state.getValue(NORTH) ? 1 : 0)
                | (state.getValue(EAST) ? 2 : 0)
                | (state.getValue(SOUTH) ? 4 : 0)
                | (state.getValue(WEST) ? 8 : 0);
    }

    private boolean connectsTo(BlockState neighborState, BlockGetter level, BlockPos neighborPos, Direction neighborFaceTowardUs) {
        if (neighborState.getBlock() instanceof FenceGateBlock) {
            return FenceGateBlock.connectsToDirection(neighborState, neighborFaceTowardUs);
        }
        return neighborState.is(this) || neighborState.is(BlockTags.WOODEN_FENCES)
                || (!isExceptionForConnection(neighborState) && neighborState.isFaceSturdy(level, neighborPos, neighborFaceTowardUs));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockGetter level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        BlockState state = this.defaultBlockState();
        for (Direction direction : Direction.Plane.HORIZONTAL) {
            BlockPos neighborPos = pos.relative(direction);
            BlockState neighborState = level.getBlockState(neighborPos);
            state = state.setValue(propertyFor(direction),
                    this.connectsTo(neighborState, level, neighborPos, direction.getOpposite()));
        }
        return state;
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighborState,
                                     LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        if (direction.getAxis().isHorizontal()) {
            return state.setValue(propertyFor(direction),
                    this.connectsTo(neighborState, level, neighborPos, direction.getOpposite()));
        }
        return super.updateShape(state, direction, neighborState, level, pos, neighborPos);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES[mask(state)];
    }

    @Override
    protected VoxelShape getVisualShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return getShape(state, level, pos, context);
    }

    @Override
    protected VoxelShape getBlockSupportShape(BlockState state, BlockGetter level, BlockPos pos) {
        return SHAPES[mask(state)];
    }

    /** 碰撞箱恒为整格：栏杆按「1 格高挡路」处理。 */
    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return Shapes.block();
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return switch (rotation) {
            case CLOCKWISE_90 -> state
                    .setValue(NORTH, state.getValue(WEST))
                    .setValue(EAST, state.getValue(NORTH))
                    .setValue(SOUTH, state.getValue(EAST))
                    .setValue(WEST, state.getValue(SOUTH));
            case CLOCKWISE_180 -> state
                    .setValue(NORTH, state.getValue(SOUTH))
                    .setValue(EAST, state.getValue(WEST))
                    .setValue(SOUTH, state.getValue(NORTH))
                    .setValue(WEST, state.getValue(EAST));
            case COUNTERCLOCKWISE_90 -> state
                    .setValue(NORTH, state.getValue(EAST))
                    .setValue(EAST, state.getValue(SOUTH))
                    .setValue(SOUTH, state.getValue(WEST))
                    .setValue(WEST, state.getValue(NORTH));
            default -> state;
        };
    }

    @Override
    protected BlockState mirror(BlockState state, Mirror mirror) {
        return switch (mirror) {
            case LEFT_RIGHT -> state.setValue(NORTH, state.getValue(SOUTH)).setValue(SOUTH, state.getValue(NORTH));
            case FRONT_BACK -> state.setValue(EAST, state.getValue(WEST)).setValue(WEST, state.getValue(EAST));
            default -> state;
        };
    }
}
