package com.northstarbeyond.command;

import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import com.northstarbeyond.log.LogEvents;
import com.northstarbeyond.log.SpaceLog;
import com.northstarbeyond.log.Transmissions;
import com.northstarbeyond.planet.Planets;
import com.northstarbeyond.registry.ModItems;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.event.RegisterCommandsEvent;

import java.util.stream.Stream;

/**
 * /nsb tp &lt;planet&gt; [player]      teleport to a world's surface (or the orbit for gas giants)
 * /nsb log unlock &lt;planet|all&gt; [player]
 * /nsb log transmissions [player]  grant every transmission
 * /nsb log reset [player]
 * /nsb book [player]               give a Space Log
 */
public final class NsbCommand {

    private static final SuggestionProvider<CommandSourceStack> BUILT_PLANETS = (ctx, b) ->
            SharedSuggestionProvider.suggest(Planets.all().stream().filter(Planets.Planet::built).map(Planets.Planet::id), b);

    private static final SuggestionProvider<CommandSourceStack> ALL_PLANETS = (ctx, b) ->
            SharedSuggestionProvider.suggest(Stream.concat(Stream.of("all"), Planets.all().stream().map(Planets.Planet::id)), b);

    public static void onRegisterCommands(RegisterCommandsEvent event) {
        register(event.getDispatcher());
    }

    private static void register(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("nsb").requires(s -> s.hasPermission(2))
                .then(Commands.literal("tp")
                        .then(Commands.argument("planet", StringArgumentType.word()).suggests(BUILT_PLANETS)
                                .executes(c -> teleport(c, c.getSource().getPlayerOrException()))
                                .then(Commands.argument("target", EntityArgument.player())
                                        .executes(c -> teleport(c, EntityArgument.getPlayer(c, "target"))))))
                .then(Commands.literal("log")
                        .then(Commands.literal("unlock")
                                .then(Commands.argument("planet", StringArgumentType.word()).suggests(ALL_PLANETS)
                                        .executes(c -> unlock(c, c.getSource().getPlayerOrException()))
                                        .then(Commands.argument("target", EntityArgument.player())
                                                .executes(c -> unlock(c, EntityArgument.getPlayer(c, "target"))))))
                        .then(Commands.literal("transmissions")
                                .executes(c -> transmissions(c, c.getSource().getPlayerOrException()))
                                .then(Commands.argument("target", EntityArgument.player())
                                        .executes(c -> transmissions(c, EntityArgument.getPlayer(c, "target")))))
                        .then(Commands.literal("reset")
                                .executes(c -> reset(c, c.getSource().getPlayerOrException()))
                                .then(Commands.argument("target", EntityArgument.player())
                                        .executes(c -> reset(c, EntityArgument.getPlayer(c, "target"))))))
                .then(Commands.literal("book")
                        .executes(c -> book(c, c.getSource().getPlayerOrException()))
                        .then(Commands.argument("target", EntityArgument.player())
                                .executes(c -> book(c, EntityArgument.getPlayer(c, "target"))))));
    }

    private static int teleport(CommandContext<CommandSourceStack> c, ServerPlayer player) throws CommandSyntaxException {
        String id = StringArgumentType.getString(c, "planet");
        Planets.Planet planet = Planets.get(id);
        if (planet == null) {
            c.getSource().sendFailure(Component.translatable("command.northstar_beyond.unknown", id));
            return 0;
        }
        ResourceKey<Level> key = ResourceKey.create(Registries.DIMENSION, planet.surface());
        ServerLevel level = c.getSource().getServer().getLevel(key);
        if (level == null || !planet.built()) {
            c.getSource().sendFailure(Component.translatable("command.northstar_beyond.not_built", Component.translatable(planet.nameKey())));
            return 0;
        }

        BlockPos target = level.dimension() == Level.OVERWORLD ? level.getSharedSpawnPos() : BlockPos.ZERO;
        int x = target.getX(), z = target.getZ();
        level.getChunk(x >> 4, z >> 4); // make sure terrain exists before reading the height
        int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        if (y <= level.getMinBuildHeight() + 1) {
            // Void world (orbit): build a small glass landing pad.
            y = 100;
            for (int dx = -2; dx <= 2; dx++)
                for (int dz = -2; dz <= 2; dz++)
                    level.setBlockAndUpdate(new BlockPos(x + dx, y - 1, z + dz), Blocks.GLASS.defaultBlockState());
        }
        boolean sameWorld = player.level() == level;
        player.teleportTo(level, x + 0.5, y + 0.1, z + 0.5, player.getYRot(), player.getXRot());
        if (sameWorld) LogEvents.land(player); // same-dimension teleports don't fire the change event
        c.getSource().sendSuccess(() -> Component.translatable("command.northstar_beyond.tp", player.getDisplayName(), Component.translatable(planet.nameKey())), true);
        return 1;
    }

    private static int unlock(CommandContext<CommandSourceStack> c, ServerPlayer player) {
        String id = StringArgumentType.getString(c, "planet");
        if (id.equals("all")) {
            for (Planets.Planet p : Planets.all()) SpaceLog.visit(player, p.id());
        } else if (Planets.get(id) != null) {
            SpaceLog.visit(player, id);
        } else {
            c.getSource().sendFailure(Component.translatable("command.northstar_beyond.unknown", id));
            return 0;
        }
        SpaceLog.sync(player, id.equals("all") ? "" : id, "");
        c.getSource().sendSuccess(() -> Component.translatable("command.northstar_beyond.unlocked", id, player.getDisplayName()), true);
        return 1;
    }

    private static int transmissions(CommandContext<CommandSourceStack> c, ServerPlayer player) {
        for (String id : Transmissions.ALL) SpaceLog.addTransmission(player, id);
        SpaceLog.sync(player, "", "");
        c.getSource().sendSuccess(() -> Component.translatable("command.northstar_beyond.transmissions", player.getDisplayName()), true);
        return 1;
    }

    private static int reset(CommandContext<CommandSourceStack> c, ServerPlayer player) {
        SpaceLog.reset(player);
        LogEvents.land(player);
        c.getSource().sendSuccess(() -> Component.translatable("command.northstar_beyond.reset", player.getDisplayName()), true);
        return 1;
    }

    private static int book(CommandContext<CommandSourceStack> c, ServerPlayer player) {
        ItemStack stack = new ItemStack(ModItems.SPACE_LOG.get());
        if (!player.getInventory().add(stack)) player.drop(stack, false);
        return 1;
    }

    private NsbCommand() {}
}
