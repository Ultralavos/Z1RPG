"""The Windows tracker's pictures made from Z1RPG's own (desktop/Z1RPGTracker/img): the quest items and the horseshoe
from their pixel art (z1rpg.quest's ITEMS, z1rpg.horseshoe's ART), the rods, the blood sword, the stick and the red
bombs recolored from the game's pictures already there. Run from the repo: python scripts/gen_tracker_img.py"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from z1rpg import quest, horseshoe  # noqa: E402

IMG = os.path.join(os.path.dirname(__file__), "..", "desktop", "Z1RPGTracker", "img")
WHITE = (236, 238, 236, 255)
BLUE = [(8, 16, 144, 255), (120, 124, 236, 255), WHITE]
RED = [(152, 34, 32, 255), (212, 136, 32, 255), WHITE]
LINK = [(116, 196, 0, 255), (212, 136, 32, 255), (120, 60, 0, 255)]
PALS = {0: LINK, 1: BLUE, 2: RED}


def art(rows: str, pal) -> Image.Image:
    rows = rows.strip("\n").split("\n")
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in "123":
                im.putpixel((x + 4, y), pal[int(c) - 1])
    return im


def recolor(name: str, table: dict) -> Image.Image:
    im = Image.open(os.path.join(IMG, name + ".png")).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] in table:
                px[x, y] = table[px[x, y]]
    return im


def main():
    for (name, pal, rows), key in zip(quest.ITEMS, ("broom", "necklace", "pineapple", "hibiscus", "lens")):
        art(rows, PALS[pal]).save(os.path.join(IMG, key + ".png"))
    art(horseshoe.ART, BLUE).transpose(Image.FLIP_TOP_BOTTOM).save(os.path.join(IMG, "horseshoe.png"))
    blue_red = {BLUE[0]: RED[0], BLUE[1]: RED[1]}
    recolor("wand", blue_red).save(os.path.join(IMG, "firerod.png"))
    recolor("wand", {}).save(os.path.join(IMG, "icerod.png"))
    recolor("bomb", blue_red).save(os.path.join(IMG, "redbomb.png"))
    recolor("sword3", {WHITE: (252, 116, 96, 255), RED[1]: RED[0], RED[0]: (88, 0, 0, 255)}).save(
        os.path.join(IMG, "sword4.png"))
    stick = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for k in range(11):                                  # (the blue stick: a plain rod, the first weapon)
        stick.putpixel((7, 2 + k), BLUE[1])
        stick.putpixel((8, 2 + k), BLUE[0])
    stick.putpixel((7, 13), BLUE[0]); stick.putpixel((8, 13), BLUE[0])
    stick.save(os.path.join(IMG, "sword0.png"))
    # (shop wares) a magic refill: the potion in green; a pity heart: a small heart
    recolor("potion1", {BLUE[0]: (0, 120, 0, 255), BLUE[1]: (88, 216, 84, 255)}).save(os.path.join(IMG, "mpot.png"))
    heart = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, r in enumerate([".11.11..", "1221221.", "1222221.", "1222221.", ".12221..", "..121...", "...1...."]):
        for x, c in enumerate(r):
            if c != ".":
                heart.putpixel((x + 4, y + 5), RED[0] if c == "1" else (252, 116, 96, 255))
    heart.save(os.path.join(IMG, "pheart.png"))


if __name__ == "__main__":
    main()
