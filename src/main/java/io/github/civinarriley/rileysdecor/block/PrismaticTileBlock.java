package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import io.github.civinarriley.rileysdecor.DecorConfig;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;

/** 放置时随机选色，之后只使用原版随机刻。颜色编号与染料及地图色一致。 */
public final class PrismaticTileBlock extends Block {
    public static final MapCodec<PrismaticTileBlock> CODEC = simpleCodec(PrismaticTileBlock::new);
    public static final IntegerProperty COLOR = IntegerProperty.create("color", 0, 15);

    public PrismaticTileBlock(Properties properties) {
        super(properties);
        registerDefaultState(defaultBlockState().setValue(COLOR, 0));
    }

    @Override
    protected MapCodec<PrismaticTileBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(COLOR);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(COLOR, context.getLevel().random.nextInt(16));
    }

    @Override
    protected void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        if (random.nextFloat() < DecorConfig.CHANGE_CHANCE.get()) {
            int next = (state.getValue(COLOR) + 1 + random.nextInt(15)) % 16;
            level.setBlock(pos, state.setValue(COLOR, next), Block.UPDATE_CLIENTS);
        }
    }
}
