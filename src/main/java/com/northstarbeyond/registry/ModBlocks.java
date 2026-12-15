package com.northstarbeyond.registry;

import com.northstarbeyond.NorthstarBeyond;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DropExperienceBlock;
import net.minecraft.world.level.block.GlassBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.function.Supplier;

public final class ModBlocks {
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(ForgeRegistries.BLOCKS, NorthstarBeyond.MODID);

    // Phobos
    public static final RegistryObject<Block> PHOBOS_REGOLITH = reg("phobos_regolith", () -> soil(MapColor.COLOR_BROWN));
    public static final RegistryObject<Block> PHOBOS_STONE = reg("phobos_stone", () -> stone(MapColor.COLOR_BROWN, 1.5f));
    public static final RegistryObject<Block> PHOBOS_DEEP_STONE = reg("phobos_deep_stone", () -> stone(MapColor.TERRACOTTA_BROWN, 3.0f));
    public static final RegistryObject<Block> CARBONACEOUS_REGOLITH = reg("carbonaceous_regolith", () -> soil(MapColor.COLOR_BLACK));
    public static final RegistryObject<Block> PHOBOS_IRIDIUM_ORE = reg("phobos_iridium_ore", () -> ore(3.0f));
    public static final RegistryObject<Block> PHOBOS_DEEP_IRIDIUM_ORE = reg("phobos_deep_iridium_ore", () -> ore(4.5f));

    // Deimos
    public static final RegistryObject<Block> DEIMOS_REGOLITH = reg("deimos_regolith", () -> soil(MapColor.SAND));
    public static final RegistryObject<Block> DEIMOS_STONE = reg("deimos_stone", () -> stone(MapColor.SAND, 1.5f));
    public static final RegistryObject<Block> DEIMOS_DEEP_STONE = reg("deimos_deep_stone", () -> stone(MapColor.TERRACOTTA_LIGHT_GRAY, 3.0f));
    public static final RegistryObject<Block> DEIMOS_IRIDIUM_ORE = reg("deimos_iridium_ore", () -> ore(3.0f));
    public static final RegistryObject<Block> REGOLITH_GLASS = reg("regolith_glass", () -> new GlassBlock(BlockBehaviour.Properties.copy(Blocks.GLASS).mapColor(MapColor.SAND)));

    // Ceres
    public static final RegistryObject<Block> CERES_REGOLITH = reg("ceres_regolith", () -> soil(MapColor.COLOR_GRAY));
    public static final RegistryObject<Block> CERES_STONE = reg("ceres_stone", () -> stone(MapColor.STONE, 1.5f));
    public static final RegistryObject<Block> CERES_DEEP_STONE = reg("ceres_deep_stone", () -> stone(MapColor.DEEPSLATE, 3.0f));
    public static final RegistryObject<Block> CERES_SALT_CRUST = reg("ceres_salt_crust", () -> new Block(BlockBehaviour.Properties.of().mapColor(MapColor.SNOW).strength(0.8f).sound(SoundType.CALCITE)));
    public static final RegistryObject<Block> AMMONIA_ICE = reg("ammonia_ice", () -> new Block(BlockBehaviour.Properties.copy(Blocks.PACKED_ICE).mapColor(MapColor.ICE)));
    public static final RegistryObject<Block> CERES_PLATINUM_ORE = reg("ceres_platinum_ore", () -> ore(3.0f));
    public static final RegistryObject<Block> CERES_DEEP_PLATINUM_ORE = reg("ceres_deep_platinum_ore", () -> ore(4.5f));

    // Storage
    public static final RegistryObject<Block> IRIDIUM_BLOCK = reg("iridium_block", () -> metal(MapColor.COLOR_LIGHT_GRAY));
    public static final RegistryObject<Block> PLATINUM_BLOCK = reg("platinum_block", () -> metal(MapColor.QUARTZ));

    private static Block stone(MapColor color, float hardness) {
        return new Block(BlockBehaviour.Properties.of().mapColor(color).strength(hardness, 6.0f).sound(SoundType.STONE).requiresCorrectToolForDrops());
    }

    private static Block soil(MapColor color) {
        return new Block(BlockBehaviour.Properties.of().mapColor(color).strength(0.6f).sound(SoundType.SAND));
    }

    private static Block ore(float hardness) {
        return new DropExperienceBlock(BlockBehaviour.Properties.of().mapColor(MapColor.STONE).strength(hardness, 6.0f).sound(SoundType.STONE).requiresCorrectToolForDrops(), UniformInt.of(1, 4));
    }

    private static Block metal(MapColor color) {
        return new Block(BlockBehaviour.Properties.of().mapColor(color).strength(5.0f, 6.0f).sound(SoundType.METAL).requiresCorrectToolForDrops());
    }

    private static <T extends Block> RegistryObject<T> reg(String name, Supplier<T> sup) {
        RegistryObject<T> obj = BLOCKS.register(name, sup);
        ModItems.blockItem(name, obj);
        return obj;
    }

    private ModBlocks() {}
}
