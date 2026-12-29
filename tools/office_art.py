"""Draws the parts of the office that no open sprite set has: walls, desks, screens, racks and holes."""

import random

from PIL import Image, ImageDraw

TILE = 32
INK = (22, 24, 32)
STEEL = [(196, 208, 204), (146, 164, 164), (98, 118, 122), (62, 78, 86)]
FABRIC = [(112, 146, 148), (78, 110, 118), (56, 82, 92), (38, 56, 68)]
WOOD = [(222, 170, 106), (196, 140, 80), (164, 108, 60), (112, 70, 44)]
STONE = [(226, 230, 212), (204, 210, 190), (176, 186, 166), (138, 150, 136)]
CARPET = [(52, 92, 92), (44, 80, 82), (37, 69, 73), (30, 58, 64)]
CASE = [(232, 226, 200), (206, 198, 168), (166, 158, 132), (112, 106, 92)]
GLOW = [(190, 255, 206), (96, 236, 140), (40, 150, 84), (12, 44, 30)]
DEPTH = (6, 14, 12)

# The sides of a tile that are open, as bits. web/land.blood counts them the same way.
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
SIDES = 16
WALL_WIDTH = 512
WALL_HEIGHT = 104
GLASS_TOP = 12
GLASS_BOTTOM = 82


def blank(width, height):
    picture = Image.new("RGBA", (width, height))
    return picture, ImageDraw.Draw(picture)


def carpets():
    """Four carpet tiles in a row. Each is made of four squares that lie crosswise."""
    dice = random.Random(3)
    picture, draw = blank(TILE * 4, TILE)
    for variant in range(4):
        for corner in range(4):
            x, y = variant * TILE + corner % 2 * 16, corner // 2 * 16
            is_across = corner in (0, 3)
            draw.rectangle((x, y, x + 15, y + 15), fill=CARPET[1] if is_across else CARPET[2])
            for step in range(1, 16, 3):
                line = (x, y + step, x + 15, y + step) if is_across else (x + step, y, x + step, y + 15)
                draw.line(line, fill=CARPET[2] if is_across else CARPET[1])
        for _ in range(variant * 5):
            place = (variant * TILE + dice.randrange(TILE), dice.randrange(TILE))
            draw.point(place, fill=dice.choice([CARPET[0], CARPET[3]]))
    return picture


def floors():
    """Four polished floor tiles in a row. The last one is worn."""
    dice = random.Random(5)
    picture, draw = blank(TILE * 4, TILE)
    for variant in range(4):
        x = variant * TILE
        draw.rectangle((x, 0, x + 31, 31), fill=STONE[1])
        draw.line((x, 0, x + 31, 0), fill=STONE[0])
        draw.line((x, 0, x, 31), fill=STONE[0])
        draw.line((x, 31, x + 31, 31), fill=STONE[3])
        draw.line((x + 31, 0, x + 31, 31), fill=STONE[3])
        for shift in (6, 9, 20):
            if variant != 2 or shift == 20:
                draw.line((x + shift, 24, x + shift + 6, 18), fill=STONE[0])
        for _ in range(4 + variant * 5):
            draw.point((x + dice.randrange(2, 30), dice.randrange(2, 30)), fill=STONE[2])
    draw.line((3 * TILE + 8, 5, 3 * TILE + 13, 11, 3 * TILE + 12, 17), fill=STONE[2])
    return picture


def marbles():
    """Four tiles of the lobby floor, with dark stones where the corners meet."""
    dice = random.Random(8)
    picture, draw = blank(TILE * 4, TILE)
    for variant in range(4):
        x = variant * TILE
        shade = STONE[0] if variant % 2 == 0 else (216, 221, 202)
        draw.rectangle((x, 0, x + 31, 31), fill=shade)
        vein = x + dice.randrange(6, 20)
        points = [(vein + step // 2 + dice.randrange(-1, 2), step) for step in range(4, 29, 4)]
        draw.line(points, fill=STONE[1])
        draw.rectangle((x, 0, x + 31, 31), outline=STONE[2])
        for corner_x, corner_y in ((x, 0), (x + 31, 0), (x, 31), (x + 31, 31)):
            draw.regular_polygon((corner_x, corner_y, 6), 4, rotation=45, fill=CARPET[3])
        # What spills over to the neighbor is cut off by the next tile.
    return picture


def cubicle(open_sides):
    """A piece of maze wall: desks behind a low partition. The top lies 8 pixels higher than the tile."""
    picture, draw = blank(TILE, 40)
    bottom = 27 if open_sides & SOUTH else 39
    draw.rectangle((0, 0, 31, bottom), fill=WOOD[1])
    for y in range(3, bottom, 7):
        draw.line((0, y, 31, y), fill=WOOD[2])
        draw.line((5 + y % 9, y - 2, 17 + y % 9, y - 2), fill=WOOD[0])
    rims = {NORTH: (0, 0, 31, 3), WEST: (0, 0, 3, bottom), EAST: (28, 0, 31, bottom), SOUTH: (0, 25, 31, 28)}
    for side, box in rims.items():
        if open_sides & side:
            draw.rectangle(box, fill=FABRIC[0])
    if open_sides & NORTH:
        draw.line((0, 0, 31, 0), fill=INK)
        draw.line((0, 4, 31, 4), fill=WOOD[3])
    if open_sides & WEST:
        draw.line((0, 0, 0, bottom), fill=INK)
        draw.line((4, 4 if open_sides & NORTH else 0, 4, bottom), fill=WOOD[3])
    if open_sides & EAST:
        draw.line((31, 0, 31, bottom), fill=INK)
    if open_sides & SOUTH:
        draw_panel(draw, 0, 27, 32, 12)
        draw.line((0, 24, 31, 24), fill=WOOD[3])
        draw.line((0, 25, 31, 25), fill=STEEL[0])
    return picture


def draw_panel(draw, x, y, width, height):
    """The front of a partition: two rows of fabric in a steel frame."""
    draw.rectangle((x, y, x + width - 1, y + height), fill=FABRIC[2])
    draw.line((x, y, x + width - 1, y), fill=FABRIC[3])
    for seam in range(x, x + width, 16):
        draw.line((seam, y + 1, seam, y + height - 2), fill=FABRIC[3])
        draw.line((seam + 1, y + 1, seam + 1, y + height - 2), fill=FABRIC[1])
    draw.rectangle((x, y + height - 1, x + width - 1, y + height), fill=INK)


def hole(open_sides):
    """A broken floor panel. `open_sides` are the sides with a floor beside them."""
    dice = random.Random(open_sides + 40)
    picture, draw = blank(TILE, TILE)
    draw.rectangle((0, 0, 31, 31), fill=DEPTH)
    if open_sides & NORTH:
        for x in range(0, 32, 2):
            depth = dice.choice([7, 8, 9, 10])
            draw.rectangle((x, 2, x + 1, depth), fill=STONE[3])
            draw.rectangle((x, 5, x + 1, depth), fill=(88, 98, 92))
            draw.rectangle((x, 0, x + 1, dice.choice([1, 2])), fill=STONE[2])
        for color in ((200, 60, 50), (222, 186, 74), (70, 160, 90)):
            x = dice.randrange(4, 27)
            draw.line((x, 6, x + 1, 11, x, dice.randrange(13, 19)), fill=color)
    for step in range(0, 32, 2):
        ragged = dice.choice([1, 2, 2, 3])
        if open_sides & WEST:
            draw.rectangle((0, step, ragged, step + 1), fill=STONE[3])
        if open_sides & EAST:
            draw.rectangle((31 - ragged, step, 31, step + 1), fill=STONE[2])
        if open_sides & SOUTH:
            draw.rectangle((step, 31 - ragged, step + 1, 31), fill=STONE[0])
    return picture


def draw_building(draw, dice, x, width, height, wall, lights):
    top = GLASS_BOTTOM - height
    draw.rectangle((x, top, x + width, GLASS_BOTTOM), fill=wall)
    draw.line((x, top, x + width, top), fill=tuple(min(255, part + 18) for part in wall))
    for window_y in range(top + 4, GLASS_BOTTOM - 1, 4):
        for window_x in range(x + 2, x + width - 1, 4):
            if dice.random() < 0.42:
                draw.rectangle((window_x, window_y, window_x + 1, window_y + 1), fill=dice.choice(lights))


def skyline(draw):
    dice = random.Random(1999)
    for y in range(GLASS_TOP, GLASS_BOTTOM):
        share = (y - GLASS_TOP) / (GLASS_BOTTOM - GLASS_TOP)
        draw.line((0, y, WALL_WIDTH, y), fill=(int(8 + 22 * share), int(20 + 62 * share), int(40 + 34 * share)))
    for wall, lights, tallest in (
        ((20, 54, 62), [(58, 104, 92), (74, 126, 100)], 62),
        ((12, 32, 44), [(255, 214, 110), (140, 236, 160), (110, 190, 200), (255, 240, 190)], 46),
    ):
        x = 0
        while x < WALL_WIDTH:
            width = dice.randrange(16, 34)
            draw_building(draw, dice, x, width, dice.randrange(tallest // 2, tallest), wall, lights)
            x += width + dice.choice([1, 2, 5])


def window_wall():
    """The outer wall of the building with the city behind it. It repeats after 16 tiles."""
    picture, draw = blank(WALL_WIDTH, WALL_HEIGHT)
    skyline(draw)
    draw.rectangle((0, 0, WALL_WIDTH, GLASS_TOP - 1), fill=STEEL[2])
    draw.rectangle((0, 0, WALL_WIDTH, 3), fill=STEEL[0])
    draw.line((0, 4, WALL_WIDTH, 4), fill=STEEL[3])
    draw.line((0, GLASS_TOP - 1, WALL_WIDTH, GLASS_TOP - 1), fill=INK)
    draw.rectangle((0, GLASS_BOTTOM, WALL_WIDTH, WALL_HEIGHT), fill=STEEL[2])
    draw.rectangle((0, GLASS_BOTTOM, WALL_WIDTH, GLASS_BOTTOM + 3), fill=STEEL[0])
    draw.line((0, GLASS_BOTTOM + 4, WALL_WIDTH, GLASS_BOTTOM + 4), fill=STEEL[3])
    draw.rectangle((0, WALL_HEIGHT - 4, WALL_WIDTH, WALL_HEIGHT), fill=STEEL[3])
    draw.line((0, WALL_HEIGHT - 1, WALL_WIDTH, WALL_HEIGHT - 1), fill=INK)
    for x in range(0, WALL_WIDTH, TILE):
        is_pillar = x % 128 == 0
        width = 18 if is_pillar else 3
        draw.rectangle((x, 5, x + width, WALL_HEIGHT - 2), fill=STEEL[1] if is_pillar else STEEL[2])
        draw.line((x, 5, x, WALL_HEIGHT - 2), fill=STEEL[0])
        draw.line((x + width, 5, x + width, WALL_HEIGHT - 2), fill=INK)
        if not is_pillar:
            draw.line((x + 10, GLASS_TOP + 26, x + 24, GLASS_TOP + 12), fill=(60, 104, 108))
    return picture


def elevator():
    picture, draw = blank(64, 80)
    draw.rectangle((0, 0, 63, 79), fill=INK)
    draw.rectangle((1, 1, 62, 79), fill=STEEL[1])
    draw.rectangle((1, 1, 62, 3), fill=STEEL[0])
    draw.rectangle((24, 5, 39, 12), fill=INK)
    draw.polygon([(28, 10), (31, 6), (34, 10)], fill=GLOW[1])
    draw.rectangle((7, 15, 56, 79), fill=INK)
    for left in (9, 33):
        draw.rectangle((left, 17, left + 21, 78), fill=STEEL[1])
        draw.rectangle((left, 17, left + 1, 78), fill=STEEL[0])
        draw.rectangle((left + 5, 17, left + 7, 78), fill=STEEL[0])
        draw.line((left + 21, 17, left + 21, 78), fill=STEEL[2])
    draw.rectangle((58, 42, 60, 48), fill=INK)
    draw.point((59, 44), fill=GLOW[1])
    return picture


def rack():
    """A server cabinet. web/scene.blood lets its lights blink."""
    picture, draw = blank(32, 66)
    draw.rectangle((0, 0, 31, 65), fill=INK)
    draw.rectangle((1, 1, 30, 9), fill=STEEL[3])
    draw.rectangle((1, 1, 30, 2), fill=STEEL[2])
    draw.rectangle((2, 11, 29, 61), fill=(30, 36, 44))
    for y in range(12, 60, 6):
        draw.rectangle((4, y, 27, y + 4), fill=(48, 58, 66))
        draw.line((4, y, 27, y), fill=(74, 88, 94))
        draw.line((6, y + 2, 15, y + 2), fill=(24, 30, 36))
        for x in (19, 22, 25):
            draw.point((x, y + 2), fill=GLOW[2])
    return picture


def cabinet():
    picture, draw = blank(28, 46)
    draw.rectangle((0, 0, 27, 45), fill=INK)
    draw.rectangle((1, 1, 26, 7), fill=STEEL[0])
    for y in (9, 21, 33):
        draw.rectangle((1, y, 26, y + 10), fill=STEEL[1])
        draw.line((1, y, 26, y), fill=STEEL[0])
        draw.line((1, y + 10, 26, y + 10), fill=STEEL[3])
        draw.rectangle((10, y + 4, 17, y + 5), fill=INK)
        draw.rectangle((4, y + 3, 7, y + 6), fill=CASE[0])
    return picture


def workstation(screen):
    """An old computer with a tube screen. `screen` chooses what it shows."""
    dice = random.Random(screen)
    picture, draw = blank(26, 30)
    draw.rounded_rectangle((1, 0, 24, 20), 2, fill=INK)
    draw.rounded_rectangle((2, 1, 23, 19), 2, fill=CASE[1])
    draw.line((3, 1, 22, 1), fill=CASE[0])
    draw.rectangle((4, 3, 21, 16), fill=INK)
    draw.rectangle((5, 4, 20, 15), fill=GLOW[3])
    if screen == 0:
        for x in range(6, 20, 2):
            start = dice.randrange(4, 9)
            draw.line((x, start, x, start + dice.randrange(2, 7)), fill=GLOW[2])
            draw.point((x, start + dice.randrange(3, 7)), fill=GLOW[0])
    if screen == 1:
        for y in range(5, 15, 2):
            draw.line((6, y, 6 + dice.randrange(4, 13), y), fill=GLOW[1])
    if screen == 2:
        draw.line((6, 13, 9, 10, 12, 12, 15, 7, 19, 5), fill=GLOW[0])
        draw.line((6, 14, 19, 14), fill=GLOW[2])
    draw.point((21, 18), fill=GLOW[1])
    draw.rectangle((7, 20, 18, 22), fill=CASE[3])
    draw.rectangle((2, 23, 23, 29), fill=INK)
    draw.rectangle((3, 24, 22, 28), fill=CASE[1])
    for y in (25, 27):
        for x in range(4, 22, 2):
            draw.point((x, y), fill=CASE[3])
    return picture


def papers():
    picture, draw = blank(20, 16)
    for x, y in ((5, 5), (1, 2), (7, 0)):
        draw.rectangle((x, y, x + 11, y + 9), fill=INK)
        draw.rectangle((x + 1, y + 1, x + 10, y + 8), fill=(246, 246, 232))
        for line in range(y + 3, y + 8, 2):
            draw.line((x + 3, line, x + 8, line), fill=(140, 150, 150))
    return picture


def mug():
    picture, draw = blank(11, 10)
    draw.rectangle((0, 1, 7, 9), fill=INK)
    draw.rectangle((1, 2, 6, 8), fill=GLOW[1])
    draw.line((1, 2, 6, 2), fill=(70, 40, 30))
    draw.rectangle((8, 3, 10, 6), outline=INK)
    return picture


def chair_back():
    picture, draw = blank(24, 30)
    draw.rounded_rectangle((3, 0, 20, 16), 3, fill=INK)
    draw.rounded_rectangle((4, 1, 19, 15), 3, fill=(58, 66, 82))
    draw.rectangle((6, 2, 17, 4), fill=(88, 98, 116))
    draw.rounded_rectangle((1, 15, 22, 21), 2, fill=INK)
    draw.rectangle((3, 16, 20, 19), fill=(44, 50, 64))
    draw.rectangle((10, 21, 13, 25), fill=STEEL[3])
    draw.line((3, 28, 11, 24, 20, 28), fill=INK, width=2)
    return picture


def desk_pod(screens):
    """A free-standing cubicle: a partition, one long desk and the chairs before it."""
    width = 40 * len(screens) + 8
    picture, draw = blank(width, 78)
    draw.rectangle((0, 0, width - 1, 4), fill=INK)
    draw.rectangle((1, 1, width - 2, 3), fill=FABRIC[0])
    draw.rectangle((0, 5, width - 1, 28), fill=FABRIC[2])
    for x in range(1, width - 16, 20):
        draw.rectangle((x, 6, x + 17, 26), fill=FABRIC[1])
    for x in (3, 0, width - 4):
        draw.rectangle((x if x != 3 else 0, 0, (x if x != 3 else 0) + 3, 56), fill=FABRIC[0], outline=INK)
    draw.rectangle((4, 24, width - 5, 46), fill=WOOD[1])
    draw.line((4, 24, width - 5, 24), fill=WOOD[3])
    for y in (30, 38):
        draw.line((4, y, width - 5, y), fill=WOOD[2])
    draw.line((4, 45, width - 5, 45), fill=WOOD[0])
    draw.rectangle((4, 47, width - 5, 55), fill=WOOD[3])
    draw.line((4, 56, width - 5, 56), fill=INK)
    for index, screen in enumerate(screens):
        left = 8 + index * 40
        picture.alpha_composite(workstation(screen), (left + 3, 13))
        picture.alpha_composite(papers() if index % 2 else mug(), (left + 28 - index % 2 * 6, 30))
        picture.alpha_composite(chair_back(), (left + 4, 48))
    return picture


def meeting_table():
    picture, draw = blank(128, 74)
    for x in (18, 52, 86):
        picture.alpha_composite(chair_back().crop((0, 0, 24, 18)), (x, 0))
    draw.rounded_rectangle((2, 14, 125, 54), 8, fill=INK)
    draw.rounded_rectangle((3, 15, 124, 48), 8, fill=WOOD[1])
    draw.rounded_rectangle((8, 18, 119, 44), 6, outline=WOOD[0])
    draw.rounded_rectangle((3, 40, 124, 53), 8, fill=WOOD[3])
    draw.rectangle((3, 36, 124, 46), fill=WOOD[1])
    draw.line((5, 46, 122, 46), fill=WOOD[0])
    for x in (24, 70):
        picture.alpha_composite(papers(), (x, 22))
    picture.alpha_composite(mug(), (54, 28))
    for x in (18, 52, 86):
        picture.alpha_composite(chair_back(), (x, 44))
    return picture


def sofa():
    picture, draw = blank(80, 42)
    leather = [(98, 108, 118), (66, 74, 86), (44, 50, 62)]
    draw.rounded_rectangle((0, 0, 79, 38), 5, fill=INK)
    draw.rounded_rectangle((2, 1, 77, 20), 4, fill=leather[1])
    draw.line((6, 2, 73, 2), fill=leather[0])
    for x in (10, 41):
        draw.rectangle((x, 16, x + 28, 27), fill=leather[0])
        draw.line((x, 27, x + 28, 27), fill=INK)
    draw.rectangle((10, 28, 69, 35), fill=leather[2])
    for x in (2, 70):
        draw.rounded_rectangle((x, 11, x + 7, 36), 3, fill=leather[1])
        draw.line((x + 2, 12, x + 5, 12), fill=leather[0])
    for x in (4, 72):
        draw.rectangle((x, 38, x + 3, 41), fill=INK)
    return picture


def pill_table():
    """A small glass table with a red and a blue pill."""
    picture, draw = blank(36, 30)
    draw.ellipse((0, 0, 35, 19), fill=INK)
    draw.ellipse((1, 1, 34, 17), fill=STEEL[2])
    draw.ellipse((3, 2, 32, 15), fill=(126, 160, 156))
    draw.line((8, 9, 14, 4), fill=(200, 224, 214))
    for x, colors in ((9, ((250, 110, 96), (196, 30, 40))), (20, ((130, 190, 255), (40, 92, 210)))):
        draw.rounded_rectangle((x, 7, x + 8, 11), 2, fill=INK)
        draw.rectangle((x + 1, 8, x + 7, 10), fill=colors[1])
        draw.line((x + 1, 8, x + 5, 8), fill=colors[0])
    draw.rectangle((16, 19, 19, 26), fill=STEEL[3])
    draw.ellipse((9, 24, 26, 29), fill=INK)
    return picture


def pillar():
    picture, draw = blank(38, 104)
    draw.rectangle((0, 0, 37, 103), fill=INK)
    draw.rectangle((1, 1, 36, 12), fill=STONE[1])
    draw.line((1, 1, 36, 1), fill=STONE[0])
    draw.rectangle((4, 13, 33, 92), fill=STONE[2])
    draw.rectangle((4, 13, 9, 92), fill=STONE[0])
    draw.rectangle((28, 13, 33, 92), fill=STONE[3])
    for y in (38, 65):
        draw.line((4, y, 33, y), fill=STONE[3])
    draw.line((15, 20, 19, 32, 17, 50), fill=STONE[1])
    draw.rectangle((1, 93, 36, 102), fill=STONE[2])
    draw.line((1, 93, 36, 93), fill=STONE[0])
    return picture


def drawn_pictures():
    """Every picture of this file by its name in the atlas."""
    pictures = {
        "CARPET": carpets(), "FLOOR": floors(), "MARBLE": marbles(), "WINDOW_WALL": window_wall(), "ELEVATOR": elevator(),
        "RACK": rack(), "CABINET": cabinet(), "PAPERS": papers(), "MUG": mug(), "MEETING": meeting_table(), "SOFA": sofa(),
        "PILLS": pill_table(), "PILLAR": pillar(),
    }
    for side in range(SIDES):
        pictures[f"CUBICLES.{side}"] = cubicle(side)
        pictures[f"HOLES.{side}"] = hole(side)
    for screen in range(3):
        pictures[f"COMPUTERS.{screen}"] = workstation(screen)
    for index, screens in enumerate([(0, 1), (2, 0, 1), (1, 2)]):
        pictures[f"PODS.{index}"] = desk_pod(screens)
    return pictures
