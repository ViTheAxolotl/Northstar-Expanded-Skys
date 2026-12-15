package com.northstarbeyond.item;

import com.mojang.datafixers.util.Pair;
import com.northstarbeyond.NorthstarBeyond;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.Optional;

/**
 * Deimos reward. Right-click to get the name, distance and direction of the nearest structure
 * (this mod's and Northstar's bases) in the current world.
 */
public class SignalScannerItem extends Item {
    public static final TagKey<Structure> SCANNABLE = TagKey.create(Registries.STRUCTURE, NorthstarBeyond.id("scannable"));
    private static final int SEARCH_CHUNKS = 48;
    private static final String[] DIRS = {"north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"};

    public SignalScannerItem(Properties props) { super(props); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && player instanceof ServerPlayer sp) {
            ServerLevel sl = sp.serverLevel();
            Optional<HolderSet.Named<Structure>> targets = sl.registryAccess().registryOrThrow(Registries.STRUCTURE).getTag(SCANNABLE);
            Pair<BlockPos, Holder<Structure>> found = targets
                    .map(set -> sl.getChunkSource().getGenerator().findNearestMapStructure(sl, set, sp.blockPosition(), SEARCH_CHUNKS, false))
                    .orElse(null);
            if (found == null) {
                sp.displayClientMessage(Component.translatable("message.northstar_beyond.scanner.none").withStyle(ChatFormatting.GRAY), true);
                level.playSound(null, sp.blockPosition(), SoundEvents.NOTE_BLOCK_BASS.value(), SoundSource.PLAYERS, 0.6f, 0.6f);
            } else {
                BlockPos pos = found.getFirst();
                double dx = pos.getX() + 0.5 - sp.getX();
                double dz = pos.getZ() + 0.5 - sp.getZ();
                int dist = (int) Math.round(Math.sqrt(dx * dx + dz * dz));
                int dir = Math.floorMod((int) Math.round(Math.atan2(dx, -dz) / (Math.PI / 4)), 8);
                ResourceLocation id = found.getSecond().unwrapKey().map(k -> k.location()).orElse(NorthstarBeyond.id("unknown"));
                Component name = Component.translatable("structure." + id.getNamespace() + "." + id.getPath()).withStyle(ChatFormatting.AQUA);
                Component direction = Component.translatable("direction.northstar_beyond." + DIRS[dir]);
                sp.displayClientMessage(Component.translatable("message.northstar_beyond.scanner.found", name, dist, direction), true);
                level.playSound(null, sp.blockPosition(), SoundEvents.NOTE_BLOCK_CHIME.value(), SoundSource.PLAYERS, 0.7f, dist < 64 ? 2.0f : 1.2f);
            }
            sp.getCooldowns().addCooldown(this, 40);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.northstar_beyond.signal_scanner.tooltip").withStyle(ChatFormatting.GRAY));
    }
}
