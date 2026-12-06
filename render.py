#!/usr/bin/env python3
"""Render the Cutest Cat Photo Contest entry v2: 'Pip in the Box'.

An original storybook illustration drawn from code with Pillow: a tiny
grey-blue kitten with one blue eye and one green eye peeks out of a
cardboard box, two paws draped over the front edge, a paper butterfly
perched on the corner. Deterministic: same bytes on every run.
Output: entry.png, 1024x1024, PNG, under 1 MiB.

Run: python3 render.py  (writes entry.png next to this file)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: warm storybook, cool-grey kitten ---------------------------
BG_TOP = (255, 248, 236)
BG_BOT = (248, 228, 196)
FLOOR_TOP = (240, 214, 168)
FLOOR_BOT = (226, 188, 128)
GLOW = (255, 246, 214, 80)
BOX = (206, 164, 110)
BOX_DARK = (178, 134, 82)
BOX_LIGHT = (224, 186, 134)
BOX_INSIDE = (112, 80, 50)
TAPE = (232, 200, 150)
FUR = (151, 167, 187)
FUR_DARK = (118, 134, 156)
FUR_LIGHT = (186, 198, 214)
MUZZLE = (228, 234, 240)
PAW = (168, 182, 200)
PINK_EAR = (240, 164, 168)
NOSE = (228, 122, 128)
TONGUE = (238, 140, 140)
IRIS_BLUE = (96, 152, 205)
IRIS_GREEN = (104, 178, 124)
IRIS_RIM = (70, 80, 95)
PUPIL = (28, 24, 26)
OUTLINE = (88, 100, 118)
WHISKER = (96, 104, 118)
BUTTERFLY = (240, 140, 60)
BUTTERFLY_DARK = (200, 100, 40)
CAPTION = (110, 76, 44)
SHADOW = (110, 70, 30, 100)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    """Deterministic vertical gradient as an RGB image."""
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(h - 1, 1))
    return img.resize((w, h))


def bezier(p0, p1, p2, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((x, y))
    return pts


def draw_background():
    img = vertical_gradient((W, H), BG_TOP, BG_BOT).convert("RGBA")
    # floor band with a soft faded top edge (no hard line)
    floor = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    fd = ImageDraw.Draw(floor)
    for y in range(260):
        a = min(255, int(255 * y / 70))
        fd.line([(0, y), (W, y)], fill=lerp(FLOOR_TOP, FLOOR_BOT,
                                            y / 259) + (a,))
    img.alpha_composite(floor, (0, H - 260))
    # soft radial glow behind the box, top-left window light
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([120, 40, 760, 640], fill=(255, 246, 214, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(glow)
    # diagonal window light, top-left to bottom-right
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(120, -40), (380, -40), (1024, 640), (1024, 1024),
                (780, 1024), (40, 280)], fill=(255, 253, 242, 80))
    beam = beam.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(beam)
    # dust motes / bokeh
    motes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for (x, y, r, a) in [(280, 220, 15, 65), (360, 400, 10, 50),
                         (220, 520, 12, 55), (760, 260, 9, 45),
                         (820, 480, 13, 60), (160, 700, 8, 40)]:
        md.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, a))
    motes = motes.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(motes)
    return img


def draw_head():
    """Kitten head on its own layer so it can be tilted a few degrees."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 512, 430, 195
    # ears
    d.polygon([(386, 288), (398, 108), (502, 250)], fill=FUR)
    d.polygon([(638, 288), (626, 108), (522, 250)], fill=FUR)
    d.polygon([(408, 264), (414, 150), (480, 232)], fill=PINK_EAR)
    d.polygon([(616, 264), (610, 150), (544, 232)], fill=PINK_EAR)
    # head
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=FUR)
    # forehead tabby stripes
    for (x0, y0, x1, y1, s, e) in [
            (452, 226, 572, 330, 250, 290),
            (420, 250, 500, 350, 230, 290),
            (524, 250, 604, 350, 250, 310)]:
        d.arc([x0, y0, x1, y1], s, e, fill=FUR_DARK, width=12)
    # cheek stripes
    for (x0, y0, x1, y1, s, e) in [
            (330, 420, 400, 490, 300, 20), (624, 420, 694, 490, 160, 240)]:
        d.arc([x0, y0, x1, y1], s, e, fill=FUR_DARK, width=9)
    # muzzle
    d.ellipse([418, 448, 606, 560], fill=MUZZLE)
    # eyes: big and round, left blue, right green (heterochromia)
    for ex, iris in ((432, IRIS_BLUE), (592, IRIS_GREEN)):
        d.ellipse([ex - 50, 366, ex + 50, 466], fill=(255, 255, 255))
        d.ellipse([ex - 44, 372, ex + 44, 460], fill=iris)
        d.ellipse([ex - 44, 372, ex + 44, 460], outline=IRIS_RIM, width=4)
        d.ellipse([ex - 14, 378, ex + 14, 454], fill=PUPIL)
        d.ellipse([ex - 24, 378, ex - 4, 398], fill=(255, 255, 255))
        d.ellipse([ex + 12, 434, ex + 22, 444], fill=(255, 255, 255))
        # upper lid line
        d.arc([ex - 52, 360, ex + 52, 452], 200, 340, fill=OUTLINE, width=5)
    # nose
    d.polygon([(488, 478), (536, 478), (512, 504)], fill=NOSE)
    d.ellipse([486, 472, 538, 490], fill=NOSE)
    # mouth + tiny tongue tip
    d.arc([478, 500, 512, 530], 20, 160, fill=OUTLINE, width=4)
    d.arc([512, 500, 546, 530], 20, 160, fill=OUTLINE, width=4)
    d.rounded_rectangle([500, 526, 524, 544], radius=9, fill=TONGUE)
    # NOTE: ImageDraw on an RGBA layer REPLACES the alpha instead of
    # blending, so a translucent blush drawn here would turn brown over
    # the dark box interior. Blush is applied on its own layer below.
    return layer.rotate(3, center=(cx, cy), resample=Image.BICUBIC)


def draw_blush():
    """Pale blush on its own layer, composited correctly over the fur."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([366, 486, 402, 508], fill=(250, 170, 160, 70))
    d.ellipse([622, 486, 658, 508], fill=(250, 170, 160, 70))
    layer = layer.filter(ImageFilter.GaussianBlur(3))
    return layer.rotate(3, center=(512, 430), resample=Image.BICUBIC)
    # whiskers
    for side in (-1, 1):
        bx = cx + side * 96
        for k, (dy, bend) in enumerate([(-6, -26), (8, -6), (22, 16)]):
            y0 = 500 + dy
            pts = bezier((bx, y0), (bx + side * 55, y0 + bend),
                         (bx + side * 108, y0 + bend * 2))
            d.line(pts, fill=WHISKER, width=3, joint="curve")
    return layer.rotate(3, center=(cx, cy), resample=Image.BICUBIC)


def draw_box_front(d):
    """Cardboard box front face; drawn AFTER the head so the chin and
    neck hide behind it — the kitten is peeking OUT of the box."""
    # front face
    d.rectangle([150, 560, 874, 930], fill=BOX)
    # right side face for depth
    d.polygon([(874, 560), (910, 528), (910, 898), (874, 930)],
              fill=BOX_DARK)
    # top edge highlight
    d.rectangle([150, 560, 874, 572], fill=BOX_LIGHT)
    # tape strip down the middle
    d.rectangle([498, 560, 526, 930], fill=TAPE)
    d.line([(498, 560), (498, 930)], fill=BOX_DARK, width=2)
    d.line([(526, 560), (526, 930)], fill=BOX_DARK, width=2)
    # kraft texture: faint horizontal strokes (opaque light tan — the
    # same alpha-replace caveat as the blush applies here)
    for (x0, y, x1) in [(180, 640, 420), (600, 700, 850), (200, 800, 440),
                        (580, 840, 830), (220, 880, 400)]:
        d.line([(x0, y), (x1, y)], fill=(216, 178, 124), width=3)
    # hand-written label on the front
    d.rectangle([620, 660, 820, 730], outline=BOX_DARK, width=3)
    d.line([(640, 686), (800, 686)], fill=BOX_DARK, width=3)
    d.line([(640, 706), (770, 706)], fill=BOX_DARK, width=3)


def draw_flaps(d):
    # open flaps sticking up/out from the top corners
    d.polygon([(150, 560), (116, 372), (224, 330), (256, 560)],
              fill=BOX_LIGHT)
    d.polygon([(874, 560), (908, 372), (800, 330), (768, 560)],
              fill=BOX_LIGHT)
    d.polygon([(150, 560), (116, 372), (224, 330), (256, 560)],
              outline=BOX_DARK, width=3)
    d.polygon([(874, 560), (908, 372), (800, 330), (768, 560)],
              outline=BOX_DARK, width=3)


def draw_paws(d):
    """Two paws draped over the box's front top edge."""
    for px in (395, 629):
        d.rounded_rectangle([px - 52, 540, px + 52, 648], radius=48,
                            fill=PAW)
        d.rounded_rectangle([px - 52, 540, px + 52, 648], radius=48,
                            outline=FUR_DARK, width=3)
        d.arc([px - 26, 606, px - 4, 640], 90, 270, fill=FUR_DARK, width=3)
        d.arc([px + 4, 606, px + 26, 640], 90, 270, fill=FUR_DARK, width=3)
        # toe beans hint
        d.ellipse([px - 30, 560, px - 6, 584], fill=FUR_LIGHT)
        d.ellipse([px + 6, 560, px + 30, 584], fill=FUR_LIGHT)


def draw_butterfly():
    """Small paper butterfly on the right flap corner, own layer."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 812, 452  # sits fully on the right flap face
    # upper wings
    d.ellipse([cx - 66, cy - 44, cx - 6, cy + 6], fill=BUTTERFLY)
    d.ellipse([cx + 6, cy - 44, cx + 66, cy + 6], fill=BUTTERFLY)
    # lower wings
    d.ellipse([cx - 48, cy + 2, cx - 6, cy + 40], fill=BUTTERFLY_DARK)
    d.ellipse([cx + 6, cy + 2, cx + 48, cy + 40], fill=BUTTERFLY_DARK)
    # wing dots
    d.ellipse([cx - 52, cy - 30, cx - 34, cy - 12], fill=(255, 220, 150))
    d.ellipse([cx + 34, cy - 30, cx + 52, cy - 12], fill=(255, 220, 150))
    # body + antennae
    d.rounded_rectangle([cx - 5, cy - 34, cx + 5, cy + 34], radius=5,
                        fill=(60, 40, 30))
    d.line([(cx - 2, cy - 32), (cx - 18, cy - 56)], fill=(60, 40, 30),
           width=3)
    d.line([(cx + 2, cy - 32), (cx + 18, cy - 56)], fill=(60, 40, 30),
           width=3)
    return layer.rotate(-14, center=(cx, cy), resample=Image.BICUBIC)


def draw_caption(img):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 30)
    except OSError:
        font = ImageFont.load_default()
    d.text((512, 972), "Pip claimed the box. The box is hers now.",
           font=font, fill=CAPTION, anchor="mm")


def render():
    img = draw_background()
    # soft shadow under the box
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([140, 896, 924, 962], fill=SHADOW)
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(shadow)

    # box interior (dark) behind the kitten
    box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(box)
    bd.rectangle([210, 300, 814, 560], fill=BOX_INSIDE)
    bd.rectangle([210, 300, 814, 314], fill=BOX_DARK)
    img.alpha_composite(box)

    # kitten head peeking out, then its blush on top
    img.alpha_composite(draw_head())
    img.alpha_composite(draw_blush())

    # box front face + flaps hide the chin/neck
    front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(front)
    draw_box_front(fd)
    draw_flaps(fd)
    img.alpha_composite(front)

    # paws draped over the front edge
    paws = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(paws)
    draw_paws(pd)
    img.alpha_composite(paws)

    # butterfly on the right flap
    img.alpha_composite(draw_butterfly())

    # gentle vignette to keep the eye on the cat (kept very light)
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-260, -260, 340, 340], fill=(90, 50, 10, 14))
    vd.ellipse([684, -260, 1284, 340], fill=(90, 50, 10, 14))
    vd.ellipse([-260, 684, 340, 1284], fill=(90, 50, 10, 14))
    vd.ellipse([684, 684, 1284, 1284], fill=(90, 50, 10, 14))
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    img.alpha_composite(vig)

    draw_caption(img)
    out = img.convert("RGB")
    out.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = render()
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")
    assert size <= 1_048_576, "over the 1 MiB gate"
