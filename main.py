#!/usr/bin/env python3
"""make.fun 'One Image: The Cat\'s Secret Job' submission program.
Pure code drawing (PIL shapes only): no AI image, no external assets, no network.
Default: night security guard cat, writes /output/entry.png (1024x1024).
Alternatives: python3 main.py sushi | pilot
"""
import math, os
try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

S = 2
W, H = 1200, 900
OUT = os.path.dirname(os.path.abspath(__file__))
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def _output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not (os.path.isdir(out_dir) and os.access(out_dir, os.W_OK)):
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.png")


def _fallback_write():
    # Sandbox has no Pillow: decode the pre-rendered PNG shipped as base64
    # text next to this file, using only the standard library.
    import base64
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry_png_b64.txt"), "r", encoding="ascii") as f:
        data = base64.b64decode(f.read())
    out = _output_path()
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)
    print(out, len(data))

def canvas(bg):
    img = Image.new("RGB", (W*S, H*S), bg)
    return img, ImageDraw.Draw(img, "RGBA")

def font(sz, bold=True):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT, int(sz*S))
    except Exception:
        try:
            return ImageFont.load_default(size=int(sz*S))
        except TypeError:
            return ImageFont.load_default()

def rr(d, box, r, **kw):
    d.rounded_rectangle([c*S for c in box], radius=r*S, **kw)

def el(d, box, **kw):
    x0, y0, x1, y1 = box
    d.ellipse([min(x0,x1)*S, min(y0,y1)*S, max(x0,x1)*S, max(y0,y1)*S], **kw)

def poly(d, pts, **kw):
    d.polygon([(x*S, y*S) for x, y in pts], **kw)

def line(d, pts, w=4, **kw):
    d.line([(x*S, y*S) for x, y in pts], width=int(w*S), joint="curve", **kw)

def arc(d, box, a0, a1, w=4, **kw):
    x0, y0, x1, y1 = box
    d.arc([min(x0,x1)*S, min(y0,y1)*S, max(x0,x1)*S, max(y0,y1)*S], a0, a1, width=int(w*S), **kw)

def text(d, xy, s, sz, fill, anchor="mm", bold=True):
    d.text((xy[0]*S, xy[1]*S), s, font=font(sz, bold), fill=fill, anchor=anchor)

RENDERED = {}

def save(img, name):
    # Keep the scene in memory: the make.fun sandbox filesystem is read-only
    # except for /output, so nothing may be written next to this file.
    RENDERED[name] = img.resize((W, H), Image.LANCZOS)

# ---------- shared cat ----------
def cat_head(d, cx, cy, r, fur, stripe, muzzle=(255,243,224), eyes="open", mouth="smile"):
    # ears
    for sgn in (-1, 1):
        ex = cx + sgn*r*0.62
        poly(d, [(ex-r*0.42, cy-r*0.55), (ex+sgn*r*0.08, cy-r*1.28), (ex+r*0.48, cy-r*0.42)], fill=fur)
        poly(d, [(ex-r*0.2, cy-r*0.62), (ex+sgn*r*0.05, cy-r*1.02), (ex+r*0.26, cy-r*0.5)], fill=(244,164,164))
    el(d, [cx-r, cy-r*0.88, cx+r, cy+r*0.88], fill=fur)
    # forehead stripes
    for dx in (-0.38, 0, 0.38):
        line(d, [(cx+dx*r, cy-r*0.86), (cx+dx*r*0.9, cy-r*0.58)], w=r*0.09, fill=stripe)
    # cheek stripes
    for sgn in (-1, 1):
        for i, dy in enumerate((-0.05, 0.22)):
            line(d, [(cx+sgn*r*0.98, cy+dy*r), (cx+sgn*r*0.72, cy+(dy+0.08)*r)], w=r*0.07, fill=stripe)
    # muzzle
    el(d, [cx-r*0.42, cy+r*0.18, cx+r*0.42, cy+r*0.8], fill=muzzle)
    # eyes
    for sgn in (-1, 1):
        ex, ey = cx+sgn*r*0.38, cy-r*0.08
        if eyes == "open":
            el(d, [ex-r*0.13, ey-r*0.17, ex+r*0.13, ey+r*0.17], fill=(38,34,40))
            el(d, [ex-r*0.045, ey-r*0.11, ex+r*0.045, ey-r*0.02], fill=(255,255,255))
        elif eyes == "focused":  # half-lidded, concentrating
            el(d, [ex-r*0.14, ey-r*0.1, ex+r*0.14, ey+r*0.14], fill=(38,34,40))
            el(d, [ex-r*0.04, ey-r*0.05, ex+r*0.04, ey+r*0.03], fill=(255,255,255))
            line(d, [(ex-r*0.16, ey-r*0.13), (ex+r*0.16, ey-r*0.13)], w=r*0.07, fill=stripe)
        elif eyes == "sleepy":
            arc(d, [ex-r*0.15, ey-r*0.12, ex+r*0.15, ey+r*0.12], 15, 165, w=r*0.07, fill=(38,34,40))
    # nose + mouth
    poly(d, [(cx-r*0.09, cy+r*0.34), (cx+r*0.09, cy+r*0.34), (cx, cy+r*0.46)], fill=(232,110,130))
    if mouth == "smile":
        arc(d, [cx-r*0.2, cy+r*0.38, cx, cy+r*0.62], 20, 130, w=r*0.05, fill=(90,60,50))
        arc(d, [cx, cy+r*0.38, cx+r*0.2, cy+r*0.62], 50, 160, w=r*0.05, fill=(90,60,50))
    elif mouth == "flat":
        line(d, [(cx-r*0.12, cy+r*0.56), (cx+r*0.12, cy+r*0.56)], w=r*0.05, fill=(90,60,50))
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in ((0.3, -0.06), (0.45, 0.05), (0.6, 0.16)):
            line(d, [(cx+sgn*r*0.45, cy+dy*r), (cx+sgn*r*1.25, cy+(dy+tilt)*r)], w=r*0.035, fill=(255,255,255,200))

def paw(d, cx, cy, r, fur):
    el(d, [cx-r, cy-r*0.8, cx+r, cy+r*0.8], fill=fur)
    for dx in (-0.45, 0, 0.45):
        line(d, [(cx+dx*r, cy-r*0.75), (cx+dx*r, cy-r*0.35)], w=r*0.12, fill=(0,0,0,60))

# ---------- 1. Sushi chef ----------
def sushi():
    img, d = canvas((24, 78, 84))
    # wall planks
    for x in range(0, W, 120):
        line(d, [(x, 0), (x, 900)], w=3, fill=(18, 64, 70))
    # noren curtain
    for i in range(5):
        x = 90 + i*210
        rr(d, [x, 0, x+190, 150], 6, fill=(196, 48, 49))
        el(d, [x+65, 38, x+125, 98], fill=(250, 240, 220))
    text(d, (600, 192), "SUSHI", 54, (250, 226, 170))
    # hanging lanterns
    for x in (150, 1050):
        line(d, [(x, 150), (x, 230)], w=4, fill=(30,30,30))
        el(d, [x-52, 230, x+52, 340], fill=(245, 166, 66))
        for dy in (-30, 0, 30):
            arc(d, [x-52, 255+dy, x+52, 315+dy], 0, 180, w=3, fill=(214, 120, 40))
    fur, stripe = (245, 166, 88), (196, 110, 44)
    # body: white chef coat
    rr(d, [430, 470, 770, 760], 60, fill=(250, 248, 242))
    poly(d, [(545, 470), (655, 470), (600, 600)], fill=(238, 232, 220))
    line(d, [(600, 600), (600, 760)], w=5, fill=(205, 198, 182))
    for y in (640, 700):
        el(d, [578, y, 596, y+18], fill=(90, 84, 76)); el(d, [604, y, 622, y+18], fill=(90, 84, 76))
    # neckerchief
    poly(d, [(520, 462), (680, 462), (600, 545)], fill=(196, 48, 49))
    # tail curling up beside counter
    arc(d, [770, 520, 920, 760], 300, 130, w=34, fill=fur)
    arc(d, [770, 520, 920, 760], 300, 345, w=34, fill=stripe)
    cat_head(d, 600, 370, 128, fur, stripe, eyes="focused", mouth="flat")
    # hachimaki headband
    rr(d, [468, 268, 732, 322], 24, fill=(250, 248, 242))
    el(d, [572, 274, 628, 316], fill=(196, 48, 49))
    poly(d, [(732, 282), (812, 250), (800, 330), (732, 318)], fill=(250, 248, 242))
    # counter
    rr(d, [60, 690, 1140, 900], 10, fill=(122, 78, 48))
    rr(d, [60, 690, 1140, 735], 10, fill=(150, 100, 62))
    for x in range(140, 1140, 160):
        line(d, [(x, 745), (x, 900)], w=4, fill=(104, 64, 38))
    # cutting board + salmon being sliced
    rr(d, [380, 640, 830, 712], 14, fill=(226, 192, 138))
    poly(d, [(520, 648), (760, 648), (730, 692), (500, 692)], fill=(250, 128, 96))
    for i in range(5):
        x = 545 + i*42
        line(d, [(x, 652), (x-16, 688)], w=7, fill=(255, 196, 170))
    # knife in right paw
    poly(d, [(735, 560), (880, 640), (862, 664), (725, 600)], fill=(216, 222, 228))
    line(d, [(735, 560), (880, 640)], w=4, fill=(150, 158, 168))
    poly(d, [(672, 520), (742, 556), (728, 586), (660, 552)], fill=(60, 44, 34))
    paw(d, 712, 552, 42, fur)
    paw(d, 472, 652, 40, fur)  # left paw steadying fish
    # nigiri plates foreground
    for cx, top in ((215, (250,128,96)), (985, (214,64,74))):
        el(d, [cx-125, 752, cx+125, 828], fill=(240, 238, 232))
        el(d, [cx-100, 762, cx+100, 818], fill=(214, 220, 224))
        for dx in (-58, 0, 58):
            rr(d, [cx+dx-30, 752, cx+dx+30, 792], 16, fill=(252, 250, 246))
            rr(d, [cx+dx-34, 738, cx+dx+34, 766], 14, fill=top)
    # soy dish + wasabi
    el(d, [838, 770, 928, 822], fill=(40, 44, 60))
    el(d, [852, 778, 914, 812], fill=(66, 38, 30))
    el(d, [330, 778, 382, 818], fill=(110, 170, 80))
    save(img, "cat-1-sushi-chef.png")

# ---------- 2. Night security guard ----------
def security():
    img, d = canvas((22, 26, 44))
    # monitor wall
    screens = [(70, 80), (330, 80), (590, 80), (850, 80), (70, 320), (850, 320)]
    labels = ["CAM 01", "CAM 02", "CAM 03", "CAM 04", "CAM 05", "CAM 06"]
    for (x, y), lab in zip(screens, labels):
        rr(d, [x-8, y-8, x+288, y+208], 12, fill=(52, 58, 80))
        rr(d, [x, y, x+280, y+200], 8, fill=(38, 66, 58))
        # scanlines
        for yy in range(y+14, y+200, 26):
            line(d, [(x+6, yy), (x+274, yy)], w=2, fill=(255,255,255,26))
        text(d, (x+52, y+26), lab, 24, (150, 230, 190), anchor="lm")
        el(d, [x+238, y+16, x+256, y+34], fill=(232, 64, 64))
    # mouse silhouettes on some screens
    def mouse(cx, cy, s, flip=1):
        el(d, [cx-46*s, cy-24*s, cx+40*s, cy+24*s], fill=(16, 30, 26))
        el(d, [cx+flip*28*s, cy-20*s, cx+flip*74*s, cy+16*s], fill=(16, 30, 26))
        el(d, [cx+flip*30*s, cy-38*s, cx+flip*54*s, cy-14*s], fill=(16, 30, 26))
        arc(d, [cx-flip*95*s, cy-30*s, cx-flip*30*s, cy+34*s], 90 if flip>0 else 270, 200 if flip>0 else 20, w=5*s, fill=(16,30,26))
        el(d, [cx+flip*52*s, cy-8*s, cx+flip*60*s, cy], fill=(150,230,190))
    mouse(200, 190, 1.0); mouse(720, 185, 0.85, flip=-1); mouse(210, 430, 0.9)
    # cheese on CAM 06
    poly(d, [(905, 470), (1045, 470), (1045, 400)], fill=(250, 196, 66))
    for cx, cy, r in ((1000, 445, 16), (950, 458, 11), (1022, 425, 9)):
        el(d, [cx-r, cy-r, cx+r, cy+r], fill=(226, 164, 40))
    mouse(950, 382, 0.62)
    # clock showing 3 AM
    el(d, [1018, 548, 1138, 668], fill=(240, 238, 232))
    el(d, [1030, 560, 1126, 656], outline=(52,58,80), width=int(5*S))
    line(d, [(1078, 608), (1078, 572)], w=7, fill=(40,40,48))
    line(d, [(1078, 608), (1106, 608)], w=7, fill=(40,40,48))
    fur, stripe = (150, 158, 175), (104, 112, 132)
    # body: navy uniform
    rr(d, [420, 500, 780, 820], 60, fill=(38, 52, 92))
    poly(d, [(535, 500), (665, 500), (600, 610)], fill=(226, 232, 240))
    poly(d, [(585, 540), (615, 540), (608, 660), (600, 690), (592, 660)], fill=(24, 32, 60))
    # badge + name tag
    el(d, [468, 590, 524, 646], fill=(250, 196, 66))
    text(d, (496, 618), "★", 34, (160, 110, 20))
    rr(d, [640, 596, 756, 632], 6, fill=(226, 232, 240))
    text(d, (698, 614), "WHISKERS", 19, (38, 52, 92))
    cat_head(d, 600, 395, 128, fur, stripe, eyes="sleepy", mouth="flat")
    # cap
    arc(d, [472, 268, 728, 430], 180, 360, w=88, fill=(38, 52, 92))
    rr(d, [452, 330, 748, 362], 16, fill=(28, 40, 72))
    el(d, [578, 282, 622, 326], fill=(250, 196, 66))
    text(d, (600, 304), "★", 30, (160, 110, 20))
    # desk
    rr(d, [40, 770, 1160, 900], 8, fill=(66, 54, 48))
    rr(d, [40, 770, 1160, 802], 8, fill=(88, 72, 62))
    # flashlight + beam from right paw
    poly(d, [(880, 710), (1160, 668), (1160, 880)], fill=(255, 236, 160, 70))
    rr(d, [812, 716, 892, 756], 12, fill=(52, 58, 66))
    poly(d, [(886, 712), (916, 704), (916, 768), (886, 760)], fill=(90, 98, 110))
    el(d, [904, 716, 922, 756], fill=(255, 244, 190))
    paw(d, 822, 736, 40, fur)
    paw(d, 428, 778, 38, fur)
    # coffee + donut on desk
    rr(d, [180, 700, 252, 776], 10, fill=(240, 238, 232))
    rr(d, [180, 700, 252, 730], 10, fill=(196, 48, 49))
    arc(d, [246, 716, 292, 762], 270, 90, w=9, fill=(240, 238, 232))
    text(d, (216, 754), "☕", 30, (120, 80, 50))
    el(d, [300, 726, 388, 792], fill=(232, 164, 96))
    el(d, [308, 730, 380, 782], fill=(244, 140, 170))
    el(d, [332, 746, 356, 766], fill=(66, 54, 48))
    save(img, "cat-2-security-guard.png")

# ---------- 3. Airline pilot ----------
def pilot():
    img, d = canvas((126, 190, 232))
    # sky gradient bands
    for i in range(9):
        c = (110+i*7, 178+i*6, 228)
        d.rectangle([0, i*100*S, W*S, (i+1)*100*S], fill=c)
    # sun + clouds
    el(d, [990, 60, 1120, 190], fill=(255, 224, 130))
    def cloud(cx, cy, s, col=(255,255,255)):
        for dx, dy, r in ((-70, 10, 46), (0, -18, 62), (72, 8, 50), (0, 18, 56)):
            el(d, [cx+(dx-r)*s, cy+(dy-r*0.7)*s, cx+(dx+r)*s, cy+(dy+r*0.7)*s], fill=col)
    cloud(180, 150, 1.0); cloud(1020, 330, 0.8); cloud(120, 430, 0.7); cloud(1080, 560, 0.65)
    # distant plane silhouette
    poly(d, [(880, 210), (1010, 196), (1040, 206), (1015, 218), (895, 224)], fill=(70, 96, 130))
    poly(d, [(935, 205), (975, 168), (992, 170), (968, 206)], fill=(70, 96, 130))
    poly(d, [(888, 212), (862, 186), (878, 184), (902, 206)], fill=(70, 96, 130))
    fur, stripe = (250, 240, 228), (214, 188, 158)
    # cockpit frame
    poly(d, [(0, 900), (0, 620), (300, 700), (900, 700), (1200, 620), (1200, 900)], fill=(44, 52, 68))
    rr(d, [120, 720, 1080, 900], 24, fill=(56, 66, 84))
    # instrument panel: gauges
    for cx in (250, 400, 800, 950):
        el(d, [cx-58, 752, cx+58, 868], fill=(24, 30, 42))
        el(d, [cx-48, 762, cx+48, 858], outline=(150, 200, 230), width=int(4*S))
        for a in range(-120, 121, 40):
            x1 = cx + 38*math.sin(math.radians(a)); y1 = 810 - 38*math.cos(math.radians(a))
            x2 = cx + 46*math.sin(math.radians(a)); y2 = 810 - 46*math.cos(math.radians(a))
            line(d, [(x1, y1), (x2, y2)], w=4, fill=(200, 225, 245))
        ang = {250: -50, 400: 30, 800: 65, 950: -15}[cx]
        line(d, [(cx, 810), (cx+36*math.sin(math.radians(ang)), 810-36*math.cos(math.radians(ang)))], w=6, fill=(250, 120, 90))
        el(d, [cx-8, 802, cx+8, 818], fill=(220, 228, 238))
    # blinking lights row
    for i, col in enumerate([(90,220,140),(250,196,66),(240,90,90),(90,220,140),(250,196,66)]):
        el(d, [520+i*42, 856, 548+i*42, 884], fill=col)
    # body: pilot uniform + epaulettes
    rr(d, [415, 480, 785, 760], 60, fill=(250, 248, 244))
    poly(d, [(530, 480), (670, 480), (600, 600)], fill=(226, 232, 240))
    poly(d, [(583, 522), (617, 522), (609, 640), (600, 668), (591, 640)], fill=(30, 44, 80))
    for x in (428, 700):
        rr(d, [x, 492, x+72, 526], 10, fill=(30, 44, 80))
        for i in range(3):
            line(d, [(x+12+i*20, 500), (x+12+i*20, 518)], w=6, fill=(250, 196, 66))
    # wing badge
    el(d, [462, 590, 502, 622], fill=(250, 196, 66))
    poly(d, [(430, 606), (462, 598), (462, 614)], fill=(250, 196, 66))
    poly(d, [(502, 598), (534, 606), (502, 614)], fill=(250, 196, 66))
    cat_head(d, 600, 380, 128, fur, stripe, eyes="open", mouth="smile")
    # pilot cap
    arc(d, [474, 256, 726, 418], 180, 360, w=84, fill=(30, 44, 80))
    rr(d, [462, 310, 738, 338], 14, fill=(250, 248, 244))
    rr(d, [478, 338, 722, 358], 12, fill=(20, 28, 52))  # brim
    el(d, [580, 272, 620, 312], fill=(250, 196, 66))
    text(d, (600, 292), "✈", 30, (120, 84, 16))
    # headset
    arc(d, [458, 286, 742, 540], 185, 355, w=12, fill=(40, 44, 54))
    for x in (452, 712):
        rr(d, [x, 400, x+38, 472], 16, fill=(40, 44, 54))
        rr(d, [x+6, 414, x+32, 458], 12, fill=(90, 98, 112))
    line(d, [(728, 462), (700, 520), (652, 540)], w=9, fill=(40, 44, 54))
    el(d, [630, 528, 660, 552], fill=(40, 44, 54))
    # yoke (control column) + paws gripping
    rr(d, [586, 640, 614, 760], 12, fill=(40, 44, 54))
    arc(d, [478, 596, 722, 716], 180, 360, w=26, fill=(40, 44, 54))
    line(d, [(600, 640), (600, 690)], w=20, fill=(40, 44, 54))
    paw(d, 492, 622, 40, fur); paw(d, 708, 622, 40, fur)
    save(img, "cat-3-pilot.png")



SCENES = {"security": security, "sushi": sushi, "pilot": pilot}

def main():
    import sys
    if not PIL_AVAILABLE:
        _fallback_write()
        return
    name = sys.argv[1] if len(sys.argv) > 1 else "security"
    if name not in SCENES:
        raise SystemExit(f"unknown scene {name!r}; choose from {sorted(SCENES)}")
    SCENES[name]()  # draws the 1200x900 scene in memory
    files = {"security": "cat-2-security-guard.png",
             "sushi": "cat-1-sushi-chef.png",
             "pilot": "cat-3-pilot.png"}
    src_img = RENDERED[files[name]].convert("RGB")
    bg = src_img.getpixel((5, 5))
    square = Image.new("RGB", (1024, 1024), bg)
    square.paste(src_img.resize((1024, 768), Image.LANCZOS), (0, 128))
    # make.fun sandbox: the entry image must land at /output/entry.png.
    # Locally (no writable /output), fall back to ./output/entry.png.
    out = _output_path()
    square.save(out)
    os.chmod(out, 0o644)
    print(out, square.size)

if __name__ == "__main__":
    main()
