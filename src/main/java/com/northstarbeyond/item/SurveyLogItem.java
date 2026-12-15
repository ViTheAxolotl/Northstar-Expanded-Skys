package com.northstarbeyond.item;

import com.northstarbeyond.log.SpaceLog;
import com.northstarbeyond.log.Transmissions;
import com.northstarbeyond.registry.ModItems;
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

/** A recovered log. Right-click to copy it into the Space Log. The entry id is stored in the "Entry" tag. */
public class SurveyLogItem extends Item {
    public static final String TAG = "Entry";

    public SurveyLogItem(Properties props) { super(props); }

    public static ItemStack withEntry(String entry) {
        ItemStack stack = new ItemStack(ModItems.SURVEY_LOG.get());
        stack.getOrCreateTag().putString(TAG, entry);
        return stack;
    }

    static String entry(ItemStack stack) {
        return stack.hasTag() ? stack.getTag().getString(TAG) : "";
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        String entry = entry(stack);
        if (!Transmissions.exists(entry)) {
            if (!level.isClientSide) player.displayClientMessage(Component.translatable("message.northstar_beyond.log_corrupted").withStyle(ChatFormatting.RED), true);
            return InteractionResultHolder.fail(stack);
        }
        if (!level.isClientSide && player instanceof ServerPlayer sp) {
            // Reading a log opens it in the Space Log. The first read also copies it in; the item is kept.
            boolean isNew = SpaceLog.addTransmission(sp, entry);
            level.playSound(null, sp.blockPosition(), SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1.0f, 0.8f);
            SpaceLog.sync(sp, "", isNew ? entry : "", entry);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        String entry = entry(stack);
        if (Transmissions.exists(entry)) {
            tooltip.add(Component.translatable(Transmissions.titleKey(entry)).withStyle(ChatFormatting.AQUA));
        }
        tooltip.add(Component.translatable("item.northstar_beyond.survey_log.tooltip").withStyle(ChatFormatting.GRAY));
    }
}
