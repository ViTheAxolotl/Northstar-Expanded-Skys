package com.northstarbeyond.client;

import com.northstarbeyond.NorthstarBeyond;
import com.northstarbeyond.log.Transmissions;
import com.northstarbeyond.network.SyncLogPacket;
import com.northstarbeyond.planet.Planets;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

/** Client-only entry points. Only reached through DistExecutor so servers never load this class. */
public final class ClientHooks {

    public static void openSpaceLog() {
        Minecraft.getInstance().setScreen(new SpaceLogScreen());
    }

    public static void applySync(SyncLogPacket msg) {
        ClientLog.visited.clear();
        ClientLog.visited.addAll(msg.visited);
        ClientLog.transmissions.clear();
        ClientLog.transmissions.addAll(msg.transmissions);
        ClientLog.last = msg.last;

        Minecraft mc = Minecraft.getInstance();
        if (!msg.newPlanet.isEmpty()) {
            Planets.Planet p = Planets.get(msg.newPlanet);
            if (p != null) {
                ClientLog.unread.add("p:" + p.id());
                mc.getToasts().addToast(new LogToast(Component.translatable("toast.northstar_beyond.planet"), Component.translatable(p.nameKey()), p.icon()));
            }
        }
        if (!msg.newTransmission.isEmpty() && Transmissions.exists(msg.newTransmission)) {
            ClientLog.unread.add("t:" + msg.newTransmission);
            mc.getToasts().addToast(new LogToast(Component.translatable("toast.northstar_beyond.transmission"),
                    Component.translatable(Transmissions.titleKey(msg.newTransmission)), NorthstarBeyond.id("textures/gui/icons/transmission.png")));
        }
        if (!msg.focus.isEmpty() && Transmissions.exists(msg.focus)) {
            mc.setScreen(new SpaceLogScreen(msg.focus));
        } else if (mc.screen instanceof SpaceLogScreen screen) {
            screen.refresh();
        }
    }

    private ClientHooks() {}
}
