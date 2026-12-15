package com.northstarbeyond.registry;

import com.northstarbeyond.NorthstarBeyond;
import com.northstarbeyond.item.SurveyLogItem;
import com.northstarbeyond.log.Transmissions;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public final class ModTabs {
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, NorthstarBeyond.MODID);

    public static final RegistryObject<CreativeModeTab> MAIN = TABS.register("main", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.northstar_beyond"))
            .icon(() -> new ItemStack(ModItems.SPACE_LOG.get()))
            .displayItems((params, out) -> {
                ModItems.ITEMS.getEntries().forEach(item -> {
                    if (item.get() != ModItems.SURVEY_LOG.get()) out.accept(item.get());
                });
                for (String entry : Transmissions.SURVEY_LOGS) {
                    out.accept(SurveyLogItem.withEntry(entry));
                }
            })
            .build());

    private ModTabs() {}
}
