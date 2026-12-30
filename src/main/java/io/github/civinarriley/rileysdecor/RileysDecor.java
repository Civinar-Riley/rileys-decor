package io.github.civinarriley.rileysdecor;

import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FireBlock;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.event.lifecycle.FMLCommonSetupEvent;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredBlock;

/**
 * Riley's Décor / 莱利的装饰模组 —— 主入口。
 */
@Mod(RileysDecor.ID)
public final class RileysDecor {
    public static final String ID = "rileys_decor";

    public RileysDecor(IEventBus bus, ModContainer mod) {
        ModBlocks.BLOCKS.register(bus);
        ModBlocks.ITEMS.register(bus);
        bus.addListener(RileysDecor::addCreativeTab);
        bus.addListener(RileysDecor::commonSetup);
    }

    private static void addCreativeTab(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.BUILDING_BLOCKS) {
            for (DeferredBlock<?> block : ModBlocks.ALL) {
                event.accept(block.get());
            }
        }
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
        });
    }
}
