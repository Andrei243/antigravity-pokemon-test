# Grimer-Alola sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grimeralola.py -- <the export's Grimer-Alola.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): green sludge that is delighted to
# see you. It rises out of its own folds, wave over wave, with both arms thrown wide and dripping; round eyes with a dot in
# each; and a mouth that is a sack, hung open to the waist on a yellow lip that runs like paint, with a blue tongue in it.
#
# folds(...) serves mukalola.py's kin too: a band of sludge, a wavy ring round an upright body.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling

nf = sibling("nidoranf"); Low, hy, lx, so, Z, oval, line, eyes_at, across, sharp = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.sharp
GREEN, GREENDK, GREENLT, YELLOW, YELLOWDK, BLUE, BLUEDK, MAW, WHITE, INK = "#589C86", "#336A5A", "#86CCB2", "#F2E23C", "#C0A420", "#48A8F4", "#2C74C4", "#24282A", "#F8F6FA", "#1A2624"
q = 0.00137


def grimeralola(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k); V = sibling("frogadier").pressed(170, 340, 0.84)(b, q, 268, 499, slope=-0.28)
    V.lump("skull", "body", 216, 240, 14, (55, 41, 50), GREEN, -8, sub=5, fuse=True); face = b.skin(0.0062, 4); V.lump("lipu", "body", 206, 262, 36, (44, 18, 34), GREEN, -6, sub=4, fuse=True); V.flesh("hunch", "body", [(258, 262, -12, 40), (272, 304, -8, 52), (274, 340, -2, 62)], GREEN, seg=26)
    V.flesh("belly", "body", [(228, 276, 6, 40), (226, 316, 8, 44), (240, 352, 6, 54)], GREEN, seg=24)
    V.lump("fold0", "body", 272, 356, 0, (84, 34, 68), GREEN, 0, sub=5, fuse=True); V.lump("fold1", "body", 296, 404, -2, (108, 34, 86), GREEN, 0, sub=5, fuse=True); V.lump("fold2", "body", 300, 464, -2, (124, 34, 100), GREEN, 0, sub=5, fuse=True); V.flesh("trail", "body", [(380, 462, -10, 34), (424, 472, -16, 20), (453, 476, -20, 6)], GREEN, seg=18); V.flesh("lobe", "body", [(196, 462, 20, 28), (172, 470, 26, 18)], GREEN, seg=18)
    for i in range(16):
        a = 2 * math.pi * i / 16; V.lump(f"hem{i}", "body", 300 + 118 * math.sin(a), 484 + 4 * math.cos(a), 80 * math.cos(a), (22 + 5 * (i % 3), 15, 30), GREEN, 0, sub=3, fuse=True)
    V.flesh("armL", "armL", [(206, 316, 6, 34), (166, 312, 14, 29), (132, 304, 18, 23), (106, 300, 20, 21)], GREEN, seg=22); V.flesh("armR", "armR", [(312, 324, 10, 48), (314, 276, 22, 36), (314, 240, 28, 31), (314, 222, 30, 29)], GREEN, seg=24)
    for i, (bone, L) in enumerate((("armL", [(108, 290, 26, 13), (107, 279, 30, 11), (105, 272, 30, 11)]), ("armL", [(98, 290, 20, 12), (78, 287, 22, 10.5), (66, 287, 22, 11)]), ("armL", [(98, 308, 22, 12), (84, 315, 24, 11), (75, 322, 24, 11)]), ("armR", [(300, 222, 36, 15), (280, 208, 40, 14), (267, 201, 40, 13)]), ("armR", [(314, 212, 32, 16), (314, 192, 34, 15), (314, 182, 34, 14)]), ("armR", [(330, 222, 30, 14), (336, 208, 32, 13), (338, 202, 32, 13)]), ("armR", [(306, 254, 56, 12), (308, 278, 60, 5), (308, 300, 60, 4), (308, 311, 60, 4.4)]))):
        V.flesh(f"digit{i}", bone, L, GREEN, seg=14)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; on = ["skull", "lipu", "hunch", "belly", "fold", "trail", "lobe", "hem", "arm", "digit"]
    b.paint(lambda P: 0.45 * smoothstep(0, -70, D(P)), GREENDK, on=on)
    wave = lambda P, y, a=4.0, w=70.0, h=9.0, t=0.0: smoothstep(h, h * 0.35, np.abs(Y(P) - y - a * np.sin(X(P) / w * 6.283 + t + D(P) / 30.0)))
    for y, t, h in ((336, 0.0, 6), (388, 1.2, 7), (440, 0.4, 7), (478, 2.0, 5)):
        b.paint(lambda P, y=y, t=t, h=h: 0.75 * wave(P, y, 5.0, 110.0, h, t), GREENDK, on=["fold", "hunch", "belly", "trail", "lobe", "hem"])
    b.paint(lambda P: 0.75 * smoothstep(5, 1.6, np.abs(Y(P) - 256 - 3 * np.sin(X(P) / 14.0))), GREENDK, on=["skull"]); b.paint(lambda P: 0.7 * smoothstep(5, 2, np.abs(Y(P) - 244 - 5 * np.sin(X(P) / 12.0))), GREENDK, on=["armR"]); b.paint(lambda P: 0.7 * smoothstep(5, 2, np.abs(Y(P) - 288 - 5 * np.sin(X(P) / 14.0))), GREENDK, on=["armR"]); b.paint(lambda P: 0.7 * smoothstep(4.5, 2, np.abs(X(P) - 138 - 4 * np.sin(Y(P) / 9.0))), GREENDK, on=["armL"])
    b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 262) / 30) ** 2 + ((Y(P) - 412) / 12) ** 2)) * (D(P) > 0), GREENLT, on=["fold"]); b.paint(lambda P: 0.7 * np.exp(-(((X(P) - 270) / 34) ** 2 + ((Y(P) - 462) / 12) ** 2)) * (D(P) > 0), GREENLT, on=["fold"]); b.paint(lambda P: 0.6 * np.exp(-(((X(P) - 216) / 26) ** 2 + ((Y(P) - 222) / 12) ** 2)) * (D(P) > 0), GREENLT, on=["skull"])
    V.lump("maw", "body", 216, 312, 44, (37, 48, 24), MAW, 6, sub=4, surface="skin"); V.lump("tongue", "body", 221, 318, 57, (30, 34, 17), BLUE, 8, sub=4, surface="skin")
    V.roll("lip", "body", [(268, 250, 34, 5), (264, 268, 48, 9), (260, 292, 60, 8), (254, 326, 67, 7.4), (240, 352, 69, 8), (214, 358, 70, 7), (190, 350, 66, 6), (180, 328, 60, 5), (178, 300, 55, 4.6), (180, 278, 50, 4)], YELLOW, seg=14, surface="skin"); V.flesh("drip0", "body", [(236, 354, 72, 11), (236, 368, 76, 9.6), (236, 378, 78, 9.6)], YELLOW, seg=16, fuse=False, surface="skin"); V.flesh("drip1", "body", [(251, 336, 68, 6), (253, 350, 72, 4.4), (254, 361, 73, 4.6)], YELLOW, seg=12, fuse=False, surface="skin")
    for i, (x, y, d, w) in enumerate(((240, 272, 66, 9), (181, 274, 58, 5), (192, 275, 62, 4))):
        V.leaf(f"tooth{i}", "body", [(x, y - 6, d, w), (x, y + 2, d + 2, w * 0.95), (x, y + 10, d, w * 0.4)], WHITE, 0.8, seg=10, surface="shell")
    b.build(voxel=0.0084, smooth=5, band=0.004, wband=0.035)
    hy.gaze(b, face, eyes_at(V, face, ((241, 234, 0.22), (174, 240, -0.72))), (15.5 * q, 17 * q), so.oval(1.0, 1.0), [(None, WHITE, None), (so.oval(0.21, 0.19, (-0.30, 0.06)), INK, None)], INK, brow=(0.05, 0.4), rim=1.10, line=0.26, fine=0.0060, base=0.0018, head="body")
    k.export(out)


if __name__ == "__main__":
    grimeralola(*args())
