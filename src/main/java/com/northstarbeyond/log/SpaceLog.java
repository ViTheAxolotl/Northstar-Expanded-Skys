package com.northstarbeyond.log;

import com.northstarbeyond.NorthstarBeyond;
import com.northstarbeyond.network.ModNetwork;
import com.northstarbeyond.network.SyncLogPacket;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.network.PacketDistributor;

import java.util.ArrayList;
import java.util.List;

/** Per-player Space Log state, kept in the player's persisted NBT so it survives death. */
public final class SpaceLog {
    private static final String ROOT = NorthstarBeyond.MODID;
    private static final String VISITED = "visited";
    private static final String TRANSMISSIONS = "transmissions";
    private static final String LAST = "last";
    private static final String GOT_BOOK = "got_book";

    static CompoundTag root(Player player) {
        CompoundTag data = player.getPersistentData();
        CompoundTag persisted = data.getCompound(Player.PERSISTED_NBT_TAG);
        CompoundTag mine = persisted.getCompound(ROOT);
        persisted.put(ROOT, mine);
        data.put(Player.PERSISTED_NBT_TAG, persisted);
        return mine;
    }

    public static List<String> visited(Player player) { return read(root(player), VISITED); }

    public static List<String> transmissions(Player player) { return read(root(player), TRANSMISSIONS); }

    public static String last(Player player) { return root(player).getString(LAST); }

    /** @return true if this planet was new for the player. */
    public static boolean visit(Player player, String planetId) {
        CompoundTag tag = root(player);
        tag.putString(LAST, planetId);
        return addUnique(tag, VISITED, planetId);
    }

    /** @return true if this transmission was new for the player. */
    public static boolean addTransmission(Player player, String id) {
        return addUnique(root(player), TRANSMISSIONS, id);
    }

    public static void reset(Player player) {
        CompoundTag tag = root(player);
        tag.remove(VISITED);
        tag.remove(TRANSMISSIONS);
        tag.remove(LAST);
    }

    public static boolean takeFirstBook(Player player) {
        CompoundTag tag = root(player);
        if (tag.getBoolean(GOT_BOOK)) return false;
        tag.putBoolean(GOT_BOOK, true);
        return true;
    }

    public static void copy(Player from, Player to) {
        CompoundTag src = root(from).copy();
        CompoundTag data = to.getPersistentData();
        CompoundTag persisted = data.getCompound(Player.PERSISTED_NBT_TAG);
        persisted.put(ROOT, src);
        data.put(Player.PERSISTED_NBT_TAG, persisted);
    }

    /** Sends the log to the client. {@code newPlanet} / {@code newTransmission} trigger a toast; pass "" for none. */
    public static void sync(ServerPlayer player, String newPlanet, String newTransmission) {
        sync(player, newPlanet, newTransmission, "");
    }

    /** Same as above, and opens the Space Log on transmission {@code focus} when it isn't "". */
    public static void sync(ServerPlayer player, String newPlanet, String newTransmission, String focus) {
        ModNetwork.CHANNEL.send(PacketDistributor.PLAYER.with(() -> player),
                new SyncLogPacket(visited(player), transmissions(player), last(player), newPlanet, newTransmission, focus));
    }

    private static List<String> read(CompoundTag tag, String key) {
        List<String> out = new ArrayList<>();
        ListTag list = tag.getList(key, Tag.TAG_STRING);
        for (int i = 0; i < list.size(); i++) out.add(list.getString(i));
        return out;
    }

    private static boolean addUnique(CompoundTag tag, String key, String value) {
        ListTag list = tag.getList(key, Tag.TAG_STRING);
        for (int i = 0; i < list.size(); i++) if (list.getString(i).equals(value)) return false;
        list.add(StringTag.valueOf(value));
        tag.put(key, list);
        return true;
    }

    private SpaceLog() {}
}
