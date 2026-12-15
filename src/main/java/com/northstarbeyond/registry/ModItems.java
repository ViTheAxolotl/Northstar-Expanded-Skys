package com.northstarbeyond.registry;

import com.northstarbeyond.NorthstarBeyond;
import com.northstarbeyond.item.DataCoreItem;
import com.northstarbeyond.item.SignalScannerItem;
import com.northstarbeyond.item.SpaceLogItem;
import com.northstarbeyond.item.SurveyLogItem;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class ModItems {
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, NorthstarBeyond.MODID);

    public static final RegistryObject<Item> SPACE_LOG = ITEMS.register("space_log", () -> new SpaceLogItem(new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON)));
    public static final RegistryObject<Item> SURVEY_LOG = ITEMS.register("survey_log", () -> new SurveyLogItem(new Item.Properties().stacksTo(16)));
    public static final RegistryObject<Item> DATA_CORE = ITEMS.register("data_core", () -> new DataCoreItem(new Item.Properties().stacksTo(16).rarity(Rarity.RARE)));

    public static final RegistryObject<Item> RAW_IRIDIUM = simple("raw_iridium");
    public static final RegistryObject<Item> IRIDIUM_INGOT = simple("iridium_ingot");
    public static final RegistryObject<Item> RAW_PLATINUM = simple("raw_platinum");
    public static final RegistryObject<Item> PLATINUM_INGOT = simple("platinum_ingot");
    public static final RegistryObject<Item> IRIDIUM_NOZZLE = ITEMS.register("iridium_nozzle", () -> new Item(new Item.Properties().stacksTo(16).rarity(Rarity.UNCOMMON)));
    public static final RegistryObject<Item> RADIATION_PLATING = ITEMS.register("radiation_plating", () -> new Item(new Item.Properties().rarity(Rarity.UNCOMMON)));

    public static final RegistryObject<Item> SIGNAL_SCANNER = ITEMS.register("signal_scanner", () -> new SignalScannerItem(new Item.Properties().stacksTo(1).rarity(Rarity.RARE)));

    public static final RegistryObject<Item> IRIDIUM_PICKAXE = ITEMS.register("iridium_pickaxe", () -> new PickaxeItem(ModTiers.IRIDIUM, 1, -2.8f, new Item.Properties()));
    public static final RegistryObject<Item> IRIDIUM_AXE = ITEMS.register("iridium_axe", () -> new AxeItem(ModTiers.IRIDIUM, 5.0f, -3.0f, new Item.Properties()));
    public static final RegistryObject<Item> IRIDIUM_SHOVEL = ITEMS.register("iridium_shovel", () -> new ShovelItem(ModTiers.IRIDIUM, 1.5f, -3.0f, new Item.Properties()));
    public static final RegistryObject<Item> IRIDIUM_HOE = ITEMS.register("iridium_hoe", () -> new HoeItem(ModTiers.IRIDIUM, -4, 0.0f, new Item.Properties()));
    public static final RegistryObject<Item> IRIDIUM_SWORD = ITEMS.register("iridium_sword", () -> new SwordItem(ModTiers.IRIDIUM, 3, -2.4f, new Item.Properties()));

    private static RegistryObject<Item> simple(String name) {
        return ITEMS.register(name, () -> new Item(new Item.Properties()));
    }

    static void blockItem(String name, RegistryObject<? extends Block> block) {
        ITEMS.register(name, () -> new BlockItem(block.get(), new Item.Properties()));
    }

    private ModItems() {}
}
