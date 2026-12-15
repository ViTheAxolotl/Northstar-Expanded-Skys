package com.northstarbeyond.network;

import com.northstarbeyond.NorthstarBeyond;
import net.minecraftforge.network.NetworkDirection;
import net.minecraftforge.network.NetworkRegistry;
import net.minecraftforge.network.simple.SimpleChannel;

public final class ModNetwork {
    private static final String VERSION = "1";
    public static final SimpleChannel CHANNEL = NetworkRegistry.newSimpleChannel(
            NorthstarBeyond.id("main"), () -> VERSION, VERSION::equals, VERSION::equals);

    public static void register() {
        CHANNEL.messageBuilder(SyncLogPacket.class, 0, NetworkDirection.PLAY_TO_CLIENT)
                .encoder(SyncLogPacket::encode)
                .decoder(SyncLogPacket::new)
                .consumerMainThread(SyncLogPacket::handle)
                .add();
    }

    private ModNetwork() {}
}
