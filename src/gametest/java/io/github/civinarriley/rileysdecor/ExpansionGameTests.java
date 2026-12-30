package io.github.civinarriley.rileysdecor;

import io.github.civinarriley.rileysdecor.block.PrismaticTileBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.ItemTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.DyeItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.ShapedRecipe;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.block.state.properties.WallSide;
import net.minecraft.world.level.levelgen.feature.configurations.OreConfiguration;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import java.util.List;

import static io.github.civinarriley.rileysdecor.DecorGameTests.*;
import static io.github.civinarriley.rileysdecor.ModBlocks.*;

@GameTestHolder(RileysDecor.ID)
@PrefixGameTestTemplate(false)
public final class ExpansionGameTests {
    private static final BlockPos POS = new BlockPos(3, 2, 3);

    private static ResourceLocation id(String key) {
        return ResourceLocation.fromNamespaceAndPath(RileysDecor.ID, key);
    }

    private static Block block(String key) {
        return BuiltInRegistries.BLOCK.getOptional(id(key)).orElseThrow();
    }

    @GameTest(template = "empty")
    public static void registryAndLoot(GameTestHelper test) {
        var level = test.getLevel();
        var pos = test.absolutePos(POS);
        test.assertTrue(ALL.size() == 116 && ALL.stream().map(h -> h.getId()).distinct().count() == 116,
                "Expected 116 distinct blocks");
        test.assertTrue(block("lattice_window") == LATTICE_WINDOW.get(), "Original window changed");
        for (var entry : ALL) {
            var block = entry.get();
            test.assertTrue(BuiltInRegistries.ITEM.get(entry.getId()) == block.asItem() && block.asItem() != Items.AIR,
                    "Missing BlockItem for " + block);
            var state = block.defaultBlockState();
            int count = 1;
            if (block instanceof SlabBlock) {
                state = state.setValue(SlabBlock.TYPE, SlabType.DOUBLE);
                count = 2;
            }
            var drops = Block.getDrops(state, level, pos, null);
            test.assertTrue(drops.size() == 1 && drops.getFirst().is(block.asItem())
                    && drops.getFirst().getCount() == count, "Wrong loot for " + state + ": " + drops);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void craftingGridConflicts(GameTestHelper test) {
        var level = test.getLevel();
        var manager = level.getRecipeManager();
        int checked = 0;
        for (var recipe : manager.getAllRecipesFor(RecipeType.CRAFTING)) {
            if (!recipe.id().getNamespace().equals(RileysDecor.ID)) continue;
            var ingredients = recipe.value().getIngredients();
            int width = recipe.value() instanceof ShapedRecipe shaped ? shaped.getWidth() : 3;
            var stacks = ingredients.stream().map(i -> i.isEmpty() ? ItemStack.EMPTY : i.getItems()[0].copy()).toList();
            var input = CraftingInput.of(width, stacks.size() / width, stacks);
            var matches = manager.getRecipesFor(RecipeType.CRAFTING, input, level);
            test.assertTrue(matches.size() == 1 && matches.getFirst().id().equals(recipe.id()),
                    "Missing or conflicting crafting recipe " + recipe.id() + " matches " + matches);
            checked++;
        }
        test.assertTrue(checked == 126, "Expected 126 crafting recipes, got " + checked);
        for (var color : DyeColor.values()) {
            var result = block(color.getName() + "_decor_block");
            var c = CLOUDSTONE.get().asItem();
            var a = block("red_decor_block").asItem();
            var b = block("white_decor_block").asItem();
            var dye = DyeItem.byColor(color);
            craft(test, result, 8, 3, c,c,c, c,dye,c, c,c,c);
            craft(test, result, 8, 3, a,b,a, b,dye,a, b,a,b);
        }
        craft(test, EVERFLAME_CORE.get(), 1, 3, Items.IRON_INGOT, Items.AIR, Items.IRON_INGOT,
                Items.IRON_INGOT, Items.CAMPFIRE, Items.IRON_INGOT, Items.AIR, Items.AMETHYST_SHARD, Items.AIR);
        craft(test, CUSHION_RED.get(), 2, 2, Items.RED_DYE, Items.AIR, Items.WHITE_WOOL, Items.WHITE_WOOL);
        craft(test, MEDALLION_CARPET.get(), 3, 3, Items.WHITE_WOOL, Items.WHITE_WOOL, Items.RED_DYE);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void cuttingAndSmelting(GameTestHelper test) {
        var level = test.getLevel();
        var manager = level.getRecipeManager();
        int count = 0;
        for (var holder : manager.getAllRecipesFor(RecipeType.STONECUTTING)) {
            if (!holder.id().getNamespace().equals(RileysDecor.ID)) continue;
            var recipe = holder.value();
            var input = new SingleRecipeInput(recipe.getIngredients().getFirst().getItems()[0]);
            var output = recipe.assemble(input, level.registryAccess());
            test.assertTrue(recipe.matches(input, level) && output.getCount() == (output.is(ItemTags.SLABS) ? 2 : 1),
                    "Stonecutter output " + holder.id());
            count++;
        }
        test.assertTrue(count == 62, "Missing stonecutter recipe");
        for (String key : List.of("cloudstone_bricks", "inkstone_bricks")) {
            var input = new SingleRecipeInput(new ItemStack(block(key)));
            var recipe = manager.getRecipeFor(RecipeType.SMELTING, input, level).orElseThrow().value();
            test.assertTrue(recipe.assemble(input, level.registryAccess()).is(block("cracked_" + key).asItem()),
                    "Missing cracked bricks for " + key);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void luminousShapesAndGlaze(GameTestHelper test) {
        var level = test.getLevel();
        var pos = test.absolutePos(POS);
        var random = RandomSource.create(852L);
        for (DyeColor color : DyeColor.values()) {
            for (String suffix : List.of("", "_stairs", "_slab")) {
                var block = block(color.getName() + "_decor_block" + suffix);
                for (var state : block.getStateDefinition().getPossibleStates()) {
                    test.assertTrue(state.getLightEmission(level, pos) == 5 && state.emissiveRendering(level, pos)
                            && state.getMapColor(level, pos) == color.getMapColor(), "Light or map color mismatch " + state);
                }
            }
            var state = PRISMATIC_TILE.get().defaultBlockState().setValue(PrismaticTileBlock.COLOR, color.getId());
            test.assertTrue(state.getMapColor(level, pos) == color.getMapColor() && state.isRandomlyTicking(),
                    "Prismatic tile did not match dye " + color);
            test.setBlock(POS, state);
            for (int i = 0; i < 32 && test.getBlockState(POS) == state; i++) state.randomTick(level, pos, random);
            test.assertTrue(test.getBlockState(POS) != state, "Prismatic tile did not change from " + color);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void familyShapesConnect(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(POS.below(), Blocks.STONE);
        for (String family : List.of("cloudstone", "inkstone")) {
            var pillar = block(family + "_pillar");
            test.setBlock(POS, Blocks.STONE);
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(pillar));
            use(test, player, POS, Direction.EAST);
            test.assertBlockProperty(POS.east(), BlockStateProperties.AXIS, Direction.Axis.X);
            for (String base : List.of(family, "polished_" + family, family + "_bricks")) {
                var wall = block(base + "_wall");
                var stairs = block(base + "_stairs");
                var slab = block(base + "_slab");
                test.assertTrue(wall.defaultBlockState().is(BlockTags.WALLS) && new ItemStack(wall).is(ItemTags.WALLS)
                        && stairs instanceof StairBlock && new ItemStack(stairs).is(ItemTags.STAIRS)
                        && slab instanceof SlabBlock && new ItemStack(slab).is(ItemTags.SLABS), "Wrong tags for " + base);
                test.setBlock(POS.west(), wall);
                test.setBlock(POS.east(), wall);
                test.setBlock(POS, Blocks.WATER);
                player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(wall));
                use(test, player, POS.below(), Direction.UP);
                test.assertBlockProperty(POS, WallBlock.WEST_WALL, WallSide.LOW);
                test.assertBlockProperty(POS, WallBlock.EAST_WALL, WallSide.LOW);
                test.assertBlockProperty(POS, WallBlock.UP, false);
                test.assertBlockProperty(POS, WallBlock.WATERLOGGED, true);
                test.setBlock(POS.above(), Blocks.STONE);
                test.assertBlockProperty(POS, WallBlock.WEST_WALL, WallSide.TALL);
                test.setBlock(POS.above(), Blocks.AIR);
                test.setBlock(POS.west(), Blocks.AIR);
                test.assertBlockProperty(POS, WallBlock.WEST_WALL, WallSide.NONE);
                test.assertBlockProperty(POS, WallBlock.UP, true);
                test.setBlock(POS.east(), Blocks.AIR);
                test.setBlock(POS, Blocks.AIR);
            }
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void carpetSeams(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(POS.below(), Blocks.STONE);
        for (var rug : List.of(MEDALLION_CARPET, OCTAGRAM_CARPET, GREEK_KEY_CARPET, PINWHEEL_CARPET)) {
            for (var side : Direction.Plane.HORIZONTAL) {
                test.setBlock(POS.relative(side).below(), Blocks.STONE);
                test.setBlock(POS.relative(side), rug.get());
            }
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(rug.get()));
            use(test, player, POS.below(), Direction.UP);
            for (var side : Direction.Plane.HORIZONTAL) {
                test.assertBlockProperty(POS, PipeBlock.PROPERTY_BY_DIRECTION.get(side), true);
                test.assertBlockProperty(POS.relative(side), PipeBlock.PROPERTY_BY_DIRECTION.get(side.getOpposite()), true);
            }
            test.setBlock(POS.east(), rug == MEDALLION_CARPET ? OCTAGRAM_CARPET.get() : MEDALLION_CARPET.get());
            test.assertBlockProperty(POS, BlockStateProperties.EAST, false);
            var joined = test.getBlockState(POS);
            test.assertTrue(!joined.rotate(Rotation.CLOCKWISE_90).getValue(BlockStateProperties.SOUTH)
                    && !joined.mirror(Mirror.FRONT_BACK).getValue(BlockStateProperties.WEST), "Bad hem orientation");
            test.setBlock(POS, Blocks.AIR);
            test.assertBlockProperty(POS.north(), BlockStateProperties.SOUTH, false);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void naturalStoneAndMining(GameTestHelper test) {
        var player = survival(test);
        var registry = test.getLevel().registryAccess();
        var plains = registry.registryOrThrow(Registries.BIOME).getHolderOrThrow(Biomes.PLAINS).value();
        var random = RandomSource.create(833L);
        for (String base : List.of("cloudstone", "inkstone", "fake_bedrock")) {
            var placed = registry.registryOrThrow(Registries.PLACED_FEATURE).get(id(base + "_ore"));
            test.assertTrue(placed != null && plains.getGenerationSettings().hasFeature(placed), "No overworld deposit " + base);
            var ore = (OreConfiguration) placed.feature().value().config();
            var rule = ore.targetStates.getFirst();
            Block host = base.equals("cloudstone") ? Blocks.STONE : Blocks.DEEPSLATE;
            test.assertTrue(rule.state.is(block(base)) && rule.target.test(host.defaultBlockState(), random)
                    && !rule.target.test(Blocks.BEDROCK.defaultBlockState(), random), "Wrong replacement for " + base);
        }
        test.setBlock(POS, FAKE_BEDROCK.get());
        mine(test, player, POS, Items.IRON_PICKAXE, FAKE_BEDROCK.get(), 0);
        test.setBlock(POS, FAKE_BEDROCK.get());
        mine(test, player, POS, Items.DIAMOND_PICKAXE, FAKE_BEDROCK.get(), 1);
        test.succeed();
    }
}
