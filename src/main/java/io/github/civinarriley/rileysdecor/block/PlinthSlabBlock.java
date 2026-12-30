package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import javax.annotation.Nullable;

/**
 * 柱础：三态（bottom / top / double）的水平半砖，行为对齐原版 SlabBlock，
 * 但**不含 waterlogged 属性**（不可含水）。
 * <ul>
 *   <li>点已有柱础 → 合并为 double；</li>
 *   <li>点方块上半/下半或侧面上下半 → 生成对应 half 的单层；</li>
 *   <li>top 状态可倒贴（作柱头），double 状态为整块。</li>
 * </ul>
 * 掉落数量（double 掉 2）由战利品表处理。
 */
public class PlinthSlabBlock extends Block {
    public static final MapCodec<PlinthSlabBlock> CODEC = simpleCodec(PlinthSlabBlock::new);
    public static final EnumProperty<SlabType> TYPE = BlockStateProperties.SLAB_TYPE;

    private static final VoxelShape BOTTOM_SHAPE = Block.box(0.0D, 0.0D, 0.0D, 16.0D, 8.0D, 16.0D);
    private static final VoxelShape TOP_SHAPE = Block.box(0.0D, 8.0D, 0.0D, 16.0D, 16.0D, 16.0D);

    public PlinthSlabBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(TYPE, SlabType.BOTTOM));
    }

    @Override
    protected MapCodec<PlinthSlabBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(TYPE);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        SlabType type = state.getValue(TYPE);
        return switch (type) {
            case DOUBLE -> Shapes.block();
            case TOP -> TOP_SHAPE;
            case BOTTOM -> BOTTOM_SHAPE;
        };
    }

    @Override
    protected boolean useShapeForLightOcclusion(BlockState state) {
        return state.getValue(TYPE) != SlabType.DOUBLE;
    }

    @Override
    protected boolean isPathfindable(BlockState state, PathComputationType type) {
        return false;
    }

    @Override
    @Nullable
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        BlockPos pos = context.getClickedPos();
        BlockState existing = context.getLevel().getBlockState(pos);
        if (existing.is(this)) {
            return existing.setValue(TYPE, SlabType.DOUBLE);
        }
        Direction face = context.getClickedFace();
        boolean bottomHalf = face != Direction.DOWN
                && (face == Direction.UP || context.getClickLocation().y - pos.getY() <= 0.5D);
        return this.defaultBlockState().setValue(TYPE, bottomHalf ? SlabType.BOTTOM : SlabType.TOP);
    }

    @Override
    public boolean canBeReplaced(BlockState state, BlockPlaceContext context) {
        ItemStack stack = context.getItemInHand();
        SlabType type = state.getValue(TYPE);
        if (type != SlabType.DOUBLE && stack.is(this.asItem())) {
            if (context.replacingClickedOnBlock()) {
                boolean upper = context.getClickLocation().y - context.getClickedPos().getY() > 0.5D;
                Direction face = context.getClickedFace();
                if (type == SlabType.BOTTOM) {
                    return face == Direction.UP || (upper && face.getAxis().isHorizontal());
                }
                return face == Direction.DOWN || (!upper && face.getAxis().isHorizontal());
            }
            return true;
        }
        return false;
    }
}
