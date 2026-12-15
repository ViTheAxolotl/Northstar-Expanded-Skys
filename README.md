# Northstar: Beyond — batch 1 (v0.1.3)

An addon for Create: Northstar Redux 0.6.6 (Forge 1.20.1, Forge 47.4+).
This batch adds the inner system, the Mars system and the asteroid belt.

## Build

You need JDK 17 installed.

```
gradlew build
```

The jar ends up in `build/libs/northstar_beyond-1.20.1-0.1.0.jar`. The first build downloads Minecraft and Forge, so it takes several minutes.
Put the jar in the mods folder of the client and the server. Northstar (and Create, GeckoLib) must already be installed.

## What's in this batch

| World | New | Structures |
|---|---|---|
| Moon | — | Crashed Lander (plains, hills, crater fields) |
| Mars | — | Olympus Survey Camp (highlands, peaks, dunes) |
| Mercury | — | Polar Ice Bunker (buried; look for a small stone hut with a ladder shaft) |
| Phobos | World, tier 5. Iridium, carbonaceous regolith | Stickney Fuel Depot (Stickney crater biome), Groove Survey Drill |
| Deimos | World, tier 5. Iridium, regolith glass | Listening Post (the vault opens with a button hidden on the side wall) |
| Ceres | World, tier 7. Platinum, salt crust, ammonia ice, brine lakes in caves | Occator Salt Works, Ahuna Cryo-Vent Outpost |

New items: Space Log, Survey Log, Data Core, raw/ingot/block iridium and platinum, Iridium Nozzle, Radiation Plating.

## Why go to each new world

| World | Reward |
|---|---|
| Phobos | **Iridium tools.** Mining level above diamond, 2400 durability, speed 10. Craft them from iridium ingots on titanium sheets. The Stickney Fuel Depot hides a free Iridium Pickaxe. |
| Deimos | **Signal Scanner.** Right-click: name, distance and direction of the nearest structure in the world you're in (works on the Moon and Mars too). One is in the Listening Post vault, and more can be crafted from a Data Core, iridium, redstone and a compass. |
| Ceres | **Ore doubling.** In a heated Create mixer, 2 crushed ore + 1 Ammonia Ice = 4 crushed ore (iron, gold, copper, zinc, tungsten). Ammonia Ice only exists on Ceres. |

## Changes in 0.1.3

- Walls, ceilings and roofs use solid blocks (polished andesite, industrial iron, waxed copper tiles and shingles, Create's cut stones) instead of framed casings and girder trims. Girders remain only in real frameworks: the gantry, drill rigs and masts.

## Changes in 0.1.2

- Buildings reshaped: curved-roof habs, domes, octagonal towers and halls instead of boxes.
- Stickney gantry ladder faces the right way (it now climbs an iron spine).
- Occator Salt Works door moved to the south end, clear of the pipes.
- Stickney's control tower has a second floor with a telescope.

## Changes in 0.1.1

- Phobos and Deimos biomes now change every few hundred blocks instead of every few thousand (you'd only ever seen one).
- Mobs spawn on Phobos, Deimos and Ceres (Northstar's mobs need their blocks tagged as natural ground).
- Spawners in structures now work in lit rooms.
- All 8 structures rebuilt with Create machinery and Northstar computers, and placed after terrain features so nothing grows through them (that was the bunker ladder).
- Survey Logs open straight to their text when right-clicked, and are no longer used up. Data Cores open the entry they decode.

## The Space Log

- Every player gets one the first time they join. It can also be crafted from a book and a compass.
- Landing in a world (by rocket, portal or command) adds it to the log, shows a toast and plays a page-turn sound.
- The Worlds tab lists every world you've landed on, plus the next stops ("?") with a hint on how to reach them.
- The Transmissions tab holds Survey Logs and Data Cores you've found in structure chests. Right-clicking one opens its text and adds it to the log.
- Controls: click entries, use the mouse wheel on either page, the up/down (or W/S) keys to change entry, and Tab or left/right to switch tabs.

## Commands (op level 2)

```
/nsb tp <planet> [player]          teleport to a world (suggests only worlds that exist)
/nsb log unlock <planet|all> [player]
/nsb log transmissions [player]    grant every transmission
/nsb log reset [player]
/nsb book [player]
```

To find structures, use vanilla locate, e.g. `/locate structure northstar_beyond:stickney_fuel_depot`.
The other structure ids are `crashed_lander`, `olympus_survey_camp`, `polar_ice_bunker`, `groove_survey_drill`, `deimos_listening_post`, `occator_salt_works` and `ahuna_cryo_vent`.

## Things to check on first launch

1. **Rocket travel to Phobos, Deimos and Ceres.** The mod overrides Northstar's own `phobos.json`, `deimos.json` and `ceres.json` planet files to give them a science requirement and a navigator icon. If they still show as unreachable in the Interplanetary Navigator, Northstar's copies are winning the load order. Tell me and I'll switch to a different approach. `/nsb tp` works either way.
2. **Structure looks.** The structures are generated from code and are deliberately simple. If you build better versions in-game with structure blocks, send me the `.nbt` files and I'll swap them in with the same names.

## Known limits (planned for later)

- Progression gates are hints for now. Northstar's science tiers decide what you can reach. The Iridium Nozzle and Radiation Plating are craftable, but nothing in Northstar requires them yet.
- Data Cores give experience and lore instead of research science, because that needs Northstar's internal API.
- Special hazards (meteor showers, cryovolcano eruptions) aren't in this batch.
- Tiny moons use a playable minimum gravity of 0.4 m/s².

`tools/` has the Python scripts that generated the data, textures and structures.
