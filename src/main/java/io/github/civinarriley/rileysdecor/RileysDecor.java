package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.block.EverflameCoreBlockEntity;
import io.github.civinarriley.rileysdecor.block.EverflameCoreEvents;
import io.github.civinarriley.rileysdecor.entity.CushionSeatEntity;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FireBlock;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;
import java.util.function.Supplier;

/**
 * Riley's Decor / 莱利的装饰模组 —— 主入口。
 */
@Mod(RileysDecor.ID)
public final class RileysDecor {
    public static final String ID = "rileys_decor";
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(Registries.ENTITY_TYPE, ID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    private static final DeferredRegister<CreativeModeTab> CREATIVE_TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

    public static final Supplier<CreativeModeTab> DECOR_TAB = CREATIVE_TABS.register("decor",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.rileys_decor"))
                    .icon(() -> new ItemStack(ModBlocks.COPPER_LANTERN.get()))
                    .withTabsBefore(CreativeModeTabs.SPAWN_EGGS)
                    .displayItems((parameters, output) -> ModBlocks.ALL.forEach(block -> output.accept(block.get())))
                    .build());

    public static final Supplier<EntityType<CushionSeatEntity>> CUSHION_SEAT = ENTITIES.register("cushion_seat",
            () -> EntityType.Builder.<CushionSeatEntity>of(CushionSeatEntity::new, MobCategory.MISC)
                    .sized(0.5F, 0.0625F).noSave().noSummon().clientTrackingRange(8).updateInterval(20)
                    .build(ID + ":cushion_seat"));
    public static final Supplier<BlockEntityType<EverflameCoreBlockEntity>> EVERFLAME_CORE =
            BLOCK_ENTITIES.register("everflame_core", () -> BlockEntityType.Builder
                    .of(EverflameCoreBlockEntity::new, ModBlocks.EVERFLAME_CORE.get()).build(null));

    public RileysDecor(IEventBus bus, ModContainer mod) {
        ModBlocks.BLOCKS.register(bus);
        ModBlocks.ITEMS.register(bus);
        CREATIVE_TABS.register(bus);
        ENTITIES.register(bus);
        BLOCK_ENTITIES.register(bus);
        mod.registerConfig(ModConfig.Type.SERVER, DecorConfig.SPEC);
        NeoForge.EVENT_BUS.addListener(CushionSeatEntity::onSize);
        NeoForge.EVENT_BUS.addListener(EverflameCoreEvents::onRightClickBlock);
        NeoForge.EVENT_BUS.addListener(EverflameCoreEvents::onFinalizeSpawn);
        NeoForge.EVENT_BUS.addListener(EverflameCoreEvents::onLevelUnload);
        bus.addListener(RileysDecor::commonSetup);
    }

    private static void commonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(() -> {
            FireBlock fire = (FireBlock) Blocks.FIRE;
            fire.setFlammable(ModBlocks.LATTICE_WINDOW.get(), 5, 20);
            fire.setFlammable(ModBlocks.WOODEN_CRATE.get(), 5, 20);
            fire.setFlammable(ModBlocks.LATTICE_DOOR.get(), 5, 20);
            fire.setFlammable(ModBlocks.WOODEN_RAILING.get(), 5, 20);
            fire.setFlammable(ModBlocks.CLOUD_BRACKET.get(), 5, 20);
            fire.setFlammable(ModBlocks.BAMBOO_BLIND.get(), 5, 20);
            fire.setFlammable(ModBlocks.MORTISE_BENCH.get(), 5, 20);
            fire.setFlammable(ModBlocks.MOUNTAIN_SCREEN.get(), 5, 20);
            fire.setFlammable(ModBlocks.PARQUET_FLOOR.get(), 5, 20);
            for (var textile : List.of(ModBlocks.MEDALLION_CARPET, ModBlocks.OCTAGRAM_CARPET,
                    ModBlocks.GREEK_KEY_CARPET, ModBlocks.PINWHEEL_CARPET, ModBlocks.CUSHION_RED, ModBlocks.CUSHION_TEAL)) {
                fire.setFlammable(textile.get(), 60, 20);
            }
        });
    }
}
