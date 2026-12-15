package com.northstarbeyond.log;

import com.northstarbeyond.NorthstarBeyond;

import java.util.List;

/** Recoverable log entries. Text lives in the lang file under transmission.northstar_beyond.&lt;id&gt;.title / .body */
public final class Transmissions {
    /** Survey Logs found in structure chests. Each carries one of these ids in its "Entry" tag. */
    public static final List<String> SURVEY_LOGS = List.of(
            "lander_log", "olympus_log", "stickney_log", "groove_log", "bunker_log", "occator_log", "ahuna_log");

    /** Data Cores decode into these, in order, one per core. */
    public static final List<String> DATA_CORES = List.of(
            "deimos_core_1", "deimos_core_2", "deimos_core_3", "deimos_core_4");

    /** Every id in display order. */
    public static final List<String> ALL = List.of(
            "lander_log", "olympus_log", "stickney_log", "groove_log",
            "deimos_core_1", "deimos_core_2", "deimos_core_3", "deimos_core_4",
            "bunker_log", "occator_log", "ahuna_log");

    public static boolean exists(String id) { return ALL.contains(id); }

    public static String titleKey(String id) { return "transmission." + NorthstarBeyond.MODID + "." + id + ".title"; }

    public static String bodyKey(String id) { return "transmission." + NorthstarBeyond.MODID + "." + id + ".body"; }

    private Transmissions() {}
}
