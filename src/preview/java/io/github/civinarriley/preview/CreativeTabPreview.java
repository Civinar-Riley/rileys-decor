package io.github.civinarriley.preview;

import io.github.civinarriley.rileysdecor.ModBlocks;
import io.github.civinarriley.rileysdecor.RileysDecor;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;

import java.io.IOException;
import java.nio.file.Path;
import java.util.concurrent.CompletableFuture;

import static io.github.civinarriley.preview.ModelCheck.require;

/** 用 -PcreativePreview 从成品 JAR 验收实际创造背包、取物、滚动、搜索与中英文名称。 */
@EventBusSubscriber(modid = "decor_preview", value = Dist.CLIENT)
public final class CreativeTabPreview {
    private static final Minecraft MC = Minecraft.getInstance();
    private static boolean active;
    private static int step, ticks, frames;
    private static Inventory inventory;
    private static CompletableFuture<Void> reload;
    private static String screenshot;

    static void start() {
        active = true;
        MC.options.hideGui = false;
        MC.getLanguageManager().setSelected("en_us");
        MC.options.languageCode = "en_us";
        reload = MC.reloadResourcePacks();
        var id = MC.player.getUUID();
        var server = MC.getSingleplayerServer();
        server.execute(() -> server.getPlayerList().getPlayer(id).setGameMode(GameType.CREATIVE));
    }

    private static class Inventory extends CreativeModeInventoryScreen {
        Inventory() { super(MC.player, MC.level.enabledFeatures(), false); }

        @Override
        public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
            super.render(graphics, -100, -100, partialTick);
        }

        void openTab(CreativeModeTab tab) {
            // 通过真实点击选择可见标签，避免绕过客户端的页签和菜单逻辑。
            for (int page = 0; page < 2; page++) {
                for (int x = 8; x < imageWidth; x += 8) {
                    for (int y = -24; y < imageHeight + 24; y += 8) {
                        if (getCurrentPage().getVisibleTabs().contains(tab) && checkTabClicked(tab, x, y)) {
                            mouseClicked(leftPos + x, topPos + y, 0);
                            mouseReleased(leftPos + x, topPos + y, 0);
                            return;
                        }
                    }
                }
                var next = children().stream().filter(child -> child instanceof Button button
                        && button.getMessage().getString().equals(">")).map(child -> (Button) child).findFirst().orElseThrow();
                mouseClicked(next.getX() + 10, next.getY() + 10, 0);
                mouseReleased(next.getX() + 10, next.getY() + 10, 0);
            }
            throw new AssertionError("Creative tab is not reachable by paging");
        }

        void pickFirstItem() {
            mouseClicked(leftPos + 9, topPos + 19, 0);
            mouseReleased(leftPos + 9, topPos + 19, 0);
            require(menu.getCarried().is(ModBlocks.COPPER_LANTERN.get().asItem()), "Creative item pickup failed");
            menu.setCarried(ItemStack.EMPTY);
        }

        void scrollToEnd() {
            mouseScrolled(leftPos + 100, topPos + 60, 0, -100);
            var last = ModBlocks.ALL.get(ModBlocks.ALL.size() - 1).get().asItem();
            require(menu.slots.subList(0, 45).stream().anyMatch(slot -> slot.getItem().is(last)),
                    "Last item is not reachable by scrolling");
        }
    }

    private static void openDecor(String title) {
        inventory = new Inventory();
        MC.setScreen(inventory);
        var tab = RileysDecor.DECOR_TAB.get();
        inventory.openTab(tab);
        require(tab.getDisplayName().getString().equals(title), "Wrong creative title: " + tab.getDisplayName());
        require(tab.getIconItem().is(ModBlocks.COPPER_LANTERN.get().asItem()), "Wrong creative icon");
        var expected = ModBlocks.ALL.stream().map(block -> block.get().asItem()).toList();
        require(inventory.getMenu().items.stream().map(ItemStack::getItem).toList().equals(expected),
                "Creative tab has missing, duplicate or misordered items");
        var vanilla = BuiltInRegistries.CREATIVE_MODE_TAB.get(CreativeModeTabs.BUILDING_BLOCKS);
        require(vanilla.getDisplayItems().stream().noneMatch(CreativeTabPreview::isDecor),
                "Mod items still fill the vanilla building blocks tab");
    }

    private static boolean isDecor(ItemStack stack) {
        return BuiltInRegistries.ITEM.getKey(stack.getItem()).getNamespace().equals(RileysDecor.ID);
    }

    private static void capture(String name) {
        screenshot = name;
        frames = 0;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (!active) return;
        require(++ticks < 2400, "Creative preview timeout at step " + step);
        if (MC.getOverlay() != null || !reload.isDone() || !MC.gameMode.hasInfiniteItems() || screenshot != null) return;
        if (step == 0) {
            require(ModList.get().getModContainerById(RileysDecor.ID).orElseThrow().getModInfo()
                    .getDisplayName().equals("莱利的装饰模组 | Riley's Decor"), "Wrong mod display name");
            openDecor("Riley's Decor");
            inventory.pickFirstItem();
            inventory.scrollToEnd();
            inventory.openTab(RileysDecor.DECOR_TAB.get());
            capture("creative-tab-en");
        } else if (step == 1) {
            inventory.openTab(CreativeModeTabs.searchTab());
            for (char c : "rileys_decor:".toCharArray()) require(inventory.charTyped(c, 0), "Search input rejected");
            require(inventory.getMenu().items.size() == ModBlocks.ALL.size()
                    && inventory.getMenu().items.stream().allMatch(CreativeTabPreview::isDecor),
                    "ASCII namespace search did not find all mod items");
            capture("creative-search");
        } else if (step == 2) {
            MC.setScreen(null);
            MC.getLanguageManager().setSelected("zh_cn");
            MC.options.languageCode = "zh_cn";
            reload = MC.reloadResourcePacks();
            step++;
        } else if (step == 3 && reload.isDone()) {
            reload.join();
            openDecor("莱利的装饰模组");
            capture("creative-tab");
        } else if (step == 4) {
            System.out.println("DECOR CREATIVE PREVIEW PASS items=" + ModBlocks.ALL.size()
                    + " pickup=true scroll=true asciiSearch=true languages=en_us,zh_cn");
            active = false;
            MC.stop();
        }
    }

    @SubscribeEvent
    public static void frame(RenderFrameEvent.Post event) throws IOException {
        if (!active || screenshot == null || MC.getOverlay() != null || ++frames < 12) return;
        try (var image = Screenshot.takeScreenshot(MC.getMainRenderTarget())) {
            image.writeToFile(Path.of(screenshot + ".png"));
        }
        System.out.println("DECOR screenshot " + screenshot);
        screenshot = null;
        step++;
    }
}
