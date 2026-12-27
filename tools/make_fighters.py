#!/usr/bin/env python3
"""Draws every fighter's pixel sprites and writes their .sff + .air files. Needs Pillow."""
import math, struct
from pathlib import Path
from PIL import Image, ImageDraw

from roster import ROSTER

CHARS = Path(__file__).resolve().parent.parent / "chars"
W, H, AX, AY = 320, 240, 160, 200

COLORS = [(255,0,255),(24,16,32),(242,190,150),(198,132,108),(150,32,52),(212,64,72),
          (236,92,44),(166,50,40),(52,48,98),(34,30,66),(244,244,250),(70,60,66),
          (255,140,34),(255,208,60),(255,250,220),(255,207,63),(170,170,190)]
T,INK,SKIN,SKIN2,HAIR,HAIR2,GI,GI2,PANT,PANT2,WHITE,SHOE,ORANGE,YELLOW,CORE,GOLD,GREY = range(17)
LIGHT, DARK = 32, 64          # palette offsets for the rim light and shadow copies
S, BULK, STYLE = 1.0, 1.0, "spiky"

def use(cfg):
    """Switch palette and body shape to one fighter."""
    global COLORS, S, BULK, STYLE
    S, BULK, STYLE = cfg["scale"], cfg["bulk"], cfg["style"]
    c = cfg["colors"]
    skin = cfg.get("skin", [(242,190,150),(198,132,108)])
    grey = tuple(v * 7 // 10 for v in c[6])
    COLORS = [(255,0,255),(24,16,32),*skin,*c[:11],c[11],grey]

def layer():
    im = Image.new("P", (W, H), T)
    return im, ImageDraw.Draw(im)

def pt(p): return (AX + p[0]*S, AY + p[1]*S)

def limb(d, pts, color, width):
    q = [pt(p) for p in pts]
    width = max(1, round(width * S * (BULK if width >= 7 else 1)))
    d.line(q, fill=color, width=width)
    r = (width - 1) / 2
    for x, y in q:
        d.ellipse([x-r, y-r, x+r, y+r], fill=color)

def dot(d, p, r, color):
    x, y = pt(p)
    r *= S
    d.ellipse([x-r, y-r, x+r, y+r], fill=color)

def poly(d, c, pts, color):
    d.polygon([pt((c[0]+x, c[1]+y)) for x, y in pts], fill=color)

def stamp(dst, src):
    """Paste a part with a 1px dark outline around it."""
    s, o = src.load(), dst.load()
    box = src.point(lambda v: 255 if v != T else 0, "L").getbbox()
    if not box: return
    for y in range(max(box[1]-1, 0), min(box[3]+1, H)):
        for x in range(max(box[0]-1, 0), min(box[2]+1, W)):
            if s[x, y] != T: o[x, y] = s[x, y]
            else:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    if 0 <= x+dx < W and 0 <= y+dy < H and s[x+dx, y+dy] != T:
                        o[x, y] = INK
                        break

def part(dst, fn):
    im, d = layer()
    fn(d)
    stamp(dst, im)

def leg(dst, hip, knee, foot, back):
    def f(d):
        limb(d, [hip, knee], PANT2 if back else PANT, 12)
        limb(d, [knee, foot], PANT2 if back else PANT, 10)
    part(dst, f)
    part(dst, lambda d: limb(d, [(foot[0]-2, foot[1]), (foot[0]+6, foot[1])], SHOE, 7))

def arm(dst, sh, el, hand, back):
    part(dst, lambda d: limb(d, [sh, el, hand], SKIN2 if back else SKIN, 8))
    def f(d):
        mid = ((el[0]+hand[0])/2, (el[1]+hand[1])/2)
        limb(d, [mid, hand], GREY if back else WHITE, 8)
        dot(d, hand, 5, GREY if back else WHITE)
    part(dst, f)

def head(dst, c, tail, hurt):
    def f(d):
        def box(x0, y0, x1, y1, color):
            d.rectangle([pt((c[0]+x0, c[1]+y0)), pt((c[0]+x1, c[1]+y1))], fill=color)
        def face_line(x0, y0, x1, y1, color):
            d.line([pt((c[0]+x0, c[1]+y0)), pt((c[0]+x1, c[1]+y1))], fill=color, width=max(1, round(S)))
        if STYLE == "golem":
            poly(d, c, [(-6,-6),(-18,-14),(-24,-28),(-13,-21),(-4,-12)], HAIR)
            poly(d, c, [(2,-10),(6,-22),(17,-30),(13,-18),(10,-6)], HAIR)
            poly(d, c, [(-11,-7),(-5,-12),(8,-11),(13,-3),(12,7),(5,12),(-8,10),(-12,2)], SKIN)
            poly(d, c, [(-2,-4),(13,-5),(12,1),(-1,0)], INK)
            box(3, -3, 11, -1, CORE if not hurt else HAIR)
            face_line(2, 6, 11, 5, HAIR2)
            face_line(-6, -9, -2, 2, HAIR2)
            return
        if STYLE == "spiky":
            poly(d, c, [(-9,-2),(-20,-10),(-11,-11),(-16,-23),(-5,-16),(0,-27),(5,-16),
                        (15,-22),(12,-11),(20,-9),(10,-5),(-6,4)], HAIR)
        elif STYLE == "ponytail":
            poly(d, c, [(-6,-8),(-18,-12),(-27,-2+tail),(-30,14+tail),(-24,28-tail),(-18,12),(-16,2),(-8,2)], HAIR)
        elif STYLE == "storm":
            poly(d, c, [(-8,2),(-30,-2+tail),(-17,-8),(-31,-18-tail),(-12,-15),(-18,-28),
                        (0,-17),(14,-20),(10,-8),(-4,0)], HAIR)
        dot(d, c, 10, SKIN)
        if STYLE == "spiky":
            poly(d, c, [(-10,3),(-12,-6),(-6,-13),(4,-15),(12,-9),(9,-6),(2,-8),(-4,-4)], HAIR)
            poly(d, c, [(-6,-13),(0,-19),(3,-14),(-2,-11)], HAIR2)
            limb(d, [(c[0]-10, c[1]-5), (c[0]+10, c[1]-5)], WHITE, 3)
            limb(d, [(c[0]-10, c[1]-5), (c[0]-18, c[1]-2+tail), (c[0]-27, c[1]-1-tail)], WHITE, 3)
        elif STYLE == "ponytail":
            poly(d, c, [(-11,5),(-13,-6),(-7,-13),(3,-15),(11,-10),(13,-1),(9,-5),(5,-2),(1,-8),(-4,-3),(-5,6)], HAIR)
            poly(d, c, [(-5,-13),(2,-14),(4,-11),(-3,-9)], HAIR2)
            dot(d, (c[0]-10, c[1]-9), 3, GOLD)
        elif STYLE == "storm":
            poly(d, c, [(-11,2),(-12,-7),(-5,-14),(8,-14),(16,-8),(8,-7),(10,-2),(3,-6),(-4,-3)], HAIR)
            poly(d, c, [(-4,-12),(6,-13),(12,-9),(2,-10)], HAIR2)
            limb(d, [(c[0]-8, c[1]+9), (c[0]+8, c[1]+9)], GOLD, 5)
            limb(d, [(c[0]-8, c[1]+9), (c[0]-20, c[1]+8+tail), (c[0]-30, c[1]+11-tail)], GOLD, 4)
        elif STYLE == "bruiser":
            poly(d, c, [(-11,-3),(-10,-13),(9,-14),(12,-7),(2,-8),(-4,-6),(-6,2),(-9,3)], HAIR)
            poly(d, c, [(-6,5),(2,7),(10,4),(9,11),(2,14),(-5,11)], HAIR)
            face_line(-6,-12,7,-12, HAIR2)
        if hurt:
            face_line(2,-1,7,0, INK)
            box(3,5,6,7, INK)
        else:
            face_line(2,-2,8,-1, INK)
            box(4,0,5,2, INK)
            face_line(4,6,7,6, SKIN2)
    part(dst, f)

SHADED = (SKIN, HAIR, GI, PANT, PANT2, WHITE, SHOE)

def shade(im):
    """Anime-style two-tone: light from the upper right, shadow on the lower left."""
    src = im.copy().load()
    px = im.load()
    box = im.point(lambda v: 255 if v != T else 0, "L").getbbox()
    edge = lambda x, y: not (0 <= x < W and 0 <= y < H) or src[x, y] in (T, INK)
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            v = src[x, y]
            if v not in SHADED: continue
            if edge(x+2, y-2): px[x, y] = v + LIGHT
            elif edge(x-3, y+2): px[x, y] = v + DARK

def fighter(p):
    im = Image.new("P", (W, H), T)
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    sh_b, sh_f = (ch[0]-6, ch[1]), (ch[0]+5, ch[1]+1)
    arm(im, sh_b, *p["ab"], True)
    leg(im, (hip[0]-4, hip[1]), *p["lb"], True)
    def torso(d):
        limb(d, [hip, ch], GI, 19)
        limb(d, [(hip[0]-6, hip[1]), (ch[0]-6, ch[1]+2)], GI2, 6)
        limb(d, [(ch[0]+1, ch[1]-4), ((hip[0]+ch[0])/2+3, (hip[1]+ch[1])/2)], SKIN, 4)
        limb(d, [(hip[0]-8, hip[1]-1), (hip[0]+8, hip[1]-1)], GOLD, 5)
    part(im, torso)
    if STYLE == "golem":
        for dx, dy, h in ((-14,2,17),(-6,-4,13),(-17,12,11)):
            part(im, lambda d, dx=dx, dy=dy, h=h: d.polygon([pt((ch[0]+dx-5, ch[1]+dy)), pt((ch[0]+dx-8, ch[1]+dy-h)),
                                                          pt((ch[0]+dx+4, ch[1]+dy-3))], fill=HAIR))
        part(im, lambda d: limb(d, [(ch[0]+3, ch[1]+2), (ch[0]-2, ch[1]+9), ((hip[0]+ch[0])/2+4, (hip[1]+ch[1])/2+4)], HAIR2, 3))
    if STYLE == "bruiser":
        part(im, lambda d: dot(d, (ch[0]-7, ch[1]-1), 8, PANT))
    leg(im, (hip[0]+4, hip[1]), *p["lf"], False)
    head(im, hd, p.get("tail", 0), p.get("hurt", False))
    arm(im, sh_f, *p["af"], False)
    if STYLE == "golem":
        part(im, lambda d: d.polygon([pt((sh_f[0]-9, sh_f[1]+4)), pt((sh_f[0]-4, sh_f[1]-13)), pt((sh_f[0]+2, sh_f[1]-4)),
                                      pt((sh_f[0]+10, sh_f[1]-9)), pt((sh_f[0]+8, sh_f[1]+6))], fill=HAIR))
    if STYLE == "ponytail":
        hand = p["af"][1]
        part(im, lambda d: d.polygon([pt((hand[0], hand[1]-3)), pt((hand[0]+27, hand[1]-20)),
                                      pt((hand[0]+5, hand[1]+2))], fill=CORE))
    shade(im)
    body = im.point(lambda v: 255 if v != T else 0, "L").getbbox()
    if p.get("aura"):
        d = ImageDraw.Draw(im)
        pos, r = p["aura"]
        dot(d, pos, r, ORANGE); dot(d, pos, r*0.68, YELLOW); dot(d, pos, r*0.34, CORE)
    return im, body

def P(hip=(0,-42), chest=(3,-64), head_=(6,-81), ab=((-13,-55),(2,-52)), af=((17,-53),(27,-68)),
      lb=((-12,-22),(-18,-3)), lf=((14,-23),(17,-3)), **kw):
    return dict(hip=hip, chest=chest, head=head_, ab=ab, af=af, lb=lb, lf=lf, **kw)

def breathe(dy, tail):
    return P(chest=(3,-64+dy), head_=(6,-81+dy), af=((17,-53+dy),(27,-68+dy)),
             ab=((-13,-55+dy),(2,-52+dy)), tail=tail)

GUARD = dict(af=((18,-58),(16,-82)), ab=((4,-54),(14,-74)))
CR = dict(hip=(-4,-24), chest=(1,-44), lb=((-19,-21),(-16,-3)), lf=((16,-25),(17,-3)))
def C(**kw):
    a = dict(head_=(5,-60), ab=((-13,-34),(3,-32)), af=((17,-34),(25,-48)), **CR)
    a.update(kw)
    return P(**a)
AIR = dict(hip=(0,-52), chest=(3,-74), lb=((-14,-40),(-16,-22)), lf=((16,-46),(11,-28)))
def J(**kw):
    a = dict(head_=(6,-91), ab=((-16,-72),(-8,-60)), af=((19,-64),(28,-76)), **AIR)
    a.update(kw)
    return P(**a)

POSES = {
 "idle0": breathe(0,0), "idle1": breathe(1,2), "idle2": breathe(2,0), "idle3": breathe(1,-2),
 "walk0": P(lb=((-10,-23),(-20,-3)), lf=((15,-24),(20,-3)), tail=2),
 "walk1": P(hip=(0,-44), chest=(3,-66), head_=(6,-83), lb=((-3,-22),(-9,-8)), lf=((8,-22),(9,-3))),
 "walk2": P(lb=((12,-24),(10,-3)), lf=((0,-21),(-8,-3)), tail=-2),
 "walk3": P(hip=(0,-44), chest=(3,-66), head_=(6,-83), lb=((8,-25),(2,-9)), lf=((6,-21),(4,-3))),
 "run0": P(hip=(2,-42), chest=(15,-60), head_=(23,-74), ab=((0,-60),(-14,-56)), af=((6,-52),(-6,-46)),
           lb=((-16,-28),(-30,-14)), lf=((22,-30),(24,-6)), tail=-3),
 "run1": P(hip=(2,-45), chest=(15,-63), head_=(23,-77), ab=((-2,-62),(-17,-60)), af=((6,-55),(-8,-50)),
           lb=((4,-24),(-10,-12)), lf=((10,-23),(2,-5)), tail=3),
 "half": P(hip=(-2,-33), chest=(2,-54), head_=(6,-71), ab=((-13,-45),(2,-42)), af=((17,-44),(26,-58)),
           lb=((-16,-20),(-17,-3)), lf=((16,-24),(17,-3))),
 "crouch": C(),
 "jumpup": J(), "jumpfwd": J(head_=(9,-90), chest=(5,-73), tail=-3),
 "jumpback": J(head_=(1,-91), chest=(0,-74), tail=3),
 "fall": J(lb=((-12,-32),(-16,-12)), lf=((12,-34),(14,-14)), ab=((-19,-80),(-24,-92)), af=((21,-78),(28,-90))),
 "guard_s": P(head_=(3,-80), **GUARD),
 "guard_c": C(head_=(3,-60), af=((18,-36),(14,-60)), ab=((4,-34),(13,-54))),
 "guard_a": J(head_=(3,-90), af=((18,-68),(15,-92)), ab=((4,-64),(14,-84))),
 "lp0": P(af=((2,-56),(12,-66)), ab=((-10,-56),(6,-60))),
 "lp1": P(hip=(3,-42), chest=(9,-64), head_=(11,-81), af=((27,-65),(44,-66)), ab=((-6,-54),(8,-56)),
          lf=((19,-24),(21,-3))),
 "up0": C(head_=(8,-59), af=((8,-28),(20,-30))),
 "up1": P(hip=(4,-48), chest=(8,-70), head_=(7,-87), af=((27,-78),(28,-106)), ab=((-12,-58),(-2,-50)),
          lb=((-8,-26),(-14,-3)), lf=((15,-26),(14,-3)), tail=4),
 "lk0": P(hip=(-3,-43), chest=(-3,-65), head_=(-1,-82), lf=((20,-44),(17,-24)), lb=((-6,-22),(-8,-3))),
 "lk1": P(hip=(-2,-43), chest=(-8,-64), head_=(-8,-81), lf=((21,-43),(44,-45)), lb=((-6,-22),(-8,-3)),
          af=((8,-54),(12,-68))),
 "hk0": P(hip=(-6,-43), chest=(-10,-64), head_=(-10,-81), lf=((10,-55),(0,-35)), lb=((-9,-22),(-10,-3))),
 "hk1": P(hip=(-2,-46), chest=(-18,-62), head_=(-25,-76), lf=((21,-60),(43,-76)), lb=((-4,-23),(-8,-3)),
          af=((-2,-46),(8,-38)), ab=((-30,-52),(-40,-46)), tail=4),
 "cp1": C(af=((26,-41),(44,-42))),
 "ck1": C(hip=(-8,-20), chest=(-12,-40), head_=(-10,-56), lf=((20,-12),(46,-4)), lb=((-22,-24),(-18,-3)),
          af=((4,-28),(10,-18)), ab=((-25,-24),(-30,-6))),
 "jp1": J(af=((25,-70),(43,-64))),
 "jk1": J(chest=(-6,-72), head_=(-7,-89), lf=((22,-40),(43,-26))),
 "cast0": P(hip=(-4,-40), chest=(-6,-62), head_=(-2,-79), ab=((-20,-50),(-16,-46)), af=((-4,-48),(-14,-48)),
            lb=((-18,-21),(-24,-3)), lf=((12,-24),(18,-3)), aura=((-18,-47),8)),
 "cast1": P(hip=(3,-39), chest=(8,-60), head_=(12,-77), ab=((12,-52),(28,-54)), af=((20,-58),(34,-56)),
            lb=((-14,-21),(-26,-3)), lf=((22,-24),(24,-3)), tail=-3),
 "super0": P(hip=(-4,-38), chest=(-6,-60), head_=(-2,-77), ab=((-20,-48),(-16,-44)), af=((-4,-46),(-14,-46)),
             lb=((-20,-21),(-27,-3)), lf=((14,-24),(20,-3)), aura=((-18,-45),17), tail=5),
 "hithigh": P(chest=(-6,-63), head_=(-13,-78), af=((12,-52),(20,-42)), ab=((-20,-52),(-22,-38)), hurt=True),
 "hitlow": P(hip=(-7,-41), chest=(2,-60), head_=(11,-73), af=((14,-44),(12,-30)), ab=((-6,-42),(0,-30)), hurt=True),
 "hitcrouch": C(head_=(-9,-57), chest=(-5,-43), hurt=True),
 "hitair": J(chest=(-9,-70), head_=(-18,-82), af=((6,-86),(16,-96)), ab=((-24,-80),(-30,-94)), hurt=True),
 "tumble": P(hip=(10,-36), chest=(-10,-40), head_=(-27,-44), af=((-2,-58),(8,-68)), ab=((-20,-56),(-18,-70)),
             lb=((22,-46),(34,-36)), lf=((28,-40),(40,-52)), hurt=True),
 "lie": P(hip=(6,-10), chest=(-16,-10), head_=(-33,-11), af=((-6,-5),(6,-5)), ab=((-24,-4),(-36,-3)),
          lb=((20,-12),(36,-6)), lf=((24,-17),(38,-6)), hurt=True),
 "kneel": C(head_=(8,-56), af=((14,-28),(20,-6)), ab=((-10,-28),(-6,-10)), hurt=True),
 "win": P(chest=(0,-65), head_=(2,-82), af=((18,-78),(14,-104)), ab=((-18,-52),(-6,-46)), aura=((14,-108),7)),
}

# action number: list of (pose, time, attack box or None)
def one(p, t=-1): return [(p, t, None)]
A = {
 0: [("idle%d" % i, 8, None) for i in range(4)],
 5: one("idle0", 3), 6: one("crouch", 3),
 10: [("half",3,None),("crouch",3,None)], 11: one("crouch"), 12: [("half",3,None),("idle0",3,None)],
 20: [("walk%d" % i, 6, None) for i in range(4)], 21: [("walk%d" % i, 6, None) for i in (3,2,1,0)],
 40: one("half",3), 41: one("jumpup"), 42: one("jumpfwd"), 43: one("jumpback"),
 44: one("fall"), 45: one("fall"), 46: one("fall"), 47: one("half",3),
 100: [("run0",4,None),("run1",4,None)], 105: one("jumpback"), 110: one("idle0"), 115: one("idle0"),
 120: one("guard_s",2), 121: one("guard_c",2), 122: one("guard_a",2),
 130: one("guard_s"), 131: one("guard_c"), 132: one("guard_a"),
 140: one("guard_s",3), 141: one("guard_c",3), 142: one("guard_a",3),
 150: one("guard_s"), 151: one("guard_c"), 152: one("guard_a"),
 170: one("kneel"), 175: one("kneel"), 180: one("win"), 181: one("win"),
 190: [("kneel",20,None),("half",10,None),("idle0",10,None),("win",30,None)], 195: one("win",40),
 200: [("lp0",3,None),("lp1",4,(22,-74,52,-58)),("lp0",3,None),("idle0",3,None)],
 210: [("up0",5,None),("up1",6,(8,-114,38,-60)),("up1",8,None),("half",7,None)],
 230: [("lk0",4,None),("lk1",5,(18,-56,54,-34)),("lk0",6,None),("idle0",2,None)],
 240: [("hk0",8,None),("hk1",6,(14,-90,54,-58)),("lk0",8,None),("idle0",5,None)],
 400: [("crouch",3,None),("cp1",4,(22,-50,52,-34)),("crouch",5,None)],
 430: [("crouch",6,None),("ck1",6,(14,-16,56,0)),("crouch",12,None)],
 600: [("jumpup",4,None),("jp1",12,(20,-74,52,-54)),("jumpup",30,None)],
 630: [("jumpup",6,None),("jk1",14,(18,-44,52,-16)),("jumpup",30,None)],
 1000: [("cast0",12,None),("cast0",4,None),("cast1",26,None),("idle0",6,None)],
 3000: [("super0",30,None),("super0",6,None),("cast1",44,None),("idle0",10,None)],
 5200: one("crouch",8), 5210: one("jumpup"), 5300: [("hitlow",10,None),("kneel",10,None)],
 5030: one("hitair",8), 5035: one("tumble",12), 5040: one("fall"), 5050: one("tumble"), 5060: one("tumble"),
 5070: one("tumble"), 5071: one("tumble"), 5080: one("lie"), 5081: one("lie"), 5090: one("lie"),
 5100: one("lie",3), 5101: one("lie"), 5110: one("lie"), 5120: [("lie",6,None),("kneel",8,None),("half",8,None)],
 5150: one("lie"), 5160: one("tumble"), 5170: one("lie"),
}
for base, pose, rec in ((5000,"hithigh",5005), (5010,"hitlow",5015), (5020,"hitcrouch",5025)):
    for i in range(3):
        A[base+i] = one(pose)
        A[rec+i] = [(pose,4,None), ("crouch" if base == 5020 else "idle0",4,None)]
LOOP_LAST = set()
NO_HURT = {5080,5081,5090,5100,5101,5110,5120,5150,5170}

def build(who, cfg):
    use(cfg)
    sprites = []   # (group, number, image, axisx, axisy)

    def add(group, number, im):
        box = im.point(lambda v: 255 if v != T else 0, "L").getbbox()
        sprites.append((group, number, im.crop(box), AX - box[0], AY - box[1]))

    # fighter poses: group 1, one image per pose
    index, boxes = {}, {}
    for n, (name, pose) in enumerate(POSES.items()):
        im, body = fighter(pose)
        index[name] = n
        # sprite 0,0 must come first in the file
        add(0 if n == 0 else 1, n, im)
        index[name] = (0 if n == 0 else 1, n)
        boxes[name] = (body[0]-AX+3, body[1]-AY+6, body[2]-AX-3, body[3]-AY)

    def fireball(r, phase, tail=True):
        im, d = layer()
        if tail:
            for k, (dy, ln) in enumerate(((-0.6,2.2),(0,3.0),(0.6,2.2))):
                wob = ((phase+k) % 3 - 1) * 2
                d.polygon([pt((0, dy*r - r*.45)), pt((-r*ln - wob*2, dy*r + wob)), pt((0, dy*r + r*.45))], fill=ORANGE)
        dot(d, (0,0), r + phase % 2, ORANGE); dot(d, (2,0), r*.7, YELLOW); dot(d, (3,0), r*.38 + phase % 2, CORE)
        return im

    def burst(r, inner):
        im, d = layer()
        pts = []
        for i in range(16):
            rr = r if i % 2 == 0 else r*.55
            a = i * math.pi / 8
            pts.append(pt((rr*math.cos(a), rr*math.sin(a))))
        d.polygon(pts, fill=ORANGE)
        dot(d, (0,0), r*.45, YELLOW)
        if inner: dot(d, (0,0), r*.22, CORE)
        return im

    for i in range(4):
        add(1005, i, fireball(11, i))
        add(3005, i, fireball(28, i))
    for i, r in enumerate((14, 22, 28)):
        add(1006, i, burst(r, i < 2))

    # standard get-hit sprite numbers that the engine's shared animations expect
    for group, pose in ((5000, "hithigh"), (5010, "hitlow")):
        for number in (0, 10, 20):
            add(group, number, fighter(POSES[pose])[0])

    # portraits
    face, _ = fighter(POSES["idle0"])
    fx, fy = (int(v) for v in pt(POSES["idle0"]["head"]))
    k = lambda v: int(v * S)
    small = face.crop((fx-k(13), fy-k(17), fx+k(13), fy+k(9))).resize((25, 25), Image.NEAREST)
    big = face.crop((fx-k(30), fy-k(32), fx+k(30), fy+k(38))).resize((120, 140), Image.NEAREST)
    for num, im in ((0, small), (1, big)):
        bg = Image.new("P", im.size, PANT2 + DARK)
        d = ImageDraw.Draw(bg)
        w, h = im.size
        for n, color in enumerate((ORANGE, YELLOW)):       # slash of aura colour behind the face
            o = n * w // 5
            d.polygon([(w//5+o, h), (w*7//10+o, 0), (w*7//10+o+w//8, 0), (w//5+o+w//8, h)], fill=color)
        bg.paste(im, (0,0), im.point(lambda v: 255 if v != T else 0, "L"))
        d.rectangle([0, 0, w-1, h-1], outline=ORANGE)
        sprites.append((9000, num, bg, 0, 0))

    def palette_bytes():
        pal = [(0,0,0)] * 256
        for i, rgb in enumerate(COLORS):
            pal[i] = rgb
            pal[i+LIGHT] = tuple(v + (255-v) * 35 // 100 for v in rgb)
            pal[i+DARK] = tuple(v * 62 // 100 for v in rgb)
        return bytes(c for rgb in pal for c in rgb)

    def pcx(im, with_palette):
        w, h = im.size
        bpl = w + (w & 1)
        head = bytearray(128)
        struct.pack_into("<BBBBHHHHHH", head, 0, 10, 5, 1, 8, 0, 0, w-1, h-1, 72, 72)
        head[65] = 1
        struct.pack_into("<HH", head, 66, bpl, 1)
        px, out = im.tobytes(), bytearray()
        for y in range(h):
            row = px[y*w:(y+1)*w] + bytes(bpl - w)
            i = 0
            while i < bpl:
                n = 1
                while i+n < bpl and n < 63 and row[i+n] == row[i]: n += 1
                if n > 1 or row[i] >= 0xC0: out.append(0xC0 | n)
                out.append(row[i])
                i += n
        tail = b"\x0c" + palette_bytes() if with_palette else b""
        return bytes(head) + bytes(out) + tail

    def write_sff(path):
        buf = bytearray(512)
        buf[0:12] = b"ElecbyteSpr\x00"
        buf[12:16] = bytes((0,1,0,1))
        struct.pack_into("<IIII", buf, 16, len({s[0] for s in sprites}), len(sprites), 512, 32)
        buf[32] = 1
        for i, (group, number, im, ax, ay) in enumerate(sprites):
            data = pcx(im, i == 0)
            nxt = len(buf) + 32 + len(data)
            sub = struct.pack("<IIhhHHHB", nxt, len(data), ax, ay, group, number, 0, 0 if i == 0 else 1)
            buf += sub + bytes(32 - len(sub)) + data
        path.write_bytes(buf)

    def write_air(path):
        out = ["; generated by tools/make_rikuto.py"]
        def box(kind, b): out.extend([f"{kind}: 1", f" {kind}[0] = {b[0]},{b[1]},{b[2]},{b[3]}"])
        for num in sorted(A):
            out.append(f"\n[Begin Action {num}]")
            for pose, time, hit in A[num]:
                if num not in NO_HURT: box("Clsn2", boxes[pose])
                if hit: box("Clsn1", [round(v*S) for v in hit])
                g, n = index[pose]
                out.append(f"{g},{n}, 0,0, {time}")
        for num, group, count, r in ((1005,1005,4,12), (3005,3005,4,29)):
            out.append(f"\n[Begin Action {num}]")
            for i in range(count):
                b = round(r*S)
                box("Clsn2", (-b,-b,b,b)); box("Clsn1", (-b,-b,b,b))
                out.append(f"{group},{i}, 0,0, 3")
        out.append("\n[Begin Action 1006]")
        out.extend(f"1006,{i}, 0,0, 4" for i in range(3))
        path.write_text("\n".join(out) + "\n")
    out = CHARS / who
    out.mkdir(parents=True, exist_ok=True)
    write_sff(out / f"{who}.sff")
    write_air(out / f"{who}.air")
    print(who, len(sprites), "sprites,", len(A) + 3, "animations")

if __name__ == "__main__":
    for name, cfg in ROSTER.items():
        if not cfg.get("sprites"):
            build(name, cfg)
