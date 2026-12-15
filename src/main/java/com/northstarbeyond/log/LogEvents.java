package com.northstarbeyond.log;

import com.northstarbeyond.planet.Planets;
import com.northstarbeyond.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** Records landings in the Space Log and keeps the client copy in sync. */
public class LogEvents {

    @SubscribeEvent
    public void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        if (SpaceLog.takeFirstBook(player)) {
            ItemStack book = new ItemStack(ModItems.SPACE_LOG.get());
            if (!player.getInventory().add(book)) player.drop(book, false);
        }
        land(player);
    }

    @SubscribeEvent
    public void onChangeDimension(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) land(player);
    }

    @SubscribeEvent
    public void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) land(player);
    }

    @SubscribeEvent
    public void onClone(PlayerEvent.Clone event) {
        SpaceLog.copy(event.getOriginal(), event.getEntity());
    }

    /** Marks the player's current world as visited and syncs. */
    public static void land(ServerPlayer player) {
        Planets.Planet planet = Planets.byDimension(player.level().dimension().location());
        if (planet == null) {
            SpaceLog.sync(player, "", "");
            return;
        }
        boolean isNew = SpaceLog.visit(player, planet.id());
        if (isNew) {
            player.sendSystemMessage(Component.translatable("message.northstar_beyond.new_entry",
                    Component.translatable(planet.nameKey()).withStyle(ChatFormatting.AQUA)).withStyle(ChatFormatting.GRAY));
            player.level().playSound(null, player.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.0f, 1.0f);
        }
        SpaceLog.sync(player, isNew ? planet.id() : "", "");
    }
}
