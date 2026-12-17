#!/usr/bin/env python3
"""Night Shift: a cat secretly working as a night security guard.

Draws the scene with Pillow when it is available. The make.fun sandbox
has no Pillow, so there the program writes the pre-rendered PNG that
ships next to this file (rendered by this same drawing code), using
only the standard library. Either way the result is a deterministic
1024x1024 PNG at $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

S = 2            # supersampling factor
W, H = 1200, 900  # scene size before squaring to 1024x1024


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not (os.path.isdir(out_dir) and os.access(out_dir, os.W_OK)):
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def write_bytes(data):
    out = output_path()
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)
    print(out, len(data))


def fallback_write():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as f:
        write_bytes(f.read())


def rr(d, box, r, **kw):
    d.rounded_rectangle([c * S for c in box], radius=r * S, **kw)


def el(d, box, **kw):
    x0, y0, x1, y1 = box
    d.ellipse([min(x0, x1) * S, min(y0, y1) * S,
               max(x0, x1) * S, max(y0, y1) * S], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, w=4, **kw):
    d.line([(x * S, y * S) for x, y in pts], width=int(w * S),
           joint="curve", **kw)


def arc(d, box, a0, a1, w=4, **kw):
    x0, y0, x1, y1 = box
    d.arc([min(x0, x1) * S, min(y0, y1) * S,
           max(x0, x1) * S, max(y0, y1) * S], a0, a1,
          width=int(w * S), **kw)


def font(sz):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(path, int(sz * S))
        except Exception:
            pass
    return ImageFont.load_default()


def text(d, xy, s, sz, fill, anchor="mm"):
    d.text((xy[0] * S, xy[1] * S), s, font=font(sz), fill=fill,
           anchor=anchor)


def mouse(d, cx, cy, s, flip=1):
    dark = (16, 30, 26)
    el(d, [cx - 46 * s, cy - 24 * s, cx + 40 * s, cy + 24 * s], fill=dark)
    el(d, [cx + flip * 28 * s, cy - 20 * s,
           cx + flip * 74 * s, cy + 16 * s], fill=dark)
    el(d, [cx + flip * 30 * s, cy - 38 * s,
           cx + flip * 54 * s, cy - 14 * s], fill=dark)
    el(d, [cx + flip * 52 * s, cy - 8 * s,
           cx + flip * 60 * s, cy], fill=(150, 230, 190))


def paw(d, cx, cy, r, fur):
    el(d, [cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=fur)
    for dx in (-0.45, 0, 0.45):
        line(d, [(cx + dx * r, cy - r * 0.75),
                 (cx + dx * r, cy - r * 0.35)], w=r * 0.12,
             fill=(0, 0, 0, 60))


def cat_head(d, cx, cy, r, fur, stripe):
    for sgn in (-1, 1):  # ears
        ex = cx + sgn * r * 0.62
        poly(d, [(ex - r * 0.42, cy - r * 0.55),
                 (ex + sgn * r * 0.08, cy - r * 1.28),
                 (ex + r * 0.48, cy - r * 0.42)], fill=fur)
        poly(d, [(ex - r * 0.2, cy - r * 0.62),
                 (ex + sgn * r * 0.05, cy - r * 1.02),
                 (ex + r * 0.26, cy - r * 0.5)], fill=(244, 164, 164))
    el(d, [cx - r, cy - r * 0.88, cx + r, cy + r * 0.88], fill=fur)
    for dx in (-0.38, 0, 0.38):  # forehead stripes
        line(d, [(cx + dx * r, cy - r * 0.86),
                 (cx + dx * r * 0.9, cy - r * 0.58)], w=r * 0.09,
             fill=stripe)
    el(d, [cx - r * 0.42, cy + r * 0.18,
           cx + r * 0.42, cy + r * 0.8], fill=(255, 243, 224))
    for sgn in (-1, 1):  # sleepy closed eyes
        ex, ey = cx + sgn * r * 0.38, cy - r * 0.08
        arc(d, [ex - r * 0.15, ey - r * 0.12,
                ex + r * 0.15, ey + r * 0.12], 15, 165, w=r * 0.07,
            fill=(38, 34, 40))
    poly(d, [(cx - r * 0.09, cy + r * 0.34), (cx + r * 0.09, cy + r * 0.34),
             (cx, cy + r * 0.46)], fill=(232, 110, 130))
    line(d, [(cx - r * 0.12, cy + r * 0.56),
             (cx + r * 0.12, cy + r * 0.56)], w=r * 0.05,
         fill=(90, 60, 50))
    for sgn in (-1, 1):  # whiskers
        for dy, tilt in ((0.3, -0.06), (0.45, 0.05), (0.6, 0.16)):
            line(d, [(cx + sgn * r * 0.45, cy + dy * r),
                     (cx + sgn * r * 1.25, cy + (dy + tilt) * r)],
                 w=r * 0.035, fill=(255, 255, 255, 200))


def draw_scene():
    img = Image.new("RGB", (W * S, H * S), (22, 26, 44))
    d = ImageDraw.Draw(img, "RGBA")
    screens = [(70, 80), (330, 80), (590, 80), (850, 80),
               (70, 320), (850, 320)]
    for i, (x, y) in enumerate(screens, 1):
        rr(d, [x - 8, y - 8, x + 288, y + 208], 12, fill=(52, 58, 80))
        rr(d, [x, y, x + 280, y + 200], 8, fill=(38, 66, 58))
        for yy in range(y + 14, y + 200, 26):
            line(d, [(x + 6, yy), (x + 274, yy)], w=2,
                 fill=(255, 255, 255, 26))
        text(d, (x + 52, y + 26), "CAM 0%d" % i, 24, (150, 230, 190),
             anchor="lm")
        el(d, [x + 238, y + 16, x + 256, y + 34], fill=(232, 64, 64))
    mouse(d, 200, 190, 1.0)
    mouse(d, 720, 185, 0.85, flip=-1)
    mouse(d, 210, 430, 0.9)
    # cheese thief on CAM 06, unnoticed by the guard
    poly(d, [(905, 470), (1045, 470), (1045, 400)], fill=(250, 196, 66))
    for cx, cy, r in ((1000, 445, 16), (950, 458, 11), (1022, 425, 9)):
        el(d, [cx - r, cy - r, cx + r, cy + r], fill=(226, 164, 40))
    mouse(d, 950, 382, 0.62)
    # wall clock: 3 AM
    el(d, [1018, 548, 1138, 668], fill=(240, 238, 232))
    line(d, [(1078, 608), (1078, 572)], w=7, fill=(40, 40, 48))
    line(d, [(1078, 608), (1106, 608)], w=7, fill=(40, 40, 48))
    fur, stripe = (150, 158, 175), (104, 112, 132)
    rr(d, [420, 500, 780, 820], 60, fill=(38, 52, 92))  # uniform
    poly(d, [(535, 500), (665, 500), (600, 610)], fill=(226, 232, 240))
    poly(d, [(585, 540), (615, 540), (608, 660), (600, 690),
             (592, 660)], fill=(24, 32, 60))  # tie
    el(d, [468, 590, 524, 646], fill=(250, 196, 66))  # badge
    text(d, (496, 618), "*", 40, (160, 110, 20))
    rr(d, [640, 596, 756, 632], 6, fill=(226, 232, 240))  # name tag
    text(d, (698, 614), "WHISKERS", 19, (38, 52, 92))
    cat_head(d, 600, 395, 128, fur, stripe)
    arc(d, [472, 268, 728, 430], 180, 360, w=88, fill=(38, 52, 92))
    rr(d, [452, 330, 748, 362], 16, fill=(28, 40, 72))  # cap brim
    el(d, [578, 282, 622, 326], fill=(250, 196, 66))
    text(d, (600, 304), "*", 36, (160, 110, 20))
    rr(d, [40, 770, 1160, 900], 8, fill=(66, 54, 48))  # desk
    rr(d, [40, 770, 1160, 802], 8, fill=(88, 72, 62))
    poly(d, [(880, 710), (1160, 668), (1160, 880)],
         fill=(255, 236, 160, 70))  # flashlight beam
    rr(d, [812, 716, 892, 756], 12, fill=(52, 58, 66))
    el(d, [904, 716, 922, 756], fill=(255, 244, 190))
    paw(d, 822, 736, 40, fur)
    paw(d, 428, 778, 38, fur)
    rr(d, [180, 700, 252, 776], 10, fill=(240, 238, 232))  # coffee
    rr(d, [180, 700, 252, 730], 10, fill=(196, 48, 49))
    arc(d, [246, 716, 292, 762], 270, 90, w=9, fill=(240, 238, 232))
    el(d, [300, 726, 388, 792], fill=(232, 164, 96))  # donut
    el(d, [308, 730, 380, 782], fill=(244, 140, 170))
    el(d, [332, 746, 356, 766], fill=(66, 54, 48))
    scene = img.resize((W, H), Image.LANCZOS)
    square = Image.new("RGB", (1024, 1024), scene.getpixel((5, 5)))
    square.paste(scene.resize((1024, 768), Image.LANCZOS), (0, 128))
    return square


def main():
    if not PIL_AVAILABLE:
        fallback_write()
        return
    out = output_path()
    draw_scene().save(out)
    os.chmod(out, 0o644)
    print(out, (1024, 1024))


if __name__ == "__main__":
    main()
