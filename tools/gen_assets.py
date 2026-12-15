"""Procedural textures, models, blockstates, book GUI and planet icons.
Usage: python3 -I gen_assets.py <project_dir>"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
A = os.path.join(OUT, "src/main/resources/assets/northstar_beyond")
M = "northstar_beyond"


def wj(rel, obj):
    p = os.path.join(A, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(obj, f, indent=2)


def save(img, rel):
    p = os.path.join(A, "textures", rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


# ---------------------------------------------------------------- block textures
def noise_tex(base, var=0.12, seed=0, grain=1, cracks=0):
    r = random.Random(seed)
    im = Image.new("RGBA", (16, 16))
    px = im.load()
    for y in range(0, 16, grain):
        for x in range(0, 16, grain):
            f = 1 + r.uniform(-var, var)
            for dy in range(grain):
                for dx in range(grain):
                    px[x + dx, y + dy] = shade(base, f) + (255,)
    for _ in range(cracks):
        x, y = r.randrange(16), r.randrange(16)
        for _ in range(r.randint(3, 6)):
            px[x % 16, y % 16] = shade(base, 0.72) + (255,)
            x += r.choice((-1, 0, 1)); y += r.choice((0, 1))
    return im


def ore_tex(stone_img, ore, seed):
    r = random.Random(seed)
    im = stone_img.copy()
    px = im.load()
    for _ in range(5):
        cx, cy = r.randrange(2, 14), r.randrange(2, 14)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)):
            if r.random() < 0.8:
                x, y = (cx + dx) % 16, (cy + dy) % 16
                px[x, y] = shade(ore, r.uniform(0.85, 1.15)) + (255,)
        px[cx % 16, (cy + 1) % 16] = shade(ore, 0.6) + (255,)
        px[cx % 16, cy % 16] = mix(ore, (255, 255, 255), 0.5) + (255,)
    return im


def metal_block(base, seed):
    im = noise_tex(base, 0.04, seed)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], outline=shade(base, 0.7) + (255,))
    d.line([(1, 1), (14, 1)], fill=shade(base, 1.25) + (255,))
    d.line([(1, 1), (1, 14)], fill=shade(base, 1.2) + (255,))
    d.line([(1, 8), (14, 8)], fill=shade(base, 0.82) + (255,))
    for x, y in ((3, 4), (12, 4), (3, 12), (12, 12)):
        im.putpixel((x, y), shade(base, 0.6) + (255,))
    return im


def glass(base):
    im = Image.new("RGBA", (16, 16), base + (40,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], outline=shade(base, 0.8) + (255,))
    d.line([(3, 12), (12, 3)], fill=(255, 255, 255, 110))
    d.line([(6, 13), (13, 6)], fill=(255, 255, 255, 70))
    return im


def ice(base, seed):
    im = noise_tex(base, 0.05, seed)
    px = im.load()
    r = random.Random(seed)
    for _ in range(4):
        x, y = r.randrange(16), r.randrange(16)
        for i in range(r.randint(4, 8)):
            px[(x + i) % 16, (y + i // 2) % 16] = mix(base, (255, 255, 255), 0.55) + (255,)
    return im


STONES = {
    "phobos": (hexc("8a7a6e"), hexc("5a4e46"), hexc("a8978a")),
    "deimos": (hexc("b4a594"), hexc("7d7064"), hexc("cbbca9")),
    "ceres": (hexc("7a7873"), hexc("4b4a47"), hexc("9a968e")),
}
IRIDIUM, PLATINUM = hexc("d4dbe8"), hexc("eae6d2")
blocks = {}
for i, (body, (stone, deep, reg)) in enumerate(STONES.items()):
    blocks[f"{body}_stone"] = noise_tex(stone, 0.10, 10 + i, 2, cracks=3)
    blocks[f"{body}_deep_stone"] = noise_tex(deep, 0.12, 20 + i, 2, cracks=4)
    blocks[f"{body}_regolith"] = noise_tex(reg, 0.09, 30 + i, 1)
blocks["carbonaceous_regolith"] = noise_tex(hexc("2f2a28"), 0.25, 41, 1)
blocks["phobos_iridium_ore"] = ore_tex(blocks["phobos_stone"], IRIDIUM, 50)
blocks["phobos_deep_iridium_ore"] = ore_tex(blocks["phobos_deep_stone"], IRIDIUM, 51)
blocks["deimos_iridium_ore"] = ore_tex(blocks["deimos_stone"], IRIDIUM, 52)
blocks["ceres_platinum_ore"] = ore_tex(blocks["ceres_stone"], PLATINUM, 53)
blocks["ceres_deep_platinum_ore"] = ore_tex(blocks["ceres_deep_stone"], PLATINUM, 54)
blocks["ceres_salt_crust"] = noise_tex(hexc("ecebe6"), 0.06, 60, 1, cracks=4)
blocks["ammonia_ice"] = ice(hexc("bfe3e6"), 61)
blocks["iridium_block"] = metal_block(hexc("b9c2d2"), 70)
blocks["platinum_block"] = metal_block(hexc("dcd6bf"), 71)
blocks["regolith_glass"] = glass(hexc("d8c8a8"))
for name, img in blocks.items():
    save(img, f"block/{name}.png")
    model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{M}:block/{name}"}}
    if name == "regolith_glass":
        model["render_type"] = "minecraft:cutout"
    wj(f"models/block/{name}.json", model)
    wj(f"blockstates/{name}.json", {"variants": {"": {"model": f"{M}:block/{name}"}}})
    wj(f"models/item/{name}.json", {"parent": f"{M}:block/{name}"})


# ---------------------------------------------------------------- item textures
def canvas():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def raw_chunk(c, seed):
    im = canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(3, 6), (6, 3), (11, 4), (13, 8), (11, 12), (5, 13), (2, 10)], fill=shade(c, 0.8) + (255,), outline=shade(c, 0.45) + (255,))
    r = random.Random(seed)
    for _ in range(8):
        x, y = r.randint(4, 11), r.randint(5, 11)
        im.putpixel((x, y), shade(c, r.uniform(0.95, 1.2)) + (255,))
    im.putpixel((6, 5), (255, 255, 255, 255))
    return im


def ingot(c):
    im = canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(1, 10), (5, 6), (15, 6), (11, 10)], fill=shade(c, 1.12) + (255,))
    d.polygon([(1, 10), (11, 10), (11, 13), (1, 13)], fill=shade(c, 0.85) + (255,))
    d.polygon([(11, 10), (15, 6), (15, 9), (11, 13)], fill=shade(c, 0.65) + (255,))
    d.line([(5, 7), (13, 7)], fill=(255, 255, 255, 200))
    return im


def nozzle():
    im = canvas()
    d = ImageDraw.Draw(im)
    c = hexc("c9d0dc")
    d.rectangle([6, 1, 9, 4], fill=shade(c, 0.8) + (255,))
    d.polygon([(6, 5), (9, 5), (13, 14), (2, 14)], fill=c + (255,), outline=shade(c, 0.55) + (255,))
    d.line([(7, 6), (4, 13)], fill=(255, 255, 255, 180))
    d.line([(3, 14), (12, 14)], fill=hexc("ff8a3d") + (255,))
    return im


def plating():
    im = canvas()
    d = ImageDraw.Draw(im)
    c = hexc("6f7682")
    d.rectangle([1, 2, 14, 13], fill=c + (255,), outline=shade(c, 0.6) + (255,))
    d.line([(2, 3), (13, 3)], fill=shade(c, 1.3) + (255,))
    y = hexc("f2c12e")
    d.ellipse([5, 5, 10, 10], fill=y + (255,))
    d.ellipse([7, 7, 8, 8], fill=(30, 30, 30, 255))
    for a in (90, 210, 330):
        x = 7.5 + 2.2 * math.cos(math.radians(a)); yy = 7.5 - 2.2 * math.sin(math.radians(a))
        im.putpixel((int(x), int(yy)), (30, 30, 30, 255))
    return im


def survey_log():
    im = canvas()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([3, 1, 13, 14], 2, fill=hexc("2b3146") + (255,), outline=hexc("12162a") + (255,))
    d.rectangle([5, 3, 11, 9], fill=hexc("5fd0ff") + (255,))
    for y in (4, 6, 8):
        d.line([(6, y), (10, y)], fill=hexc("bff0ff") + (255,))
    d.rectangle([5, 11, 7, 12], fill=hexc("ff8a3d") + (255,))
    return im


def data_core():
    im = canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(8, 1), (14, 4), (14, 11), (8, 14), (2, 11), (2, 4)], fill=hexc("3a3f55") + (255,), outline=hexc("1a1d2b") + (255,))
    d.polygon([(8, 4), (11, 6), (11, 10), (8, 12), (5, 10), (5, 6)], fill=hexc("7cf2c8") + (255,))
    d.point([(8, 7), (7, 8)], fill=(255, 255, 255, 255))
    return im


def space_log_item():
    im = canvas()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([2, 1, 13, 14], 1, fill=hexc("1d2447") + (255,), outline=hexc("0b0f24") + (255,))
    d.rectangle([2, 1, 3, 14], fill=hexc("0b0f24") + (255,))
    d.rectangle([13, 2, 14, 13], fill=hexc("eceadf") + (255,))
    d.ellipse([6, 4, 11, 9], outline=hexc("8fb3ff") + (255,))
    d.point([(8, 6), (9, 7)], fill=hexc("ffd36b") + (255,))
    d.point([(5, 11), (10, 12), (12, 3)], fill=(255, 255, 255, 255))
    return im


items = {"raw_iridium": raw_chunk(IRIDIUM, 1), "iridium_ingot": ingot(hexc("c6cfdf")),
         "raw_platinum": raw_chunk(PLATINUM, 2), "platinum_ingot": ingot(hexc("e3ddc4")),
         "iridium_nozzle": nozzle(), "radiation_plating": plating(), "survey_log": survey_log(),
         "data_core": data_core(), "space_log": space_log_item()}
for name, img in items.items():
    save(img, f"item/{name}.png")
    wj(f"models/item/{name}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{M}:item/{name}"}})

# ---------------------------------------------------------------- planet icons (16x16 GUI) + navigator textures (20x20)
COLORS = {
    "earth": ("7fb5ff", "1f5fb0"), "the_moon": ("d9d9d9", "7d7d84"), "mars": ("f08a5d", "9c3a22"), "phobos": ("a8978a", "4f4540"),
    "deimos": ("b9a898", "5e544b"), "mercury": ("bdb4a8", "6b625a"), "venus": ("f2d79a", "b0823c"), "ceres": ("c9c3b8", "5d5a55"),
    "jupiter": ("e8c89a", "a5683b"), "io": ("f4e26a", "c0752b"), "europa": ("f2eee3", "a88f72"), "ganymede": ("c8bfae", "5f574d"),
    "callisto": ("9a8f80", "3e3832"), "saturn": ("f2dfa8", "b0904f"), "mimas": ("e2e2e2", "8b8b8b"), "enceladus": ("ffffff", "a6c8d8"),
    "dione": ("e9e9ef", "8e8e9c"), "rhea": ("d9d6d0", "7b7770"), "titan": ("f0b45a", "9c5a1e"), "hyperion": ("c9a983", "5d4a36"),
    "iapetus": ("efe6d6", "2e2620"), "phoebe": ("6e6660", "23201d"), "uranus": ("c9f2f2", "58a9b5"), "ariel": ("e3e6ea", "7c8590"),
    "umbriel": ("6c6a6a", "1d1c1c"), "titania": ("d6cfc6", "6f665d"), "oberon": ("cbbfb4", "5a4d44"), "neptune": ("7d9bff", "2a3fae"),
    "triton": ("f2d9d4", "9b7f86"), "proteus": ("7c7570", "2c2826"), "nereid": ("cfc8c0", "6b625a"), "pluto": ("f1dcc4", "8b5a3c"),
    "charon": ("c9c0b8", "6e3b2e"), "eris": ("ffffff", "a9a6b8"), "sol": ("fff1a8", "ff8a1f"),
}


def planet_disc(size, light, dark, ringed=False, glow=False, irregular=0):
    S = size * 8
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = im.load()
    c = (S - 1) / 2
    rad = S * (0.36 if ringed else 0.46)
    rnd = random.Random(size + len(light))
    bumps = [rnd.uniform(-1, 1) for _ in range(6)]
    for y in range(S):
        for x in range(S):
            dx, dy = x - c, y - c
            a = math.atan2(dy, dx)
            rr = rad * (1 + irregular * sum(b * math.sin((i + 2) * a + i) for i, b in enumerate(bumps)) / 6)
            d = math.hypot(dx, dy)
            if d <= rr:
                lx, ly = (x - c * 0.6) / S, (y - c * 0.6) / S
                t = min(1, math.hypot(lx, ly) * 1.6)
                col = mix(hexc(light), hexc(dark), t)
                if d > rr * 0.9:
                    col = shade(col, 0.8)
                px[x, y] = col + (255,)
            elif glow and d <= rad * 1.12:
                px[x, y] = hexc(light) + (int(140 * (1 - (d - rad) / (rad * 0.12))),)
    if ringed:
        d = ImageDraw.Draw(im)
        d.ellipse([S * 0.04, S * 0.40, S * 0.96, S * 0.60], outline=mix(hexc(light), (255, 255, 255), 0.2) + (230,), width=max(2, S // 22))
    return im.resize((size, size), Image.LANCZOS)


IRREG = {"phobos": 0.35, "deimos": 0.3, "hyperion": 0.45, "proteus": 0.3, "nereid": 0.2, "phoebe": 0.2}
for pid, (l, d) in COLORS.items():
    icon = planet_disc(16, l, d, ringed=pid == "saturn", glow=pid == "sol", irregular=IRREG.get(pid, 0))
    save(icon, f"gui/icons/{pid}.png")
for pid in ("phobos", "deimos", "ceres"):
    l, d = COLORS[pid]
    save(planet_disc(20, l, d, irregular=IRREG.get(pid, 0)), f"planet/{pid}.png")

unk = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
dd = ImageDraw.Draw(unk)
dd.ellipse([1, 1, 14, 14], outline=(106, 111, 134, 255), width=1)
dd.text((5, 2), "?", fill=(106, 111, 134, 255))
save(unk, "gui/icons/unknown.png")
tr = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
dd = ImageDraw.Draw(tr)
dd.rectangle([7, 6, 8, 14], fill=(60, 66, 90, 255))
dd.polygon([(4, 15), (11, 15), (8, 11), (7, 11)], fill=(60, 66, 90, 255))
for r_, a in ((3, 255), (5, 180), (7, 110)):
    dd.arc([7.5 - r_, 5 - r_, 7.5 + r_, 5 + r_], 200, 340, fill=(47, 91, 216, a), width=1)
dd.ellipse([6, 4, 9, 7], fill=(255, 138, 61, 255))
save(tr, "gui/icons/transmission.png")

# ---------------------------------------------------------------- Space Log book (300x190 inside a 512x256 sheet)
W, H = 300, 190
bk = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(bk)
d.rounded_rectangle([0, 0, W - 1, H - 1], 10, fill=hexc("1b2147") + (255,), outline=hexc("0a0d22") + (255,), width=2)
rs = random.Random(5)
for _ in range(70):
    x, y = rs.randrange(4, W - 4), rs.randrange(4, H - 4)
    if 8 < x < W - 8 and 8 < y < H - 8:
        continue
    bk.putpixel((x, y), (255, 255, 255, rs.randint(120, 255)))
page = hexc("f4f3ee")
for x0, x1 in ((10, 148), (152, 290)):
    d.rounded_rectangle([x0, 8, x1, H - 9], 4, fill=page + (255,))
    for x in range(x0, x1 + 1):  # soft shading toward the spine
        dist = (x1 - x) if x0 == 10 else (x - x0)
        if dist < 10:
            a = int(60 * (1 - dist / 10))
            for y in range(10, H - 10):
                r_, g_, b_, _ = bk.getpixel((x, y))
                bk.putpixel((x, y), (max(0, r_ - a), max(0, g_ - a), max(0, b_ - a // 2), 255))
d.rectangle([148, 6, 152, H - 7], fill=hexc("0a0d22") + (255,))
for y in range(43, 168, 13):  # faint ruled lines between list rows
    d.line([(16, y + 10), (142, y + 10)], fill=(220, 222, 232, 255))
d.ellipse([268, 166, 282, 180], outline=hexc("c9cde0") + (255,))  # orbit mark
d.ellipse([273, 171, 277, 175], fill=hexc("c9cde0") + (255,))
save(bk, "gui/space_log.png")
print("assets ok:", len(blocks), "blocks,", len(items), "items,", len(COLORS), "icons")

# ---------------------------------------------------------------- batch 1.1: iridium tools (recoloured from Northstar's MIT-licensed martian tools) + scanner
NS_TEX = os.environ.get("NS_TEX", "/home/claude/ns/assets/northstar/textures/item")
IR_DARK, IR_LIGHT = hexc("5d6a80"), hexc("e8eef8")
HANDLE_DARK, HANDLE_LIGHT = hexc("3b2f2a"), hexc("9a8f86")
for tool in ("pickaxe", "axe", "shovel", "hoe", "sword"):
    src = Image.open(os.path.join(NS_TEX, f"martian_{tool}.png")).convert("RGBA")
    out = Image.new("RGBA", src.size)
    for y in range(src.size[1]):
        for x in range(src.size[0]):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            is_handle = (r > g + 18 and r > b + 25 and lum < 0.55) or (r < 110 and g < 90 and b < 80 and abs(r - g) < 40 and r > b)
            lo, hi = (HANDLE_DARK, HANDLE_LIGHT) if is_handle else (IR_DARK, IR_LIGHT)
            out.putpixel((x, y), mix(lo, hi, min(1, lum * 1.25)) + (a,))
    save(out, f"item/iridium_{tool}.png")
    wj(f"models/item/iridium_{tool}.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"{M}:item/iridium_{tool}"}})

sc = canvas()
d = ImageDraw.Draw(sc)
d.rounded_rectangle([3, 3, 12, 14], 2, fill=hexc("2c3347") + (255,), outline=hexc("11152a") + (255,))
d.rectangle([5, 5, 10, 10], fill=hexc("0e3b2e") + (255,))
d.arc([5, 5, 10, 10], 200, 340, fill=hexc("7cf2c8") + (255,))
d.point([(8, 7), (7, 8)], fill=hexc("7cf2c8") + (255,))
d.rectangle([5, 12, 6, 12], fill=hexc("ff8a3d") + (255,)); d.rectangle([9, 12, 10, 12], fill=hexc("5fd0ff") + (255,))
d.line([(10, 3), (12, 0)], fill=hexc("c6cfdf") + (255,)); d.point([(12, 0)], fill=hexc("ff5a5a") + (255,))
save(sc, "item/signal_scanner.png")
wj("models/item/signal_scanner.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{M}:item/signal_scanner"}})
print("batch 1.1 assets ok")
