package io.github.civinarriley.rileysdecor.block;

import com.mojang.serialization.MapCodec;
import io.github.civinarriley.rileysdecor.RileysDecor;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.TooltipFlag;
import java.util.List;

import static io.github.civinarriley.rileysdecor.DecorConfig.CORE;
import static io.github.civinarriley.rileysdecor.DecorConfig.value;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

// 长明晶核：完整方块形态的基地守护核心。
// Side: BOTH（方块状态双端共用，放置效果、光环与禁刷只在服务端执行）
//
// 开启时提供治疗、饱食度、禁刷、落成灼烧与持续压制；空手右键或潜行 + 任意物品右键切换。
// 关闭后光照降到 4，所有功能停止，但方块仍保留在世界上。
public class EverflameCoreBlock extends BaseEntityBlock {
    public static final MapCodec<EverflameCoreBlock> CODEC = simpleCodec(EverflameCoreBlock::new);
    public static final BooleanProperty ENABLED = BooleanProperty.create("enabled");

    public EverflameCoreBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(ENABLED, true));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(ENABLED);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.MODEL;
    }

    public static int lightLevel(BlockState state) {
        return state.getValue(ENABLED) ? 15 : 4;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new EverflameCoreBlockEntity(pos, state);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state,
            BlockEntityType<T> type) {
        return level.isClientSide ? null : createTickerHelper(type, RileysDecor.EVERFLAME_CORE.get(),
                (world, pos, blockState, core) -> core.serverTick((ServerLevel) world, blockState));
    }

    @Override
    public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.rileys_decor.everflame_core.desc", value(CORE.healRadius),
                value(CORE.spawnBlockRadius), value(CORE.suppressionRadius)).withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.translatable("item.rileys_decor.everflame_core.toggle").withStyle(ChatFormatting.DARK_GRAY));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player,
            BlockHitResult hit) {
        // 1.21.1 的默认主手交互也会在持物时调用此方法。
        if (!player.getMainHandItem().isEmpty() && !player.isShiftKeyDown()) {
            return InteractionResult.PASS;
        }
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        level.setBlock(pos, state.cycle(ENABLED), Block.UPDATE_ALL);
        return InteractionResult.SUCCESS;
    }

    @Override
    public void setPlacedBy(Level level, BlockPos pos, BlockState state, LivingEntity placer, ItemStack stack) {
        super.setPlacedBy(level, pos, state, placer, stack);
        if (level instanceof ServerLevel server && state.getValue(ENABLED)
                && level.getBlockEntity(pos) instanceof EverflameCoreBlockEntity core) {
            core.ignite(server);
        }
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState newState, boolean movedByPiston) {
        if (level instanceof ServerLevel server && !state.is(newState.getBlock())
                && level.getBlockEntity(pos) instanceof EverflameCoreBlockEntity core) {
            core.extinguish(server);
        }
        super.onRemove(state, level, pos, newState, movedByPiston);
    }
}
