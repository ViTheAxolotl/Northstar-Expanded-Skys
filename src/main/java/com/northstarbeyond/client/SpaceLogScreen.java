package com.northstarbeyond.client;

import com.northstarbeyond.NorthstarBeyond;
import com.northstarbeyond.log.Transmissions;
import com.northstarbeyond.planet.Planets;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/**
 * The Space Log. Left page: a tab bar (Worlds / Transmissions), progress and a scrollable list.
 * Right page: the selected entry, scrollable. Mouse wheel scrolls whichever page is under the cursor;
 * arrow keys change the selection and Tab switches tabs.
 */
public class SpaceLogScreen extends Screen {
    private static final ResourceLocation BOOK = NorthstarBeyond.id("textures/gui/space_log.png");
    private static final ResourceLocation UNKNOWN = NorthstarBeyond.id("textures/gui/icons/unknown.png");
    private static final ResourceLocation TRANSMISSION = NorthstarBeyond.id("textures/gui/icons/transmission.png");
    private static final int W = 300, H = 190, TEX_W = 512, TEX_H = 256;
    private static final int INK = 0xFF1E2233, MUTE = 0xFF6A6F86, ACCENT = 0xFF2F5BD8, GOOD = 0xFF0B7A5C, SELECT = 0x332F5BD8, MARK = 0xFFD9472B;
    private static final int ROW_H = 13, ROWS = 10;
    private static final int LIST_TOP = 42;
    private static final int RIGHT_X = 160, RIGHT_W = 124, BODY_TOP = 48, BODY_BOTTOM = 176;

    private enum Tab { WORLDS, TRANSMISSIONS }

    /** One row on the left page. kind: 'p' visited planet, 'f' frontier planet, 't' transmission. */
    private record Row(char kind, String id) {
        String unreadKey() { return (kind == 't' ? "t:" : "p:") + id; }
    }

    /** One line on the right page. */
    private record Line(FormattedCharSequence text, int color, int gapAbove) {}

    private Tab tab = Tab.WORLDS;
    private final List<Row> rows = new ArrayList<>();
    private int selected = 0;
    private int listScroll = 0;
    private int bodyScroll = 0;
    private List<Line> body = List.of();
    private int x0, y0;

    /** Transmission to open on, or null to open on the current world. */
    private final String focus;

    public SpaceLogScreen() {
        this(null);
    }

    public SpaceLogScreen(String focusTransmission) {
        super(Component.translatable("item.northstar_beyond.space_log"));
        this.focus = focusTransmission;
    }

    @Override
    protected void init() {
        x0 = (width - W) / 2;
        y0 = (height - H) / 2;
        if (focus != null) {
            tab = Tab.TRANSMISSIONS;
            refresh();
            for (int i = 0; i < rows.size(); i++) if (rows.get(i).id().equals(focus)) { select(i, false); break; }
        } else {
            refresh();
            selectLast();
        }
    }

    /** Rebuilds rows from ClientLog, keeping the selection where possible. */
    public void refresh() {
        Row keep = selected < rows.size() ? rows.get(selected) : null;
        rows.clear();
        if (tab == Tab.WORLDS) {
            for (Planets.Planet p : Planets.all()) {
                if (ClientLog.visited.contains(p.id())) rows.add(new Row('p', p.id()));
                else if (isFrontier(p)) rows.add(new Row('f', p.id()));
            }
        } else {
            for (String id : Transmissions.ALL) if (ClientLog.transmissions.contains(id)) rows.add(new Row('t', id));
        }
        int idx = keep == null ? -1 : rows.indexOf(keep);
        select(idx >= 0 ? idx : Mth.clamp(selected, 0, Math.max(0, rows.size() - 1)), false);
    }

    /** A planet is on the frontier when you've visited the world that points to it. */
    private static boolean isFrontier(Planets.Planet p) {
        for (Planets.Planet other : Planets.all())
            if (p.id().equals(other.next()) && ClientLog.visited.contains(other.id())) return true;
        return ClientLog.visited.isEmpty() && p.id().equals("earth");
    }

    private void selectLast() {
        if (tab != Tab.WORLDS) return;
        for (int i = 0; i < rows.size(); i++) if (rows.get(i).id().equals(ClientLog.last)) { select(i, false); return; }
    }

    private void select(int i, boolean sound) {
        if (rows.isEmpty()) { selected = 0; buildBody(); return; }
        i = Mth.clamp(i, 0, rows.size() - 1);
        if (sound && i != selected) Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1.0f));
        selected = i;
        ClientLog.unread.remove(rows.get(i).unreadKey());
        if (selected < listScroll) listScroll = selected;
        if (selected >= listScroll + ROWS) listScroll = selected - ROWS + 1;
        bodyScroll = 0;
        buildBody();
    }

    private void switchTab(Tab t) {
        if (t == tab) return;
        tab = t;
        selected = 0;
        listScroll = 0;
        refresh();
        if (t == Tab.WORLDS) selectLast();
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1.2f));
    }

    // ---------- right page content ----------

    private void buildBody() {
        List<Line> out = new ArrayList<>();
        if (rows.isEmpty()) {
            wrap(out, Component.translatable(tab == Tab.WORLDS ? "gui.northstar_beyond.no_worlds" : "gui.northstar_beyond.no_transmissions"), MUTE, 0);
            body = out;
            return;
        }
        Row row = rows.get(selected);
        if (row.kind() == 't') {
            wrap(out, Component.translatable(Transmissions.bodyKey(row.id())), INK, 0);
        } else {
            Planets.Planet p = Planets.get(row.id());
            if (row.kind() == 'p') {
                wrap(out, Component.translatable("gui.northstar_beyond.stats", p.gravity(), p.temp()), MUTE, 0);
                wrap(out, Component.translatable(p.blurbKey()), INK, 5);
                Planets.Planet next = Planets.get(p.next());
                if (next != null) {
                    wrap(out, Component.translatable("gui.northstar_beyond.next", Component.translatable(next.nameKey())).withStyle(ChatFormatting.BOLD), GOOD, 7);
                    wrap(out, Component.translatable(p.hintKey()), INK, 2);
                    if (!next.built()) wrap(out, Component.translatable("gui.northstar_beyond.future"), MUTE, 4);
                } else {
                    wrap(out, Component.translatable(p.hintKey()), GOOD, 7);
                }
            } else {
                wrap(out, Component.translatable("gui.northstar_beyond.uncharted"), MUTE, 0);
                for (Planets.Planet from : Planets.all()) {
                    if (p.id().equals(from.next()) && ClientLog.visited.contains(from.id())) {
                        wrap(out, Component.translatable("gui.northstar_beyond.how").withStyle(ChatFormatting.BOLD), GOOD, 6);
                        wrap(out, Component.translatable(from.hintKey()), INK, 2);
                        break;
                    }
                }
                if (p.id().equals("earth") && ClientLog.visited.isEmpty()) wrap(out, Component.translatable("gui.northstar_beyond.start"), INK, 6);
                if (!p.built()) wrap(out, Component.translatable("gui.northstar_beyond.future"), MUTE, 6);
            }
        }
        body = out;
    }

    private void wrap(List<Line> out, Component text, int color, int gap) {
        List<FormattedCharSequence> lines = font.split(text, RIGHT_W);
        for (int i = 0; i < lines.size(); i++) out.add(new Line(lines.get(i), color, i == 0 ? gap : 0));
    }

    private int bodyHeight() {
        int h = 0;
        for (Line l : body) h += l.gapAbove() + 10;
        return h;
    }

    // ---------- rendering ----------

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        renderBackground(g);
        g.blit(BOOK, x0, y0, 0, 0, W, H, TEX_W, TEX_H);
        renderLeft(g, mx, my);
        renderRight(g);
        super.render(g, mx, my, pt);
    }

    private void renderLeft(GuiGraphics g, int mx, int my) {
        int lx = x0 + 18;
        Component worlds = Component.translatable("gui.northstar_beyond.tab.worlds");
        Component trans = Component.translatable("gui.northstar_beyond.tab.transmissions");
        int tw = font.width(worlds);
        drawTab(g, worlds, lx, tab == Tab.WORLDS, hasUnread('p'));
        drawTab(g, trans, lx + tw + 14, tab == Tab.TRANSMISSIONS, hasUnread('t'));

        Component progress = tab == Tab.WORLDS
                ? Component.translatable("gui.northstar_beyond.progress", ClientLog.visited.size(), Planets.count())
                : Component.translatable("gui.northstar_beyond.progress_t", ClientLog.transmissions.size(), Transmissions.ALL.size());
        g.drawString(font, progress, lx, y0 + 28, MUTE, false);

        for (int i = 0; i < ROWS && listScroll + i < rows.size(); i++) {
            int idx = listScroll + i;
            Row row = rows.get(idx);
            int ry = y0 + LIST_TOP + i * ROW_H;
            boolean hover = mx >= lx - 2 && mx < lx + 124 && my >= ry - 2 && my < ry + ROW_H - 2;
            if (idx == selected) g.fill(lx - 3, ry - 2, lx + 125, ry + ROW_H - 2, SELECT);
            else if (hover) g.fill(lx - 3, ry - 2, lx + 125, ry + ROW_H - 2, 0x182F5BD8);

            ResourceLocation icon;
            Component name;
            int color = INK;
            if (row.kind() == 't') {
                icon = TRANSMISSION;
                name = Component.translatable(Transmissions.titleKey(row.id()));
            } else {
                Planets.Planet p = Planets.get(row.id());
                icon = row.kind() == 'p' ? p.icon() : UNKNOWN;
                name = Component.translatable(p.nameKey());
                if (row.kind() == 'f') { color = MUTE; name = Component.translatable("gui.northstar_beyond.frontier", name); }
            }
            g.blit(icon, lx, ry, 10, 10, 0, 0, 16, 16, 16, 16);
            String text = font.plainSubstrByWidth(name.getString(), 104);
            g.drawString(font, text, lx + 14, ry + 1, color, false);
            if (ClientLog.unread.contains(row.unreadKey())) g.fill(lx + 119, ry + 3, lx + 123, ry + 7, MARK);
        }
        if (listScroll > 0) g.drawString(font, "▲", x0 + 136, y0 + LIST_TOP - 10, MUTE, false);
        if (listScroll + ROWS < rows.size()) g.drawString(font, "▼", x0 + 136, y0 + LIST_TOP + ROWS * ROW_H - 4, MUTE, false);
    }

    private void drawTab(GuiGraphics g, Component label, int x, boolean active, boolean unread) {
        int y = y0 + 14;
        g.drawString(font, active ? label.copy().withStyle(ChatFormatting.BOLD) : label, x, y, active ? ACCENT : MUTE, false);
        if (active) g.fill(x, y + 10, x + font.width(label.copy().withStyle(ChatFormatting.BOLD)), y + 11, ACCENT);
        if (unread && !active) g.fill(x + font.width(label) + 2, y, x + font.width(label) + 5, y + 3, MARK);
    }

    private boolean hasUnread(char kind) {
        String prefix = kind == 't' ? "t:" : "p:";
        for (String s : ClientLog.unread) if (s.startsWith(prefix)) return true;
        return false;
    }

    private void renderRight(GuiGraphics g) {
        int rx = x0 + RIGHT_X;
        if (!rows.isEmpty()) {
            Row row = rows.get(selected);
            if (row.kind() == 't') {
                g.blit(TRANSMISSION, rx, y0 + 14, 0, 0, 16, 16, 16, 16);
                drawTitle(g, Component.translatable(Transmissions.titleKey(row.id())), Component.translatable("gui.northstar_beyond.recovered"), rx);
            } else {
                Planets.Planet p = Planets.get(row.id());
                g.blit(row.kind() == 'p' ? p.icon() : UNKNOWN, rx, y0 + 14, 0, 0, 16, 16, 16, 16);
                drawTitle(g, Component.translatable(p.nameKey()),
                        Component.translatable("gui.northstar_beyond.subtitle", Component.translatable(p.systemKey()), p.tier()), rx);
            }
        }
        g.fill(rx, y0 + BODY_TOP - 5, rx + RIGHT_W, y0 + BODY_TOP - 4, 0x401E2233);

        int max = Math.max(0, bodyHeight() - (BODY_BOTTOM - BODY_TOP));
        bodyScroll = Mth.clamp(bodyScroll, 0, max);
        g.enableScissor(rx, y0 + BODY_TOP, rx + RIGHT_W + 4, y0 + BODY_BOTTOM);
        int y = y0 + BODY_TOP - bodyScroll;
        for (Line l : body) {
            y += l.gapAbove();
            g.drawString(font, l.text(), rx, y, l.color(), false);
            y += 10;
        }
        g.disableScissor();
        if (bodyScroll > 0) g.drawString(font, "▲", x0 + 280, y0 + BODY_TOP - 3, MUTE, false);
        if (bodyScroll < max) g.drawString(font, "▼", x0 + 280, y0 + BODY_BOTTOM - 2, MUTE, false);
    }

    private void drawTitle(GuiGraphics g, Component title, Component sub, int rx) {
        String t = font.plainSubstrByWidth(title.getString(), RIGHT_W - 20);
        g.drawString(font, Component.literal(t).withStyle(ChatFormatting.BOLD), rx + 20, y0 + 14, INK, false);
        g.drawString(font, font.plainSubstrByWidth(sub.getString(), RIGHT_W - 20), rx + 20, y0 + 25, MUTE, false);
    }

    // ---------- input ----------

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        int lx = x0 + 18;
        int tabY = y0 + 14;
        if (my >= tabY - 2 && my < tabY + 12) {
            int tw = font.width(Component.translatable("gui.northstar_beyond.tab.worlds"));
            int t2 = font.width(Component.translatable("gui.northstar_beyond.tab.transmissions"));
            if (mx >= lx && mx < lx + tw + 4) { switchTab(Tab.WORLDS); return true; }
            if (mx >= lx + tw + 14 && mx < lx + tw + 18 + t2) { switchTab(Tab.TRANSMISSIONS); return true; }
        }
        if (mx >= lx - 3 && mx < lx + 125 && my >= y0 + LIST_TOP - 2) {
            int i = (int) ((my - (y0 + LIST_TOP - 2)) / ROW_H);
            if (i >= 0 && i < ROWS && listScroll + i < rows.size()) { select(listScroll + i, true); return true; }
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (mx < x0 + 150) {
            listScroll = Mth.clamp(listScroll - (int) Math.signum(delta), 0, Math.max(0, rows.size() - ROWS));
        } else {
            bodyScroll -= (int) (Math.signum(delta) * 20);
        }
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_DOWN || key == GLFW.GLFW_KEY_S) { select(selected + 1, true); return true; }
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_W) { select(selected - 1, true); return true; }
        if (key == GLFW.GLFW_KEY_TAB || key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT) {
            switchTab(tab == Tab.WORLDS ? Tab.TRANSMISSIONS : Tab.WORLDS);
            return true;
        }
        if (key == GLFW.GLFW_KEY_PAGE_DOWN) { bodyScroll += 60; return true; }
        if (key == GLFW.GLFW_KEY_PAGE_UP) { bodyScroll -= 60; return true; }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
