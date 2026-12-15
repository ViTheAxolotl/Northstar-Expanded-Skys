"""Structure templates (Create-heavy), placement JSON and chest loot for batch 1.
Usage: python3 -I gen_structures.py <project_dir>"""
import json, math, os, random, sys
import nbtlib
from nbtlib import Compound, List, Int, String, Byte, Short

OUT = sys.argv[1]
RES = os.path.join(OUT, "src/main/resources")
M = "northstar_beyond"
C = "create:"
NSB = "northstar:"
DATA_VERSION = 3465  # 1.20.1


def w(path, obj):
    p = os.path.join(RES, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, indent=2)


OPP = {"north": "south", "south": "north", "east": "west", "west": "east", "up": "down", "down": "up"}
STEP = {"north": (0, 0, -1), "south": (0, 0, 1), "east": (1, 0, 0), "west": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}


# Walls, ceilings and trims use solid blocks: no framed casings and no girders.
SOLID = {
    "create:railway_casing": "create:industrial_iron_block",
    "create:andesite_casing": "create:polished_cut_andesite",
    "create:copper_casing": "create:waxed_copper_tiles",
    "create:brass_casing": "create:polished_cut_ochrum",
    "create:metal_girder": "create:polished_cut_deepslate",
    "create:copper_shingles": "create:waxed_copper_shingles",
}
solid = lambda b: SOLID.get(b, b) if b else b


class T:
    """Voxel canvas. Unset cells are structure void (terrain kept)."""

    def __init__(self, sx, sy, sz, seed=1):
        self.size = (sx, sy, sz)
        self.cells, self.nbt = {}, {}
        self.r = random.Random(seed)

    def set(self, px, py, pz, name, **props):
        if 0 <= px < self.size[0] and 0 <= py < self.size[1] and 0 <= pz < self.size[2]:
            self.cells[(px, py, pz)] = (name, tuple(sorted((k, str(v).lower() if isinstance(v, bool) else str(v)) for k, v in props.items())))
            self.nbt.pop((px, py, pz), None)

    def get(self, x, y, z):
        c = self.cells.get((x, y, z))
        return c[0] if c else None

    def box(self, x0, y0, z0, x1, y1, z1, name, **p):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, name, **p)

    def room(self, x0, y0, z0, x1, y1, z1, wall, floor=None, roof=None, corner=None):
        """Hollow box: clears the inside, then floor, roof, walls and optional corner posts."""
        wall, roof, corner = solid(wall), solid(roof), solid(corner)
        self.box(x0, y0, z0, x1, y1, z1, "minecraft:air")
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    edge_x, edge_z = x in (x0, x1), z in (z0, z1)
                    if y == y0:
                        self.set(x, y, z, floor or wall)
                    elif y == y1:
                        self.set(x, y, z, roof or wall)
                    elif edge_x and edge_z and corner:
                        self.set(x, y, z, corner)
                    elif edge_x or edge_z:
                        self.set(x, y, z, wall)

    def windows(self, x0, z0, x1, z1, y, every=3, name=C + "industrial_iron_window"):
        for x in range(x0 + 2, x1 - 1, every):
            self.set(x, y, z0, name); self.set(x, y, z1, name)
        for z in range(z0 + 2, z1 - 1, every):
            self.set(x0, y, z, name); self.set(x1, y, z, name)

    def door(self, x, y, z):
        self.set(x, y, z, "minecraft:air"); self.set(x, y + 1, z, "minecraft:air")

    def disc(self, cx, y, cz, r, name, hollow=False, **p):
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.35 and (not hollow or d > r - 0.75):
                    self.set(x, y, z, name, **p)

    # --- curved and angled shells ---
    def shell(self, inside, bbox, wall, roof=None, roof_y=None, floor=None, trim=None, trim_every=0, trim_axis="z"):
        """Builds the skin of any shape. inside(x, y, z) says which cells belong to it; the bottom layer is
        floor, cells with an outside neighbour are wall (or roof from roof_y up), the rest is cleared.
        trim_every > 0 swaps every Nth slice along trim_axis for the trim block, as ribs."""
        x0, y0, z0, x1, y1, z1 = bbox
        wall, roof, trim, floor = solid(wall), solid(roof), solid(trim), solid(floor)
        cells = {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1) if inside(x, y, z)}
        skin = set()
        for (x, y, z) in cells:
            if y == y0:
                self.set(x, y, z, floor or wall)
                continue
            nbrs = ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y, z + 1), (x, y, z - 1))
            if any(n not in cells for n in nbrs):
                block = roof if roof and roof_y is not None and y >= roof_y else wall
                coord = x if trim_axis == "x" else z
                if trim and trim_every and coord % trim_every == 0:
                    block = trim
                self.set(x, y, z, block)
                skin.add((x, y, z))
            else:
                self.set(x, y, z, "minecraft:air")
        self.last_skin = skin
        return cells

    def skin_windows(self, y, every, name=None, axis="z"):
        """Puts windows into side-facing skin cells at height y."""
        name = name or C + "industrial_iron_window"
        for (x, yy, z) in sorted(self.last_skin):
            if yy == y and ((x if axis == "x" else z) % every == 0):
                self.set(x, y, z, name)

    def put(self, x, y, z, name, **props):
        """Furniture: refuses to overwrite a wall, so nothing punches holes in the hull."""
        assert self.get(x, y, z) in (None, "minecraft:air"), f"({x},{y},{z}) is {self.get(x, y, z)}"
        self.set(x, y, z, name, **props)

    # --- Create pieces ---
    def tank(self, x, z, y0, h, window=True):
        for i in range(h):
            shape = "window" if window and 0 < i < h - 1 else "plain"
            self.set(x, y0 + i, z, C + "fluid_tank", bottom=i == 0, top=i == h - 1, shape=shape)

    def vgirder(self, x, z, y0, y1):
        for y in range(y0, y1 + 1):
            self.set(x, y, z, C + "metal_girder", x=False, z=False, top=False, bottom=False)

    def hgirder(self, x0, z0, x1, z1, y):
        along_x = z0 == z1
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                self.set(x, y, z, C + "metal_girder", x=along_x, z=not along_x, top=False, bottom=False)

    def pipe(self, x, y, z, *dirs):
        props = {d: d in dirs for d in ("north", "south", "east", "west", "up", "down")}
        self.set(x, y, z, C + "fluid_pipe", **props)

    def pipe_run(self, a, b):
        """Straight pipe between two points (inclusive), with open ends along the run."""
        (x0, y0, z0), (x1, y1, z1) = a, b
        if x0 != x1:
            for x in range(min(x0, x1), max(x0, x1) + 1): self.pipe(x, y0, z0, "east", "west")
        elif z0 != z1:
            for z in range(min(z0, z1), max(z0, z1) + 1): self.pipe(x0, y0, z, "north", "south")
        else:
            for y in range(min(y0, y1), max(y0, y1) + 1): self.pipe(x0, y, z0, "up", "down")

    def shaft(self, x, y, z, axis): self.set(x, y, z, C + "shaft", axis=axis)
    def cog(self, x, y, z, axis, large=False): self.set(x, y, z, C + ("large_cogwheel" if large else "cogwheel"), axis=axis)

    def ladder(self, x, z, y0, y1, facing):
        for y in range(y0, y1 + 1):
            self.set(x, y, z, C + "andesite_ladder", facing=facing, waterlogged=False)

    def chest(self, x, y, z, loot, facing="north", barrel=False):
        assert self.get(x, y, z) in (None, "minecraft:air"), f"chest at ({x},{y},{z}) hits {self.get(x, y, z)}"
        if barrel:
            self.set(x, y, z, "minecraft:barrel", facing="up", open=False)
        else:
            self.set(x, y, z, "minecraft:chest", facing=facing, type="single", waterlogged=False)
        self.nbt[(x, y, z)] = {"id": "minecraft:barrel" if barrel else "minecraft:chest", "LootTable": f"{M}:chests/{loot}"}

    def spawner(self, x, y, z, entity):
        self.set(x, y, z, "minecraft:spawner")
        rules = {"block_light_limit": {"min_inclusive": 0, "max_inclusive": 15},
                 "sky_light_limit": {"min_inclusive": 0, "max_inclusive": 15}}
        self.nbt[(x, y, z)] = {"id": "minecraft:mob_spawner",
                               "SpawnData": {"entity": {"id": entity}, "custom_spawn_rules": rules},
                               "Delay": ("s", 20), "MinSpawnDelay": ("s", 200), "MaxSpawnDelay": ("s", 500), "SpawnCount": ("s", 2),
                               "MaxNearbyEntities": ("s", 4), "RequiredPlayerRange": ("s", 16), "SpawnRange": ("s", 4)}

    def scatter(self, names, n, x0, z0, x1, z1, y):
        for _ in range(n):
            x, z = self.r.randint(x0, x1), self.r.randint(z0, z1)
            if self.get(x, y, z) in (None, "minecraft:air"):
                name = self.r.choice(names)
                if name in (C + "shaft", C + "cogwheel"):
                    self.set(x, y, z, name, axis=self.r.choice(("x", "z")))
                else:
                    self.set(x, y, z, name)

    def save(self, name):
        palette, index = [], {}
        blocks = List[Compound]()
        for (x, y, z), state in sorted(self.cells.items()):
            if state not in index:
                index[state] = len(palette)
                pc = Compound({"Name": String(state[0])})
                if state[1]:
                    pc["Properties"] = Compound({k: String(v) for k, v in state[1]})
                palette.append(pc)
            b = Compound({"pos": List[Int]([Int(x), Int(y), Int(z)]), "state": Int(index[state])})
            if (x, y, z) in self.nbt:
                b["nbt"] = to_nbt(self.nbt[(x, y, z)])
            blocks.append(b)
        root = Compound({"DataVersion": Int(DATA_VERSION), "size": List[Int]([Int(s) for s in self.size]),
                         "palette": List[Compound](palette), "blocks": blocks, "entities": List[Compound]()})
        path = os.path.join(RES, f"data/{M}/structures/{name}.nbt")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        nbtlib.File(root).save(path, gzipped=True)
        return len(self.cells)


def to_nbt(v):
    if isinstance(v, tuple) and v[0] == "s":
        return Short(v[1])
    if isinstance(v, dict):
        return Compound({k: to_nbt(x) for k, x in v.items()})
    if isinstance(v, bool):
        return Byte(int(v))
    if isinstance(v, int):
        return Int(v)
    return String(v)



def octo(cx, cz, a):
    """Octagon footprint with half-width a."""
    return lambda x, z: abs(x - cx) <= a and abs(z - cz) <= a and abs(x - cx) + abs(z - cz) <= a + a // 2 + 1

LAMP = NSB + "glowstone_lamp"
SEA = "minecraft:sea_lantern"
DEBRIS = [C + "shaft", C + "cogwheel", C + "andesite_alloy_block", C + "andesite_casing", "minecraft:iron_bars", C + "industrial_iron_block"]
sizes = {}

# =============================================================== Moon: Crashed Lander
t = T(19, 13, 19, 11)
t.disc(9, 0, 9, 9, NSB + "moon_sand")
for i in range(26):
    a, r = t.r.random() * 6.28, t.r.uniform(3, 9)
    t.set(int(9 + r * math.cos(a)), 0, int(9 + r * math.sin(a)), "minecraft:black_concrete_powder")
def lander(x, y, z):
    a = 4 if y <= 7 else {8: 3, 9: 2, 10: 1}.get(y, -1)
    return a >= 0 and octo(9, 9, a)(x, z)
t.shell(lander, (4, 2, 4, 14, 10, 14), C + "railway_casing", roof=C + "copper_casing", roof_y=8, floor=C + "industrial_iron_block")
t.skin_windows(5, 2, C + "framed_glass")
t.set(9, 11, 9, NSB + "rocket_thruster"); t.set(9, 12, 9, "minecraft:lightning_rod")
for lx, lz in ((4, 4), (14, 4), (4, 14)):  # three landing legs; the fourth snapped off
    t.vgirder(lx, lz, 1, 4); t.set(lx, 0, lz, C + "andesite_casing")
t.hgirder(14, 15, 17, 15, 1); t.set(17, 1, 16, C + "andesite_casing")
t.set(9, 1, 9, C + "encased_fan", facing="down"); t.set(8, 1, 9, C + "fluid_tank", bottom=True, top=True, shape="plain"); t.set(10, 1, 9, C + "fluid_tank", bottom=True, top=True, shape="plain")
for (bx, by, bz) in ((12, 6, 12), (12, 7, 12), (11, 7, 13), (13, 6, 11), (12, 8, 11)):  # hull breach
    t.set(bx, by, bz, "minecraft:air")
t.door(9, 3, 5)
t.set(9, 0, 5, C + "polished_cut_andesite"); t.set(9, 1, 5, C + "polished_cut_andesite")
t.ladder(9, 4, 1, 2, "north")  # attached to the hull at z=5
for x in (8, 10):
    t.put(x, 3, 12, C + "white_seat")
t.put(9, 4, 12, C + "display_board", facing="north", up=False, down=False, waterlogged=False)
t.chest(6, 3, 11, "crashed_lander", facing="east")
t.put(6, 3, 7, C + "red_toolbox", facing="east", waterlogged=False)
t.put(12, 3, 7, C + "copper_backtank", facing="west", waterlogged=False)
t.put(9, 7, 9, LAMP); t.put(12, 3, 10, "minecraft:cobweb")
t.scatter(DEBRIS, 14, 0, 0, 18, 18, 1)
sizes["crashed_lander"] = t.save("moon/crashed_lander")

# =============================================================== Mars: Olympus Survey Camp
t = T(25, 18, 21, 12)
t.box(0, 0, 0, 24, 0, 20, "minecraft:air")
t.box(1, 0, 1, 23, 0, 19, C + "cut_andesite_bricks")
t.box(2, 0, 2, 22, 0, 18, NSB + "martian_steel_plating")
# lab: a curved-roof hab along x
lab = lambda x, y, z: 2 <= x <= 11 and ((z - 5) / 4.6) ** 2 + ((y - 1) / 5.6) ** 2 <= 1 and y >= 1
tube = lambda x, y, z: 11 <= x <= 13 and ((z - 5) / 2.3) ** 2 + ((y - 1) / 3.3) ** 2 <= 1 and y >= 1
dome = lambda x, y, z: (x - 17) ** 2 + (z - 5) ** 2 <= 4.6 ** 2 and y >= 1 and (y <= 3 or (x - 17) ** 2 + (z - 5) ** 2 + 1.4 * (y - 3) ** 2 <= 4.6 ** 2)
t.shell(tube, (11, 1, 2, 13, 5, 8), C + "copper_casing", floor=C + "railway_casing")
t.shell(lab, (2, 1, 0, 11, 8, 10), C + "copper_casing", roof=C + "copper_shingles", roof_y=4, floor=C + "industrial_iron_block", trim=C + "brass_casing", trim_every=3, trim_axis="x")
t.skin_windows(3, 2, axis="x")
t.shell(dome, (12, 1, 0, 22, 9, 10), C + "copper_casing", roof=C + "copper_shingles", roof_y=4, floor=C + "industrial_iron_block")
t.skin_windows(3, 2)
for x in (11, 12, 13):
    t.set(x, 2, 5, "minecraft:air"); t.set(x, 3, 5, "minecraft:air")
t.put(3, 2, 3, C + "schematic_table", facing="south")
t.put(5, 2, 4, C + "depot"); t.put(5, 4, 4, C + "mechanical_press", facing="south")
t.put(7, 2, 4, C + "blaze_burner"); t.put(7, 3, 4, C + "basin", facing="down"); t.put(7, 5, 4, C + "mechanical_mixer")
t.put(6, 5, 4, C + "shaft", axis="x"); t.put(5, 5, 4, C + "cogwheel", axis="x")
t.chest(3, 2, 7, "olympus_survey_camp", facing="east")
t.put(4, 2, 7, C + "blue_toolbox", facing="north", waterlogged=False)
t.put(9, 2, 7, NSB + "computer_rack", facing="north")
t.set(6, 6, 5, LAMP)
for x in (15, 17, 19):
    t.put(x, 2, 7, C + "red_seat")
t.chest(20, 2, 3, "olympus_supplies", barrel=True)
t.set(17, 7, 5, LAMP)
# survey drill driven by a windmill
t.vgirder(4, 14, 1, 12); t.vgirder(8, 14, 1, 12); t.vgirder(4, 18, 1, 12); t.vgirder(8, 18, 1, 12)
t.hgirder(4, 14, 8, 14, 12); t.hgirder(4, 18, 8, 18, 12)
t.set(6, 13, 16, C + "windmill_bearing", facing="up")
for y in range(14, 18):
    t.set(6, y, 16, C + "sail_frame", facing="up")
for d in (1, 2, 3):
    for dx, dz in ((d, 0), (-d, 0), (0, d), (0, -d)):
        t.set(6 + dx, 16, 16 + dz, C + "white_sail", facing="up")
for y in range(3, 13):
    t.shaft(6, y, 16, "y")
t.set(6, 2, 16, C + "gearbox", axis="y"); t.set(6, 1, 16, C + "mechanical_drill", facing="down", waterlogged=False)
t.set(6, 0, 16, NSB + "mars_deep_titanium_ore"); t.set(5, 0, 16, NSB + "mars_iron_ore")
t.set(7, 2, 16, C + "item_vault", axis="x", large=False)
# comms mast and fuel tanks
t.vgirder(20, 16, 1, 14); t.set(20, 15, 16, C + "nixie_tube", double_face="floor", facing="north", waterlogged=False); t.set(20, 16, 16, "minecraft:lightning_rod")
t.tank(14, 15, 1, 4); t.tank(16, 15, 1, 4); t.pipe_run((14, 5, 16), (14, 5, 17)); t.pipe_run((15, 5, 15), (15, 5, 15))
t.pipe(15, 5, 15, "east", "west")
for x in range(1, 24, 2):
    t.set(x, 1, 19, C + "andesite_bars", north=False, south=False, east=True, west=True)
t.scatter(DEBRIS + ["minecraft:barrel"], 8, 11, 10, 23, 19, 1)
sizes["olympus_survey_camp"] = t.save("mars/olympus_survey_camp")

# =============================================================== Mercury: Polar Ice Bunker (buried)
H = 24
t = T(15, H, 15, 13)
WALL, FLOOR = C + "small_andesite_bricks", C + "polished_cut_andesite"
t.room(0, 0, 0, 14, 7, 14, WALL, floor=FLOOR, roof=C + "cut_andesite_bricks", corner=C + "andesite_casing")
t.box(1, 1, 1, 13, 1, 13, FLOOR)
# cold storage: blue ice racks, vaults and cooling fans
for x in (2, 4):
    for z in range(2, 7):
        t.box(x, 2, z, x, 4, z, "minecraft:blue_ice")
for z in (9, 11):
    t.set(2, 2, z, C + "item_vault", axis="x", large=False); t.set(3, 2, z, C + "item_vault", axis="x", large=False)
for x in (8, 10, 12):
    t.set(x, 6, 1, C + "encased_fan", facing="south")
t.pipe_run((1, 6, 4), (13, 6, 4))
t.tank(12, 9, 2, 4); t.tank(12, 11, 2, 4)
t.set(11, 5, 13, C + "nixie_tube", double_face="wall", facing="north", waterlogged=False)
t.chest(8, 2, 13, "polar_ice_bunker", facing="north")
t.chest(12, 2, 6, "bunker_tungsten", facing="west")
t.set(9, 2, 13, C + "white_toolbox", facing="north", waterlogged=False)
for x, z in ((4, 9), (9, 4), (10, 9)):
    t.set(x, 6, z, SEA)
# shaft: column at (7,7) with the ladder on its south wall side
LX, LZ = 7, 7
t.box(LX - 1, 2, LZ - 1, LX + 1, 6, LZ - 1, WALL)  # pillar behind the ladder inside the room
for y in range(7, H):
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if (dx, dz) != (0, 0):
                t.set(LX + dx, y, LZ + dz, WALL)
t.ladder(LX, LZ, 2, H - 4, "south")  # wall is at z-1
# surface hut
HY = H - 5
def hut(x, y, z):
    a = 3 if y <= HY + 2 else {HY + 3: 2, HY + 4: 1}.get(y, -1)
    return a >= 0 and octo(LX, LZ, a)(x, z)
t.shell(hut, (LX - 3, HY, LZ - 3, LX + 3, H - 1, LZ + 3), C + "andesite_casing", roof=C + "copper_shingles", roof_y=HY + 3, floor=FLOOR)
t.skin_windows(HY + 2, 2, C + "framed_glass")
t.set(LX, HY, LZ - 1, WALL); t.set(LX, HY + 1, LZ - 1, WALL); t.ladder(LX, LZ, HY, HY + 1, "south")
t.door(LX - 3, HY + 1, LZ + 1)
t.set(LX + 1, HY + 3, LZ + 1, LAMP)
sizes["polar_ice_bunker"] = t.save("mercury/polar_ice_bunker")

# =============================================================== Phobos: Stickney Fuel Depot
t = T(29, 16, 23, 14)
t.box(0, 0, 0, 28, 0, 22, C + "cut_andesite_bricks")
t.box(1, 0, 1, 15, 0, 15, C + "railway_casing")  # launch pad
for i in range(1, 16):
    for x, z in ((i, 1), (i, 15), (1, i), (15, i)):
        if (x + z) % 2 == 0:
            t.set(x, 0, z, "minecraft:yellow_concrete")
t.disc(8, 0, 8, 3, "minecraft:black_concrete")
# gantry tower beside the pad
for y in range(1, 15):
    t.set(17, y, 8, C + "metal_girder", x=False, z=False, top=False, bottom=False)
    t.set(17, y, 10, C + "metal_girder", x=False, z=False, top=False, bottom=False)
for y in (5, 10, 14):
    t.hgirder(17, 8, 17, 10, y); t.hgirder(14, 9, 16, 9, y)
t.box(17, 1, 9, 17, 14, 9, C + "industrial_iron_block")
t.ladder(18, 9, 1, 14, "east")  # attached to the iron spine at x=17
t.set(17, 15, 9, SEA)
# tank farm, piped to the pad
for tx, tz in ((21, 2), (24, 2), (21, 5), (24, 5)):
    t.tank(tx, tz, 1, 6)
t.pipe_run((22, 6, 2), (23, 6, 2)); t.pipe_run((22, 6, 5), (23, 6, 5)); t.pipe_run((21, 7, 3), (21, 7, 4)); t.pipe_run((24, 7, 3), (24, 7, 4))
t.set(20, 1, 3, C + "mechanical_pump", facing="west"); t.pipe_run((16, 1, 3), (19, 1, 3)); t.pipe(15, 1, 3, "east", "south")
t.set(19, 2, 2, C + "steam_engine", face="wall", facing="west", waterlogged=False)
t.set(25, 1, 8, C + "fluid_valve", axis_along_first=False, enabled=False, facing="north", waterlogged=False)
# control tower: octagonal, two floors, stepped copper roof
def tower(x, y, z):
    a = 4 if y <= 9 else {10: 3, 11: 2, 12: 1}.get(y, -1)
    return a >= 0 and octo(23, 16, a)(x, z)
t.shell(tower, (19, 1, 12, 27, 12, 20), C + "brass_casing", roof=C + "copper_shingles", roof_y=10, floor=C + "industrial_iron_block", trim=C + "railway_casing", trim_every=4, trim_axis="x")
t.skin_windows(3, 2); t.skin_windows(7, 1)
t.door(19, 2, 16); t.door(19, 2, 17)
# upper floor with a ladder up the central pillar
for x in range(19, 28):
    for z in range(12, 21):
        if t.get(x, 6, z) == "minecraft:air":
            t.set(x, 6, z, C + "industrial_iron_block")
t.box(23, 2, 16, 23, 6, 16, C + "industrial_iron_block")
t.set(24, 6, 16, "minecraft:air"); t.ladder(24, 16, 2, 6, "east")
t.put(26, 2, 15, C + "display_board", facing="west", up=False, down=False, waterlogged=False)
for z in (14, 18):
    t.put(25, 2, z, C + "black_seat"); t.put(26, 2, z, NSB + "computer_rack", facing="west")
t.chest(21, 2, 19, "stickney_fuel_depot", facing="north")
t.chest(22, 2, 19, "stickney_fuel_tanks", barrel=True)
t.put(20, 2, 14, C + "orange_toolbox", facing="east", waterlogged=False)
t.spawner(22, 2, 13, NSB + "frozen_zombie")
t.put(25, 7, 13, C + "schematic_table", facing="south")
t.put(21, 7, 16, NSB + "telescope", facing="west")
for x, z in ((22, 18), (25, 18)):
    t.put(x, 7, z, C + "black_seat")
t.set(23, 9, 16, LAMP); t.set(21, 5, 17, LAMP)
t.scatter(DEBRIS, 10, 1, 17, 17, 22, 1)
sizes["stickney_fuel_depot"] = t.save("phobos/stickney_fuel_depot")

# =============================================================== Phobos: Groove Survey Drill
t = T(11, 18, 11, 15)
t.box(0, 3, 0, 10, 3, 10, C + "andesite_scaffolding", bottom=True)
t.box(3, 3, 3, 7, 3, 7, "minecraft:air")
for x, z in ((1, 1), (9, 1), (1, 9), (9, 9)):
    t.vgirder(x, z, 0, 16)
for y in (8, 13, 16):
    t.hgirder(1, 1, 9, 1, y); t.hgirder(1, 9, 9, 9, y); t.hgirder(1, 1, 1, 9, y); t.hgirder(9, 1, 9, 9, y)
# drill string: hand crank on top, shafts down to an exposed drill head in a dug pit
t.set(5, 17, 5, C + "hand_crank", facing="up", waterlogged=False)
t.set(5, 16, 5, C + "large_cogwheel", axis="y"); t.set(4, 16, 4, C + "cogwheel", axis="y")
for y in range(4, 16):
    t.shaft(5, y, 5, "y")
t.set(5, 3, 5, C + "gearbox", axis="y")
t.box(3, 0, 3, 7, 2, 7, "minecraft:air")
t.box(3, 0, 3, 7, 0, 7, M + ":phobos_iridium_ore")
t.set(4, 0, 4, M + ":carbonaceous_regolith"); t.set(6, 0, 6, M + ":phobos_deep_iridium_ore")
t.shaft(5, 2, 5, "y"); t.set(5, 1, 5, C + "mechanical_drill", facing="down", waterlogged=False)
for y in range(0, 4):
    t.set(10, y, 5, C + "andesite_ladder", facing="east", waterlogged=False)
t.set(9, 0, 5, C + "polished_cut_andesite"); t.set(9, 1, 5, C + "polished_cut_andesite"); t.set(9, 2, 5, C + "andesite_casing")
t.chest(2, 4, 8, "groove_survey_drill", facing="east")
t.set(8, 4, 8, C + "cyan_toolbox", facing="west", waterlogged=False)
t.set(8, 4, 2, C + "item_vault", axis="z", large=False)
t.set(2, 4, 2, SEA)
sizes["groove_survey_drill"] = t.save("phobos/groove_survey_drill")

# =============================================================== Deimos: Listening Post
t = T(23, 24, 23, 16)
t.box(0, 0, 0, 22, 0, 22, C + "cut_andesite_bricks")
base = lambda x, y, z: y <= 6 and octo(11, 11, 7)(x, z)
t.shell(base, (4, 0, 4, 18, 6, 18), C + "andesite_casing", roof=C + "railway_casing", roof_y=6, floor=C + "polished_cut_andesite", trim=C + "metal_girder", trim_every=7, trim_axis="x")
t.skin_windows(3, 3)
tier = lambda x, y, z: 6 <= y <= 10 and octo(11, 11, 3 if y < 10 else 2)(x, z)
t.shell(tier, (8, 6, 8, 14, 10, 14), C + "railway_casing", floor=C + "railway_casing")
t.skin_windows(8, 2, C + "framed_glass")
t.door(11, 1, 4)
for z in (8, 11, 14):
    for x in range(6, 10):
        if t.get(x, 1, z) == "minecraft:air":
            t.set(x, 1, z, NSB + "computer_rack", facing="north")
            t.set(x, 2, z, NSB + "computer_rack", facing="north")
            t.set(x, 3, z, C + "nixie_tube", double_face="floor", facing="north", waterlogged=False)
t.set(8, 5, 11, LAMP); t.set(10, 5, 7, LAMP)
t.put(12, 1, 6, C + "white_seat"); t.put(12, 1, 5, C + "display_board", facing="south", up=False, down=False, waterlogged=False)
t.chest(13, 1, 6, "deimos_listening_post", facing="west")
t.put(6, 1, 15, NSB + "telescope", facing="east")
t.spawner(8, 1, 16, NSB + "moon_lunargrade")
t.room(13, 0, 11, 16, 5, 16, "minecraft:iron_block", floor=C + "industrial_iron_block", roof="minecraft:iron_block")
t.set(13, 1, 14, "minecraft:iron_door", facing="west", half="lower", hinge="left", open=False, powered=False)
t.set(13, 2, 14, "minecraft:iron_door", facing="west", half="upper", hinge="left", open=False, powered=False)
t.set(12, 2, 15, "minecraft:polished_blackstone_button", face="wall", facing="west", powered=False)
t.chest(15, 1, 15, "deimos_vault", facing="west")
t.put(15, 1, 12, C + "item_vault", axis="x", large=False)
t.set(14, 4, 13, SEA)
t.set(9, 7, 9, C + "white_seat"); t.set(12, 7, 13, C + "cyan_toolbox", facing="west", waterlogged=False)
# dish: bearing on a gearbox tower, sails as the reflector
for y in range(7, 12):
    t.set(11, y, 11, C + "industrial_iron_block")
t.set(11, 12, 11, C + "gearbox", axis="y")
t.set(11, 13, 11, C + "mechanical_bearing", facing="up")
for r in range(1, 7):
    y = 14 + (r * r) // 8
    for x in range(11 - r - 1, 11 + r + 2):
        for z in range(11 - r - 1, 11 + r + 2):
            d = math.hypot(x - 11, z - 11)
            if r - 0.6 < d <= r + 0.4:
                t.set(x, y, z, C + "white_sail", facing="up")
t.vgirder(11, 11, 14, 20); t.set(11, 21, 11, C + "nixie_tube", double_face="floor", facing="north", waterlogged=False)
t.set(11, 22, 11, "minecraft:lightning_rod")
for cx, cz in ((1, 1), (21, 1), (1, 21), (21, 21)):
    t.vgirder(cx, cz, 1, 6); t.set(cx, 7, cz, SEA)
sizes["deimos_listening_post"] = t.save("deimos/listening_post")

# =============================================================== Ceres: Occator Salt Works
t = T(29, 14, 23, 17)
t.box(0, 0, 0, 28, 0, 22, f"{M}:ceres_salt_crust")
for px, pz in ((1, 1), (7, 1), (1, 7), (7, 7), (1, 13), (7, 13)):
    t.box(px, 0, pz, px + 4, 0, pz + 4, C + "cut_andesite_bricks")
    t.box(px + 1, 0, pz + 1, px + 3, 0, pz + 3, NSB + "brine", level=0)
    t.set(px + 2, 1, pz + 4, C + "mechanical_pump", facing="south")
t.pipe_run((3, 2, 5), (14, 2, 5)); t.pipe_run((3, 2, 11), (14, 2, 11)); t.pipe_run((3, 2, 17), (14, 2, 17))
t.pipe_run((15, 2, 5), (15, 2, 17))  # trunk along the outside of the west wall
# processing hall: a long curved-roof hall with brass ribs
hall = lambda x, y, z: 2 <= z <= 20 and ((x - 21.5) / 6.0) ** 2 + (y / 7.2) ** 2 <= 1 and y >= 0
t.shell(hall, (15, 0, 2, 28, 8, 20), C + "copper_casing", roof=C + "copper_shingles", roof_y=4, floor=C + "industrial_iron_block", trim=C + "brass_casing", trim_every=4, trim_axis="z")
t.skin_windows(3, 3)
t.door(21, 1, 20); t.door(22, 1, 20)
t.set(16, 2, 11, C + "fluid_valve", axis_along_first=False, enabled=False, facing="east", waterlogged=False)
t.tank(19, 4, 1, 4); t.tank(19, 6, 1, 4); t.tank(21, 4, 1, 4)
t.put(19, 1, 10, C + "blaze_burner"); t.put(19, 2, 10, C + "basin", facing="down"); t.put(19, 4, 10, C + "mechanical_mixer")
t.put(22, 1, 10, C + "millstone"); t.put(22, 2, 10, C + "cogwheel", axis="y")
t.put(24, 2, 9, C + "crushing_wheel", axis="z"); t.put(24, 2, 12, C + "crushing_wheel", axis="z")
t.put(24, 1, 14, C + "depot"); t.put(24, 3, 14, C + "mechanical_press", facing="east")
t.put(26, 2, 8, C + "encased_fan", facing="west")
for z in range(5, 18, 3):
    t.put(23, 5, z, C + "shaft", axis="z")
t.put(25, 1, 17, C + "item_vault", axis="x", large=False); t.put(26, 1, 17, C + "item_vault", axis="x", large=False)
t.chest(26, 1, 4, "occator_salt_works", facing="west")
t.chest(26, 1, 6, "occator_salt_stock", barrel=True)
t.spawner(20, 1, 16, NSB + "frozen_zombie")
t.set(21, 7, 6, LAMP); t.set(21, 7, 15, LAMP)
t.vgirder(27, 21, 1, 12); t.set(27, 13, 21, SEA)
sizes["occator_salt_works"] = t.save("ceres/occator_salt_works")

# =============================================================== Ceres: Ahuna Cryo-Vent Outpost
t = T(17, 13, 17, 18)
t.disc(8, 0, 8, 8, f"{M}:ammonia_ice")
t.disc(8, 1, 8, 7, C + "polished_cut_andesite", hollow=True)
for y in range(2, 9):
    r = int(round(math.sqrt(max(0, 49 - (y - 1) ** 2))))
    t.disc(8, y, 8, r, C + "framed_glass" if y > 2 else C + "polished_cut_andesite", hollow=True)
    if r > 1:
        t.disc(8, y, 8, r - 1, "minecraft:air")
t.disc(8, 1, 8, 6, C + "polished_cut_andesite")
t.door(8, 2, 1); t.set(8, 1, 1, C + "polished_cut_andesite")
# geothermal boiler over the vent
t.set(8, 1, 8, "minecraft:magma_block")
t.set(8, 2, 8, C + "fluid_tank", bottom=True, top=False, shape="plain"); t.set(8, 3, 8, C + "fluid_tank", bottom=False, top=False, shape="window"); t.set(8, 4, 8, C + "fluid_tank", bottom=False, top=True, shape="plain")
t.set(9, 3, 8, C + "steam_engine", face="wall", facing="east", waterlogged=False)
t.set(10, 3, 8, C + "large_cogwheel", axis="x")
t.set(8, 5, 8, C + "steam_whistle", facing="north", powered=False, size="medium")
t.set(5, 2, 8, C + "light_blue_seat"); t.set(5, 2, 7, C + "light_blue_seat")
t.chest(11, 2, 5, "ahuna_cryo_vent", facing="west")
t.set(11, 2, 11, C + "purple_toolbox", facing="west", waterlogged=False)
t.set(4, 2, 11, NSB + "temperature_regulator", facing="north")
t.set(8, 7, 5, LAMP)
for sx, sz, h in ((0, 1, 5), (16, 3, 7), (1, 15, 6), (15, 16, 4), (16, 9, 3)):
    for y in range(1, h):
        t.set(sx, y, sz, "minecraft:packed_ice" if y < h - 1 else f"{M}:ammonia_ice")
sizes["ahuna_cryo_vent"] = t.save("ceres/ahuna_cryo_vent")

# =============================================================== placement
STRUCTS = {
    "crashed_lander": ("moon/crashed_lander", ["northstar:lunar_plains", "northstar:lunar_hills", "northstar:lunar_crater_fields"], 22, 8, 81923401, -1, "beard_thin"),
    "olympus_survey_camp": ("mars/olympus_survey_camp", ["northstar:martian_highlands", "northstar:martian_peaks", "northstar:martian_dunes"], 26, 9, 81923402, 0, "beard_thin"),
    "polar_ice_bunker": ("mercury/polar_ice_bunker", ["northstar:mercury_basins", "northstar:mercury_hills"], 24, 8, 81923403, -(H - 5), "none"),
    "stickney_fuel_depot": ("phobos/stickney_fuel_depot", [f"{M}:phobos_stickney_crater"], 18, 6, 81923404, 0, "beard_thin"),
    "groove_survey_drill": ("phobos/groove_survey_drill", [f"{M}:phobos_grooved_plains", f"{M}:phobos_regolith_fields"], 12, 4, 81923405, -3, "beard_thin"),
    "deimos_listening_post": ("deimos/listening_post", [f"{M}:deimos_smooth_plains", f"{M}:deimos_swift_crater"], 16, 6, 81923406, 0, "beard_thin"),
    "occator_salt_works": ("ceres/occator_salt_works", [f"{M}:ceres_occator_flats"], 18, 6, 81923407, 0, "beard_thin"),
    "ahuna_cryo_vent": ("ceres/ahuna_cryo_vent", [f"{M}:ceres_ahuna_highlands"], 16, 5, 81923408, 0, "beard_thin"),
}
for name, (tpl, biomes, spacing, sep, salt, sh, adapt) in STRUCTS.items():
    w(f"data/{M}/tags/worldgen/biome/has_structure/{name}.json", {"replace": False, "values": biomes})
    w(f"data/{M}/worldgen/template_pool/{name}.json", {"fallback": "minecraft:empty", "elements": [{"weight": 1, "element": {
        "element_type": "minecraft:single_pool_element", "location": f"{M}:{tpl}",
        "processors": {"processors": []}, "projection": "rigid"}}]})
    # top_layer_modification: placed after ores, clusters and crystals so nothing grows into the structure
    w(f"data/{M}/worldgen/structure/{name}.json", {
        "type": "minecraft:jigsaw", "biomes": f"#{M}:has_structure/{name}", "step": "top_layer_modification", "spawn_overrides": {},
        "terrain_adaptation": adapt, "start_pool": f"{M}:{name}", "size": 1, "start_height": {"absolute": sh},
        "project_start_to_heightmap": "WORLD_SURFACE_WG", "max_distance_from_center": 80, "use_expansion_hack": False})
    w(f"data/{M}/worldgen/structure_set/{name}.json", {
        "structures": [{"structure": f"{M}:{name}", "weight": 1}],
        "placement": {"type": "minecraft:random_spread", "spacing": spacing, "separation": sep, "salt": salt}})
w(f"data/{M}/tags/worldgen/structure/scannable.json", {"replace": False, "values": [f"{M}:{n}" for n in STRUCTS] + [
    {"id": "northstar:lunar_base", "required": False}, {"id": "northstar:martian_base", "required": False}]})


# =============================================================== chest loot
def item(name, lo=1, hi=1, weight=10, extra=None):
    e = {"type": "minecraft:item", "name": name, "weight": weight}
    fns = []
    if (lo, hi) != (1, 1):
        fns.append({"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": lo, "max": hi}})
    if extra:
        fns += extra
    if fns:
        e["functions"] = fns
    return e


def log(entry):
    return {"type": "minecraft:item", "name": f"{M}:survey_log",
            "functions": [{"function": "minecraft:set_nbt", "tag": "{Entry:\"%s\"}" % entry}]}


def chest(name, guaranteed, pool, rolls=(3, 6)):
    pools = [{"rolls": 1, "entries": [g]} for g in guaranteed]
    pools.append({"rolls": {"type": "minecraft:uniform", "min": rolls[0], "max": rolls[1]}, "entries": pool})
    w(f"data/{M}/loot_tables/chests/{name}.json", {"type": "minecraft:chest", "pools": pools})


food = [item("minecraft:bread", 1, 4, 8), item("minecraft:cooked_beef", 1, 3, 5), item("northstar:martian_strawberry", 1, 3, 4)]
create_bits = [item("create:andesite_alloy", 2, 8, 8), item("create:brass_ingot", 1, 4, 5), item("create:precision_mechanism", 1, 1, 2),
               item("create:electron_tube", 1, 3, 4), item("create:cogwheel", 2, 6, 6), item("create:shaft", 4, 12, 6)]
chest("crashed_lander", [log("lander_log")], food + create_bits + [
    item("northstar:titanium_ingot", 1, 3, 8), item("northstar:circuit", 1, 2, 4), item("northstar:oxygen_bucket", 1, 1, 3),
    item("northstar:iron_space_suit_helmet", 1, 1, 1), item("northstar:broken_iron_space_suit_chestpiece", 1, 1, 2),
    item("northstar:lunar_sapphire_shard", 1, 4, 5)])
chest("olympus_survey_camp", [log("olympus_log"), item(f"{M}:raw_iridium", 2, 4)], food + create_bits + [
    item("northstar:martian_steel_ingot", 1, 3, 8), item("northstar:titanium_sheet", 1, 3, 6), item("northstar:targeting_computer", 1, 1, 1),
    item("northstar:advanced_circuit", 1, 1, 2)])
chest("olympus_supplies", [], food + [item("northstar:liquid_oxygen_bucket", 1, 1, 2), item("create:andesite_alloy", 4, 12, 6),
                                      item("minecraft:iron_ingot", 2, 5, 6)], (2, 5))
chest("polar_ice_bunker", [log("bunker_log")], [
    item("minecraft:blue_ice", 2, 6, 8), item("minecraft:packed_ice", 4, 12, 8), item("northstar:tungsten_ingot", 1, 3, 6),
    item("minecraft:diamond", 1, 2, 2)] + food + create_bits)
chest("bunker_tungsten", [item("northstar:tungsten_ingot", 3, 7)], [
    item("northstar:tungsten_sheet", 1, 3, 6), item("northstar:raw_tungsten_ore", 2, 6, 8), item("minecraft:gold_ingot", 1, 4, 5)], (2, 4))
chest("stickney_fuel_depot", [log("stickney_log"), item(f"{M}:iridium_pickaxe")], food + create_bits + [
    item(f"{M}:raw_iridium", 2, 5, 8), item(f"{M}:iridium_ingot", 1, 3, 5), item("northstar:methane_bucket", 1, 1, 4),
    item("northstar:titanium_sheet", 2, 4, 6), item("northstar:rocket_combustion_chamber", 1, 1, 1)])
chest("stickney_fuel_tanks", [item("northstar:methane_bucket", 1, 2)], [
    item("northstar:liquid_hydrogen_bucket", 1, 1, 4), item("northstar:liquid_oxygen_bucket", 1, 1, 4), item("minecraft:bucket", 1, 3, 6)], (1, 3))
chest("groove_survey_drill", [log("groove_log"), item(f"{M}:raw_iridium", 3, 6)], [
    item(f"{M}:iridium_ingot", 1, 2, 6), item("minecraft:coal", 2, 8, 6), item("create:andesite_alloy", 2, 6, 6)], (2, 4))
chest("deimos_listening_post", [item(f"{M}:data_core", 1, 1)], food + create_bits + [
    item("minecraft:redstone", 4, 12, 8), item("northstar:circuit", 1, 3, 6), item("northstar:advanced_circuit", 1, 1, 3),
    item(f"{M}:iridium_ingot", 1, 2, 4)])
chest("deimos_vault", [item(f"{M}:data_core", 2, 3), item(f"{M}:signal_scanner")], [
    item(f"{M}:iridium_ingot", 2, 5, 8), item("minecraft:diamond", 1, 3, 4), item("northstar:targeting_computer", 1, 1, 3),
    item("minecraft:experience_bottle", 4, 10, 6)], (2, 4))
chest("occator_salt_works", [log("occator_log"), item(f"{M}:raw_platinum", 2, 4)], food + create_bits + [
    item("northstar:salt", 4, 16, 10), item("northstar:brine_bucket", 1, 1, 4), item(f"{M}:platinum_ingot", 1, 2, 4),
    item(f"{M}:ammonia_ice", 4, 12, 8)])
chest("occator_salt_stock", [item("northstar:salt", 8, 24)], [item("northstar:brine_bucket", 1, 1, 6), item(f"{M}:ammonia_ice", 4, 16, 6)], (1, 3))
chest("ahuna_cryo_vent", [log("ahuna_log"), item(f"{M}:ammonia_ice", 8, 16)], food + create_bits + [
    item(f"{M}:raw_platinum", 1, 4, 8), item(f"{M}:platinum_ingot", 1, 2, 4), item("minecraft:blue_ice", 2, 6, 5)])
print("structures ok:", sizes)
