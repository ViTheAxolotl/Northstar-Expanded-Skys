"""Generates all JSON data for Northstar: Beyond (batch 1: inner system, Mars system, asteroid belt).
Usage: python3 -I gen_data.py <northstar_extracted_dir> <project_dir>"""
import json, os, sys, copy

NS = sys.argv[1]
OUT = sys.argv[2]
RES = os.path.join(OUT, "src/main/resources")
M = "northstar_beyond"


def w(path, obj):
    p = os.path.join(RES, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, indent=2)


def ns_json(rel):
    with open(os.path.join(NS, "data/northstar", rel)) as f:
        return json.load(f)


def st(name, **props):
    s = {"Name": name}
    if props:
        s["Properties"] = {k: str(v) for k, v in props.items()}
    return s


def simple(name):
    return {"type": "minecraft:simple_state_provider", "state": st(name)}


def uni(a, b):
    return {"type": "minecraft:uniform", "value": {"min_inclusive": a, "max_inclusive": b}}


# ---------------------------------------------------------------- bodies
BODIES = {
    "phobos": dict(stone="phobos_stone", deep="phobos_deep_stone", top="phobos_regolith", router="moon",
                   temp=-40, gravity=0.4, science=5.0, cls=None),
    "deimos": dict(stone="deimos_stone", deep="deimos_deep_stone", top="deimos_regolith", router="moon",
                   temp=-40, gravity=0.4, science=5.0, cls=None),
    "ceres": dict(stone="ceres_stone", deep="ceres_deep_stone", top="ceres_regolith", router="mercury",
                  temp=-105, gravity=0.4, science=7.0, cls=None),
}

# biome id -> settings
BIOMES = {
    # Biomes are split on erosion and weirdness, which change every few hundred blocks.
    # (Temperature on this noise router changes over thousands of blocks, so it hid two of the three Phobos biomes.)
    "phobos_regolith_fields": dict(body="phobos", params=dict(erosion=[-2, 0.0], weirdness=[-2, 0.3]), craters=["small"],
                                   ores=["phobos_iridium", "phobos_carbon_blob"], spawns=[("northstar:moon_lunargrade", 12, 1, 2)]),
    "phobos_grooved_plains": dict(body="phobos", params=dict(erosion=[0.0, 2], weirdness=[-2, 0.3]), craters=["small"],
                                  ores=["phobos_iridium", "phobos_iridium_rich", "phobos_carbon_blob"], spawns=[("northstar:moon_lunargrade", 12, 1, 2)]),
    "phobos_stickney_crater": dict(body="phobos", params=dict(weirdness=[0.3, 2]), craters=["big", "small"],
                                   ores=["phobos_iridium", "phobos_iridium_rich", "phobos_carbon_blob"], spawns=[("northstar:frozen_zombie", 20, 1, 3)]),
    "deimos_smooth_plains": dict(body="deimos", params=dict(erosion=[-2, 0.15]), craters=[],
                                 ores=["deimos_iridium"], spawns=[("northstar:moon_lunargrade", 30, 1, 3), ("northstar:moon_snail", 15, 1, 2)]),
    "deimos_swift_crater": dict(body="deimos", params=dict(erosion=[0.15, 2]), craters=["big"],
                                ores=["deimos_iridium"], spawns=[("northstar:moon_lunargrade", 30, 1, 3), ("northstar:moon_snail", 15, 1, 2)]),
    "ceres_occator_flats": dict(body="ceres", params=dict(erosion=[-2, 0.05]), craters=["small"],
                                ores=["ceres_platinum", "ceres_salt_blob"], spawns=[("northstar:frozen_zombie", 30, 1, 3), ("northstar:mercury_roach", 20, 2, 4)]),
    "ceres_ahuna_highlands": dict(body="ceres", params=dict(erosion=[0.05, 2]), craters=["small"],
                                  ores=["ceres_platinum", "ceres_ammonia_blob"], spawns=[("northstar:frozen_zombie", 30, 1, 3), ("northstar:mercury_roach", 20, 2, 4)]),
    "ceres_brine_caverns": dict(body="ceres", params=dict(depth=[0.25, 0.9]), craters=[], cave=True,
                                ores=["ceres_platinum", "ceres_platinum_deep_rich", "ceres_ammonia_blob"], lakes=["ceres_brine_lake"],
                                spawns=[("northstar:frozen_zombie", 30, 1, 3), ("northstar:mercury_roach", 40, 2, 4)]),
}

# ---------------------------------------------------------------- dimension types / dimensions / noise
dt = ns_json("dimension_type/moon.json")
w(f"data/{M}/dimension_type/airless.json", dt)


def full(v):
    return v if v is not None else [-2.0, 2.0]


for body, b in BODIES.items():
    entries = []
    for bid, bs in BIOMES.items():
        if bs["body"] != body:
            continue
        p = bs["params"]
        entries.append({"biome": f"{M}:{bid}", "parameters": {
            "temperature": full(p.get("temperature")), "humidity": full(p.get("humidity")),
            "continentalness": full(p.get("continentalness")), "erosion": full(p.get("erosion")),
            "weirdness": full(p.get("weirdness")), "depth": p.get("depth", 0.0), "offset": 0.0}})
    w(f"data/{M}/dimension/{body}.json", {
        "type": f"{M}:airless",
        "generator": {"type": "minecraft:noise", "settings": f"{M}:{body}",
                      "biome_source": {"type": "minecraft:multi_noise", "biomes": entries}}})

    ns = copy.deepcopy(ns_json(f"worldgen/noise_settings/{b['router']}.json"))
    ns["default_block"] = st(f"{M}:{b['stone']}")
    ns["default_fluid"] = st("minecraft:air")
    floor = lambda depth, then: {"type": "minecraft:condition",
                                 "if_true": {"type": "minecraft:stone_depth", "offset": depth, "surface_type": "floor",
                                             "add_surface_depth": False, "secondary_depth_range": 0},
                                 "then_run": then}
    block = lambda name: {"type": "minecraft:block", "result_state": st(name)}
    noise_pick = lambda name_hi, name_lo, thr: {"type": "minecraft:sequence", "sequence": [
        {"type": "minecraft:condition",
         "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": thr, "max_threshold": 10.0},
         "then_run": block(name_hi)},
        block(name_lo)]}
    surf = []
    top = f"{M}:{b['top']}"
    if body == "phobos":
        surf.append({"type": "minecraft:condition",
                     "if_true": {"type": "minecraft:biome", "biome_is": [f"{M}:phobos_grooved_plains"]},
                     "then_run": floor(3, noise_pick(f"{M}:carbonaceous_regolith", top, 0.25))})
        surf.append(floor(3, block(top)))
    elif body == "deimos":
        surf.append(floor(5, block(top)))
    else:
        surf.append({"type": "minecraft:condition",
                     "if_true": {"type": "minecraft:biome", "biome_is": [f"{M}:ceres_occator_flats"]},
                     "then_run": {"type": "minecraft:sequence", "sequence": [floor(0, noise_pick(f"{M}:ceres_salt_crust", top, -0.4)), floor(3, block(top))]}})
        surf.append({"type": "minecraft:condition",
                     "if_true": {"type": "minecraft:biome", "biome_is": [f"{M}:ceres_ahuna_highlands"]},
                     "then_run": floor(2, noise_pick(f"{M}:ammonia_ice", top, 0.35))})
        surf.append(floor(3, block(top)))
    ns["surface_rule"] = {"type": "minecraft:sequence", "sequence": [
        {"type": "minecraft:condition",
         "if_true": {"type": "minecraft:vertical_gradient", "random_name": "minecraft:bedrock_floor",
                     "true_at_and_below": {"above_bottom": 0}, "false_at_and_above": {"above_bottom": 5}},
         "then_run": block("minecraft:bedrock")},
        {"type": "minecraft:condition",
         "if_true": {"type": "minecraft:vertical_gradient", "random_name": f"{M}:{b['deep']}",
                     "true_at_and_below": {"above_bottom": 52}, "false_at_and_above": {"above_bottom": 64}},
         "then_run": block(f"{M}:{b['deep']}")},
        {"type": "minecraft:condition", "if_true": {"type": "minecraft:above_preliminary_surface"},
         "then_run": {"type": "minecraft:sequence", "sequence": surf}}]}
    w(f"data/{M}/worldgen/noise_settings/{body}.json", ns)

    # Northstar planet + planet_dimension
    planet = ns_json(f"northstar/planet/{body}.json")
    planet["required_science"] = b["science"]
    planet["texture"] = f"{M}:{body}"
    w(f"data/northstar/northstar/planet/{body}.json", planet)
    w(f"data/{M}/northstar/planet_dimension/{body}.json", {
        "atmosphere": {"composition": [], "daytime_star_brightness": 1.0, "pressure_pa": 0.0},
        "average_temperature": float(b["temp"]), "temperature": float(b["temp"]),
        "dimension": f"{M}:{body}", "gravity": b["gravity"], "heat_gradient": 0.0, "name": "surface",
        "planet": f"northstar:{body}",
        "sun_multiplier": {"type": "northstar:arithmetic",
                           "a": {"type": "northstar:light", "mode": "sky_darken", "normalize": True}, "b": 1.5, "mode": "mul"},
        "wind_multiplier": 0.0})

# ---------------------------------------------------------------- features
CF, PF = {}, {}


def crater(name, top, natural, radius, depth, rarity):
    CF[name] = {"type": "northstar:crater", "config": {
        "air_provider": simple("minecraft:air"), "block_provider": simple(f"{M}:{top}"),
        "can_delete": f"#{M}:{natural}", "depth": uni(*depth), "half_height": 2, "radius": uni(*radius)}}
    PF[name] = {"feature": f"{M}:{name}", "placement": [
        {"type": "minecraft:rarity_filter", "chance": rarity}, {"type": "minecraft:in_square"},
        {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, {"type": "minecraft:biome"}]}


def ore(name, targets, size, count, lo, hi, shape="trapezoid", air_discard=0.0):
    CF[name] = {"type": "minecraft:ore", "config": {"discard_chance_on_air_exposure": air_discard, "size": size, "targets": [
        {"state": st(f"{M}:{s}"), "target": {"predicate_type": "minecraft:tag_match", "tag": f"{M}:{tag}"}} for s, tag in targets]}}
    PF[name] = {"feature": f"{M}:{name}", "placement": [
        {"type": "minecraft:count", "count": count}, {"type": "minecraft:in_square"},
        {"type": "minecraft:height_range", "height": {"type": f"minecraft:{shape}",
                                                       "min_inclusive": {"absolute": lo}, "max_inclusive": {"absolute": hi}}},
        {"type": "minecraft:biome"}]}


for body, b in BODIES.items():
    crater(f"{body}_crater_small", b["top"], f"natural_{body}_blocks", (5, 11), (2, 3), 5)
    crater(f"{body}_crater_big", b["top"], f"natural_{body}_blocks", (14, 26), (3, 6), 9)

ore("phobos_iridium", [("phobos_iridium_ore", "phobos_stone_replaceable"), ("phobos_deep_iridium_ore", "phobos_deep_stone_replaceable")], 6, 7, -64, 64)
ore("phobos_iridium_rich", [("phobos_iridium_ore", "phobos_stone_replaceable"), ("phobos_deep_iridium_ore", "phobos_deep_stone_replaceable")], 9, 3, -64, 0)
ore("phobos_carbon_blob", [("carbonaceous_regolith", "phobos_stone_replaceable")], 30, 4, 0, 100, "uniform")
ore("deimos_iridium", [("deimos_iridium_ore", "deimos_stone_replaceable"), ("deimos_iridium_ore", "deimos_deep_stone_replaceable")], 5, 4, -64, 64)
ore("ceres_platinum", [("ceres_platinum_ore", "ceres_stone_replaceable"), ("ceres_deep_platinum_ore", "ceres_deep_stone_replaceable")], 6, 7, -64, 48)
ore("ceres_platinum_deep_rich", [("ceres_platinum_ore", "ceres_stone_replaceable"), ("ceres_deep_platinum_ore", "ceres_deep_stone_replaceable")], 10, 3, -64, -16)
ore("ceres_salt_blob", [("ceres_salt_crust", "ceres_stone_replaceable")], 28, 3, 0, 90, "uniform")
ore("ceres_ammonia_blob", [("ammonia_ice", "ceres_stone_replaceable")], 26, 4, -40, 90, "uniform")

CF["ceres_brine_lake"] = {"type": "minecraft:lake", "config": {
    "fluid": {"type": "minecraft:simple_state_provider", "state": st("northstar:brine", level=0)},
    "barrier": simple(f"{M}:ceres_salt_crust")}}
PF["ceres_brine_lake"] = {"feature": f"{M}:ceres_brine_lake", "placement": [
    {"type": "minecraft:rarity_filter", "chance": 3}, {"type": "minecraft:in_square"},
    {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -50}, "max_inclusive": {"absolute": 20}}},
    {"type": "minecraft:environment_scan", "direction_of_search": "down", "max_steps": 32,
     "target_condition": {"type": "minecraft:all_of", "predicates": [
         {"type": "minecraft:not", "predicate": {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"}},
         {"type": "minecraft:inside_world_bounds", "offset": [0, -5, 0]}]},
     "allowed_search_condition": {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"}},
    {"type": "minecraft:biome"}]}

for k, v in CF.items():
    w(f"data/{M}/worldgen/configured_feature/{k}.json", v)
for k, v in PF.items():
    w(f"data/{M}/worldgen/placed_feature/{k}.json", v)

# ---------------------------------------------------------------- biomes
SKY = {"phobos": (0x0c0a0a, 0x000000), "deimos": (0x0a0a0c, 0x000000), "ceres": (0x05070c, 0x000000)}
for bid, bs in BIOMES.items():
    body = bs["body"]
    stages = [[] for _ in range(8)]
    for c in bs["craters"]:
        stages[0].append(f"{M}:{body}_crater_{c}")
    for l in bs.get("lakes", []):
        stages[1].append(f"{M}:{l}")
    stages[6] = [f"{M}:{o}" for o in bs["ores"]]
    w(f"data/{M}/worldgen/biome/{bid}.json", {
        "carvers": {"air": ["minecraft:cave", "minecraft:cave_extra_underground"]},
        "downfall": 0.0, "temperature": 0.5, "has_precipitation": False,
        "effects": {"fog_color": SKY[body][1], "sky_color": SKY[body][1], "water_color": 4159204, "water_fog_color": 329011},
        "features": stages, "spawn_costs": {},
        "spawners": {"ambient": [], "axolotls": [], "creature": [], "misc": [], "underground_water_creature": [],
                     "water_ambient": [], "water_creature": [],
                     "monster": [{"type": t, "weight": wt, "minCount": a, "maxCount": c} for t, wt, a, c in bs["spawns"]]}})

# ---------------------------------------------------------------- tags
def tag(path, values):
    w(f"data/{path}.json", {"replace": False, "values": values})


B = lambda *n: [f"{M}:{x}" for x in n]
for body, b in BODIES.items():
    tag(f"{M}/tags/blocks/{body}_stone_replaceable", B(b["stone"]))
    tag(f"{M}/tags/blocks/{body}_deep_stone_replaceable", B(b["deep"]))
natural = {
    "phobos": B("phobos_regolith", "phobos_stone", "phobos_deep_stone", "carbonaceous_regolith"),
    "deimos": B("deimos_regolith", "deimos_stone", "deimos_deep_stone"),
    "ceres": B("ceres_regolith", "ceres_stone", "ceres_deep_stone", "ceres_salt_crust", "ammonia_ice"),
}
for body, vals in natural.items():
    tag(f"{M}/tags/blocks/natural_{body}_blocks", vals)

ORES_IR = ["phobos_iridium_ore", "phobos_deep_iridium_ore", "deimos_iridium_ore"]
ORES_PT = ["ceres_platinum_ore", "ceres_deep_platinum_ore"]
tag("minecraft/tags/blocks/mineable/pickaxe", B("phobos_stone", "phobos_deep_stone", "deimos_stone", "deimos_deep_stone",
                                                "ceres_stone", "ceres_deep_stone", "ceres_salt_crust", "ammonia_ice",
                                                "iridium_block", "platinum_block", *ORES_IR, *ORES_PT))
tag("minecraft/tags/blocks/mineable/shovel", B("phobos_regolith", "deimos_regolith", "ceres_regolith", "carbonaceous_regolith"))
tag("minecraft/tags/blocks/needs_iron_tool", B("iridium_block", "platinum_block", *ORES_IR, *ORES_PT))
tag("forge/tags/blocks/ores", B(*ORES_IR, *ORES_PT))
tag("forge/tags/blocks/ores/iridium", B(*ORES_IR))
tag("forge/tags/blocks/ores/platinum", B(*ORES_PT))
tag("forge/tags/items/ores/iridium", B(*ORES_IR))
tag("forge/tags/items/ores/platinum", B(*ORES_PT))
tag("forge/tags/items/ingots/iridium", B("iridium_ingot"))
tag("forge/tags/items/ingots/platinum", B("platinum_ingot"))
tag("forge/tags/items/raw_materials/iridium", B("raw_iridium"))
tag("forge/tags/items/raw_materials/platinum", B("raw_platinum"))
tag("forge/tags/blocks/storage_blocks/iridium", B("iridium_block"))
tag("forge/tags/blocks/storage_blocks/platinum", B("platinum_block"))

# ---------------------------------------------------------------- block loot
def self_drop(name):
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:item", "name": f"{M}:{name}"}],
                                                   "conditions": [{"condition": "minecraft:survives_explosion"}]}]}


def ore_drop(block, item, lo=1, hi=1):
    silk = {"condition": "minecraft:match_tool", "predicate": {"enchantments": [{"enchantment": "minecraft:silk_touch", "levels": {"min": 1}}]}}
    fns = [{"function": "minecraft:apply_bonus", "enchantment": "minecraft:fortune", "formula": "minecraft:ore_drops"},
           {"function": "minecraft:explosion_decay"}]
    if (lo, hi) != (1, 1):
        fns.insert(0, {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}})
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0, "entries": [{"type": "minecraft:alternatives", "children": [
        {"type": "minecraft:item", "name": f"{M}:{block}", "conditions": [silk]},
        {"type": "minecraft:item", "name": item, "functions": fns}]}]}]}


ALL_BLOCKS = ["phobos_regolith", "phobos_stone", "phobos_deep_stone", "carbonaceous_regolith", "phobos_iridium_ore", "phobos_deep_iridium_ore",
              "deimos_regolith", "deimos_stone", "deimos_deep_stone", "deimos_iridium_ore", "regolith_glass",
              "ceres_regolith", "ceres_stone", "ceres_deep_stone", "ceres_salt_crust", "ammonia_ice", "ceres_platinum_ore", "ceres_deep_platinum_ore",
              "iridium_block", "platinum_block"]
for bl in ALL_BLOCKS:
    if bl in ORES_IR:
        lt = ore_drop(bl, f"{M}:raw_iridium")
    elif bl in ORES_PT:
        lt = ore_drop(bl, f"{M}:raw_platinum")
    elif bl == "carbonaceous_regolith":
        lt = ore_drop(bl, "minecraft:coal", 1, 2)
    elif bl == "ceres_salt_crust":
        lt = ore_drop(bl, "northstar:salt", 1, 3)
    else:
        lt = self_drop(bl)
    w(f"data/{M}/loot_tables/blocks/{bl}.json", lt)

# ---------------------------------------------------------------- recipes
def cook(name, ing, res, xp, kinds=("smelting", "blasting")):
    for k in kinds:
        w(f"data/{M}/recipes/{name}_from_{k}.json", {"type": f"minecraft:{k}", "ingredient": ing, "result": res,
                                                      "experience": xp, "cookingtime": 200 if k == "smelting" else 100})


cook("iridium_ingot_raw", {"item": f"{M}:raw_iridium"}, f"{M}:iridium_ingot", 1.0)
cook("iridium_ingot_ore", {"tag": "forge:ores/iridium"}, f"{M}:iridium_ingot", 1.0)
cook("platinum_ingot_raw", {"item": f"{M}:raw_platinum"}, f"{M}:platinum_ingot", 1.0)
cook("platinum_ingot_ore", {"tag": "forge:ores/platinum"}, f"{M}:platinum_ingot", 1.0)
cook("regolith_glass_deimos", {"item": f"{M}:deimos_regolith"}, f"{M}:regolith_glass", 0.1, ("smelting",))
cook("regolith_glass_phobos", {"item": f"{M}:phobos_regolith"}, f"{M}:regolith_glass", 0.1, ("smelting",))

for metal in ("iridium", "platinum"):
    w(f"data/{M}/recipes/{metal}_block.json", {"type": "minecraft:crafting_shaped", "category": "misc",
                                               "pattern": ["###", "###", "###"], "key": {"#": {"item": f"{M}:{metal}_ingot"}},
                                               "result": {"item": f"{M}:{metal}_block"}})
    w(f"data/{M}/recipes/{metal}_ingot_from_block.json", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                                          "ingredients": [{"item": f"{M}:{metal}_block"}],
                                                          "result": {"item": f"{M}:{metal}_ingot", "count": 9}})
w(f"data/{M}/recipes/iridium_nozzle.json", {"type": "minecraft:crafting_shaped", "category": "misc",
                                            "pattern": [" T ", "I I", "I I"],
                                            "key": {"T": {"item": "northstar:titanium_sheet"}, "I": {"item": f"{M}:iridium_ingot"}},
                                            "result": {"item": f"{M}:iridium_nozzle"}})
w(f"data/{M}/recipes/radiation_plating.json", {"type": "minecraft:crafting_shaped", "category": "misc",
                                               "pattern": ["TPT", "PIP", "TPT"],
                                               "key": {"T": {"item": "northstar:tungsten_sheet"}, "P": {"item": f"{M}:platinum_ingot"},
                                                       "I": {"item": f"{M}:iridium_ingot"}},
                                               "result": {"item": f"{M}:radiation_plating", "count": 4}})
w(f"data/{M}/recipes/space_log.json", {"type": "minecraft:crafting_shapeless", "category": "misc",
                                       "ingredients": [{"item": "minecraft:book"}, {"item": "minecraft:compass"}],
                                       "result": {"item": f"{M}:space_log"}})
# Northstar's mobs only spawn on blocks in its "natural" tags, so add ours.
tag("northstar/tags/blocks/natural_moon_blocks", B("phobos_regolith", "phobos_stone", "carbonaceous_regolith", "deimos_regolith", "deimos_stone"))
tag("northstar/tags/blocks/natural_mercury_blocks", B("ceres_regolith", "ceres_stone", "ceres_deep_stone", "ceres_salt_crust", "ammonia_ice"))

# Ceres reward: ammonia leaching in a heated Create mixer doubles crushed ore.
LEACH = ["create:crushed_raw_iron", "create:crushed_raw_gold", "create:crushed_raw_copper", "create:crushed_raw_zinc", "northstar:crushed_raw_tungsten"]
for ore in LEACH:
    name = ore.split(":")[1]
    w(f"data/{M}/recipes/leaching/{name}.json", {"type": "create:mixing", "heatRequirement": "heated",
        "ingredients": [{"item": ore}, {"item": ore}, {"item": f"{M}:ammonia_ice"}],
        "results": [{"item": ore, "count": 4}]})

# Phobos reward: iridium tools.
TOOLS = {"pickaxe": ["III", " S ", " S "], "axe": ["II", "IS", " S"], "shovel": ["I", "S", "S"], "hoe": ["II", " S", " S"], "sword": ["I", "I", "S"]}
for tool, pat in TOOLS.items():
    w(f"data/{M}/recipes/iridium_{tool}.json", {"type": "minecraft:crafting_shaped", "category": "equipment", "pattern": pat,
        "key": {"I": {"item": f"{M}:iridium_ingot"}, "S": {"item": "northstar:titanium_sheet"}}, "result": {"item": f"{M}:iridium_{tool}"}})
tag("minecraft/tags/items/pickaxes", B("iridium_pickaxe")); tag("minecraft/tags/items/axes", B("iridium_axe"))
tag("minecraft/tags/items/shovels", B("iridium_shovel")); tag("minecraft/tags/items/hoes", B("iridium_hoe")); tag("minecraft/tags/items/swords", B("iridium_sword"))
tag(f"{M}/tags/blocks/needs_iridium_tool", [])

# Deimos reward: the Signal Scanner.
w(f"data/{M}/recipes/signal_scanner.json", {"type": "minecraft:crafting_shaped", "category": "tools",
    "pattern": [" R ", "IDI", " C "], "key": {"R": {"item": "minecraft:redstone"}, "I": {"item": f"{M}:iridium_ingot"},
    "D": {"item": f"{M}:data_core"}, "C": {"item": "minecraft:compass"}}, "result": {"item": f"{M}:signal_scanner"}})

print("data ok:", len(CF), "features,", len(BIOMES), "biomes")
