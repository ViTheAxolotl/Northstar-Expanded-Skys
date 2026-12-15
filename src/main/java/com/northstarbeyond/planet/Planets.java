package com.northstarbeyond.planet;

import com.northstarbeyond.NorthstarBeyond;
import net.minecraft.resources.ResourceLocation;

import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Every body in the expansion, in route order. Text (name, blurb, hint) lives in the lang file
 * under planet.northstar_beyond.&lt;id&gt;.*; the hint on each planet explains how to reach {@code next}.
 */
public final class Planets {

    /** One body. {@code built} is true when its world exists in this version of the mod. */
    public record Planet(String id, String system, int tier, String gravity, String temp, String next, boolean built, List<ResourceLocation> dimensions) {
        public String nameKey() { return "planet." + NorthstarBeyond.MODID + "." + id + ".name"; }
        public String blurbKey() { return "planet." + NorthstarBeyond.MODID + "." + id + ".blurb"; }
        public String hintKey() { return "planet." + NorthstarBeyond.MODID + "." + id + ".hint"; }
        public String systemKey() { return "system." + NorthstarBeyond.MODID + "." + system; }
        public ResourceLocation icon() { return NorthstarBeyond.id("textures/gui/icons/" + id + ".png"); }
        public ResourceLocation surface() { return dimensions.get(0); }
    }

    private static final Map<String, Planet> BY_ID = new LinkedHashMap<>();
    private static final Map<ResourceLocation, Planet> BY_DIM = new HashMap<>();

    static {
        add("earth", "inner", 1, "9.81", "15", "the_moon", true, "minecraft:overworld", "northstar:earth_orbit");
        add("the_moon", "inner", 2, "1.62", "-183", "mars", true, "northstar:moon");
        add("mars", "mars", 5, "3.71", "-100", "phobos", true, "northstar:mars", "northstar:mars_orbit");
        add("phobos", "mars", 5, "0.006", "-40", "deimos", true, "northstar_beyond:phobos");
        add("deimos", "mars", 5, "0.003", "-40", "mercury", true, "northstar_beyond:deimos");
        add("mercury", "inner", 6, "3.70", "167", "venus", true, "northstar:mercury", "northstar:mercury_orbit");
        add("venus", "inner", 6, "8.87", "464", "ceres", true, "northstar:venus", "northstar:venus_orbit");
        add("ceres", "belt", 7, "0.28", "-105", "jupiter", true, "northstar_beyond:ceres");
        // Planned worlds: listed so the Space Log can point at them before they exist.
        future("jupiter", "jup", 8, "Station", "-110", "io");
        future("io", "jup", 8, "1.80", "-143", "europa");
        future("europa", "jup", 9, "1.31", "-160", "ganymede");
        future("ganymede", "jup", 9, "1.43", "-163", "callisto");
        future("callisto", "jup", 10, "1.24", "-139", "saturn");
        future("saturn", "sat", 11, "Station", "-140", "mimas");
        future("mimas", "sat", 11, "0.064", "-200", "enceladus");
        future("enceladus", "sat", 12, "0.113", "-198", "dione");
        future("dione", "sat", 12, "0.232", "-186", "rhea");
        future("rhea", "sat", 12, "0.264", "-174", "titan");
        future("titan", "sat", 13, "1.35", "-179", "hyperion");
        future("hyperion", "sat", 13, "0.02", "-180", "iapetus");
        future("iapetus", "sat", 13, "0.223", "-160", "phoebe");
        future("phoebe", "sat", 13, "0.04", "-198", "uranus");
        future("uranus", "ura", 14, "Station", "-195", "ariel");
        future("ariel", "ura", 14, "0.27", "-213", "umbriel");
        future("umbriel", "ura", 14, "0.2", "-198", "titania");
        future("titania", "ura", 15, "0.37", "-203", "oberon");
        future("oberon", "ura", 15, "0.35", "-198", "neptune");
        future("neptune", "nep", 16, "Station", "-200", "triton");
        future("triton", "nep", 16, "0.78", "-235", "proteus");
        future("proteus", "nep", 17, "0.07", "-222", "nereid");
        future("nereid", "nep", 17, "0.07", "-223", "pluto");
        future("pluto", "kui", 18, "0.62", "-229", "charon");
        future("charon", "kui", 18, "0.29", "-220", "eris");
        future("eris", "kui", 20, "0.82", "-231", "sol");
        future("sol", "sol", 20, "Station", "5500", "");
    }

    private static void add(String id, String system, int tier, String g, String temp, String next, boolean built, String... dims) {
        List<ResourceLocation> list = new ArrayList<>();
        for (String d : dims) list.add(new ResourceLocation(d));
        Planet p = new Planet(id, system, tier, g, temp, next, built, Collections.unmodifiableList(list));
        BY_ID.put(id, p);
        if (built) for (ResourceLocation d : list) BY_DIM.put(d, p);
    }

    private static void future(String id, String system, int tier, String g, String temp, String next) {
        add(id, system, tier, g, temp, next, false, "northstar_beyond:" + id);
    }

    public static List<Planet> all() { return List.copyOf(BY_ID.values()); }

    public static Planet get(String id) { return BY_ID.get(id); }

    public static Planet byDimension(ResourceLocation dim) { return BY_DIM.get(dim); }

    public static int count() { return BY_ID.size(); }

    private Planets() {}
}
