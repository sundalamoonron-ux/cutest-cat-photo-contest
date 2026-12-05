#!/usr/bin/env python3
"""Render the Cutest Cat Photo Contest entry: 'Milo in the Sunbeam'.

An original storybook illustration drawn from code with Pillow: a ginger
kitten sitting upright in a warm sunbeam, head tilted, big amber eyes on
the viewer, one paw resting on a red yarn ball. Deterministic: same
bytes on every run. Output: entry.png, 1024x1024, PNG, under 1 MiB.

Run: python3 render.py  (writes entry.png next to this file)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: warm storybook ---------------------------------------------
BG_TOP = (255, 247, 234)
BG_BOT = (246, 224, 184)
FLOOR_TOP = (239, 215, 164)
FLOOR_BOT = (227, 190, 130)
BEAM = (255, 253, 242, 64)
GINGER = (232, 146, 59)
GINGER_DARK = (206, 114, 32)
GINGER_LIGHT = (242, 169, 92)
CREAM = (251, 231, 192)
BELLY = (253, 240, 211)
PINK_EAR = (242, 160, 160)
NOSE = (232, 123, 123)
TONGUE = (240, 138, 138)
IRIS = (217, 138, 38)
IRIS_RIM = (138, 90, 26)
PUPIL = (31, 19, 10)
OUTLINE = (122, 74, 30)
WHISKER = (107, 68, 35)
YARN = (217, 79, 61)
YARN_DARK = (178, 58, 44)
YARN_LIGHT = (232, 112, 92)
CAPTION = (122, 74, 34)
SHADOW = (120, 80, 40, 90)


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
        a = min(255, int(255 * y / 70))  # fade in over the top 70 px
        fd.line([(0, y), (W, y)], fill=lerp(FLOOR_TOP, FLOOR_BOT,
                                            y / 259) + (a,))
    img.alpha_composite(floor, (0, H - 260))
    # soft radial glow behind the cat
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([212, 80, 812, 680], fill=(255, 244, 200, 90))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(glow)
    # diagonal sunbeam, top-left to bottom-right
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(180, -40), (430, -40), (1024, 700), (1024, 1024),
                (760, 1024), (60, 300)], fill=(255, 253, 242, 95))
    beam = beam.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(beam)
    # dust motes / bokeh in the beam
    motes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(motes)
    for (x, y, r, a) in [(300, 250, 16, 70), (380, 420, 10, 55),
                         (250, 560, 12, 60), (700, 300, 9, 50),
                         (760, 520, 14, 65), (180, 720, 8, 45)]:
        md.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 220, a))
    motes = motes.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(motes)
    return img


def draw_tail(d):
    # tail sweeps out from behind the body, along the floor, and curls
    # up beside the yarn ball; the cream tip sits ON the tail's end.
    pts = bezier((648, 780), (800, 800), (836, 884))
    d.line(pts, fill=GINGER_DARK, width=56, joint="curve")
    pts2 = bezier((650, 772), (794, 792), (826, 876))
    d.line(pts2, fill=GINGER, width=42, joint="curve")
    # tip: cream cap centred on the curve's end, overlapping the line
    d.ellipse([796, 856, 852, 912], fill=CREAM)
    d.ellipse([806, 866, 842, 902], fill=GINGER_LIGHT)


def draw_body(d):
    # soft ground shadow is drawn on the bg layer; body here.
    # No side shading: flat warm ginger reads cleaner in storybook style;
    # depth comes from the cream belly and the ground shadow.
    d.ellipse([302, 410, 722, 872], fill=GINGER)
    # cream belly
    d.ellipse([392, 560, 632, 856], fill=BELLY)
    # tabby stripes on the body sides
    for (x0, y0, x1, y1, s, e) in [
            (330, 520, 400, 580, 200, 290), (330, 620, 400, 680, 200, 290),
            (624, 520, 694, 580, 250, 340), (624, 620, 694, 680, 250, 340)]:
        d.arc([x0, y0, x1, y1], s, e, fill=GINGER_DARK, width=10)


def draw_head():
    """Head on its own layer so it can be tilted a few degrees."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, r = 512, 380, 185
    # ears
    d.polygon([(382, 262), (398, 92), (500, 232)], fill=GINGER)
    d.polygon([(642, 262), (626, 92), (524, 232)], fill=GINGER)
    d.polygon([(404, 240), (412, 132), (478, 216)], fill=PINK_EAR)
    d.polygon([(620, 240), (612, 132), (546, 216)], fill=PINK_EAR)
    # head
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GINGER)
    # forehead tabby stripes
    for (x0, y0, x1, y1, s, e) in [
            (452, 196, 572, 300, 250, 290),
            (420, 220, 500, 320, 230, 290),
            (524, 220, 604, 320, 250, 310)]:
        d.arc([x0, y0, x1, y1], s, e, fill=GINGER_DARK, width=12)
    # cheek stripes
    for (x0, y0, x1, y1, s, e) in [
            (330, 400, 400, 470, 300, 20), (624, 400, 694, 470, 160, 240)]:
        d.arc([x0, y0, x1, y1], s, e, fill=GINGER_DARK, width=9)
    # muzzle
    d.ellipse([418, 428, 606, 540], fill=CREAM)
    # eyes: big amber, looking at the viewer
    for ex in (430, 594):
        d.ellipse([ex - 44, 336, ex + 44, 424], fill=(255, 255, 255))
        d.ellipse([ex - 40, 340, ex + 40, 420], fill=IRIS)
        d.ellipse([ex - 40, 340, ex + 40, 420], outline=IRIS_RIM, width=4)
        d.ellipse([ex - 13, 348, ex + 13, 412], fill=PUPIL)
        d.ellipse([ex - 22, 348, ex - 2, 368], fill=(255, 255, 255))
        d.ellipse([ex + 12, 392, ex + 22, 402], fill=(255, 255, 255))
        # upper lid line
        d.arc([ex - 46, 330, ex + 46, 420], 200, 340, fill=OUTLINE, width=5)
    # nose
    d.polygon([(488, 448), (536, 448), (512, 474)], fill=NOSE)
    d.ellipse([486, 442, 538, 460], fill=NOSE)
    # mouth + tiny tongue tip
    d.arc([478, 470, 512, 500], 20, 160, fill=OUTLINE, width=4)
    d.arc([512, 470, 546, 500], 20, 160, fill=OUTLINE, width=4)
    d.rounded_rectangle([500, 496, 524, 514], radius=9, fill=TONGUE)
    # blush
    d.ellipse([360, 452, 408, 482], fill=(240, 150, 120, 90))
    d.ellipse([616, 452, 664, 482], fill=(240, 150, 120, 90))
    # whiskers
    for side in (-1, 1):
        bx = cx + side * 96
        for k, (dy, bend) in enumerate([( -6, -26), (8, -6), (22, 16)]):
            y0 = 470 + dy
            pts = bezier((bx, y0), (bx + side * 55, y0 + bend),
                         (bx + side * 108, y0 + bend * 2))
            d.line(pts, fill=WHISKER, width=3, joint="curve")
    return layer.rotate(-4, center=(cx, cy), resample=Image.BICUBIC)


def draw_paws_and_yarn(d):
    # front paws
    for px in (440, 584):
        d.ellipse([px - 56, 800, px + 56, 876], fill=CREAM)
        d.ellipse([px - 56, 800, px + 56, 876], outline=GINGER_DARK, width=3)
        d.arc([px - 24, 838, px - 2, 872], 90, 270, fill=GINGER_DARK, width=3)
        d.arc([px + 2, 838, px + 24, 872], 90, 270, fill=GINGER_DARK, width=3)
    # red yarn ball under the right paw
    bx, by, br = 706, 868, 52
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=YARN)
    for (x0, y0, x1, y1, s, e) in [
            (bx - br, by - br + 8, bx + br, by + br - 8, 200, 330),
            (bx - br, by - br + 22, bx + br, by + br - 22, 20, 150),
            (bx - br + 6, by - br, bx + br - 6, by + br, 300, 60)]:
        d.arc([x0, y0, x1, y1], s, e, fill=YARN_DARK, width=7)
    d.ellipse([bx - 26, by - 34, bx + 2, by - 8], fill=YARN_LIGHT)
    # loose thread curling from the ball
    pts = bezier((bx - 46, by + 20), (bx - 110, by + 34), (bx - 150, by - 6))
    d.line(pts, fill=YARN_DARK, width=5, joint="curve")


def draw_caption(img):
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 32)
    except OSError:
        font = ImageFont.load_default()
    d.text((512, 966), "Milo, 8 weeks old - guarding his favourite sunbeam.",
           font=font, fill=CAPTION, anchor="mm")


def render():
    img = draw_background()
    # soft shadow under the cat
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([300, 838, 724, 906], fill=SHADOW)
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(shadow)

    cat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cat)
    draw_tail(cd)
    draw_body(cd)
    draw_paws_and_yarn(cd)
    img.alpha_composite(cat)
    img.alpha_composite(draw_head())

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
