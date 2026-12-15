package com.northstarbeyond.item;

import com.northstarbeyond.log.SpaceLog;
import com.northstarbeyond.log.Transmissions;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * Deimos Data Core. Decoding one gives experience and the next undecoded Deimos transmission.
 * (Feeding Northstar's research science directly needs Northstar's API and is planned for later.)
 */
public class DataCoreItem extends Item {
    private static final int XP = 60;

    public DataCoreItem(Properties props) { super(props); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!level.isClientSide && player instanceof ServerPlayer sp) {
            String decoded = "";
            List<String> have = SpaceLog.transmissions(sp);
            for (String id : Transmissions.DATA_CORES) {
                if (!have.contains(id)) { decoded = id; break; }
            }
            if (!decoded.isEmpty()) SpaceLog.addTransmission(sp, decoded);
            sp.giveExperiencePoints(XP);
            level.playSound(null, sp.blockPosition(), SoundEvents.BEACON_ACTIVATE, SoundSource.PLAYERS, 0.6f, 1.6f);
            sp.displayClientMessage(Component.translatable(decoded.isEmpty()
                    ? "message.northstar_beyond.core_empty" : "message.northstar_beyond.core_decoded").withStyle(ChatFormatting.AQUA), true);
            if (!sp.getAbilities().instabuild) stack.shrink(1);
            SpaceLog.sync(sp, "", decoded, decoded);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.northstar_beyond.data_core.tooltip").withStyle(ChatFormatting.GRAY));
    }
}
