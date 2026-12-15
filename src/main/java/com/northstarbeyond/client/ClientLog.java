package com.northstarbeyond.client;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Client copy of the player's Space Log, filled by SyncLogPacket. */
public final class ClientLog {
    public static final List<String> visited = new ArrayList<>();
    public static final List<String> transmissions = new ArrayList<>();
    public static String last = "";
    /** Entries added since the player last looked at them (shows a marker in the book). */
    public static final Set<String> unread = new HashSet<>();

    private ClientLog() {}
}
