package io.github.civinarriley.preview;

import io.github.civinarriley.rileysdecor.ModBlocks;
import io.github.civinarriley.rileysdecor.RileysDecor;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.WallSide;

import java.util.HashSet;
import java.util.Set;

/** 从实际游戏加载的模型检查材质与楼梯、台阶的世界坐标 UV。 */
final class ModelCheck {
    private final Minecraft mc = Minecraft.getInstance();
    private final Set<String> textures = new HashSet<>();
    private int vertices;

    static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    void run() {
        int states = 0;
        for (var entry : ModBlocks.ALL) {
            for (var state : entry.get().getStateDefinition().getPossibleStates()) {
                check(mc.getBlockRenderer().getBlockModel(state), state, 13);
                states++;
            }
            check(mc.getItemRenderer().getModel(new ItemStack(entry.get()), mc.level, mc.player, 0), null, 1);
        }
        var mosaic = ModBlocks.MOSAIC_DECOR.get().defaultBlockState();
        for (int seed = 0; seed < 256; seed++) check(mc.getBlockRenderer().getBlockModel(mosaic), mosaic, seed);
        for (int i = 0; i < 6; i++) require(textures.contains("block/mosaic_decor_" + i), "Missing mosaic " + i);
        require(ModBlocks.ALL.size() == 116 && vertices > 50000, "Incomplete model test");
        System.out.printf("DECOR models OK blocks=%d states=%d items=%d textures=%d UV vertices=%d%n",
                ModBlocks.ALL.size(), states, ModBlocks.ALL.size(), textures.size(), vertices);
    }

    private void check(BakedModel model, BlockState state, int seed) {
        require(model != mc.getModelManager().getMissingModel(), "Missing model " + state);
        int count = 0;
        for (int i = 0; i < 7; i++) {
            Direction face = i == 6 ? null : Direction.values()[i];
            for (var quad : model.getQuads(state, face, RandomSource.create(seed))) {
                var sprite = quad.getSprite().contents();
                var name = sprite.name();
                require(name.getNamespace().equals(RileysDecor.ID) || name.toString().equals("minecraft:block/bedrock"),
                        "Unexpected sprite " + name + " on " + state);
                require(sprite.width() == 16 && sprite.height() == 16, "Wrong resolution " + name);
                textures.add(name.getPath());
                if (state != null && (state.getBlock() instanceof StairBlock || state.getBlock() instanceof SlabBlock)) {
                    checkUV(quad, state);
                }
                count++;
            }
        }
        // 原版墙体的理论状态含一个没有柱也没有墙臂的组合，正常放置不会出现。
        if (count == 0 && state != null && state.getBlock() instanceof WallBlock && !state.getValue(WallBlock.UP)
                && state.getValue(WallBlock.NORTH_WALL) == WallSide.NONE && state.getValue(WallBlock.SOUTH_WALL) == WallSide.NONE
                && state.getValue(WallBlock.WEST_WALL) == WallSide.NONE && state.getValue(WallBlock.EAST_WALL) == WallSide.NONE) return;
        require(count > 0, "Empty geometry " + state);
    }

    private void checkUV(BakedQuad quad, BlockState state) {
        var sprite = quad.getSprite();
        var side = quad.getDirection();
        int[] data = quad.getVertices();
        for (int i = 0; i < 4; i++) {
            int index = i * data.length / 4;
            float x = Float.intBitsToFloat(data[index]), y = Float.intBitsToFloat(data[index + 1]);
            float z = Float.intBitsToFloat(data[index + 2]);
            double u = (Float.intBitsToFloat(data[index + 4]) - sprite.getU0()) / (sprite.getU1() - sprite.getU0());
            double v = (Float.intBitsToFloat(data[index + 5]) - sprite.getV0()) / (sprite.getV1() - sprite.getV0());
            double expectedU = switch (side) {case WEST -> z; case EAST -> 1 - z; case NORTH -> 1 - x; default -> x;};
            double expectedV = switch (side) {case UP -> z; case DOWN -> 1 - z; default -> 1 - y;};
            if (Math.abs(u - expectedU) > 0.005 || Math.abs(v - expectedV) > 0.005) {
                throw new AssertionError("UV mismatch " + state + " " + side + " " + u + "," + v);
            }
            vertices++;
        }
    }
}
