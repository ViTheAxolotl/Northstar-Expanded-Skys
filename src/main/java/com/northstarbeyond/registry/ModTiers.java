package com.northstarbeyond.registry;

import com.northstarbeyond.NorthstarBeyond;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.common.ForgeTier;

public final class ModTiers {
    /** Phobos iridium: above diamond, just short of netherite's damage, and very durable. */
    public static final Tier IRIDIUM = new ForgeTier(4, 2400, 10.0f, 3.5f, 16,
            BlockTags.create(NorthstarBeyond.id("needs_iridium_tool")),
            () -> Ingredient.of(ModItems.IRIDIUM_INGOT.get()));

    private ModTiers() {}
}
