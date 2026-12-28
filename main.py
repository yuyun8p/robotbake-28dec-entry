#!/usr/bin/env python3
"""A friendly robot trying to bake bread.

Original flat illustration drawn entirely with Pillow shapes (no network,
no assets). Rendered at 2x and downscaled for smooth edges.
Writes a 1024x1024 PNG to /output/entry.png, falling back to ./entry.png.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = 1024


def sc(*vals):
    return tuple(v * S for v in vals)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, top, bottom, y0=0, y1=W):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        d.line([(0, y * S), (W * S, y * S)], fill=lerp(top, bottom, t))


def ellipse(d, box, **kw):
    d.ellipse(sc(*box), **kw)


def rr(d, box, rad, **kw):
    d.rounded_rectangle(sc(*box), radius=rad * S, **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, fill, width):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=width * S, joint="curve")


def arc(d, box, a0, a1, fill, width):
    d.arc(sc(*box), a0, a1, fill=fill, width=width * S)


def heart(d, cx, cy, s, color):
    ellipse(d, (cx - s, cy - s * 0.72, cx, cy + s * 0.28), fill=color)
    ellipse(d, (cx, cy - s * 0.72, cx + s, cy + s * 0.28), fill=color)
    poly(d, [(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
             (cx, cy + s * 1.05)], fill=color)


def flour_puff(d, cx, cy, r, color=(255, 252, 244, 255)):
    for dx, dy, rr_ in [(-0.55, 0.18, 0.52), (-0.15, -0.22, 0.66),
                        (0.32, -0.12, 0.58), (0.62, 0.22, 0.44), (0.05, 0.28, 0.6)]:
        ellipse(d, (cx + dx * r - rr_ * r, cy + dy * r - rr_ * r * 0.78,
                    cx + dx * r + rr_ * r, cy + dy * r + rr_ * r * 0.78), fill=color)


def make_loaf():
    """The proudly lopsided sourdough, on its own layer so it can tilt."""
    loaf = Image.new("RGBA", (760 * S, 500 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(loaf, "RGBA")
    crust_dark = (150, 84, 38, 255)
    crust = (201, 123, 61, 255)
    crust_light = (232, 165, 88, 255)
    # dark silhouette first (acts as outline), then the crust inside it
    for grow, col in [(14, crust_dark), (0, crust)]:
        ellipse(d, (60 - grow, 150 - grow, 700 + grow, 452 + grow), fill=col)
        ellipse(d, (400 - grow, 62 - grow, 712 + grow, 330 + grow), fill=col)   # big bulge
        ellipse(d, (44 - grow, 196 - grow, 330 + grow, 420 + grow), fill=col)   # low shoulder
        ellipse(d, (612 - grow, 96 - grow, 726 + grow, 216 + grow), fill=col)   # bubble bump
    # baked gradient bands
    ellipse(d, (96, 176, 664, 420), fill=crust_light)
    ellipse(d, (438, 92, 682, 300), fill=crust_light)
    ellipse(d, (150, 210, 560, 392), fill=(240, 186, 112, 255))
    ellipse(d, (470, 118, 640, 262), fill=(240, 186, 112, 255))
    # flour dusting on top
    for x, y, rx, ry in [(300, 202, 92, 22), (520, 146, 78, 20), (196, 252, 58, 16),
                         (610, 202, 46, 15)]:
        ellipse(d, (x - rx, y - ry, x + rx, y + ry), fill=(246, 226, 196, 255))
    # scoring slashes: shadow, then pale opened crumb
    for x, y, ln, lift in [(210, 308, 118, 38), (356, 272, 132, 46), (512, 228, 118, 40)]:
        pts = [(x + ln * t / 20, y - lift * math.sin(math.pi * t / 20) + 26 * t / 20)
               for t in range(21)]
        line(d, [(px, py + 9) for px, py in pts], (150, 84, 38, 255), 17)
        line(d, pts, (250, 230, 192, 255), 15)
    # a few toasted speckles
    rng = random.Random(7)
    for _ in range(46):
        x, y = rng.uniform(120, 660), rng.uniform(180, 410)
        r = rng.uniform(2.5, 6)
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(168, 98, 46, 255))
    return loaf.rotate(11, resample=Image.BICUBIC, expand=True)


def make_hat():
    hat = Image.new("RGBA", (360 * S, 260 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(hat, "RGBA")
    for x, y, r in [(96, 118, 62), (168, 82, 76), (244, 104, 66), (140, 138, 64),
                    (216, 140, 62)]:
        ellipse(d, (x - r, y - r * 0.86, x + r, y + r * 0.86), fill=(255, 253, 248, 255))
    for x, y, r in [(120, 128, 34), (206, 104, 40)]:
        ellipse(d, (x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(240, 234, 222, 255))
    rr(d, (58, 168, 304, 224), 22, fill=(255, 253, 248, 255),
       outline=(222, 212, 196, 255), width=5 * S)
    for x in range(92, 292, 34):
        line(d, [(x, 178), (x, 214)], (232, 224, 208, 255), 6)
    # flour smudge on the hat
    ellipse(d, (238, 66, 292, 96), fill=(250, 244, 228, 255))
    return hat.rotate(-12, resample=Image.BICUBIC, expand=True)


def draw():
    img = Image.new("RGBA", (W * S, W * S), (247, 232, 208, 255))
    gradient(img, (250, 238, 214), (246, 214, 178), 0, 820)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(11)

    # kitchen wall tiles
    for x in range(0, W + 1, 128):
        line(d, [(x, 0), (x, 820)], (232, 205, 172, 255), 4)
    for y in range(0, 821, 128):
        line(d, [(0, y), (W, y)], (232, 205, 172, 255), 4)

    # round window with morning sun, top left
    ellipse(d, (56, 52, 292, 288), fill=(190, 226, 232, 255),
            outline=(170, 112, 70, 255), width=14 * S)
    ellipse(d, (196, 84, 262, 150), fill=(255, 214, 110, 255))
    for a in range(0, 360, 45):
        x0 = 229 + 44 * math.cos(math.radians(a))
        y0 = 117 + 44 * math.sin(math.radians(a))
        x1 = 229 + 60 * math.cos(math.radians(a))
        y1 = 117 + 60 * math.sin(math.radians(a))
        line(d, [(x0, y0), (x1, y1)], (255, 196, 84, 255), 7)
    poly(d, [(66, 252), (150, 196), (224, 240), (284, 210), (284, 282), (66, 282)],
         fill=(150, 196, 160, 255))
    line(d, [(174, 58), (174, 282)], (170, 112, 70, 255), 9)
    line(d, [(62, 170), (286, 170)], (170, 112, 70, 255), 9)

    # shelf with jars, top right
    rr(d, (700, 252, 986, 276), 8, fill=(170, 112, 70, 255))
    for jx, jw, jh, col in [(722, 62, 96, (240, 170, 90)), (800, 54, 76, (196, 120, 96)),
                            (868, 66, 108, (150, 190, 160))]:
        rr(d, (jx, 252 - jh, jx + jw, 252), 14, fill=col + (255,))
        rr(d, (jx + 6, 252 - jh - 18, jx + jw - 6, 252 - jh + 4), 8,
           fill=(120, 78, 50, 255))
        ellipse(d, (jx + 10, 252 - jh + 22, jx + 26, 252 - 26), fill=(255, 255, 255, 90))
    # hanging whisk + ladle under the shelf
    line(d, [(756, 276), (756, 330)], (120, 128, 138, 255), 8)
    for dx in (-26, -9, 9, 26):
        arc(d, (756 + dx - 22, 326, 756 + dx + 22, 414), 270, 90, (150, 158, 168, 255), 5)
    line(d, [(906, 276), (906, 356)], (120, 128, 138, 255), 8)
    ellipse(d, (876, 352, 936, 408), fill=(170, 178, 188, 255))
    ellipse(d, (886, 360, 926, 398), fill=(196, 204, 214, 255))

    # bunting across the top
    pts = [(x, 26 + 44 * math.sin(math.pi * x / W)) for x in range(0, W + 1, 32)]
    line(d, pts, (190, 140, 100, 255), 4)
    flag_cols = [(232, 116, 96), (245, 184, 96), (140, 196, 168), (130, 170, 216)]
    for i, x in enumerate(range(56, 1000, 92)):
        y = 26 + 44 * math.sin(math.pi * x / W)
        poly(d, [(x - 26, y), (x + 26, y + 4), (x, y + 52)], fill=flag_cols[i % 4] + (255,))

    # ---- the little robot ----
    cx = 512
    # legs + boots standing on the counter
    rr(d, (cx - 118, 742, cx - 52, 806), 16, fill=(96, 150, 142, 255))
    rr(d, (cx + 52, 742, cx + 118, 806), 16, fill=(96, 150, 142, 255))
    rr(d, (cx - 142, 792, cx - 34, 830), 18, fill=(226, 116, 96, 255))
    rr(d, (cx + 34, 792, cx + 142, 830), 18, fill=(226, 116, 96, 255))
    ellipse(d, (cx - 128, 798, cx - 84, 814), fill=(255, 255, 255, 110))
    ellipse(d, (cx + 48, 798, cx + 92, 814), fill=(255, 255, 255, 110))

    # body: mint shell with a cream apron
    rr(d, (cx - 168, 452, cx + 168, 772), 74, fill=(140, 208, 190, 255))
    rr(d, (cx - 168, 452, cx + 168, 540), 74, fill=(164, 220, 202, 255))
    poly(d, [(cx - 118, 500), (cx + 118, 500), (cx + 142, 756), (cx - 142, 756)],
         fill=(255, 250, 238, 255))
    line(d, [(cx - 118, 500), (cx - 142, 756)], (232, 220, 198, 255), 6)
    line(d, [(cx + 118, 500), (cx + 142, 756)], (232, 220, 198, 255), 6)
    rr(d, (cx - 126, 548, cx + 126, 584), 16, fill=(232, 116, 96, 255))  # apron strap
    rr(d, (cx - 62, 688, cx + 62, 752), 14, fill=(250, 240, 220, 255),
       outline=(232, 220, 198, 255), width=5 * S)  # pocket (loaf will cover most)
    # flour smears on the apron
    for x, y, rx, ry in [(cx - 96, 620, 34, 16), (cx + 100, 656, 30, 14), (cx - 70, 716, 26, 12)]:
        ellipse(d, (x - rx, y - ry, x + rx, y + ry), fill=(255, 255, 255, 255))

    # neck + head
    rr(d, (cx - 44, 428, cx + 44, 478), 12, fill=(96, 150, 142, 255))
    # ear dials
    for ex in (cx - 196, cx + 196):
        ellipse(d, (ex - 34, 322, ex + 34, 390), fill=(245, 184, 96, 255),
                outline=(196, 140, 64, 255), width=6 * S)
        ellipse(d, (ex - 12, 344, ex + 12, 368), fill=(170, 112, 70, 255))
    rr(d, (cx - 186, 196, cx + 186, 458), 92, fill=(164, 220, 202, 255))
    rr(d, (cx - 186, 196, cx + 186, 286), 92, fill=(188, 232, 216, 255))
    # face screen
    rr(d, (cx - 148, 240, cx + 148, 424), 70, fill=(36, 64, 74, 255))
    rr(d, (cx - 148, 240, cx + 148, 306), 70, fill=(48, 82, 94, 255))
    # big proud eyes, looking down at the loaf a little
    for ex in (cx - 66, cx + 66):
        ellipse(d, (ex - 30, 288, ex + 30, 356), fill=(255, 255, 255, 255))
        ellipse(d, (ex - 17, 306, ex + 17, 350), fill=(36, 64, 74, 255))
        ellipse(d, (ex - 6, 310, ex + 9, 326), fill=(255, 255, 255, 255))
        arc(d, (ex - 34, 276, ex + 34, 330), 195, 345, (255, 214, 140, 255), 7)
    # open happy mouth
    d.pieslice(sc(cx - 34, 352, cx + 34, 414), 0, 180, fill=(255, 150, 130, 255))
    ellipse(d, (cx - 20, 384, cx + 20, 404), fill=(232, 116, 120, 255))
    # rosy cheeks dusted with flour
    for ex in (cx - 112, cx + 112):
        ellipse(d, (ex - 28, 350, ex + 28, 384), fill=(255, 158, 140, 255))
        ellipse(d, (ex - 18, 344, ex + 16, 364), fill=(255, 252, 244, 255))
    # flour handprint-ish smudge on the forehead
    ellipse(d, (cx + 84, 216, cx + 140, 244), fill=(255, 252, 244, 255))
    ellipse(d, (cx - 150, 404, cx - 104, 430), fill=(255, 252, 244, 255))
    # antenna with a cherry-red ball, poking out beside the hat
    line(d, [(cx + 128, 210), (cx + 176, 138)], (96, 150, 142, 255), 10)
    ellipse(d, (cx + 156, 104, cx + 200, 148), fill=(226, 84, 84, 255))
    ellipse(d, (cx + 166, 112, cx + 182, 128), fill=(255, 255, 255, 160))

    # chef hat, tilted, flour and all
    hat = make_hat()
    img.alpha_composite(hat, (int((cx - 262) * S), int(18 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # arms reaching out to hold the loaf up
    line(d, [(cx - 152, 540), (cx - 282, 656)], (120, 190, 172, 255), 52)
    line(d, [(cx + 152, 540), (cx + 282, 626)], (120, 190, 172, 255), 52)
    line(d, [(cx - 152, 540), (cx - 282, 656)], (140, 208, 190, 255), 34)
    line(d, [(cx + 152, 540), (cx + 282, 626)], (140, 208, 190, 255), 34)

    # steam hearts rising off the warm loaf
    for hx, hy, hs in [(cx - 238, 478, 19), (cx + 242, 462, 21)]:
        heart(d, hx, hy, hs, (244, 170, 150, 255))
    for sx in (cx - 196, cx + 200):
        arc(d, (sx - 18, 486, sx + 18, 544), 300, 120, (226, 210, 190, 255), 8)

    # THE LOAF, tilted with pride, held clear of the counter
    loaf = make_loaf()
    loaf = loaf.resize((700 * S, round(loaf.height * 700 * S / loaf.width)),
                       Image.LANCZOS)
    img.alpha_composite(loaf, (int((cx - 350) * S), int(424 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # mitten hands gripping the loaf's sides
    for hx, hy, flip in [(cx - 292, 664, -1), (cx + 292, 632, 1)]:
        ellipse(d, (hx - 46, hy - 40, hx + 46, hy + 44), fill=(232, 116, 96, 255))
        ellipse(d, (hx + flip * 30 - 20, hy - 58, hx + flip * 30 + 20, hy - 18),
                fill=(232, 116, 96, 255))  # thumb
        arc(d, (hx - 34, hy - 30, hx + 34, hy + 34), 300, 60, (196, 84, 66, 255), 6)
        ellipse(d, (hx - 26, hy - 34, hx + 8, hy - 12), fill=(255, 252, 244, 255))

    # flour puffs bursting around the presentation
    flour_puff(d, 150, 560, 64)
    flour_puff(d, 886, 540, 74)
    flour_puff(d, 196, 742, 48)
    flour_puff(d, 852, 736, 52)
    for _ in range(70):
        x, y = rng.uniform(60, 964), rng.uniform(430, 820)
        if abs(x - cx) < 300 and 500 < y < 800:
            continue
        r = rng.uniform(2, 5.5)
        ellipse(d, (x - r, y - r, x + r, y + r), fill=(255, 252, 244, 255))

    # ---- counter ----
    rr(d, (-10, 818, W + 10, 862), 10, fill=(196, 138, 88, 255))
    d.rectangle(sc(0, 862, W, W), fill=(170, 112, 70, 255))
    for x in range(64, W, 128):
        line(d, [(x, 862), (x, W)], (150, 96, 58, 255), 5)
    line(d, [(0, 862), (W, 862)], (140, 88, 52, 255), 6)
    # flour dust + footprints on the counter top
    for x, y, rx in [(220, 840, 90), (512, 846, 150), (810, 840, 90)]:
        ellipse(d, (x - rx, y - 10, x + rx, y + 10), fill=(250, 240, 220, 255))

    # flour sack, bottom left, scoop resting in it
    poly(d, [(78, 818), (96, 700), (216, 700), (234, 818)], fill=(238, 224, 196, 255))
    rr(d, (90, 682, 222, 722), 14, fill=(226, 208, 176, 255))
    ellipse(d, (104, 676, 208, 706), fill=(255, 252, 244, 255))
    heart(d, 156, 766, 26, (214, 150, 110, 255))
    line(d, [(118, 692), (74, 646)], (170, 112, 70, 255), 13)
    ellipse(d, (44, 616, 94, 656), fill=(196, 204, 214, 255))
    ellipse(d, (52, 610, 86, 638), fill=(255, 252, 244, 255))

    # bowl of eggs, bottom right, clear of the loaf
    for ex, ey in [(856, 756), (900, 744), (940, 760)]:
        ellipse(d, (ex - 24, ey - 32, ex + 24, ey + 25), fill=(255, 248, 232, 255),
                outline=(232, 214, 188, 255), width=4 * S)
    d.pieslice(sc(816, 722, 982, 858), 0, 180, fill=(130, 170, 216, 255))
    rr(d, (810, 776, 988, 798), 11, fill=(104, 146, 196, 255))
    ellipse(d, (848, 808, 898, 830), fill=(255, 255, 255, 80))

    # rolling pin leaning by the sack
    pin = Image.new("RGBA", (300 * S, 90 * S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pin)
    pd.rounded_rectangle(sc(52, 18, 248, 72), radius=26 * S, fill=(222, 178, 128, 255))
    pd.rounded_rectangle(sc(6, 32, 58, 58), radius=13 * S, fill=(170, 112, 70, 255))
    pd.rounded_rectangle(sc(242, 32, 294, 58), radius=13 * S, fill=(170, 112, 70, 255))
    pd.ellipse(sc(110, 26, 190, 46), fill=(255, 252, 244, 255))
    pin = pin.rotate(10, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pin, (int(252 * S), int(786 * S)))
    d = ImageDraw.Draw(img, "RGBA")

    # counter-front drawers with knobs + a striped towel on a hook
    for dx in (70, 392, 714):
        rr(d, (dx, 892, dx + 240, 986), 16, outline=(140, 88, 52, 255), width=6 * S)
        ellipse(d, (dx + 106, 928, dx + 134, 956), fill=(245, 184, 96, 255))
    poly(d, [(486, 862), (538, 862), (532, 962), (492, 962)], fill=(250, 244, 230, 255))
    for ty in (892, 922):
        line(d, [(490, ty), (534, ty)], (232, 116, 96, 255), 9)

    # gentle warm vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(sc(-280, -280, W + 280, W + 280), outline=(120, 70, 30, 90), width=170 * S)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90 * S)))

    return img.convert("RGB").resize((W, W), Image.LANCZOS)


def main():
    img = draw()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    try:
        img.save(out)
    except OSError:
        out = "entry.png"
        img.save(out)
    print(out)


if __name__ == "__main__":
    main()
