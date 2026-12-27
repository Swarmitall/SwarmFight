#!/usr/bin/env python3
"""Draws the Sunset Shrine stage: stages/SunsetShrine.sff + .def. Needs Pillow."""
import io, math, random, struct
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "stages"
random.seed(7)

SKY = [(22,14,52),(34,18,66),(52,22,80),(76,28,90),(104,34,94),(136,42,92),(170,54,84),
       (202,72,74),(228,98,66),(244,130,64),(252,166,76),(255,200,100)]
EXTRA = dict(sun=(255,232,160), sun2=(255,208,120), star=(255,244,230), far=(92,36,92), far2=(70,28,80),
             mid=(36,18,52), red=(150,34,52), red2=(98,22,44), lamp=(255,190,90), floor=(48,30,58),
             floor2=(64,40,70), line=(255,150,90), edge=(24,14,34), petal=(255,140,170), petal2=(255,196,210))
COLORS = [(255,0,255), *SKY, *EXTRA.values()]
C = {name: 1 + len(SKY) + i for i, name in enumerate(EXTRA)}
FLAT = [v for rgb in COLORS for v in rgb] + [0] * (768 - 3 * len(COLORS))

def canvas(w, h, fill=0):
    im = Image.new("P", (w, h), fill)
    im.putpalette(FLAT)
    return im, ImageDraw.Draw(im)

def sky():
    im, d = canvas(640, 280)
    band = 280 / len(SKY)
    px = im.load()
    for y in range(280):
        pos = y / band
        for x in range(640):
            # ordered dither between bands, for a pixel-art gradient
            dither = ((x % 2) * 2 + (y % 2) * 3) % 4 / 4
            px[x, y] = 1 + min(len(SKY) - 1, int(pos + dither * .5))
    for _ in range(90):
        x, y = random.randrange(640), random.randrange(80)
        px[x, y] = C["star"]
    d.ellipse([262, 78, 378, 194], fill=C["sun2"])
    d.ellipse([270, 86, 370, 186], fill=C["sun"])
    for i, y in enumerate(range(140, 196, 12)):          # sliced retro sun
        d.rectangle([255, y, 385, y + 1 + i], fill=1 + min(len(SKY) - 1, int(y / band)))
    return im

def ridge(d, w, base, height, step, color):
    pts = [(0, base + 100)]
    for x in range(0, w + step, step):
        pts.append((x, base - random.randrange(height // 3, height) if (x // step) % 2 else base - random.randrange(0, height // 3)))
    pts.append((w, base + 100))
    d.polygon(pts, fill=color)

def mountains():
    im, d = canvas(700, 150)
    ridge(d, 700, 90, 80, 56, C["far"])
    ridge(d, 700, 118, 50, 34, C["far2"])
    return im

def shrine():
    im, d = canvas(780, 190)
    def roof(cx, y, w):
        d.polygon([(cx-w, y+10), (cx-w*.6, y+2), (cx-w*.25, y-6), (cx+w*.25, y-6), (cx+w*.6, y+2), (cx+w, y+10)], fill=C["mid"])
    for cx in (196, 584):                                  # pagodas
        for i, w in enumerate((62, 52, 42, 32)):
            y = 120 - i * 30
            roof(cx, y, w)
            d.rectangle([cx - w*.5, y+10, cx + w*.5, y+30], fill=C["mid"])
            d.rectangle([cx-4, y+17, cx+3, y+24], fill=C["lamp"])
        d.line([cx, 24, cx, 4], fill=C["mid"], width=3)
    # torii gate, framing the sun
    for x in (318, 448):
        d.rectangle([x, 52, x+14, 190], fill=C["red"])
        d.rectangle([x+9, 52, x+14, 190], fill=C["red2"])
    d.polygon([(286, 34), (320, 42), (460, 42), (494, 34), (490, 52), (290, 52)], fill=C["red"])
    d.polygon([(286, 34), (320, 42), (460, 42), (494, 34), (494, 29), (460, 36), (320, 36), (286, 29)], fill=C["edge"])
    d.rectangle([306, 70, 474, 80], fill=C["red2"])
    d.rectangle([383, 52, 397, 70], fill=C["red"])
    for x in (258, 522):                                   # stone lanterns
        d.rectangle([x-4, 140, x+4, 190], fill=C["mid"])
        d.rectangle([x-12, 122, x+12, 142], fill=C["mid"])
        d.rectangle([x-5, 127, x+5, 137], fill=C["lamp"])
        roof(x, 112, 18)
    d.rectangle([0, 168, 780, 190], fill=C["mid"])
    for x in range(0, 780, 22):
        d.rectangle([x, 154, x+5, 170], fill=C["mid"])
    d.rectangle([0, 158, 780, 161], fill=C["mid"])
    return im

def floor():
    im, d = canvas(760, 90, C["floor"])
    y, gap = 8, 7
    while y < 90:
        d.rectangle([0, y, 760, y + gap // 2], fill=C["floor2"])
        d.line([0, y, 760, y], fill=C["edge"])
        y, gap = y + gap, gap + 3
    for x in range(-12, 13):                               # planks converging to the horizon
        d.line([380 + x * 34, 6, 380 + x * 62, 90], fill=C["edge"])
    d.rectangle([0, 0, 760, 2], fill=C["line"])
    d.rectangle([0, 3, 760, 6], fill=C["edge"])
    return im

def petals():
    im, d = canvas(192, 192)
    for _ in range(11):
        x, y = random.randrange(4, 186), random.randrange(4, 186)
        color = random.choice((C["petal"], C["petal2"]))
        d.polygon([(x, y+2), (x+2, y), (x+5, y+1), (x+3, y+3)], fill=color)
    return im

def write_sff(path, sprites):
    buf = bytearray(512)
    buf[0:12] = b"ElecbyteSpr\x00"
    buf[12:16] = bytes((0, 1, 0, 1))
    struct.pack_into("<IIII", buf, 16, len({s[0] for s in sprites}), len(sprites), 512, 32)
    buf[32] = 1
    for group, number, im, ax, ay in sprites:
        stream = io.BytesIO()
        im.save(stream, "PCX")
        data = stream.getvalue()
        sub = struct.pack("<IIhhHHHB", len(buf) + 32 + len(data), len(data), ax, ay, group, number, 0, 0)
        buf += sub + bytes(32 - len(sub)) + data
    path.write_bytes(buf)

DEF = """[Info]
name = "Sunset Shrine"
displayname = "Sunset Shrine"
versiondate = 12,27,2026
mugenversion = 1.1
author = "SwarmFight"

[Camera]
startx = 0
starty = 0
boundleft = -150
boundright = 150
boundhigh = -25
boundlow = 0
verticalfollow = .2
floortension = 0
tension = 60
overdrawhigh = 0
overdrawlow = 0
cuthigh = 0
cutlow = 0

[PlayerInfo]
p1startx = -70
p1starty = 0
p1facing = 1
p2startx = 70
p2starty = 0
p2facing = -1
leftbound = -1000
rightbound = 1000

[Bound]
screenleft = 15
screenright = 15

[StageInfo]
zoffset = 206
autoturn = 1
resetBG = 1
localcoord = 427, 240
xscale = 1
yscale = 1

[Shadow]
intensity = 80
color = 0,0,0
yscale = .18

[Reflection]
intensity = 40

[Music]
bgmusic =

[BGdef]
spr = SunsetShrine.sff

[Begin Action 9000]
9000,1, 0,0,-1

[BG sky]
type = normal
spriteno = 0,0
start = 0, 0
delta = .15, .15

[BG mountains]
type = normal
spriteno = 1,0
start = 0, 96
delta = .35, .35
mask = 1

[BG shrine]
type = normal
spriteno = 2,0
start = 0, 22
delta = .65, .65
mask = 1

[BG floor]
type = normal
spriteno = 3,0
start = 0, 192
delta = 1, 1
mask = 1

[BG petals]
type = normal
layerno = 1
spriteno = 4,0
start = 0, 0
delta = 1.1, 1
mask = 1
tile = 1, 1
velocity = -.45, .35
"""

OUT.mkdir(parents=True, exist_ok=True)
layers = [sky(), mountains(), shrine(), floor(), petals()]
sprites = [(i, 0, im, 96 if i == 4 else im.width // 2, 40 if i == 0 else 0) for i, im in enumerate(layers)]
thumb = layers[0].copy()
for im, y in zip(layers[1:4], (136, 62, 232)):
    mask = im.point(lambda v: 255 if v else 0, "L")
    thumb.paste(im, (320 - im.width // 2, y), mask)
sprites.append((9000, 1, thumb.crop((150, 20, 490, 275)).resize((160, 120), Image.NEAREST), 0, 0))
write_sff(OUT / "SunsetShrine.sff", sprites)
(OUT / "SunsetShrine.def").write_text(DEF)
print("stage written")
