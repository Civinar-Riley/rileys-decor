package io.github.civinarriley.rileysdecor;

import net.neoforged.neoforge.common.ModConfigSpec;

// 长明晶核与流彩地砖的可调参数。Side: BOTH（服务端配置，NeoForge 自动同步给客户端）。
// 所有数值在运行时读取，保存后下一次光环检查/刷怪判定即生效，无需重启。
public final class DecorConfig {
    private static final ModConfigSpec.Builder BUILDER = new ModConfigSpec.Builder();
    public static final DecorConfig CORE = new DecorConfig(BUILDER);
    public static final ModConfigSpec.DoubleValue CHANGE_CHANCE = BUILDER
            .translation("rileys_decor.config.gameplay.prismatic_tile.change_chance")
            .comment("流彩地砖在一次随机刻中改变颜色的概率")
            .defineInRange("gameplay.prismatic_tile.change_chance", 0.5D, 0.0D, 1.0D);
    public static final ModConfigSpec SPEC = BUILDER.build();

    // 标题画面及世界创建期间尚未同步服务端配置。
    public static <T> T value(ModConfigSpec.ConfigValue<T> setting) {
        return SPEC.isLoaded() ? setting.get() : setting.getDefault();
    }

    private static final String KEY = "rileys_decor.config.gameplay.everflame_core.";

    public final ModConfigSpec.IntValue tickIntervalTicks;
    public final ModConfigSpec.IntValue healIntervalTicks;
    public final ModConfigSpec.IntValue satietyIntervalTicks;
    public final ModConfigSpec.IntValue suppressionIntervalTicks;
    public final ModConfigSpec.IntValue healRadius;
    public final ModConfigSpec.IntValue spawnBlockRadius;
    public final ModConfigSpec.IntValue suppressionRadius;
    public final ModConfigSpec.IntValue burnRadius;
    public final ModConfigSpec.IntValue burnSeconds;
    public final ModConfigSpec.IntValue regenerationSeconds;
    public final ModConfigSpec.IntValue regenerationAmplifier;
    public final ModConfigSpec.IntValue satietyAmount;
    public final ModConfigSpec.DoubleValue suppressionDamage;
    public final ModConfigSpec.BooleanValue healPassiveMobs;
    public final ModConfigSpec.BooleanValue blockSpawnerSpawns;
    public final ModConfigSpec.BooleanValue protectNamedMobs;

    private DecorConfig(ModConfigSpec.Builder builder) {
        builder.translation("rileys_decor.config.gameplay").push("gameplay");
        builder.translation("rileys_decor.config.gameplay.everflame_core")
                .comment("长明晶核：治疗、禁刷、落成灼烧与持续压制")
                .push("everflame_core");

        builder.translation(KEY + "tick_interval_ticks");
        tickIntervalTicks = builder.defineInRange("tick_interval_ticks", 20, 5, 200);
        builder.translation(KEY + "heal_interval_ticks");
        healIntervalTicks = builder.defineInRange("heal_interval_ticks", 40, 10, 1200);
        builder.translation(KEY + "satiety_interval_ticks");
        satietyIntervalTicks = builder.defineInRange("satiety_interval_ticks", 40, 10, 1200);
        builder.translation(KEY + "suppression_interval_ticks");
        suppressionIntervalTicks = builder.defineInRange("suppression_interval_ticks", 20, 5, 1200);

        builder.translation(KEY + "heal_radius");
        healRadius = builder.defineInRange("heal_radius", 16, 0, 64);
        builder.translation(KEY + "spawn_block_radius");
        spawnBlockRadius = builder.defineInRange("spawn_block_radius", 32, 0, 64);
        builder.translation(KEY + "suppression_radius");
        suppressionRadius = builder.defineInRange("suppression_radius", 16, 0, 64);
        builder.translation(KEY + "burn_radius");
        burnRadius = builder.defineInRange("burn_radius", 16, 0, 64);
        builder.translation(KEY + "burn_seconds");
        burnSeconds = builder.defineInRange("burn_seconds", 30, 0, 600);

        builder.translation(KEY + "regeneration_seconds");
        regenerationSeconds = builder.defineInRange("regeneration_seconds", 60, 0, 600);
        builder.translation(KEY + "regeneration_amplifier");
        regenerationAmplifier = builder.defineInRange("regeneration_amplifier", 0, 0, 10);
        builder.translation(KEY + "satiety_amount");
        satietyAmount = builder.defineInRange("satiety_amount", 1, 0, 20);
        builder.translation(KEY + "suppression_damage");
        suppressionDamage = builder.defineInRange("suppression_damage", 1.0D, 0.0D, 100.0D);

        builder.translation(KEY + "heal_passive_mobs");
        healPassiveMobs = builder.define("heal_passive_mobs", true);
        builder.translation(KEY + "block_spawner_spawns");
        blockSpawnerSpawns = builder.define("block_spawner_spawns", false);
        builder.translation(KEY + "protect_named_mobs");
        protectNamedMobs = builder.define("protect_named_mobs", true);

        builder.pop(2);
    }
}
