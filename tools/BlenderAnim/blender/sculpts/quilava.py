# Quilava (No. 156) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/quilava.py -- <the export's Quilava.glb> <out.glb>
# From its two pictures: a weasel sat up like a skittle, broad at the foot and narrow at the brow, one fire standing off
# its head and another off its tail. The picture looks to the right and is mirrored here. In its pixels (560) on
# latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUEDK, CREAM, CREAMDK, ORANGE, YELLOW, RED, WHITE, INK = "#2C6A86", "#1C4860", "#F2E2A2", "#C2A660", "#F0702A", "#FCD444", "#CC2C48", "#FAFAF8", "#17131A"
B = L_.Short(258, 546, 0.0018, 0.92); Q = B.q; E, N, UP = -unit(*B.E), B.N, np.array([0, 0, 1.0]); MX = lambda x: 516 - x; at = lambda x, y, d: B.at(MX(x), y, d)


def quilava(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CREAM: b.add(n, s, c, bone); T = lambda L, R: tube([at(*p) for p in L], [r * Q for r in R], seg=36, per=9)
    A("hips", ell(at(253, 456, 0.0), (106 * Q, 100 * Q, 64 * Q), sub=5)); A("trunk", T([(253, 440, 0.0), (250, 384, -0.004), (246, 330, -0.008), (244, 286, -0.008)], [92, 80, 64, 54])); A("neck", T([(246, 300, -0.008), (256, 250, -0.004), (274, 214, 0.0)], [55, 50, 48]), "head")
    A("skull", ell(at(286, 202, 0.0), (52 * Q, 50 * Q, 45 * Q), sub=5), "head"); A("snout", T([(292, 218, 0.01), (324, 236, 0.022), (346, 243, 0.03)], [42, 26, 13]), "head"); A("jaw", T([(288, 238, 0.01), (318, 252, 0.02), (336, 254, 0.026)], [30, 16, 8]), "head")
    for t, s, L in (("L", 1, [(292, 338, 0.10), (296, 392, 0.135), (289, 440, 0.15)]), ("R", -1, [(214, 340, 0.10), (212, 396, 0.135), (222, 450, 0.15)])):
        A("arm" + t, T(L, [22, 15, 14]), "arm" + t)
        for i in (-1, 0, 1):
            x, y, d = L[2]; A(f"finger{t}{i}", T([(x + i * 7, y + 4, d + 0.004), (x + i * 8, y + 18, d + 0.008)], [7, 5]), "arm" + t)
    for t, x, d in (("L", 344, 0.03), ("R", 166, 0.03)):
        s = 1 if x > 253 else -1; A("foot" + t, T([(x - s * 40, 510, d), (x, 528, d + 0.03), (x + s * 14, 535, d + 0.04)], [24, 18, 13]), "leg" + t)
        for i in (-1, 0, 1):
            A(f"toe{t}{i}", T([(x + s * 10 + i * 10, 536, d + 0.045), (x + s * 14 + i * 13, 540, d + 0.06)], [8, 6]), "leg" + t)
    for i, d in ((0, 0.062), (1, -0.062)):
        A(f"ear{i}", T([(262, 186, d), (258, 168, d * 1.05), (254, 150, d * 1.05)], [17, 12, 2]), "head", BLUE)
    b.add("lining", outward(ell(at(259, 170, 0.094), (8 * Q, 6 * Q, 13 * Q))), RED, "head", fuse=False, surface="skin")
    # the fires: a tall one off the brow, a wide one off the tail, each in two leaves with a yellow heart
    M = lambda O: [(MX(x), y) for x, y in O]
    H1 = [(250, 184), (236, 140), (205, 80), (246, 108), (262, 68), (284, 104), (306, 116), (327, 80), (332, 122), (350, 116), (344, 160), (354, 186), (340, 208), (300, 196)]; Y1 = [(258, 184), (246, 150), (222, 104), (256, 132), (262, 116), (276, 140), (290, 128), (298, 156), (312, 150), (314, 178), (300, 196)]
    H2 = [(296, 330), (318, 306), (352, 282), (354, 316), (378, 308), (374, 340), (426, 322), (394, 356), (408, 364), (394, 384), (424, 390), (386, 418), (396, 430), (358, 452), (330, 420)]; Y2 = [(300, 336), (326, 318), (330, 336), (346, 330), (344, 354), (372, 346), (356, 372), (376, 380), (354, 400), (364, 418), (348, 432), (326, 410)]
    for i, d in ((0, 0.018), (1, -0.022)):
        pad(b, B, f"flame{i}", M(H1), lambda u, v, d=d: d * (1 + 0.012 * (200 - v)), ORANGE, "flame", thick=0.03, fields=[(M(Y1), YELLOW)]); pad(b, B, f"tailfire{i}", M(H2), lambda u, v, d=d: -0.10 + d * 1.6 + 0.00025 * (MX(u) - 300) * (1 if d > 0 else -1), ORANGE, "tail", thick=0.03, fields=[(M(Y2), YELLOW)])
    X = lambda P: np.stack([MX(B.back(P)[0][:, 0]), B.back(P)[0][:, 1]], 1); dep = lambda P: P @ N; HD = ["skull", "snout", "neck", "jaw"]
    cap = [(362, 244), (346, 236), (322, 236), (300, 238), (276, 226), (250, 226), (226, 262), (204, 304), (160, 330), (160, 100), (380, 100)]; b.paint(lambda P: np.maximum(smoothstep(1.3, -1.3, U.apart(X(P), cap)) * (dep(P) > -0.02), smoothstep(0.004, -0.004, dep(P) + 0.012) * (X(P)[:, 1] < 262)), BLUE, on=HD)
    b.paint(lambda P: smoothstep(0.003, -0.003, dep(P) + 0.045) * smoothstep(484, 478, X(P)[:, 1]), BLUE, on=["trunk", "hips", "neck"]); b.paint(lambda P: 0.45 * smoothstep(440, 510, X(P)[:, 1]) * (dep(P) > -0.045), CREAMDK, on=["hips", "trunk"]); b.paint(lambda P: 0.4 * smoothstep(0.06, 0.0, dep(P)) * (dep(P) > -0.045) * (X(P)[:, 1] > 270), CREAMDK, on=["trunk", "hips"])
    b.add("nose", outward(ell(at(357, 238, 0.032), (6 * Q, 7 * Q, 5 * Q))), INK, "head", fuse=False, surface="skin")
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.6), (-0.5, 0.0), (0.4, 0.75), (1.0, 0.95), (0.9, -0.1), (0.4, -0.85), (-0.4, -1.0)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.15) / 0.52, (v + 0.12) / 0.72); c[q < 1] = srgb(RED); c[q < 0.5] = srgb(INK); c[np.hypot(u + 0.32, v - 0.2) < 0.15] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(306, 220, 0.0), N * 0.96 + E * 0.12 + UP * 0.12), (at(330, 218, -0.02), -N * 0.3 + E * 0.92 + UP * 0.2)], (0.032, 0.028), EYE, look, BLUE, rimwide=1.1, cut=(0.1, 0.5), shut=0.95, lw=0.2); k.export(out)


if __name__ == "__main__":
    quilava(*args())
