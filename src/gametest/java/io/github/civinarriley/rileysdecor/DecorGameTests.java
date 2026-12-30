package io.github.civinarriley.rileysdecor;

import com.mojang.authlib.GameProfile;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.PipeBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.level.block.state.properties.StairsShape;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import java.util.Arrays;
import java.util.List;
import java.util.UUID;

import static io.github.civinarriley.rileysdecor.ModBlocks.*;

@GameTestHolder(RileysDecor.ID)
@PrefixGameTestTemplate(false)
public final class DecorGameTests {
    private static final BlockPos POS = new BlockPos(3, 2, 3);

    static ServerPlayer survival(GameTestHelper test) {
        ServerPlayer player = new FakePlayer(test.getLevel(), new GameProfile(UUID.randomUUID(), "DecorTest"));
        player.setGameMode(GameType.SURVIVAL);
        player.setPos(test.absolutePos(POS.south(2)).getCenter());
        return player;
    }

    static InteractionResult use(GameTestHelper test, ServerPlayer player, BlockPos pos, Direction face) {
        BlockPos world = test.absolutePos(pos);
        var hit = new BlockHitResult(world.getCenter().relative(face, 0.5), face, world, false);
        return player.gameMode.useItemOn(player, test.getLevel(), player.getMainHandItem(), InteractionHand.MAIN_HAND, hit);
    }

    static void mine(GameTestHelper test, ServerPlayer player, BlockPos pos, Item tool, Block block, int count) {
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(tool));
        test.assertTrue(player.gameMode.destroyBlock(test.absolutePos(pos)), "Could not break " + block);
        test.assertBlockNotPresent(block, pos);
        test.assertItemEntityCountIs(block.asItem(), pos, 1.0, count);
    }

    @GameTest(template = "empty")
    public static void stoneNeedsPickaxe(GameTestHelper test) {
        ServerPlayer player = survival(test);
        for (Block block : List.of(STONE_LANTERN.get(), CARVED_PILLAR.get(), STONE_PLINTH.get(),
                MEANDER_STONE_BRICKS.get(), MEANDER_STONE_BRICKS_STAIRS.get(), MEANDER_STONE_BRICKS_SLAB.get(),
                WATER_LILY_BASIN.get())) {
            for (Item tool : List.of(Items.AIR, Items.IRON_AXE, Items.WOODEN_PICKAXE)) {
                test.setBlock(POS, block);
                mine(test, player, POS, tool, block, tool == Items.WOODEN_PICKAXE ? 1 : 0);
            }
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void copperAndWoodDrops(GameTestHelper test) {
        ServerPlayer player = survival(test);
        test.setBlock(POS.above(), Blocks.STONE);
        for (Block block : List.of(COPPER_LANTERN.get(), COPPER_BRICK.get(), COPPER_LEAF_CHIME.get())) {
            for (Item tool : List.of(Items.AIR, Items.WOODEN_PICKAXE, Items.GOLDEN_PICKAXE, Items.STONE_PICKAXE)) {
                test.setBlock(POS, block);
                mine(test, player, POS, tool, block, tool == Items.STONE_PICKAXE ? 1 : 0);
            }
        }
        for (Block block : List.of(LATTICE_WINDOW.get(), WOODEN_CRATE.get(), WOODEN_RAILING.get(),
                CLOUD_BRACKET.get(), BAMBOO_BLIND.get(), MORTISE_BENCH.get())) {
            test.setBlock(POS, block);
            mine(test, player, POS, Items.AIR, block, 1);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void slabsStackAndDropTwice(GameTestHelper test) {
        ServerPlayer player = survival(test);
        test.setBlock(POS.below(), Blocks.STONE);
        for (Block block : List.of(STONE_PLINTH.get(), MEANDER_STONE_BRICKS_SLAB.get())) {
            test.setBlock(POS, Blocks.WATER);
            player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(block, 2));
            use(test, player, POS.below(), Direction.UP);
            test.assertBlockProperty(POS, BlockStateProperties.SLAB_TYPE, SlabType.BOTTOM);
            test.assertTrue(test.getBlockState(POS).getFluidState().isEmpty() == (block == STONE_PLINTH.get()), "Unexpected waterlogging");
            use(test, player, POS, Direction.UP);
            test.assertBlockProperty(POS, BlockStateProperties.SLAB_TYPE, SlabType.DOUBLE);
            test.assertTrue(test.getBlockState(POS).getFluidState().isEmpty(), "Double slab retained water");
            test.assertTrue(player.getMainHandItem().isEmpty(), "Stacking should consume two items");
            mine(test, player, POS, Items.WOODEN_PICKAXE, block, 2);
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void plinthUnderCeiling(GameTestHelper test) {
        ServerPlayer player = survival(test);
        test.setBlock(POS.above(), Blocks.STONE);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(STONE_PLINTH.get(), 2));
        use(test, player, POS.above(), Direction.DOWN);
        test.assertBlockProperty(POS, BlockStateProperties.SLAB_TYPE, SlabType.TOP);
        test.assertTrue(!test.getBlockState(POS).isPathfindable(PathComputationType.LAND), "Path through solid plinth");
        use(test, player, POS, Direction.DOWN);
        test.assertBlockProperty(POS, BlockStateProperties.SLAB_TYPE, SlabType.DOUBLE);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void pillarOrientations(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(POS, Blocks.STONE);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(CARVED_PILLAR.get(), 6));
        for (Direction face : Direction.values()) {
            use(test, player, POS, face);
            test.assertBlockPresent(CARVED_PILLAR.get(), POS.relative(face));
            test.assertBlockProperty(POS.relative(face), BlockStateProperties.AXIS, face.getAxis());
        }
        test.assertTrue(player.getMainHandItem().isEmpty(), "Incorrect pillar consumption");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void waterloggedStairCorners(GameTestHelper test) {
        var player = survival(test);
        var stairs = MEANDER_STONE_BRICKS_STAIRS.get();
        test.setBlock(POS.below(), Blocks.STONE);
        test.setBlock(POS, Blocks.WATER);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(stairs));
        use(test, player, POS.below(), Direction.UP);
        var facing = test.getBlockState(POS).getValue(StairBlock.FACING);
        var left = stairs.defaultBlockState().setValue(StairBlock.FACING, facing.getCounterClockWise());
        test.setBlock(POS.relative(facing), left);
        test.assertBlockProperty(POS, StairBlock.SHAPE, StairsShape.OUTER_LEFT);
        test.setBlock(POS.relative(facing), Blocks.AIR);
        test.assertBlockProperty(POS, StairBlock.SHAPE, StairsShape.STRAIGHT);
        test.setBlock(POS.relative(facing.getOpposite()), left);
        test.assertBlockProperty(POS, StairBlock.SHAPE, StairsShape.INNER_LEFT);
        test.assertBlockProperty(POS, StairBlock.WATERLOGGED, true);
        mine(test, player, POS, Items.WOODEN_PICKAXE, stairs, 1);
        test.assertBlockPresent(Blocks.WATER, POS);
        test.succeed();
    }

    private static int explosionDrops(GameTestHelper test, BlockState state, long seed) {
        var level = test.getLevel();
        var params = new LootParams.Builder(level)
                .withParameter(LootContextParams.BLOCK_STATE, state)
                .withParameter(LootContextParams.ORIGIN, test.absolutePos(POS).getCenter())
                .withParameter(LootContextParams.TOOL, ItemStack.EMPTY)
                .withParameter(LootContextParams.EXPLOSION_RADIUS, 2.0F)
                .create(LootContextParamSets.BLOCK);
        return level.getServer().reloadableRegistries().getLootTable(state.getBlock().getLootTable())
                .getRandomItems(params, seed).stream().mapToInt(ItemStack::getCount).sum();
    }

    @GameTest(template = "empty")
    public static void singleExplosionDecay(GameTestHelper test) {
        for (SlabType type : SlabType.values()) {
            var vanilla = Blocks.STONE_BRICK_SLAB.defaultBlockState().setValue(BlockStateProperties.SLAB_TYPE, type);
            for (Block block : List.of(STONE_PLINTH.get(), MEANDER_STONE_BRICKS_SLAB.get())) {
                var state = block.defaultBlockState().setValue(BlockStateProperties.SLAB_TYPE, type);
                for (long seed : List.of(1L, 23L, 12345L, 81732L, 1234567L)) {
                    test.assertTrue(explosionDrops(test, state, seed) == explosionDrops(test, vanilla, seed),
                            "Explosion drop count differed from vanilla for " + state + " seed " + seed);
                }
            }
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void doorPlacementAndRemoval(GameTestHelper test) {
        ServerPlayer player = survival(test);
        var door = LATTICE_DOOR.get();
        test.setBlock(POS.below(), Blocks.DIRT);
        test.setBlock(POS.above(), Blocks.STONE);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(door));
        test.assertTrue(!use(test, player, POS.below(), Direction.UP).consumesAction(), "Placed door in occupied space");
        test.assertTrue(player.getMainHandItem().getCount() == 1, "Failed placement consumed the door");
        test.setBlock(POS.above(), Blocks.AIR);
        test.setBlock(POS, Blocks.TALL_GRASS.defaultBlockState());
        test.setBlock(POS.above(), Blocks.TALL_GRASS.defaultBlockState().setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER));
        test.assertBlockPresent(Blocks.TALL_GRASS, POS.above());
        use(test, player, POS.below(), Direction.UP);
        test.assertBlockPresent(door, POS);
        test.assertBlockProperty(POS.above(), DoorBlock.HALF, DoubleBlockHalf.UPPER);
        use(test, player, POS.above(), Direction.NORTH);
        test.assertBlockProperty(POS, DoorBlock.OPEN, true);
        test.setBlock(POS.east(), Blocks.REDSTONE_BLOCK);
        test.assertBlockProperty(POS.above(), DoorBlock.POWERED, true);
        test.setBlock(POS.east(), Blocks.AIR);
        test.assertBlockProperty(POS.above(), DoorBlock.OPEN, false);
        mine(test, player, POS.above(), Items.AIR, door, 1);
        test.assertBlockNotPresent(door, POS);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void doorSupportAndCreativeRemoval(GameTestHelper test) {
        var player = survival(test);
        var door = LATTICE_DOOR.get();
        test.setBlock(POS.below(), Blocks.STONE);
        player.setGameMode(GameType.CREATIVE);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(door));
        use(test, player, POS.below(), Direction.UP);
        test.assertBlockPresent(door, POS.above());
        mine(test, player, POS.above(), Items.AIR, door, 0);
        test.assertBlockNotPresent(door, POS);
        player.setGameMode(GameType.SURVIVAL);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(door));
        use(test, player, POS.below(), Direction.UP);
        test.assertBlockPresent(door, POS.above());
        test.setBlock(POS.below(), Blocks.AIR);
        test.assertBlockNotPresent(door, POS);
        test.assertBlockNotPresent(door, POS.above());
        test.assertItemEntityCountIs(door.asItem(), POS, 1, 1);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void lanternLight(GameTestHelper test) {
        BlockPos copper = POS.west(2);
        BlockPos stone = POS.east(3);
        test.setBlock(copper, COPPER_LANTERN.get());
        test.setBlock(stone, STONE_LANTERN.get());
        test.succeedWhen(() -> {
            var level = test.getLevel();
            test.assertTrue(level.getBrightness(LightLayer.BLOCK, test.absolutePos(copper)) == 15
                    && level.getBrightness(LightLayer.BLOCK, test.absolutePos(copper.south())) == 14, "Copper lamp light");
            test.assertTrue(level.getBrightness(LightLayer.BLOCK, test.absolutePos(stone)) == 12
                    && level.getBrightness(LightLayer.BLOCK, test.absolutePos(stone.south())) == 11, "Stone lamp light");
        });
    }

    @GameTest(template = "empty")
    public static void transparentWindow(GameTestHelper test) {
        test.setBlock(POS, LATTICE_WINDOW.get());
        var state = test.getBlockState(POS);
        var world = test.absolutePos(POS);
        var level = test.getLevel();
        test.assertTrue(state.propagatesSkylightDown(level, world) && state.getLightBlock(level, world) == 0, "Window blocks skylight");
        test.assertTrue(!state.isViewBlocking(level, world) && !state.isSuffocating(level, world), "Window behaves like a solid wall");
        test.assertTrue(state.getVisualShape(level, world, CollisionContext.empty()).isEmpty(), "Window obstructs camera");
        test.assertTrue(state.isCollisionShapeFullBlock(level, world), "Window lost collision");
        test.assertTrue(!state.isRedstoneConductor(level, world), "Window conducts redstone");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void railingTransforms(GameTestHelper test) {
        var properties = PipeBlock.PROPERTY_BY_DIRECTION;
        for (var state : WOODEN_RAILING.get().getStateDefinition().getPossibleStates()) {
            for (var direction : Direction.Plane.HORIZONTAL) {
                boolean connected = state.getValue(properties.get(direction));
                for (var rotation : Rotation.values()) {
                    var rotated = state.rotate(test.getLevel(), test.absolutePos(POS), rotation);
                    test.assertTrue(rotated.getValue(properties.get(rotation.rotate(direction))) == connected,
                            "Rotation " + rotation + " changed connection " + direction + " on " + state);
                }
                for (var mirror : Mirror.values()) {
                    test.assertTrue(state.mirror(mirror).getValue(properties.get(mirror.mirror(direction))) == connected,
                            "Mirror " + mirror + " changed connection " + direction + " on " + state);
                }
            }
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void railingConnections(GameTestHelper test) {
        var player = survival(test);
        test.setBlock(POS.below(), Blocks.STONE);
        test.setBlock(POS.north(), Blocks.OAK_FENCE);
        test.setBlock(POS.south(), Blocks.STONE);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(WOODEN_RAILING.get()));
        use(test, player, POS.below(), Direction.UP);
        test.assertBlockProperty(POS.north(), BlockStateProperties.SOUTH, true);
        test.assertBlockProperty(POS, BlockStateProperties.NORTH, true);
        test.assertBlockProperty(POS, BlockStateProperties.SOUTH, true);
        test.setBlock(POS.north(), Blocks.AIR);
        test.assertBlockProperty(POS, BlockStateProperties.NORTH, false);
        test.setBlock(POS.west(), Blocks.OAK_FENCE_GATE.defaultBlockState().setValue(FenceGateBlock.FACING, Direction.NORTH));
        test.assertBlockProperty(POS, BlockStateProperties.WEST, true);
        test.setBlock(POS.west(), Blocks.OAK_FENCE_GATE.defaultBlockState().setValue(FenceGateBlock.FACING, Direction.WEST));
        test.assertBlockProperty(POS, BlockStateProperties.WEST, false);
        test.setBlock(POS.east(), Blocks.NETHER_BRICK_FENCE);
        test.assertBlockProperty(POS.east(), BlockStateProperties.WEST, false);
        var state = test.getBlockState(POS);
        test.assertTrue(state.isCollisionShapeFullBlock(test.getLevel(), test.absolutePos(POS)), "Railing must block one full cube");
        test.assertTrue(!state.isFaceSturdy(test.getLevel(), test.absolutePos(POS), Direction.NORTH), "Floating wall attachments");
        test.succeed();
    }

    static void craft(GameTestHelper test, Block output, int count, int width, Item... ingredients) {
        var level = test.getLevel();
        var stacks = Arrays.stream(ingredients).map(ItemStack::new).toList();
        var grid = CraftingInput.of(width, ingredients.length / width, stacks);
        var matches = level.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, grid, level);
        test.assertTrue(matches.size() == 1, "Missing or conflicting recipe for " + output + ": " + matches);
        var result = matches.getFirst().value().assemble(grid, level.registryAccess());
        test.assertTrue(result.is(output.asItem()) && result.getCount() == count, "Wrong result for " + output + ": " + result);
    }

    @GameTest(template = "empty")
    public static void woodRecipes(GameTestHelper test) {
        Item s = Items.STICK;
        var planks = BuiltInRegistries.ITEM.getTag(ItemTags.PLANKS).orElseThrow();
        test.assertTrue(planks.size() > 0, "No planks available for recipe tests");
        for (var wood : planks) {
            Item p = wood.value();
            craft(test, LATTICE_DOOR.get(), 3, 2, p,s, p,s, p,s);
            craft(test, LATTICE_DOOR.get(), 3, 2, s,p, s,p, s,p);
            craft(test, WOODEN_RAILING.get(), 3, 3, s,p,s, s,p,s, s,p,s);
            craft(test, WOODEN_CRATE.get(), 2, 3, p,p,p, s,Items.AIR,s, p,p,p);
            craft(test, LATTICE_WINDOW.get(), 4, 3, p,s,p, s,Items.AIR,s, p,s,p);
            Item c = Items.COPPER_INGOT, a = Items.AIR;
            craft(test, CLOUD_BRACKET.get(), 2, 3, p,p,p, p,c,a, p,a,a);
            craft(test, CLOUD_BRACKET.get(), 2, 3, p,p,p, a,c,p, a,a,p);
            craft(test, MORTISE_BENCH.get(), 2, 3, p,p,p, s,c,s);
            craft(test, MOUNTAIN_SCREEN.get(), 3, 3, p,Items.PAPER,p, p,Items.INK_SAC,p, s,a,s);
        }
        Item oak = Items.OAK_PLANKS;
        craft(test, Blocks.OAK_FENCE_GATE, 1, 3, s,oak,s, s,oak,s);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void craftingAndStonecutting(GameTestHelper test) {
        var level = test.getLevel();
        var manager = level.getRecipeManager();
        Item c = Items.COPPER_INGOT, o = Items.OXIDIZED_CUT_COPPER;
        Item s = Items.STONE_BRICK_SLAB, b = Items.STONE_BRICKS;
        Item p = CARVED_PILLAR.get().asItem(), m = MEANDER_STONE_BRICKS.get().asItem();
        craft(test, COPPER_LANTERN.get(), 1, 3, c,c,c, c,Items.GLOWSTONE,c, c,c,c);
        craft(test, COPPER_BRICK.get(), 4, 2, o,o, o,o);
        craft(test, STONE_LANTERN.get(), 1, 3, s,b,s, b,Items.TORCH,b, s,b,s);
        craft(test, CARVED_PILLAR.get(), 3, 3, b,s,b, b,s,b, b,s,b);
        craft(test, STONE_PLINTH.get(), 6, 3, p,p,p);
        craft(test, MEANDER_STONE_BRICKS.get(), 4, 2, p,p, p,p);
        craft(test, MEANDER_STONE_BRICKS_SLAB.get(), 6, 3, m,m,m);
        craft(test, MEANDER_STONE_BRICKS_STAIRS.get(), 4, 3, m,Items.AIR,Items.AIR, m,m,Items.AIR, m,m,m);
        for (var block : List.of(CARVED_PILLAR, COPPER_BRICK, MEANDER_STONE_BRICKS_STAIRS, MEANDER_STONE_BRICKS_SLAB)) {
            var input = new SingleRecipeInput(new ItemStack(switch (block.getId().getPath()) {
                case "carved_pillar" -> Blocks.STONE_BRICKS;
                case "copper_brick" -> Blocks.OXIDIZED_CUT_COPPER;
                default -> MEANDER_STONE_BRICKS.get();
            }));
            var result = manager.getRecipesFor(RecipeType.STONECUTTING, input, level).stream()
                    .filter(r -> r.id().equals(block.getId().withSuffix("_from_stonecutting"))).findFirst().orElseThrow()
                    .value().assemble(input, level.registryAccess());
            test.assertTrue(result.is(block.get().asItem()) && result.getCount() == (block == MEANDER_STONE_BRICKS_SLAB ? 2 : 1),
                    "Wrong stonecutting output for " + block.getId());
        }
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void courtyardRecipes(GameTestHelper test) {
        Item a = Items.AIR, c = Items.COPPER_INGOT, b = Items.BAMBOO, s = Items.STONE_BRICKS;
        craft(test, COPPER_LEAF_CHIME.get(), 2, 3, a,Items.STRING,a, c,c,c, a,Items.RED_DYE,a);
        craft(test, BAMBOO_BLIND.get(), 2, 3, b,b,b, Items.STRING,a,Items.STRING, b,b,b);
        Item[] basin = {a,Items.LILY_PAD,Items.PINK_DYE, s,Items.WATER_BUCKET,s, s,s,s};
        craft(test, WATER_LILY_BASIN.get(), 1, 3, basin);
        var grid = CraftingInput.of(3, 3, Arrays.stream(basin).map(ItemStack::new).toList());
        var level = test.getLevel();
        var returns = level.getRecipeManager().getRemainingItemsFor(RecipeType.CRAFTING, grid, level);
        test.assertTrue(returns.get(4).is(Items.BUCKET) && returns.stream().mapToInt(ItemStack::getCount).sum() == 1,
                "Basin should return one empty bucket");
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void recipeBookUnlocks(GameTestHelper test) {
        // 1.21.1 的 FakePlayer 不处理进度。用带背包监听器的服务端测试玩家验证实际解锁。
        @SuppressWarnings("removal")
        ServerPlayer player = test.makeMockServerPlayerInLevel();
        for (Item item : List.of(Items.OAK_PLANKS, Items.COPPER_INGOT, Items.STONE_BRICKS, Items.OXIDIZED_CUT_COPPER,
                CARVED_PILLAR.get().asItem(), MEANDER_STONE_BRICKS.get().asItem(),
                Items.BAMBOO, Items.LILY_PAD, Items.PAPER, Items.CAMPFIRE, Items.PURPLE_CONCRETE,
                Items.WHITE_CONCRETE, Items.BROWN_GLAZED_TERRACOTTA, Items.WHITE_WOOL)) {
            player.getInventory().add(new ItemStack(item));
            player.inventoryMenu.broadcastChanges();
        }
        // 轮流放入同一格，避免 98 个方块塞满背包后跳过后续材料。
        for (var block : ALL) {
            player.getInventory().setItem(0, new ItemStack(block.get()));
            player.inventoryMenu.broadcastChanges();
        }
        List<ResourceLocation> recipes = test.getLevel().getRecipeManager().getRecipeIds()
                .filter(id -> id.getNamespace().equals(RileysDecor.ID)).toList();
        test.assertTrue(recipes.size() == 190, "Expected 190 decor recipes, found " + recipes.size());
        var missing = recipes.stream().filter(id -> !player.getRecipeBook().contains(id)).toList();
        test.assertTrue(missing.isEmpty(), "Recipes did not unlock on ingredient pickup: " + missing);
        test.succeed();
    }

    @GameTest(template = "empty")
    public static void itemTagsAndFire(GameTestHelper test) {
        test.assertTrue(new ItemStack(LATTICE_DOOR.get()).is(ItemTags.WOODEN_DOORS), "Missing wooden door item tag");
        test.assertTrue(new ItemStack(WOODEN_RAILING.get()).is(ItemTags.WOODEN_FENCES), "Missing wooden fence item tag");
        test.assertTrue(new ItemStack(MEANDER_STONE_BRICKS_STAIRS.get()).is(ItemTags.STAIRS), "Missing stairs item tag");
        for (Block slab : List.of(STONE_PLINTH.get(), MEANDER_STONE_BRICKS_SLAB.get())) {
            test.assertTrue(new ItemStack(slab).is(ItemTags.SLABS), "Missing slab item tag for " + slab);
        }
        for (Block wood : List.of(LATTICE_WINDOW.get(), LATTICE_DOOR.get(), WOODEN_RAILING.get(), WOODEN_CRATE.get(),
                CLOUD_BRACKET.get(), BAMBOO_BLIND.get(), MORTISE_BENCH.get(), MOUNTAIN_SCREEN.get())) {
            var state = wood.defaultBlockState();
            var pos = test.absolutePos(POS);
            test.assertTrue(state.ignitedByLava(test.getLevel(), pos, Direction.UP)
                    && state.getFlammability(test.getLevel(), pos, Direction.UP) == 20
                    && state.getFireSpreadSpeed(test.getLevel(), pos, Direction.UP) == 5, "Wrong fire properties for " + wood);
        }
        test.succeed();
    }
}
