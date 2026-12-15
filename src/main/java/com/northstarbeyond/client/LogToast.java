package com.northstarbeyond.client;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.toasts.Toast;
import net.minecraft.client.gui.components.toasts.ToastComponent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

/** "Space Log updated" popup in the top-right corner. */
public class LogToast implements Toast {
    private final Component title;
    private final Component subtitle;
    private final ResourceLocation icon;

    public LogToast(Component title, Component subtitle, ResourceLocation icon) {
        this.title = title;
        this.subtitle = subtitle;
        this.icon = icon;
    }

    @Override
    public Visibility render(GuiGraphics g, ToastComponent toasts, long time) {
        g.blit(TEXTURE, 0, 0, 0, 0, width(), height());
        g.blit(icon, 8, 8, 0, 0, 16, 16, 16, 16);
        g.drawString(toasts.getMinecraft().font, title, 30, 7, 0xFF7FD3FF, false);
        g.drawString(toasts.getMinecraft().font, subtitle, 30, 18, 0xFFFFFFFF, false);
        return time >= 6000L ? Visibility.HIDE : Visibility.SHOW;
    }
}
