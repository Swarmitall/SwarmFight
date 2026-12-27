"""The whole cast. Change numbers or colours here, then run make_fighters.py and make_code.py."""
# colors: hair, hair shine, top, top shade, legs, back leg, gloves, shoes, aura, aura mid, aura core, belt
ROSTER = {
    "Rikuto": dict(style="spiky", scale=1.0, bulk=1.0, life=1000, power=1.0, speed=1.0,
        blast=5.0, super_hits=5,
        colors=[(150,32,52),(212,64,72),(236,92,44),(166,50,40),(52,48,98),(34,30,66),
                (244,244,250),(70,60,66),(255,140,34),(255,208,60),(255,250,220),(255,207,63)]),
    "Shiori": dict(style="ponytail", scale=0.96, bulk=0.86, life=920, power=0.9, speed=1.18,
        blast=6.0, super_hits=6,
        colors=[(168,178,214),(236,242,255),(62,108,190),(42,72,138),(52,56,104),(36,38,78),
                (150,226,255),(58,58,100),(70,170,255),(150,226,255),(240,252,255),(232,190,70)]),
    "Gantetsu": dict(style="bruiser", scale=1.1, bulk=1.35, life=1150, power=1.2, speed=0.78,
        blast=3.6, super_hits=4,
        colors=[(58,44,34),(104,80,58),(76,138,90),(46,92,62),(120,86,58),(82,58,40),
                (196,178,140),(52,40,34),(110,190,60),(190,240,110),(244,255,210),(214,90,50)]),
    "Hayate": dict(style="storm", scale=0.98, bulk=0.92, life=900, power=0.85, speed=1.3,
        blast=7.5, super_hits=7,
        colors=[(230,184,24),(255,236,100),(40,50,92),(24,30,62),(30,34,58),(20,22,40),
                (255,236,100),(230,184,24),(232,190,20),(255,240,110),(255,255,230),(80,220,230)]),
    # original boss: a basalt giant with crystal horns
    "Vorrak": dict(style="golem", scale=1.34, bulk=1.55, life=1400, power=1.3, speed=0.72,
        blast=4.2, super_hits=8, skin=[(82,76,104),(56,50,76)],
        colors=[(28,190,170),(130,255,228),(66,60,88),(42,38,60),(60,54,80),(40,36,56),
                (96,88,122),(30,26,42),(20,180,170),(90,250,220),(225,255,248),(150,60,200)]),
    # hand-drawn CC0 sprites (see art/CREDITS.md), built by make_sprite_fighters.py
    "Akagasa": dict(sprites=True, flip=False, axis=(99, 122), scale=1.0, life=1000, power=1.05, speed=1.05,
        blast=5.5, super_hits=5, fx=[(200,30,60),(255,110,110),(255,235,230)]),
    "Aoyoru": dict(sprites=True, flip=True, axis=(102, 128), scale=1.0, life=950, power=0.95, speed=1.2,
        blast=6.5, super_hits=6, fx=[(50,80,210),(110,170,255),(230,245,255)]),
}
