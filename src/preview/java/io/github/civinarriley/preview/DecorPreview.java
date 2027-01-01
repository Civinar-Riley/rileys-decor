package io.github.civinarriley.preview;

import io.github.civinarriley.rileysdecor.ModBlocks;
import io.github.civinarriley.rileysdecor.entity.CushionSeatEntity;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.AccessibilityOnboardingScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.function.Consumer;

import static io.github.civinarriley.preview.Gallery.Y;
import static io.github.civinarriley.preview.ModelCheck.require;

/** runPreview 专用。创建一次性超平坦世界，通过客户端主手点击入座并按潜行键离座。 */
@Mod("decor_preview")
@EventBusSubscriber(modid = "decor_preview", value = Dist.CLIENT)
public final class DecorPreview {
    private static final Minecraft MC = Minecraft.getInstance();
    private record View(String name, double x, double eye, double z, double targetX, double targetY,
                        double targetZ, int fov, int time) {
        boolean seat() { return name.startsWith("cushion-"); }
        BlockPos seatPos() { return Gallery.pos((int) Math.floor(x), 1, 4); }
    }
    private static final List<View> VIEWS = List.of(
            new View("room", 2.45, 4.85, 13.8, 0.5, 2.25, 3.65, 33, 5300),
            new View("cushion-red", -1.5, 2.62, 2.5, -1.5, 1.25, 4.5, 43, 5300),
            new View("cushion-teal", 2.5, 2.62, 2.5, 2.5, 1.25, 4.5, 43, 5300),
            new View("rugs", 24.5, 23.2, 9.8, 24.5, 1.0, 6.0, 33, 5400),
            new View("stonework", -23.1, 6.9, 20.2, -24.5, 3.1, 1.9, 34, 5000),
            new View("luminescence", 49, 6.65, 17.9, 49, 1.8, 2.6, 34, 13300),
            new View("core", 74.9, 4.1, 9.4, 72.5, 2.28, 2.32, 30, 5500),
            new View("catalog", 74.9, 4.1, 9.4, 72.5, 2.28, 2.32, 30, 5500));
    private enum Stage { TITLE, LOADING, MOVING, ARRIVED, CLICKED, SEATED, STANDING, DONE }
    private static volatile Stage stage = Stage.TITLE;
    private static volatile Throwable failure;
    private static int index = -1, ticks, frames;
    private static View view;

    private static class Catalog extends Screen {
        Catalog() { super(Component.literal("Riley's Decor")); }
        @Override public boolean isPauseScreen() { return false; }
        @Override public void render(GuiGraphics graphics, int x, int y, float partial) {
            graphics.fill(0, 0, width, height, 0xfff7f3e9);
            for (int i = 0; i < 98; i++) {
                int column, row, columns;
                if (i < 30) { column = i % 15; row = i / 15; columns = 15; }
                else if (i < 78) { column = (i - 30) / 3; row = 2 + (i - 30) % 3; columns = 16; }
                else { column = (i - 78) % 10; row = 5 + (i - 78) / 10; columns = 10; }
                var pose = graphics.pose();
                pose.pushPose();
                float scale = width / 310.0F;
                pose.translate(width * (0.025F + 0.95F * (column + 0.5F) / columns), height * (row + 0.5F) / 7, 0);
                pose.scale(scale, scale, 1);
                graphics.renderItem(new ItemStack(ModBlocks.ALL.get(18 + i).get()), -8, -8);
                pose.popPose();
            }
        }
    }

    private static void server(Consumer<ServerPlayer> action) {
        var server = MC.getSingleplayerServer();
        var id = MC.player.getUUID();
        server.execute(() -> {
            try { action.accept(server.getPlayerList().getPlayer(id)); }
            catch (Throwable error) { failure = error; }
        });
    }

    private static void next() {
        ticks = frames = 0;
        MC.options.setCameraType(CameraType.FIRST_PERSON);
        if (++index == VIEWS.size()) {
            stage = Stage.DONE;
            System.out.println("DECOR PREVIEW PASS");
            MC.stop();
            return;
        }
        stage = Stage.MOVING;
        view = VIEWS.get(index);
        MC.options.fov().set(view.fov);
        if (view.name.equals("catalog")) MC.setScreen(new Catalog());
        server(player -> {
            ServerLevel level = player.serverLevel();
            if (index == 0) {
                level.setWeatherParameters(30000, 0, false, false);
                new Gallery(level).build();
            }
            player.setGameMode(view.seat() ? GameType.SURVIVAL : GameType.SPECTATOR);
            level.setDayTime(view.time);
            double dx = view.targetX - view.x, dz = view.targetZ - view.z;
            player.teleportTo(level, view.x, Y + view.eye - 1.62, view.z, (float) Math.toDegrees(Math.atan2(-dx, dz)),
                    (float) Math.toDegrees(Math.atan2(view.eye - view.targetY, Math.hypot(dx, dz))));
            stage = Stage.ARRIVED;
        });
    }

    private static void createWorld() {
        MC.options.pauseOnLostFocus = false;
        MC.options.renderDistance().set(5);
        MC.options.simulationDistance().set(5);
        MC.options.gamma().set(0.75);
        MC.options.bobView().set(false);
        MC.options.hideGui = true;
        var rules = new GameRules();
        for (var rule : List.of(GameRules.RULE_DAYLIGHT, GameRules.RULE_DOMOBSPAWNING, GameRules.RULE_WEATHER_CYCLE)) {
            rules.getRule(rule).set(false, null);
        }
        rules.getRule(GameRules.RULE_RANDOMTICKING).set(0, null);
        rules.getRule(GameRules.RULE_SPAWN_RADIUS).set(0, null);
        var settings = new LevelSettings("Decor", GameType.CREATIVE, false, Difficulty.NORMAL, true, rules, WorldDataConfiguration.DEFAULT);
        MC.createWorldOpenFlows().createFreshLevel("Decor-" + System.currentTimeMillis(), settings,
                new WorldOptions(505L, false, false), registries -> registries.registryOrThrow(Registries.WORLD_PRESET)
                        .getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions(), MC.screen);
    }

    @SubscribeEvent
    public static void onTick(ClientTickEvent.Post event) {
        if (failure != null) throw new AssertionError(failure);
        if (stage == Stage.DONE) return;
        if (stage == Stage.TITLE) {
            require(++ticks < 1800, "Timeout waiting for title screen: " + MC.screen);
            if (MC.getOverlay() != null) return;
            // 新的预览目录没有 options.txt，首次启动会先显示辅助功能引导。
            if (MC.screen instanceof AccessibilityOnboardingScreen intro) {
                intro.onClose();
            } else if (MC.screen instanceof TitleScreen) {
                stage = Stage.LOADING;
                ticks = 0;
                createWorld();
            }
            return;
        }
        if (++ticks % 300 == 0) System.out.println("DECOR waiting " + stage + " " + view + " screen=" + MC.screen);
        require(ticks < 1800, "Timeout " + stage + " " + view + " crosshair=" + MC.hitResult);
        var player = MC.player;
        if (player == null || MC.level == null || MC.getSingleplayerServer() == null || MC.getOverlay() != null
                || (MC.screen != null && !(MC.screen instanceof Catalog))) return;
        if (stage == Stage.LOADING) {
            new ModelCheck().run();
            if (Boolean.getBoolean("decor.preview.creativeOnly")) {
                stage = Stage.DONE;
                CreativeTabPreview.start();
            } else next();
        } else if (stage == Stage.ARRIVED && view.seat() && ticks > 15 && MC.hitResult instanceof BlockHitResult hit
                && hit.getType() == HitResult.Type.BLOCK && hit.getBlockPos().equals(view.seatPos())) {
            require(MC.gameMode.useItemOn(player, InteractionHand.MAIN_HAND, hit).consumesAction(), "Seat click failed");
            stage = Stage.CLICKED;
        } else if (stage == Stage.CLICKED && player.getVehicle() instanceof CushionSeatEntity) {
            player.setXRot(0);
            player.setYRot(0);
            MC.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
            ticks = frames = 0;
            stage = Stage.SEATED;
        } else if (stage == Stage.STANDING && !player.isPassenger()) {
            MC.options.keyShift.setDown(false);
            if (player.getEyeHeight() > 1.60F && ticks > 8) {
                require(player.getY() >= Y + 1.24, "Dismount sank into floor");
                System.out.println("DECOR stood up " + view.name + " feet=" + (player.getY() - Y) + " eyes=" + player.getEyeHeight());
                next();
            }
        }
    }

    @SubscribeEvent
    public static void sideView(ViewportEvent.ComputeCameraAngles event) {
        if (stage == Stage.SEATED) {
            event.setYaw(view.x < 0 ? 67 : -35);
            event.setPitch(view.x < 0 ? -7 : -14);
        }
    }

    @SubscribeEvent
    public static void onFrame(RenderFrameEvent.Post event) throws IOException {
        if (stage != Stage.SEATED && (stage != Stage.ARRIVED || view.seat())) return;
        if (MC.level == null || MC.player == null || ticks < 25 || MC.getOverlay() != null || failure != null) return;
        if (Math.abs(MC.player.getX() - view.x) > 0.1 || (!view.seat() && Math.abs(MC.player.getZ() - view.z) > 0.1)) return;
        var center = BlockPos.containing(view.targetX, Y + view.targetY, view.targetZ);
        if (!MC.levelRenderer.isSectionCompiled(center) || (!MC.levelRenderer.hasRenderedAllSections() && ticks < 160)) return;
        if (++frames < 9 || ticks < (index == 0 ? 90 : 45)) return;
        if (stage == Stage.SEATED) {
            var player = MC.player;
            require(player.getVehicle() instanceof CushionSeatEntity && Math.abs(player.getY() - Y - 1.25) < 1E-5
                    && Math.abs(player.getEyeHeight() - 1.0575) < 1E-4 && !player.isInWall(), "Client seat height mismatch");
            System.out.println("DECOR seated " + view.name + " feet=" + (player.getY() - Y) + " eyes=" + player.getEyeHeight());
        }
        try (var image = Screenshot.takeScreenshot(MC.getMainRenderTarget())) {
            image.writeToFile(Path.of(view.name + ".png"));
            System.out.printf("DECOR screenshot %s %dx%d after %d ticks%n", view.name, image.getWidth(), image.getHeight(), ticks);
        }
        if (stage == Stage.SEATED) {
            MC.options.keyShift.setDown(true);
            stage = Stage.STANDING;
            ticks = 0;
        } else next();
    }
}
