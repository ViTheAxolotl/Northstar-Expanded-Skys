package com.northstarbeyond;

import com.northstarbeyond.command.NsbCommand;
import com.northstarbeyond.log.LogEvents;
import com.northstarbeyond.network.ModNetwork;
import com.northstarbeyond.registry.ModBlocks;
import com.northstarbeyond.registry.ModItems;
import com.northstarbeyond.registry.ModTabs;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLCommonSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(NorthstarBeyond.MODID)
public class NorthstarBeyond {
    public static final String MODID = "northstar_beyond";

    public NorthstarBeyond() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModBlocks.BLOCKS.register(modBus);
        ModItems.ITEMS.register(modBus);
        ModTabs.TABS.register(modBus);
        modBus.addListener(this::commonSetup);

        MinecraftForge.EVENT_BUS.register(new LogEvents());
        MinecraftForge.EVENT_BUS.addListener(NsbCommand::onRegisterCommands);
    }

    private void commonSetup(FMLCommonSetupEvent event) {
        event.enqueueWork(ModNetwork::register);
    }

    public static ResourceLocation id(String path) {
        return new ResourceLocation(MODID, path);
    }
}
