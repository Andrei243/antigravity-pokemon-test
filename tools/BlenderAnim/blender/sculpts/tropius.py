# Tropius (No. 357) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/tropius.py -- <the export's Tropius.glb> <out.glb>
# From its two pictures: an orchard that flies. A brown sauropod with a neck like a swan's, banana leaves for wings and a
# collar and a hood of them, and a bunch of ripe fruit under its chin. In the picture's pixels (560) on latias.py's
# shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
HIDE, HIDELT, HIDEDK, LEAF, LEAFLT, LEAFDK, FRUIT, FRUITDK, MOUTH, WHITE, INK = "#BC8A5C", "#DEB48A", "#86603C", "#4E9E3E", "#84CC5C", "#2C6A2A", "#F6CC44", "#C08E24", "#D0525C", "#FAFAF8", "#17131A"
B = L_.Short(300, 548, 0.00178, 0.8); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def frond(b, n, O, d, bone, rib, col=LEAF, thick=0.018):
    """A banana leaf from its outline: a dark rib down it and slits toward the edge."""
    f = []; R = np.array(rib, float); v = R[-1] - R[0]; L = np.hypot(*v); v = v / L; w = np.array([-v[1], v[0]])
    f.append(([tuple(R[0] + w * 3), tuple(R[-1] + w * 1.4), tuple(R[-1] - w * 1.4), tuple(R[0] - w * 3)], LEAFDK))
    for t in (0.25, 0.5, 0.75):
        for s in (1, -1):
            p = R[0] + v * L * t; q = p + v * 24 + w * s * 26; f.append(([tuple(p + v * 1.2), tuple(q + v * 0.8), tuple(q - v * 0.8), tuple(p - v * 1.2)], LEAFDK))
    pad(b, B, n, O, d, col, bone, thick=thick, fields=f)


def tropius(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HIDE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("belly", ell(at(348, 430, 0.0), (128 * Q, 112 * Q, 92 * Q), sub=5)); A("hips", ell(at(286, 446, -0.03), (96 * Q, 96 * Q, 78 * Q), sub=5)); A("root", T([(384, 380, 0.0), (440, 330, 0.0)], [92, 60], 40)); A("neck", T([(428, 344, 0.0), (486, 296, 0.0), (514, 234, 0.0), (508, 168, 0.0), (466, 118, 0.0), (410, 120, 0.0), (372, 144, 0.0)], [62, 43, 32, 29, 28, 30, 34], 36), "head")
    A("skull", ell(at(350, 164, 0.0), (48 * Q, 42 * Q, 38 * Q), sub=5), "head"); A("snout", T([(330, 178, 0.0), (300, 196, 0.0), (284, 206, 0.0)], [28, 18, 11], 26), "head"); A("jaw", T([(340, 196, 0.0), (322, 218, 0.0), (310, 226, 0.0)], [24, 14, 9], 24), "head")
    for n, x, y, d, bn in (("R", 366, 548, 0.10, "legR"), ("L", 232, 538, 0.03, "hindR"), ("hR", 482, 546, 0.0, "legL"), ("hL", 330, 530, -0.13, "hindL")):
        A("leg" + n, T([(x + (348 - x) * 0.18, y - 108, d * 0.7), (x, y - 56, d), (x, y - 34, d)], [54, 39, 36], 28), bn)
        for i in (-1, 0, 1):
            J(f"nail{n}{i}", ell(np.array(at(x + i * 20 - 6, y - 12, d)) + N * (0.056 - 0.012 * abs(i)), (11 * Q, 9 * Q, 12 * Q)), bn, FRUIT, "shell")
    # wings: two to a side, the hood, the collar
    frond(b, "wingR0", [(396, 296), (366, 262), (300, 202), (220, 164), (150, 150), (84, 150), (62, 142), (68, 158), (36, 160), (50, 174), (20, 186), (40, 196), (22, 214), (46, 214), (44, 236), (120, 262), (210, 296), (300, 324), (370, 324)], lambda u, v: -0.075 + 0.00008 * (396 - u), "wingL", [(392, 300), (56, 192)]); frond(b, "wingR1", [(366, 320), (300, 344), (212, 378), (120, 410), (56, 434), (36, 456), (48, 460), (12, 484), (40, 480), (30, 494), (62, 486), (60, 498), (92, 484), (96, 494), (140, 474), (206, 442), (280, 408), (340, 378)], lambda u, v: 0.05 + 0.0005 * (366 - u), "wingR", [(360, 330), (44, 462)])
    frond(b, "wingL0", [(424, 300), (446, 256), (482, 196), (470, 130), (440, 70), (412, 40), (400, 22), (388, 32), (376, 18), (364, 34), (346, 26), (346, 46), (324, 48), (334, 64), (316, 78), (322, 116), (350, 180), (380, 250), (402, 296)], lambda u, v: -0.10 - 0.0004 * (300 - v), "wingL", [(412, 300), (350, 44)]); frond(b, "wingL1", [(430, 320), (470, 300), (512, 262), (546, 212), (556, 180), (540, 184), (532, 170), (516, 188), (500, 180), (474, 226), (440, 272), (416, 308)], lambda u, v: -0.13 - 0.0004 * (u - 420), "wingL", [(424, 316), (540, 190)])
    pad(b, B, "hood", [(442, 92), (400, 98), (352, 116), (314, 142), (284, 184), (270, 216), (296, 186), (330, 170), (372, 168), (412, 160), (438, 130)], 0.0, LEAF, "head", thick=0.105)
    for s in (1, -1):
        pad(b, B, f"flap{s}", [(330, 158), (356, 144), (384, 154), (384, 186), (368, 208), (342, 210), (346, 190), (326, 184)], lambda u, v, s=s: s * 0.062, LEAF, "head", thick=0.02)
        for i, (x, y, u, v) in enumerate(((372, 196, 16, 66), (386, 190, 34, 56), (396, 180, 42, 36), (366, 204, -4, 62))):
            J(f"fruit{s}{i}", T([(x, y, s * 0.035), (x + u * 0.55 + 6, y + v * 0.5, s * (0.055 + 0.006 * i)), (x + u, y + v, s * 0.05)], [8, 12, 5], 18), "head", FRUIT)
    from mathutils import Vector
    tree0 = b.skin(0.008, 4); hit = lambda x, y, s: (lambda h: 0.0 if h is None else (0.6 - (Vector(at(x, y, 0.6 * s)) - h).length) * s)(tree0.ray_cast(Vector(at(x, y, 0.6 * s)), Vector(-N * s))[0])
    for s in (1, -1):
        for i, (O, c) in enumerate((([(444, 286), (412, 294), (366, 326), (318, 366), (296, 414), (290, 456), (340, 436), (394, 410), (430, 372), (452, 330)], LEAF), ([(448, 290), (486, 354), (492, 396), (486, 436), (466, 474), (440, 440), (414, 398), (428, 344)], "#5AAE48"))):
            dep0 = lambda u, v, s=s: np.vectorize(lambda a, q: max(hit(float(a), float(q), s) * s, 0.02))(u, v) * s + s * 0.008; frond(b, f"collar{s}{i}", O, dep0, "body", [(440, 296), (300, 446)] if i == 0 else [(450, 300), (464, 462)], c, 0.02)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.45 * smoothstep(460, 530, X(P)[:, 1]), HIDEDK, on=["belly", "hips"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.14, dep(P)), HIDEDK, on=["belly", "hips", "neck", "leg"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(306, 206), (336, 192), (348, 200), (330, 212), (314, 222)])), MOUTH, on=["skull", "snout", "jaw"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    b.build(voxel=0.0072, smooth=4, band=0.004, wband=0.038)
    EYE = [(-1.0, -0.35), (0.0, 0.3), (1.0, 0.85), (0.8, -0.3), (0.2, -0.9), (-0.6, -0.8)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.1) / 0.36, (v + 0.2) / 0.52) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(320, 186, 0.0), N * 0.94 - E * 0.3), (at(320, 186, 0.0), -N * 0.94 - E * 0.3)], (0.029, 0.022), EYE, look, HIDE, rimwide=1.12, cut=(0.18, 0.5), shut=0.95, lw=0.22, lift=0.002); k.export(out)


if __name__ == "__main__":
    tropius(*args())
