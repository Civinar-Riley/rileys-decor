package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import javax.annotation.Nullable;
import java.util.List;
import java.util.Map;

import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER;

/** 同向的下半扇决定画面，上半扇跟随自己的下半扇，避免拼图上下错位。 */
public final class MountainScreenBlock extends JoinedDecorBlock {
    public static final MapCodec<MountainScreenBlock> CODEC = simpleCodec(MountainScreenBlock::new);
    public static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    private static final Map<Direction, VoxelShape> TOP = rotations(Direction.SOUTH, box(0, 0, 7, 16, 16, 9));
    private static final List<Map<Direction, VoxelShape>> BASE = List.of(
            base(3, 13), base(2, 13), base(3, 14), base(2, 14));

    public MountainScreenBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(HALF, LOWER));
    }

    @Override
    protected MapCodec<MountainScreenBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(HALF);
    }

    private static VoxelShape foot(int start, int end) {
        return Shapes.or(box(start, 0, 4, end, 1, 12), box(start, 1, 5, end, 2, 11),
                box(start, 2, 6, end, 3, 10), box(start, 3, 7, end, 4, 9));
    }

    private static Map<Direction, VoxelShape> base(int left, int right) {
        return rotations(Direction.SOUTH, Shapes.or(foot(0, left), foot(right, 16), box(0, 4, 7, 16, 16, 9)));
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        Direction facing = state.getValue(FACING);
        if (state.getValue(HALF) == UPPER) return TOP.get(facing);
        int index = (state.getValue(LEFT) ? 1 : 0) + (state.getValue(RIGHT) ? 2 : 0);
        return BASE.get(index).get(facing);
    }

    @Override
    protected boolean connectsTo(BlockState state, BlockState neighbor) {
        return super.connectsTo(state, neighbor) && neighbor.getValue(HALF) == LOWER;
    }

    @Override
    @Nullable
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Level level = context.getLevel();
        BlockPos upper = context.getClickedPos().above();
        Player player = context.getPlayer();
        if (level.isOutsideBuildHeight(upper) || !level.getBlockState(upper).canBeReplaced(context)) return null;
        if (player != null && (!level.mayInteract(player, upper)
                || !player.mayUseItemAt(upper, Direction.UP, context.getItemInHand()))) return null;
        BlockState state = super.getStateForPlacement(context);
        CollisionContext collision = player == null ? CollisionContext.empty() : CollisionContext.of(player);
        return level.isUnobstructed(state.setValue(HALF, UPPER), upper, collision) ? state : null;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, @Nullable LivingEntity placer, ItemStack stack) {
        level.setBlock(pos.above(), state.setValue(HALF, UPPER), UPDATE_ALL);
    }

    private boolean isPartner(BlockState state, BlockState other) {
        return other.is(this) && state.getValue(FACING) == other.getValue(FACING) && state.getValue(HALF) != other.getValue(HALF);
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        BlockPos below = pos.below();
        BlockState support = level.getBlockState(below);
        return state.getValue(HALF) == UPPER ? isPartner(state, support) : support.isFaceSturdy(level, below, Direction.UP);
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction direction, BlockState neighbor,
                                     LevelAccessor level, BlockPos pos, BlockPos neighborPos) {
        if (state.getValue(HALF) == UPPER) {
            if (direction != Direction.DOWN) return state;
            return isPartner(state, neighbor) ? neighbor.setValue(HALF, UPPER) : Blocks.AIR.defaultBlockState();
        }
        if (direction == Direction.UP && !isPartner(state, neighbor)
                || direction == Direction.DOWN && !canSurvive(state, level, pos)) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, direction, neighbor, level, pos, neighborPos);
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        // 战利品只来自下半扇。创造模式拆上半扇时，让下半扇也跳过掉落。
        if (!level.isClientSide && player.isCreative() && state.getValue(HALF) == UPPER) {
            BlockPos below = pos.below();
            BlockState lower = level.getBlockState(below);
            if (isPartner(state, lower)) {
                level.setBlock(below, Blocks.AIR.defaultBlockState(), UPDATE_ALL | UPDATE_SUPPRESS_DROPS);
                level.levelEvent(player, 2001, below, Block.getId(lower));
            }
        }
        return super.playerWillDestroy(level, pos, state, player);
    }
}
