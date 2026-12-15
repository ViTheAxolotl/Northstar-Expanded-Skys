"""Writes en_us.json. Usage: python3 -I gen_lang.py <project_dir>"""
import json, os, sys

OUT = sys.argv[1]
M = "northstar_beyond"
L = {}

# (name, blurb, hint-to-next)
PLANETS = {
    "earth": ("Earth",
              "Home. Everything you build out there starts here: Create machinery, Northstar's rockets and the research that tells you where to point them.",
              "Raise your research with Northstar's Telescope and Astronomy Table, then fly a rocket to the Moon. Look for a crashed lander on the lunar plains."),
    "the_moon": ("The Moon",
                 "Grey, airless and quiet. Lunar Sapphire and titanium are why you came, and a lander that didn't make it is scattered somewhere on the plains.",
                 "Mars opens at tier 5. The crashed lander's Survey Log points to a camp in the Martian highlands. Bring oxygen and a proper suit."),
    "mars": ("Mars",
             "Red dust, thin air and Martian Steel. The Olympus Survey Camp in the highlands still has its windmill drill turning, and its lab holds iridium samples that didn't come from Mars.",
             "Phobos is tier 5, just like Mars. Grab the iridium sample from the Olympus Survey Camp, then launch for the little moon hanging low in the sky."),
    "phobos": ("Phobos",
               "Why come here: iridium. Iridium tools mine faster than diamond and last almost as long as netherite, and the Stickney Fuel Depot keeps a spare Iridium Pickaxe in its control hut. The grooved plains are streaked with carbon dust that digs up as coal, and survey drills stand where the richest ore is.",
               "Deimos is the same tier and close by. Craft Iridium tools first (iridium ingots on titanium sheets), and save some ingots: the Signal Scanner on Deimos needs them."),
    "deimos": ("Deimos",
               "Why come here: the Signal Scanner. The Listening Post's vault holds one, and Data Cores to craft more. A scanner points you at the nearest structure on any world, with its name, distance and direction, so every later world is quicker to explore. Decode the cores to hear what the dish was listening to.",
               "Mercury opens at tier 6. Its day side will cook you, but the polar craters stay frozen, and its tungsten is half of the Radiation Plating you'll need beyond Ceres."),
    "mercury": ("Mercury",
                "Scorching by day and frozen in the shadows. Tungsten runs deep. Old ice bunkers are buried under the basins with only a small hatch showing above the surface.",
                "Venus is also tier 6. Expect acid and crushing heat. When you're done with the inner planets, Ceres waits out in the asteroid belt at tier 7."),
    "venus": ("Venus",
              "A pressure cooker under sulfuric clouds. Fungal forests, lava caves and some of the most dangerous wildlife in the system.",
              "Ceres is tier 7, out in the asteroid belt. Craft an Iridium Nozzle (iridium ingots and a titanium sheet) for the trip, and pack plenty of fuel."),
    "ceres": ("Ceres",
              "Why come here: ore doubling. Ammonia Ice only exists on Ceres, and in a heated Create mixer two crushed ores plus one Ammonia Ice come out as four. Bring it home by the stack. Ceres also has platinum, salt flats and brine caverns, plus a salt works full of Create machinery left running when the crew pulled out.",
              "Jupiter's radiation will kill an unshielded crew. Craft Radiation Plating from tungsten sheets, platinum and iridium before you go."),
    "jupiter": ("Jupiter",
                "A gas giant you can't land on. Floating skimmer platforms drift in its upper clouds, harvesting helium-3. The radiation is lethal without shielding.",
                "Io is the innermost big moon and the most violent. Bring heat protection and keep your Radiation Plating on."),
    "io": ("Io", "Volcanoes everywhere. Sulfur plains, lava lakes and poison plumes. Its Volcanic Glass is the key to surviving the Sun.",
           "Europa hides an ocean under its ice. You'll need to drill down to reach it."),
    "europa": ("Europa", "A shell of ice over a black alien ocean. Deep below, its heavy water yields deuterium for Fusion Fuel.",
               "Ganymede has its own magnetic field, the safest base in Jupiter's system."),
    "ganymede": ("Ganymede", "The biggest moon in the system, with a magnetosphere of its own. Magnetite here makes Mag-Boots.",
                 "Callisto is the outermost big moon. The old Valhalla Outpost there holds the way to Saturn."),
    "callisto": ("Callisto", "Ancient, cratered and calm. The Valhalla Outpost is the largest ruin before Saturn.",
                 "Saturn needs Fusion Fuel: helium-3 from Jupiter plus deuterium from Europa."),
    "saturn": ("Saturn", "The Ring Field: endless floating ice to mine in zero gravity, and a refinery left behind.",
               "Mimas is the closest moon, with a giant crater hiding a crystal core."),
    "mimas": ("Mimas", "One giant crater. The Impact Core under its peak holds meteoric iron and shocked quartz.",
              "Enceladus sprays geysers into space. Their silica becomes aerogel insulation."),
    "enceladus": ("Enceladus", "Blinding snow and geysers that can launch you. Silica Aerogel insulation comes from here.",
                  "Dione's ice cliffs hide an archive and an easy oxygen supply."),
    "dione": ("Dione", "Towering ice cliffs and Oxygen Frost you can melt into air.",
              "Rhea's abandoned colony is the hub of the Saturn system."),
    "rhea": ("Rhea", "The abandoned Rhea Colony, Saturn's hub, with charts pointing toward Uranus.",
             "Titan is wrapped in thick orange haze, over seas of liquid methane."),
    "titan": ("Titan", "Seas of liquid methane, free rocket fuel, under a sky thick enough to glide in.",
              "Hyperion tumbles chaotically. Its sponge caves are full of caches."),
    "hyperion": ("Hyperion", "A sponge of a moon that tumbles so wildly the Sun jumps around the sky.",
                 "Iapetus is half black, half white, and something stands on its ridge."),
    "iapetus": ("Iapetus", "The Ridge Monolith holds the first Precursor Fragment.",
                "Phoebe orbits backwards. Something is buried in it."),
    "phoebe": ("Phoebe", "A captured outsider moon with an alien derelict half-buried in it. Precursor Fragment 2.",
               "Uranus needs a Cryo-Insulated Hull, made with Enceladus aerogel."),
    "uranus": ("Uranus", "An ice giant tipped on its side. Ammonia harvested here makes powerful fertilizer.",
               "Ariel's canyons flow with cryolava."),
    "ariel": ("Ariel", "Young canyons and frozen cryolava, the source of Cryo Coolant.",
              "Umbriel is the darkest moon. Bring light."),
    "umbriel": ("Umbriel", "Near-total darkness. Shadowglass from here makes better solar panels.",
                "Titania's great canyon has an elevator down to a research base."),
    "titania": ("Titania", "Rich titanium and a Create-powered elevator down a giant canyon.",
                "Oberon's observatory holds the Nav Core data for Neptune."),
    "oberon": ("Oberon", "A deep-space observatory on its tallest peak.",
               "Neptune needs the Nav Core built from Oberon's data."),
    "neptune": ("Neptune", "Supersonic winds and a platform that catches diamond hail.",
                "Triton has nitrogen geysers and a natural maze."),
    "triton": ("Triton", "The coldest surface yet. Nitrogen Ice becomes liquid nitrogen for the Cryo Reactor.",
               "Proteus has a lighthouse that needs repairing."),
    "proteus": ("Proteus", "Repair the Pharos Lighthouse to light the way to Pluto.",
                "Nereid's wild orbit hides comet ice."),
    "nereid": ("Nereid", "Comet Ice refines Fusion Fuel into Fusion Fuel+.",
               "Pluto needs the Pharos Beacon and a Cryo Reactor."),
    "pluto": ("Pluto", "A heart-shaped nitrogen glacier with a seed vault beneath it.",
              "Charon, Pluto's partner, completes Kuiper Alloy."),
    "charon": ("Charon", "Red polar crust and Pluto hanging fixed in the sky.",
               "Eris is the last world. Bring Kuiper Alloy and Fusion Fuel+."),
    "eris": ("Eris", "The farthest world, and the Eris Vault, with the last Precursor Fragment.",
             "Assemble the Stellar Key and shield your ship with Volcanic Glass. The Sun is waiting."),
    "sol": ("The Sun", "The Dyson Fragment. Bring the Stellar Key.",
            "This is the end of the road. The Ember Core is your reward."),
}
for pid, (name, blurb, hint) in PLANETS.items():
    L[f"planet.{M}.{pid}.name"] = name
    L[f"planet.{M}.{pid}.blurb"] = blurb
    L[f"planet.{M}.{pid}.hint"] = hint

SYSTEMS = {"inner": "Inner system", "mars": "Mars system", "belt": "Asteroid belt", "jup": "Jupiter system", "sat": "Saturn system",
           "ura": "Uranus system", "nep": "Neptune system", "kui": "Kuiper belt", "sol": "The Sun"}
for k, v in SYSTEMS.items():
    L[f"system.{M}.{k}"] = v

TRANS = {
    "lander_log": ("Lander flight recorder",
                   "Descent nominal until the leg failed on touchdown. Crew safe. We're abandoning the lander and hitching a ride to the Olympus camp on Mars. The survey team there found something in the highlands they won't stop talking about. Iridium, they think."),
    "olympus_log": ("Olympus survey notes",
                    "Confirmed: the iridium didn't come from Mars. Trace analysis matches Phobos. Coordinates logged. Deimos is showing a regular radio signature too, faint and periodic. Probably equipment we left behind. Probably."),
    "stickney_log": ("Stickney depot manifest",
                     "Tanks 1 to 3 topped up with methane. Iridium crates shipped to Earth for nozzle fabrication: a nozzle made of the stuff survives the long burn to the belt. Frozen crew members reported near tank 2. Do not open the hut at night."),
    "groove_log": ("Drill site report",
                   "The grooves run parallel and dead straight for kilometres. Geology says tidal stress from Mars. The crew says something dragged across this moon. Iridium yield is excellent either way."),
    "deimos_core_1": ("Data Core: carrier",
                      "The signal repeats every 11 hours and 6 minutes. It isn't coming from Mars and it isn't coming from Earth. Triangulation puts the source somewhere past the asteroid belt."),
    "deimos_core_2": ("Data Core: structure",
                      "Decoded a header. It's a list of positions, one per line, nine lines. Most of them are moons. The first one is Phobos."),
    "deimos_core_3": ("Data Core: source",
                      "Better fix on the source. Saturn system. One of the outer moons, half black and half white. Our dish is too small to resolve more. Recommending a crewed mission."),
    "deimos_core_4": ("Data Core: last entry",
                      "Mission denied. Funding moved to the Ceres salt works. Shutting down the post. If anyone reads this, the signal is still running. Something out there wants to be found."),
    "bunker_log": ("Polar bunker inventory",
                   "Ice reserves steady. Tungsten output up again. Requisition from the Ceres team: tungsten sheets, as many as we can spare. They're building radiation shielding for a Jupiter run and need tungsten, platinum and iridium in every plate."),
    "occator_log": ("Occator shift log",
                    "Brine evaporation running at full rate. Platinum turned up in the deep veins below the flats. We're pulling out ahead of the Jupiter expedition. Nobody's going near that radiation without plating. Leave the pumps on."),
    "ahuna_log": ("Ahuna vent readings",
                  "The cryovolcano is warm underneath. Liquid brine, ammonia, enough heat to keep a dome alive. If Ceres can hide an ocean, the big icy moons further out probably can too. Europa first."),
}
for tid, (title, body) in TRANS.items():
    L[f"transmission.{M}.{tid}.title"] = title
    L[f"transmission.{M}.{tid}.body"] = body

BLOCKS = {
    "phobos_regolith": "Phobos Regolith", "phobos_stone": "Phobos Stone", "phobos_deep_stone": "Deep Phobos Stone",
    "carbonaceous_regolith": "Carbonaceous Regolith", "phobos_iridium_ore": "Phobos Iridium Ore", "phobos_deep_iridium_ore": "Deep Phobos Iridium Ore",
    "deimos_regolith": "Deimos Regolith", "deimos_stone": "Deimos Stone", "deimos_deep_stone": "Deep Deimos Stone",
    "deimos_iridium_ore": "Deimos Iridium Ore", "regolith_glass": "Regolith Glass",
    "ceres_regolith": "Ceres Regolith", "ceres_stone": "Ceres Stone", "ceres_deep_stone": "Deep Ceres Stone",
    "ceres_salt_crust": "Salt Crust", "ammonia_ice": "Ammonia Ice", "ceres_platinum_ore": "Ceres Platinum Ore",
    "ceres_deep_platinum_ore": "Deep Ceres Platinum Ore", "iridium_block": "Block of Iridium", "platinum_block": "Block of Platinum",
}
for k, v in BLOCKS.items():
    L[f"block.{M}.{k}"] = v
ITEMS = {"space_log": "Space Log", "survey_log": "Survey Log", "data_core": "Data Core", "raw_iridium": "Raw Iridium",
         "iridium_ingot": "Iridium Ingot", "raw_platinum": "Raw Platinum", "platinum_ingot": "Platinum Ingot",
         "iridium_nozzle": "Iridium Nozzle", "radiation_plating": "Radiation Plating", "signal_scanner": "Signal Scanner",
         "iridium_pickaxe": "Iridium Pickaxe", "iridium_axe": "Iridium Axe", "iridium_shovel": "Iridium Shovel",
         "iridium_hoe": "Iridium Hoe", "iridium_sword": "Iridium Sword"}
for k, v in ITEMS.items():
    L[f"item.{M}.{k}"] = v
L.update({
    f"item.{M}.space_log.tooltip": "Records every world you land on. Right-click to read.",
    f"item.{M}.survey_log.tooltip": "Right-click to read. Reading it copies it into your Space Log.",
    f"item.{M}.signal_scanner.tooltip": "Right-click to find the nearest structure in this world.",
    f"message.{M}.scanner.found": "Signal: %s, %s blocks %s",
    f"message.{M}.scanner.none": "No signals in range.",
    f"item.{M}.data_core.tooltip": "Right-click to decode.",
    f"itemGroup.{M}": "Northstar: Beyond",
    f"gui.{M}.tab.worlds": "Worlds",
    f"gui.{M}.tab.transmissions": "Transmissions",
    f"gui.{M}.progress": "Charted %s of %s",
    f"gui.{M}.progress_t": "Recovered %s of %s",
    f"gui.{M}.stats": "Gravity %s m/s²  ·  %s °C",
    f"gui.{M}.subtitle": "%s · Tier %s",
    f"gui.{M}.next": "Next: %s",
    f"gui.{M}.how": "How to get there",
    f"gui.{M}.uncharted": "Uncharted. You haven't landed here yet.",
    f"gui.{M}.frontier": "%s ?",
    f"gui.{M}.start": "Your journey starts at home.",
    f"gui.{M}.future": "This world is still out of reach. It arrives in a future update of Northstar: Beyond.",
    f"gui.{M}.recovered": "Recovered transmission",
    f"gui.{M}.no_worlds": "Nothing charted yet. Land somewhere!",
    f"gui.{M}.no_transmissions": "No transmissions yet. Survey Logs and Data Cores turn up in structure chests.",
    f"toast.{M}.planet": "Space Log: new world",
    f"toast.{M}.transmission": "Space Log: transmission",
    f"message.{M}.new_entry": "New Space Log entry: %s",
    f"message.{M}.log_corrupted": "This log is corrupted.",
    f"message.{M}.already_logged": "Already in your Space Log.",
    f"message.{M}.core_decoded": "Data Core decoded. Check your Space Log.",
    f"message.{M}.core_empty": "Nothing new in this core, but the data was worth some experience.",
    f"command.{M}.unknown": "Unknown planet: %s",
    f"command.{M}.not_built": "%s doesn't have a world yet.",
    f"command.{M}.tp": "Sent %s to %s",
    f"command.{M}.unlocked": "Unlocked %s in %s's Space Log",
    f"command.{M}.transmissions": "Gave %s every transmission",
    f"command.{M}.reset": "Reset %s's Space Log",
})
for k, v in {"crashed_lander": "Crashed Lander", "olympus_survey_camp": "Olympus Survey Camp", "polar_ice_bunker": "Polar Ice Bunker",
             "stickney_fuel_depot": "Stickney Fuel Depot", "groove_survey_drill": "Groove Survey Drill", "deimos_listening_post": "Listening Post",
             "occator_salt_works": "Occator Salt Works", "ahuna_cryo_vent": "Ahuna Cryo-Vent Outpost"}.items():
    L[f"structure.{M}.{k}"] = v
L["structure.northstar.lunar_base"] = "Lunar Base"
L["structure.northstar.martian_base"] = "Martian Base"
L[f"structure.{M}.unknown"] = "Unknown signal"
for d in ("north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"):
    L[f"direction.{M}.{d}"] = d
p = os.path.join(OUT, f"src/main/resources/assets/{M}/lang/en_us.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
with open(p, "w", encoding="utf-8") as f:
    json.dump(L, f, indent=2, ensure_ascii=False)
print("lang ok:", len(L), "keys")
