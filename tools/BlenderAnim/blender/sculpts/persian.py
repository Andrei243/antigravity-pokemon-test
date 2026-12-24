# Persian sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/persian.py -- <the export's Persian.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (skeledirge.py's Low): a cat that owns the room it is walking through. Shoulders high and loose, the back slung low
# between them and the haunch; every leg bent somewhere, one paw lifted out in front in the middle of its step. A broad flat
# face turned to you over the shoulder, a red stone on its brow, slits for eyes, round dark ears; the tail wound up like a spring.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, outward, args, sibling

sk = sibling("skeledirge"); tk = sk.tk; Low = sk.Low; hy, lx, so, ball, Z, oval, line = tk.hy, tk.lx, tk.so, tk.ball, tk.Z, tk.oval, tk.line
sb = sibling("scorbunny"); sharp, eyes_at = sb.sharp, sb.eyes_at
CREAM, CREAMDK, CREAMLT, SOOT, TAN, STONE, STONELT, RED, WHITE, INK = "#EBD88E", "#BFA65C", "#F8EDB8", "#473C2C", "#C39468", "#DC2A3A", "#FF9AA0", "#C81E30", "#FAFAFA", "#1A1512"
q = 0.00162


def low(Y, a, z):
    """The far hind leg let down to the ground the others stand on."""
    return Y if Y < a else a + (Y - a) * z


def add_body(b, V):
    V.flesh("trunk", "body", [(172, 326, 0, 50), (206, 319, 0, 45), (244, 315, 0, 43), (284, 302, 0, 51), (322, 296, 0, 55)], CREAM, seg=28); V.flesh("neck", "body", [(318, 290, 0, 52), (342, 252, 4, 40), (356, 218, 8, 34)], CREAM, seg=26); V.lump("withers", "body", 290, 280, 10, (36, 30, 38), CREAM, 0, sub=4, fuse=True)
    V.flesh("hindR", "hindR", [(172, 330, 16, 45), (156, 368, 24, 36), (136, 400, 30, 23), (138, 430, 33, 19.5), (150, 462, 36, 20)], CREAM, seg=22); V.lump("pawHR", "hindR", 168, 480, 46, (30, 19, 27), CREAM, 0, sub=4, fuse=True)
    g = lambda y: low(y, 385, 1.38); V.flesh("hindL", "hindL", [(208, 340, -18, 40), (220, 376, -28, 27), (216, g(402), -32, 19), (224, g(430), -32, 17)], CREAM, seg=20); V.lump("pawHL", "hindL", 238, g(449), -26, (28, 17, 24), CREAM, 0, sub=3, fuse=True)
    V.flesh("legR", "legR", [(290, 312, 18, 48), (278, 354, 30, 36), (272, 390, 36, 25), (278, 424, 40, 22), (286, 458, 42, 22)], CREAM, seg=22); V.lump("pawR", "legR", 300, 478, 52, (31, 20, 29), CREAM, 0, sub=4, fuse=True)
    V.flesh("legL", "legL", [(344, 316, -12, 42), (368, 350, -20, 31), (400, 376, -26, 25), (434, 396, -28, 22), (452, 412, -28, 19)], CREAM, seg=20); V.lump("pawL", "legL", 456, 424, -24, (22, 19, 23), CREAM, 20, sub=4, fuse=True)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0))
    b.paint(lambda P: 0.55 * smoothstep(2, -40, D(P)), CREAMDK, on=["trunk", "neck", "hind", "leg", "paw"]); b.paint(lambda P: 0.55 * smoothstep(318, 368, Y(P)) * smoothstep(165, 205, X(P)) * smoothstep(345, 300, X(P)) * smoothstep(56, 20, D(P)), CREAMDK, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(246, 226, Y(P)), CREAMDK, on=["neck"]); b.paint(sun((296, 284), (30, 24), 0.7), CREAMLT, on=["trunk", "neck", "withers"]); b.paint(sun((162, 330), (22, 26), 0.55), CREAMLT, on=["hindR"]); b.paint(sun((282, 410), (12, 40), 0.5), CREAMLT, on=["legR"])
    V.roll("tail", "tail", [(156, 356, -6, 15), (130, 376, -8, 14.5), (104, 384, -10, 13.5), (78, 380, -10, 13.5), (57, 362, -10, 14), (49, 332, -9, 14.5), (52, 304, -7, 15), (68, 288, -3, 15), (88, 288, 2, 15), (101, 304, 7, 14.5), (98, 322, 12, 13.5), (84, 328, 16, 12), (74, 318, 19, 10.5), (77, 306, 21, 8.5), (84, 306, 22, 4)], CREAM, seg=22, per=9, surface="fur")


def add_feet(b, V, tree):
    P = {"hindR": (168, 480, 46, 30, 27), "hindL": (238, 473, -26, 28, 24), "legR": (300, 478, 52, 31, 29)}
    for t, (x, y, d, w, z) in P.items():
        for i, k in enumerate((-0.35, 0.22, 0.72)):
            X, Y_, D = x + w * k * 0.95, y + 12, d + z * math.sqrt(1 - k * k) * 0.92; V.leaf(f"claw{t}{i}", t, [(X, Y_ - 5, D - 6, 4), (X + 1, Y_ + 1, D + 1, 3.6), (X + 2.5, Y_ + 8.5, D + 5, 0.6)], WHITE, 0.8, seg=8)
        V.marks("toe" + t, t, tree, [(line((x + w * k, y - 10), (x + w * k + 2, y + 1), (x + w * k, y + 11), w=1.5), "#A58B46") for k in (-0.05, 0.48)], d=130, lift=0.9, fine=4)
    for i, (x, y, d) in enumerate(((444, 436, -8), (453, 442, -4), (464, 438, -8))):
        V.leaf(f"clawlegL{i}", "legL", [(x, y - 6, d - 8, 4), (x - 1, y + 1, d, 3.6), (x - 4, y + 9, d + 4, 0.6)], WHITE, 0.8, seg=8)


def add_head(b, V):
    V.lump("skull", "head", 354, 172, 14, (47, 47, 44), CREAM, 0, sub=5, fuse=True); V.lump("cheeks", "head", 353, 194, 20, (47, 32, 40), CREAM, 0, sub=4, fuse=True); V.lump("muzzle", "head", 337, 211, 48, (25, 16, 19), CREAM, 0, sub=4, fuse=True); V.lump("chin", "head", 340, 224, 40, (20, 9, 17), CREAM, 0, sub=3, fuse=True)
    b.paint(lambda P: 0.55 * smoothstep(10, -30, V.deep(P)), CREAMDK, on=["skull", "cheeks"]); b.paint(lambda P: 0.55 * smoothstep(220, 234, V.pic(P)[1]), CREAMDK, on=["cheeks", "chin", "muzzle"]); b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (340, 148)) / (24, 16)) ** 2).sum(1)) * (V.deep(P) > 0), CREAMLT, on=["skull"])
    for t, bone, O_, I, d in (("L", "earL", [(361, 156), (366, 138), (376, 121), (390, 110), (406, 105), (420, 107), (428, 120), (424, 137), (413, 150), (400, 160), (384, 166)], [(398, 156), (394, 138), (380, 129), (382, 121), (394, 114), (410, 112), (420, 121), (417, 135), (408, 147)], 4), ("R", "earR", [(332, 152), (328, 130), (320, 113), (309, 104), (300, 108), (297, 124), (302, 142), (314, 156), (326, 162)], [(314, 150), (304, 136), (302, 119), (307, 112), (317, 119), (323, 132), (318, 140)], -2)):
        V.sail("ear" + t, bone, O_, SOOT, lambda X, Y, d=d: d - 0.05 * (156 - np.asarray(Y, float)), 5, fine=8, smooth=3, surface="fur"); V.sail("inear" + t, bone, I, TAN, lambda X, Y, d=d: d + 4.4 - 0.05 * (156 - np.asarray(Y, float)), 3, fine=7, smooth=3, surface="skin")
    V.lump("stone", "head", 341, 171, 60, (8.6, 8.2, 6.5), STONE, 0, sub=4); V.lump("stoneg", "head", 339.5, 167.5, 64.5, (5, 2.6, 2.6), STONELT, 0, sub=2)
    for i, L in enumerate(([(392, 194, 34, 2.6), (414, 192, 34, 2.4), (438, 195, 28, 0.6)], [(388, 203, 38, 2.6), (412, 207, 40, 2.4), (440, 217, 34, 0.6)], [(384, 210, 40, 2.6), (402, 218, 44, 2.4), (419, 232, 40, 0.6)], [(312, 192, 40, 2.6), (298, 187, 42, 2.4), (280, 187, 38, 0.6)], [(312, 201, 44, 2.6), (296, 202, 48, 2.4), (278, 209, 44, 0.6)], [(316, 208, 48, 2.6), (306, 214, 52, 2.4), (297, 225, 50, 0.6)])):
        V.roll(f"whisk{i}", "head", L, "#F3E29C", seg=8, per=5, surface="skin")


def persian(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); V = Low(b, q, 262, 498, flip=True, slope=0.56); add_head(b, V); face = b.skin(0.0068, 4); add_body(b, V); tree = b.skin(0.0084, 4); add_feet(b, V, tree)
    M = lambda n, L, l=1.0, f=4.0: V.marks(n, "head", face, L, d=140, lift=l, fine=f); M("nose", [([(329, 206), (337, 205), (345, 206), (344, 210), (338, 215), (331, 210)], INK)], 1.8); M("mouth", [(line((337.5, 213), (337.5, 217), (337.5, 222), w=1.6), INK), (line((319, 220), (328, 223), (337, 222), w=1.4), "#7A6430"), (line((337, 222), (348, 224), (360, 220), w=1.4), "#7A6430")])
    for i, x in enumerate((322, 357)):
        V.leaf(f"fang{i}", "head", [(x, 219, 52 if i == 0 else 50, 3.2), (x, 223, 55 if i == 0 else 53, 2.6), (x, 229, 55 if i == 0 else 53, 0.6)], WHITE, 0.8, seg=8)
    b.build(voxel=0.0084, smooth=5, band=0.005, wband=0.05)
    hy.gaze(b, face, eyes_at(V, face, ((320, 184, 0.55), (366, 184, -0.32))), (12.5 * q, 14 * q), [(-1.0, -0.62), (-0.45, 0.0), (0.2, 0.6), (0.78, 1.0), (1.0, 0.2), (0.82, -0.6), (0.2, -1.0), (-0.5, -0.95)], [(None, WHITE, None), (so.oval(0.17, 0.78, (0.10, -0.12)), RED, None), (so.oval(0.05, 0.5, (0.10, -0.12)), "#5A0A14", None)], INK, brow=(0.1, 0.7), rim=1.12, line=0.35, fine=0.0060, base=0.0020)
    k.export(out)


if __name__ == "__main__":
    persian(*args())
