# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Packs art/ into web/public/atlas.png and its map, web/atlas.blood.

Run it after a change in art/: uv run tools/bake_art.py
Both results are committed, so a normal build does not need Python.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import office_art

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "art"
TILE = 32
ATLAS_WIDTH = 1024
GAP = 1
SIGN_LETTERS = "ABCDEFGHIJKLM0123456789"
GLYPHS = "0123456789ABCDEF<>{}[]=+*/#%&$"

# Single pictures: sheet and place in tiles (x, y, width, height). Empty edges are cut off.
PICTURES = {
    "PLANTS": [("clinic", 0, 6, 1, 1.6), ("clinic", 1, 6, 1, 1.6), ("city", 10, 3, 1, 2), ("city", 11, 3, 1, 2)],
    "PLANTERS": [("clinic", 0, 4.6, 3, 1), ("clinic", 2, 6, 1, 1)],
    "BINS": [("bins", 3, 1, 1, 1), ("bins", 4, 1, 1, 1), ("bins", 2, 2, 1, 1), ("bins", 1, 1, 1, 1)],
    "COPIER": [("copier", 0, 0, 2, 2)],
    "COOLER": [("coolers", 1, 0, 1, 2)],
    "PHONES": [("phones", 1, 0, 1, 1), ("phones", 1, 1, 1, 1)],
    "LAPTOPS": [("laptops", 1, 0, 1, 1), ("laptops", 3, 0, 1, 1)],
    "COFFEE": [("coffee", 0, 0, 1, 1)],
    "BOOKS": [("appliances", 1, 2, 1, 1), ("appliances", 2, 2, 1, 1)],
    "SHELF": [("clinic", 4, 0.4, 1, 2.1)],
    "MAILBOXES": [("mailboxes", 0, 0, 3, 3)],
    "RECEPTION": [("desk", 0, 0, 3, 2)],
}
PALETTE = {
    "ink": (24, 18, 20), "green": (28, 92, 58), "green_light": (58, 140, 84), "green_dark": (14, 52, 38),
    "glass": (16, 38, 32), "glow": (140, 255, 170), "code": (62, 214, 110), "red": (190, 40, 40),
    "red_light": (226, 84, 70), "red_dark": (122, 22, 34), "wood": (92, 56, 34), "bone": (236, 226, 204),
    "bone_dark": (178, 164, 146),
}


def sheet(name):
    return Image.open(ART / f"{name}.png").convert("RGBA")


SHEETS = {name: sheet(name) for name in sorted({part[0] for parts in PICTURES.values() for part in parts})}


def cut(name, x, y, width, height):
    box = [round(v * TILE) for v in (x, y, x + width, y + height)]
    return SHEETS[name].crop(box)


def trimmed(picture):
    return picture.crop(picture.getchannel("A").getbbox())


def zeo_layer(path):
    picture = Image.open(path).convert("RGBA").crop((0, 0, 64 * 9, 64 * 4))
    is_skin = path.stem[2:] in {"body", "head", "glasses"}
    if is_skin:
        return picture
    pixels = picture.load()
    strength = {"hair": 0.42, "boots": 0.42, "shirt": 0.22, "trousers": 0.4, "coat-tail": 0.34}.get(path.stem[2:], 1)
    for y in range(picture.height):
        for x in range(picture.width):
            red, green, blue, alpha = pixels[x, y]
            value = min(110, int((red + green + blue) / 3 * strength))
            pixels[x, y] = (value, value, min(255, int(value * 1.15)), alpha)
    return picture


def coat_tail(picture):
    """Only the lower part of the cape, so it reads as the end of a long coat."""
    result = Image.new("RGBA", picture.size)
    for row in range(4):
        box = (0, row * 64 + 40, picture.width, row * 64 + 59)
        result.paste(picture.crop(box), box)
    return result


def zeo():
    """All walk frames. Rows: north, west, south, east. The first frame stands still."""
    result = Image.new("RGBA", (64 * 9, 64 * 4))
    for path in sorted((ART / "zeo").glob("*.png")):
        layer = zeo_layer(path)
        result.alpha_composite(coat_tail(layer) if "coat-tail" in path.stem else layer)
    frames = Image.new("RGBA", (40 * 9, 52 * 4))
    for row in range(4):
        for column in range(9):
            frames.paste(result.crop((column * 64 + 12, row * 64 + 12, column * 64 + 52, row * 64 + 64)), (column * 40, row * 52))
    return frames


def phone_booth():
    """The exit. The light and the ringing are drawn in web/scene.blood."""
    picture = Image.new("RGBA", (34, 62))
    draw = ImageDraw.Draw(picture)
    draw.rectangle((1, 6, 32, 60), fill=PALETTE["ink"])
    draw.rectangle((3, 2, 30, 9), fill=PALETTE["ink"])
    draw.rectangle((2, 7, 31, 59), fill=PALETTE["green"])
    draw.rectangle((4, 3, 29, 8), fill=PALETTE["green_light"])
    draw.rectangle((2, 7, 4, 59), fill=PALETTE["green_light"])
    draw.rectangle((29, 7, 31, 59), fill=PALETTE["green_dark"])
    draw.rectangle((5, 10, 28, 15), fill=PALETTE["bone"])
    for x in range(8, 27, 4):
        draw.rectangle((x, 12, x + 1, 13), fill=PALETTE["ink"])
    draw.rectangle((6, 18, 27, 54), fill=PALETTE["glass"])
    draw.rectangle((8, 20, 25, 30), fill=(40, 96, 70))
    draw.rectangle((13, 27, 20, 40), fill=PALETTE["ink"])
    draw.rectangle((14, 28, 19, 39), fill=(66, 72, 78))
    for y in (31, 34, 37):
        for x in (15, 18):
            picture.putpixel((x, y), PALETTE["glow"])
    draw.rectangle((9, 26, 11, 38), fill=PALETTE["ink"])
    draw.rectangle((9, 26, 12, 28), fill=PALETTE["ink"])
    draw.rectangle((9, 36, 12, 38), fill=PALETTE["ink"])
    draw.line((10, 38, 16, 46), fill=PALETTE["ink"])
    for x in (6, 27):
        draw.line((x, 18, x, 54), fill=PALETTE["green_dark"])
    draw.line((6, 42, 27, 42), fill=PALETTE["green_dark"])
    draw.rectangle((2, 55, 31, 59), fill=PALETTE["green_dark"])
    return picture


def red_chair():
    picture = Image.new("RGBA", (32, 38))
    draw = ImageDraw.Draw(picture)
    draw.rounded_rectangle((3, 0, 28, 28), 6, fill=PALETTE["ink"])
    draw.rounded_rectangle((4, 1, 27, 28), 6, fill=PALETTE["red_dark"])
    draw.rounded_rectangle((6, 3, 25, 26), 5, fill=PALETTE["red"])
    draw.rectangle((9, 4, 21, 5), fill=PALETTE["red_light"])
    for x, y in ((10, 10), (16, 10), (21, 10), (13, 15), (18, 15)):
        draw.point((x, y), fill=PALETTE["red_dark"])
    draw.rounded_rectangle((0, 14, 8, 33), 3, fill=PALETTE["ink"])
    draw.rounded_rectangle((23, 14, 31, 33), 3, fill=PALETTE["ink"])
    draw.rounded_rectangle((1, 15, 7, 32), 3, fill=PALETTE["red"])
    draw.rounded_rectangle((24, 15, 30, 32), 3, fill=PALETTE["red"])
    draw.rectangle((8, 20, 23, 33), fill=PALETTE["ink"])
    draw.rectangle((8, 21, 23, 27), fill=PALETTE["red_light"])
    draw.rectangle((8, 28, 23, 32), fill=PALETTE["red_dark"])
    for x in (2, 26):
        draw.rectangle((x, 33, x + 3, 37), fill=PALETTE["wood"])
    return picture


def draw_m(draw, left):
    """The font's own M looks like an N at this size."""
    for x, top, bottom in ((0, 3, 11), (1, 4, 5), (2, 6, 7), (3, 4, 5), (4, 3, 11)):
        draw.line((left + x, top, left + x, bottom), fill=1)


def letters(characters, size):
    """One row of letters without soft edges, each in its own cell."""
    font = ImageFont.truetype(str(ART / "fonts" / "VT323-Regular.ttf"), size)
    width = round(font.getlength("0"))
    picture = Image.new("RGBA", (width * len(characters), size), (255, 255, 255, 0))
    mask = Image.new("1", picture.size)
    draw = ImageDraw.Draw(mask)
    for index, character in enumerate(characters):
        if character == "M":
            draw_m(draw, index * width)
        else:
            draw.text((index * width, 0), character, font=font, fill=1)
    picture.putalpha(mask.convert("L"))
    return picture, width


class Atlas:
    """Places pictures on shelves, tallest first."""

    def __init__(self):
        self.pictures = {}

    def add(self, name, picture):
        self.pictures[name] = picture

    def pack(self):
        places, x, y, shelf = {}, 0, 0, 0
        for name, picture in sorted(self.pictures.items(), key=lambda pair: -pair[1].height):
            if x + picture.width > ATLAS_WIDTH:
                x, y, shelf = 0, y + shelf + GAP, 0
            places[name] = (x, y)
            x += picture.width + GAP
            shelf = max(shelf, picture.height)
        atlas = Image.new("RGBA", (ATLAS_WIDTH, y + shelf))
        for name, place in places.items():
            atlas.paste(self.pictures[name], place)
        return atlas, places


def grey(picture):
    alpha = picture.getchannel("A")
    result = Image.merge("RGB", [picture.convert("L")] * 3).convert("RGBA")
    result.putalpha(alpha)
    return result


def grey_shelf():
    """The shelf comes in green, but its books keep their colors."""
    shelf = trimmed(cut(*PICTURES["SHELF"][0]))
    pixels, plain = shelf.load(), grey(shelf).load()
    for y in range(shelf.height):
        for x in range(shelf.width):
            red, green, blue, _ = pixels[x, y]
            if green > red and green > blue:
                pixels[x, y] = plain[x, y]
    return shelf


def collect():
    atlas = Atlas()
    for group, parts in PICTURES.items():
        for index, part in enumerate(parts):
            atlas.add(f"{group}.{index}" if len(parts) > 1 else group, trimmed(cut(*part)))
    atlas.add("SHELF", grey_shelf())
    for name, picture in office_art.drawn_pictures().items():
        atlas.add(name, picture)
    atlas.add("ZEO", zeo())
    atlas.add("BOOTH", phone_booth())
    atlas.add("CHAIR", red_chair())
    atlas.add("LETTERS", letters(SIGN_LETTERS, 16)[0])
    atlas.add("GLYPHS", letters(GLYPHS, 16)[0])
    return atlas


def save_icon():
    """The head of Zeo, for the tab of the browser."""
    head = zeo().crop((8, 2 * 52 + 2, 32, 2 * 52 + 26)).resize((72, 72), Image.NEAREST)
    icon = Image.new("RGBA", (72, 72), (28, 79, 57))
    icon.alpha_composite(head)
    icon.save(ROOT / "web" / "public" / "icon.png", optimize=True)


def describe(atlas, places, height):
    lines = [
        "/// Made by tools/bake_art.py. Where each picture is in web/public/atlas.png: x, y, width, height.",
        "namespace web", "",
        f"pub const ATLAS_WIDTH: i64 = {ATLAS_WIDTH}", f"pub const ATLAS_HEIGHT: i64 = {height}",
        f"pub const GLYPH_COUNT: u64 = {len(GLYPHS)}",
        f"pub const LETTER_WIDTH: i64 = {letters('0', 16)[1]}",
    ]
    groups = {}
    for name, picture in atlas.pictures.items():
        group, _, _ = name.partition(".")
        groups.setdefault(group, []).append((*places[name], picture.width, picture.height))
    for group, parts in groups.items():
        cells = [f"[{', '.join(map(str, part))}]" for part in parts]
        is_list = f"{group}.0" in atlas.pictures
        kind = f"[[i64; 4]; {len(parts)}]" if is_list else "[i64; 4]"
        lines.append(f"pub const {group}: {kind} = {'[' + ', '.join(cells) + ']' if is_list else cells[0]}")
    return "\n".join(lines) + "\n"


def main():
    atlas = collect()
    picture, places = atlas.pack()
    target = ROOT / "web" / "public" / "atlas.png"
    picture.quantize(256, method=Image.Quantize.FASTOCTREE).save(target, optimize=True)
    save_icon()
    (ROOT / "web" / "atlas.blood").write_text(describe(atlas, places, picture.height))
    print(f"atlas.png: {picture.width} x {picture.height}, {target.stat().st_size} bytes")


main()
