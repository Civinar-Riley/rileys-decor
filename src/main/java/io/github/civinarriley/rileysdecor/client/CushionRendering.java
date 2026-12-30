package io.github.civinarriley.rileysdecor.client;

import io.github.civinarriley.rileysdecor.RileysDecor;
import io.github.civinarriley.rileysdecor.entity.CushionSeatEntity;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.RenderPlayerEvent;

/** 只调整蒲团乘客的原版坐姿，盔甲和手持物跟随玩家一起移动。 */
@EventBusSubscriber(modid = RileysDecor.ID, value = Dist.CLIENT)
public final class CushionRendering {
    private CushionRendering() {}

    @SubscribeEvent
    public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(RileysDecor.CUSHION_SEAT.get(), NoopRenderer::new);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void beforePlayer(RenderPlayerEvent.Pre event) {
        move(event, -1);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void afterPlayer(RenderPlayerEvent.Post event) {
        move(event, 1);
    }

    private static void move(RenderPlayerEvent event, int sign) {
        var player = event.getEntity();
        if (player.getVehicle() instanceof CushionSeatEntity) {
            event.getPoseStack().translate(0, sign * CushionSeatEntity.sittingOffset(player), 0);
        }
    }
}
