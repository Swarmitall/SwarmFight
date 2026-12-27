#!/usr/bin/env python3
"""Turns the PNG strips in art/<name>/ into <name>.sff + .air. Needs Pillow."""
import math, struct, io
from pathlib import Path
from PIL import Image, ImageDraw
from roster import ROSTER

ROOT = Path(__file__).resolve().parent.parent
ZOOM = 2            # the art is half the height of the other fighters
FRAME = 200

# which frames play each role, per pack
POSES = {
    "Akagasa": dict(kneel=("Death", 2), guard=("Attack2", 0),
                    a1=[("Attack1", 3), ("Attack1", 4), ("Attack1", 5)],
                    a2=[("Attack2", 3), ("Attack2", 4), ("Attack2", 5)]),
    "Aoyoru": dict(kneel=("Death", 2), guard=("Attack1", 2),
                   a1=[("Attack1", 0), ("Attack1", 1), ("Attack1", 2)],
                   a2=[("Attack2", 0), ("Attack2", 1), ("Attack2", 2)]),
}

TRAILS = {}         # frame -> where its sword trail is (in art pixels)

def tint_trail(im, colors):
    """Give the plain white sword trail a coloured rim in the fighter's colour."""
    px = im.load()
    white = {(x, y) for x in range(im.width) for y in range(im.height)
             if px[x, y][3] > 128 and min(px[x, y][:3]) > 245}
    for x, y in white:
        for reach, color in ((2, colors[0]), (4, colors[1]), (99, colors[2])):
            if any((x+dx, y+dy) not in white for dx, dy in ((reach,0),(-reach,0),(0,reach),(0,-reach))) or reach == 99:
                px[x, y] = (*color, 255)
                break

def load(name, cfg):
    frames = {}
    for path in sorted((ROOT / "art" / name).glob("*.png")):
        strip = Image.open(path).convert("RGBA")
        for i in range(strip.width // FRAME):
            im = strip.crop((i * FRAME, 0, (i + 1) * FRAME, FRAME))
            ax, ay = cfg["axis"]
            if cfg["flip"]:                      # this pack is drawn facing left
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            if path.stem.startswith("Attack"):
                white = Image.new("L", im.size)
                white.putdata([255 if a > 128 and min(r, g, b) > 245 else 0 for r, g, b, a in im.get_flattened_data()])
                TRAILS[name, path.stem, i] = white.getbbox()
                tint_trail(im, cfg["fx"])
            im = im.resize((FRAME * ZOOM, FRAME * ZOOM), Image.NEAREST)
            frames[path.stem, i] = (im, ax * ZOOM, ay * ZOOM)
    return frames

def star(colors, r, inner):
    im = Image.new("RGBA", (r * 2 + 2, r * 2 + 2))
    d = ImageDraw.Draw(im)
    pts = [(r + 1 + (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / 8),
            r + 1 + (r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / 8)) for i in range(16)]
    d.polygon(pts, fill=(*colors[0], 255))
    for scale, color in ((.5, colors[1]), (.26, colors[2])):
        d.ellipse([r + 1 - r * scale, r + 1 - r * scale, r + 1 + r * scale, r + 1 + r * scale], fill=(*color, 255))
    return im, r + 1, r + 1

def crescent(colors, r, phase):
    """A flying sword wave."""
    w, h = r * 3, r * 2 + 2
    im = Image.new("RGBA", (w, h))
    for shift, color in ((0, colors[0]), (r // 5, colors[1]), (r // 3, colors[2])):
        layer = Image.new("L", (w, h))
        d = ImageDraw.Draw(layer)
        d.ellipse([r - shift // 2, 1 + shift, w - 2 - shift // 3, h - 2 - shift], fill=255)
        d.ellipse([r // 3 - phase * 2 - shift, 1 + shift, w - 2 - r // 2 - shift, h - 2 - shift], fill=0)
        im.paste((*color, 255), (0, 0), layer)
    return im, r * 2, h // 2

def build(name, cfg):
    frames, pose = load(name, cfg), POSES[name]
    fx = cfg["fx"]
    images = {}                                  # key -> (rgba, axisx, axisy, group, number)
    def add(key, group, number, im, ax, ay):
        box = im.getbbox()
        if number is not None and group != 9000:
            im, ax, ay = im.crop(box), ax - box[0], ay - box[1]
        images[key] = (im, ax, ay, group, number)

    add(("Idle", 0), 0, 0, *frames["Idle", 0])   # sprite 0,0 goes first
    for n, key in enumerate(k for k in frames if k != ("Idle", 0)):
        add(key, 1, n, *frames[key])
    # standard get-hit sprite numbers that the shared animations expect
    for group in (5000, 5010):
        for number in (0, 10, 20):
            add((group, number), group, number, *frames["Hit", 0])
    for i in range(4):
        add((1005, i), 1005, i, *crescent(fx, 16, i % 2))
        add((3005, i), 3005, i, *crescent(fx, 40, i % 2))
    for i, r in enumerate((16, 26, 34)):
        add((1006, i), 1006, i, *star(fx, r, .5 - i * .08))

    idle, ax, ay = frames["Idle", 0]
    top = idle.getbbox()[1]
    head = (ax - 26, top, ax + 26, top + 52)
    for number, box, size in ((0, head, (25, 25)), (1, (ax - 48, top - 6, ax + 48, top + 106), (120, 140))):
        bg = Image.new("RGBA", size, (30, 22, 48, 255))
        d = ImageDraw.Draw(bg)
        w, h = size
        d.polygon([(w * .25, h), (w * .65, 0), (w * .85, 0), (w * .45, h)], fill=(*fx[0], 255))
        face = idle.crop(box).resize(size, Image.NEAREST)
        bg.paste(face, (0, 0), face)
        d.rectangle([0, 0, w - 1, h - 1], outline=(*fx[1], 255))
        images[9000, number] = (bg, 0, 0, 9000, number)

    write_sff(ROOT / "chars" / name / f"{name}.sff", list(images.values()))
    write_air(ROOT / "chars" / name / f"{name}.air", name, frames, pose, images)
    print(name, len(images), "sprites")

def write_sff(path, sprites):
    # one shared 256-colour palette; index 0 is transparent
    colors = {}
    for im, *_ in sprites:
        for r, g, b, a in im.get_flattened_data():
            if a >= 128:
                colors[r, g, b] = colors.get((r, g, b), 0) + 1
    keep = sorted(colors, key=colors.get, reverse=True)[:255]
    index = {c: i + 1 for i, c in enumerate(keep)}
    for c in colors:
        if c not in index:
            index[c] = 1 + min(range(len(keep)), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, keep[i])))
    flat = [255, 0, 255] + [v for c in keep for v in c]
    flat += [0] * (768 - len(flat))

    buf = bytearray(512)
    buf[0:12] = b"ElecbyteSpr\x00"
    buf[12:16] = bytes((0, 1, 0, 1))
    struct.pack_into("<IIII", buf, 16, len({s[3] for s in sprites}), len(sprites), 512, 32)
    buf[32] = 1
    for n, (im, ax, ay, group, number) in enumerate(sprites):
        out = Image.new("P", im.size, 0)
        out.putpalette(flat)
        out.putdata([index[r, g, b] if a >= 128 else 0 for r, g, b, a in im.get_flattened_data()])
        stream = io.BytesIO()
        out.save(stream, "PCX")
        data = stream.getvalue()
        if n:                                    # later sprites reuse the first palette
            assert data[-769] == 12
            data = data[:-769]
        sub = struct.pack("<IIhhHHHB", len(buf) + 32 + len(data), len(data), ax, ay, group, number, 0, int(n > 0))
        buf += sub + bytes(32 - len(sub)) + data
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(buf)

def write_air(path, name, frames, pose, images):
    count = lambda n: sum(1 for k in frames if k[0] == n)
    run = lambda n, t: [((n, i), t) for i in range(count(n))]
    kneel, guard, a1, a2 = pose["kneel"], pose["guard"], pose["a1"], pose["a2"]
    idle, hit, lie = ("Idle", 0), ("Hit", 0), ("Death", count("Death") - 1)
    down = ("Death", count("Death") - 3)
    one = lambda k, t=-1: [(k, t)]
    attack = lambda s, t0, t1, t2: [(s[0], t0), (s[1], t1), (s[2], t2), (idle, 3)]
    A = {
        0: run("Idle", 6), 5: one(idle, 3), 6: one(kneel, 3), 10: one(kneel, 4), 11: one(kneel), 12: one(idle, 4),
        20: run("Run", 6), 21: run("Run", 6)[::-1], 40: one(kneel, 3), 41: one(("Jump", 0)), 42: one(("Jump", 0)),
        43: one(("Jump", 1)), 44: run("Fall", 5), 45: run("Fall", 5), 46: run("Fall", 5), 47: one(kneel, 3),
        100: run("Run", 3), 105: one(("Jump", 0)), 110: one(idle), 115: one(idle),
        120: one(guard, 2), 121: one(kneel, 2), 122: one(guard, 2), 130: one(guard), 131: one(kneel), 132: one(guard),
        140: one(guard, 3), 141: one(kneel, 3), 142: one(guard, 3), 150: one(guard), 151: one(kneel), 152: one(guard),
        170: one(down), 175: one(down), 180: run("Idle", 6), 181: one(idle), 190: run("Idle", 10), 195: one(idle, 40),
        200: attack(a1, 3, 4, 5), 210: attack(a2, 5, 6, 10), 230: attack(a1, 5, 5, 7), 240: attack(a2, 9, 6, 11),
        400: attack(a1, 3, 4, 5), 430: attack(a2, 7, 6, 12),
        600: [(a1[0], 4), (a1[1], 12), (a1[2], 30)], 630: [(a2[0], 6), (a2[1], 14), (a2[2], 30)],
        1000: [(a2[0], 12), (a2[0], 4), (a2[1], 26), (idle, 6)],
        3000: [(a2[0], 30), (a2[0], 6), (a2[1], 44), (idle, 10)],
        5030: one(hit, 8), 5035: one(down, 12), 5040: one(("Fall", 0)), 5050: one(down), 5060: one(down),
        5070: one(down), 5071: one(down), 5080: one(lie), 5081: one(lie), 5090: one(lie), 5100: one(lie, 3),
        5101: one(lie), 5110: one(lie), 5120: [(lie, 6), (down, 8), (kneel, 8)], 5150: one(lie), 5160: one(down),
        5170: one(lie), 5200: one(kneel, 8), 5210: one(("Jump", 0)), 5300: [(hit, 10), (kneel, 10)],
    }
    for base, rec in ((5000, 5005), (5010, 5015), (5020, 5025)):
        for i in range(3):
            A[base + i] = run("Hit", 4)
            A[rec + i] = [(hit, 4), (kneel if base == 5020 else idle, 4)]

    attacks = {200, 210, 230, 240, 400, 430, 600, 630}
    no_hurt = {5080, 5081, 5090, 5100, 5101, 5110, 5120, 5150, 5170}
    low = {10, 11, 40, 47, 121, 131, 141, 151, 400, 430, 5020, 5021, 5022, 5025, 5026, 5027}

    def slash_box(key, num):
        """Hit box from the white sword trail in the active frame, with a sensible reach."""
        _, ax, ay = frames[key]
        trail = TRAILS.get((name, *key))
        box = [v * ZOOM for v in trail] if trail else (ax, ay - 90, ax + 70, ay - 30)
        x0, x1 = 10, max(50, min(box[2] - ax, 100))
        if num == 430: return (x0, -24, x1, 0)
        if num == 400: return (x0, -60, min(x1, 70), -30)
        return (x0, max(box[1] - ay, -115), x1, min(box[3] - ay, -20))

    out = ["; generated by tools/make_sprite_fighters.py"]
    def box(kind, b): out.extend([f"{kind}: 1", f" {kind}[0] = {b[0]},{b[1]},{b[2]},{b[3]}"])
    ref = lambda k: f"{images[k][3]},{images[k][4]}"
    for num in sorted(A):
        out.append(f"\n[Begin Action {num}]")
        for element, (key, time) in enumerate(A[num]):
            if num not in no_hurt:
                box("Clsn2", (-20, -64, 20, 0) if num in low else (-18, -102, 18, 0))
            if num in attacks and element == 1:
                box("Clsn1", slash_box(key, num))
            out.append(f"{ref(key)}, 0,0, {time}")
    for num, r in ((1005, 14), (3005, 36)):
        out.append(f"\n[Begin Action {num}]")
        for i in range(4):
            box("Clsn2", (-r, -r, r, r)); box("Clsn1", (-r, -r, r, r))
            out.append(f"{num},{i}, 0,0, 3")
    out.append("\n[Begin Action 1006]")
    out.extend(f"1006,{i}, 0,0, 4" for i in range(3))
    path.write_text("\n".join(out) + "\n")

if __name__ == "__main__":
    for name, cfg in ROSTER.items():
        if cfg.get("sprites"):
            build(name, cfg)
