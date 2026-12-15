package com.northstarbeyond.network;

import com.northstarbeyond.client.ClientHooks;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;

import java.util.List;
import java.util.function.Supplier;

public class SyncLogPacket {
    public final List<String> visited;
    public final List<String> transmissions;
    public final String last;
    public final String newPlanet;
    public final String newTransmission;
    /** Transmission to open the Space Log on, or "" to just update it. */
    public final String focus;

    public SyncLogPacket(List<String> visited, List<String> transmissions, String last, String newPlanet, String newTransmission, String focus) {
        this.visited = visited;
        this.transmissions = transmissions;
        this.last = last;
        this.newPlanet = newPlanet;
        this.newTransmission = newTransmission;
        this.focus = focus;
    }

    public SyncLogPacket(FriendlyByteBuf buf) {
        this.visited = buf.readList(FriendlyByteBuf::readUtf);
        this.transmissions = buf.readList(FriendlyByteBuf::readUtf);
        this.last = buf.readUtf();
        this.newPlanet = buf.readUtf();
        this.newTransmission = buf.readUtf();
        this.focus = buf.readUtf();
    }

    public void encode(FriendlyByteBuf buf) {
        buf.writeCollection(visited, FriendlyByteBuf::writeUtf);
        buf.writeCollection(transmissions, FriendlyByteBuf::writeUtf);
        buf.writeUtf(last);
        buf.writeUtf(newPlanet);
        buf.writeUtf(newTransmission);
        buf.writeUtf(focus);
    }

    public void handle(Supplier<NetworkEvent.Context> ctx) {
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> ClientHooks.applySync(this));
    }
}
