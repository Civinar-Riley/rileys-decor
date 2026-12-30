package io.github.civinarriley.rileysdecor.block;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;

import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/** 仅记录已加载且开启的晶核。生成线程只读索引，不查询世界或请求加载区块。 */
final class EverflameCoreIndex {
    private static final Map<ServerLevel, Map<Long, Set<BlockPos>>> LEVELS = new ConcurrentHashMap<>();

    private EverflameCoreIndex() {}

    static void set(ServerLevel level, BlockPos pos, boolean active) {
        long key = ChunkPos.asLong(pos);
        if (active) {
            LEVELS.computeIfAbsent(level, ignored -> new ConcurrentHashMap<>())
                    .computeIfAbsent(key, ignored -> ConcurrentHashMap.newKeySet()).add(pos.immutable());
        } else {
            var chunks = LEVELS.get(level);
            if (chunks == null) return;
            var positions = chunks.get(key);
            if (positions != null && positions.remove(pos) && positions.isEmpty()) chunks.remove(key);
            if (chunks.isEmpty()) LEVELS.remove(level);
        }
    }

    static boolean isBlocked(ServerLevel level, BlockPos spawn, int radius) {
        var chunks = LEVELS.get(level);
        if (chunks == null) return false;
        int minX = (spawn.getX() - radius) >> 4, maxX = (spawn.getX() + radius) >> 4;
        int minZ = (spawn.getZ() - radius) >> 4, maxZ = (spawn.getZ() + radius) >> 4;
        for (int x = minX; x <= maxX; x++) {
            for (int z = minZ; z <= maxZ; z++) {
                var positions = chunks.get(ChunkPos.asLong(x, z));
                if (positions == null) continue;
                for (BlockPos core : positions) {
                    if (core.distSqr(spawn) <= radius * radius) return true;
                }
            }
        }
        return false;
    }

    static void clear(ServerLevel level) {
        LEVELS.remove(level);
    }
}
