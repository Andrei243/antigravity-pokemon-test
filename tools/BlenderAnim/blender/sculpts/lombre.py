# Lombre (No. 271) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/lombre.py -- <the export's Lombre.glb> <out.glb>
# From its two pictures: a river imp under a leaf. The lily pad it wears is broader than it is, tipped back with a notch
# out of the rim; a pout like a duck's bill and an eye that has seen better; arms as long as it is tall, red claws
# trailing. The picture looks to the right and is mirrored. In its pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
from sculptkit import slab

GREEN, GREENLT, GREENDK, TEAL, TEALLT, TEALDK, PINK, WHITE, INK = "#68B046", "#94D468", "#3C7828", "#98DCC8", "#C8F2E6", "#5CA494", "#E4647C", "#FAFAF8", "#17131A"
B = L_.Short(280, 546, 0.0018, 0.86); Q = B.q; E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0]); MX = lambda x: 560 - x; at = lambda x, y, d: B.at(MX(x), y, d)


def lombre(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("skull", ell(at(270, 276, 0.0), (92 * Q, 82 * Q, 78 * Q), sub=5), "head"); A("jaw", ell(at(300, 304, 0.03), (62 * Q, 56 * Q, 44 * Q), sub=5), "head"); A("trunk", T([(276, 344, 0.0), (278, 384, 0.0), (278, 412, 0.0)], [46, 58, 60], 40))
    for t, L in (("L", [(236, 380, 0.03), (186, 414, 0.06), (134, 462, 0.09), (110, 500, 0.10)]), ("R", [(322, 380, 0.0), (376, 412, 0.02), (424, 458, 0.04), (446, 490, 0.05)])):
        s = "R" if t == "L" else "L"; A("arm" + s, T(L, [28, 22, 24, 30], 26), "arm" + s, TEAL); x, y, d = L[3]; w = -1 if t == "L" else 1
        for i in range(4):
            u = (i - 1.5); J(f"claw{s}{i}", T([(x + u * 13, y + 8 - w * u * 5, d + 0.014), (x + u * 16 + w * 4, y + 24 - w * u * 6, d + 0.024), (x + u * 18 + w * 8, y + 42 - w * u * 7, d + 0.018)], [9.5, 7.5, 0.8], 14), "arm" + s, PINK, "shell")
    for t, L in (("L", [(244, 448, 0.02), (226, 484, 0.03), (208, 520, 0.05)]), ("R", [(314, 448, 0.02), (332, 484, 0.03), (346, 522, 0.05)])):
        s = "R" if t == "L" else "L"; A("leg" + s, T(L, [32, 23, 24], 26), "leg" + s); x, y, d = L[2]
        for i in (-1, 0, 1):
            J(f"toe{s}{i}", T([(x + i * 14, y + 8, d + 0.02), (x + i * 19, y + 16, d + 0.05), (x + i * 23, y + 24, d + 0.068)], [9.5, 8, 0.8], 14), "leg" + s, PINK, "shell")
    # the lily pad: tipped back, a notch out of its rim, dark beneath
    n = unit(*(UP * 0.80 - E * 0.42 - N * 0.36)); ex = unit(*np.cross(np.cross(n, E), n)); ey = np.cross(n, ex); ey = ey if ey @ N > 0 else -ey; o = np.array(at(236, 204, -0.012)); t0 = math.atan2(0.75, -0.62)
    def disc(R, w, dn, col, nm, notch=1.0):
        a = np.linspace(0.12 * notch, 2 * math.pi - 0.12 * notch, 60) + t0; O = [(R * math.cos(q) * (1 + 0.0 * q), R * math.sin(q)) for q in a] + [(R * 0.52 * math.cos(t0), R * 0.52 * math.sin(t0))]; b.add(nm, slab(O, o + n * dn, ex, ey, w), col, "head", fuse=False, surface="leaf")
    disc(158 * Q, 40 * Q, 10 * Q, GREENLT, "pad"); disc(150 * Q, 10 * Q, 32 * Q, GREEN, "padtop"); disc(138 * Q, 12 * Q, -14 * Q, GREENDK, "under")
    X = lambda P: np.stack([MX(B.back(P)[0][:, 0]), B.back(P)[0][:, 1]], 1); dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "jaw"]; FA = [(236, 236), (262, 212), (300, 200), (372, 214), (380, 300), (336, 348), (270, 350), (236, 320), (222, 278)]; b.paint(lambda P: 0.42 * smoothstep(0.0, -0.14, dep(P)), GREENDK); b.paint(poly(FA, -0.02), TEAL, on=HD); b.paint(poly([(182, 246), (196, 256), (198, 282), (186, 294), (172, 282), (170, 256)], 0.0), TEAL, on=HD); b.paint(lambda P: smoothstep(-1.4, 1.4, np.abs(X(P)[:, 0] - 278 - (X(P)[:, 1] - 400) * -0.12) - 19) * smoothstep(442, 439, X(P)[:, 1]) * smoothstep(352, 356, X(P)[:, 1]), TEAL, on=["trunk"]); b.paint(lambda P: 0.4 * smoothstep(320, 350, X(P)[:, 1]) * (dep(P) > 0), TEALDK, on=["jaw"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    dl = lambda x, y, e: max(on(x, y), 0.03) + e; J("lipU", T([(268, 306, dl(268, 306, -0.004)), (292, 284, dl(292, 284, 0.008)), (322, 268, dl(322, 268, 0.014)), (346, 268, dl(336, 268, 0.004)), (366, 280, dl(340, 280, -0.02))], [6, 11, 13, 11, 6], 18), "head", PINK); J("lipD", T([(272, 306, dl(272, 306, -0.004)), (300, 292, dl(300, 292, 0.008)), (328, 282, dl(328, 282, 0.012)), (362, 284, dl(340, 284, -0.018))], [4, 9, 10, 5], 18), "head", PINK)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.032)
    EYE = [(-1.0, 0.95), (0.0, 0.5), (1.0, 0.05), (0.7, -0.6), (0.1, -0.95), (-0.6, -0.6)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.35) / 0.18, (v - 0.02) / 0.32) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(264, 262, 0.0), N * 0.98 - E * 0.05 + UP * 0.15), (at(330, 250, 0.0), N * 0.6 + E * 0.78 + UP * 0.2)], (0.047, 0.0315), EYE, look, TEAL, rimwide=1.08, cut=(0.2, 0.5), shut=0.85, lw=0.2); k.export(out)


if __name__ == "__main__":
    lombre(*args())
