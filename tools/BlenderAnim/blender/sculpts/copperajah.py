# Copperajah (No. 879) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/copperajah.py -- <the export's Copperajah.glb> <out.glb>
# From its two pictures: a copper elephant reared up on its hind legs, green with age and orange where it shines. The
# trunk is the whole of it: a great hood that arches over from the brow and hangs like a shovel, white slits down its
# face and a ragged pale hem; blunt tusks, a turban of a crest, half-shut eyes, a pale breast and belly, short pillars
# of legs with white nails under a crown of orange. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, TEAL, TEALDK, ORANGE, YELLOW, WHITE, WHITEDK, PINK, INK = "#1F6464", "#34807C", "#134444", "#34BCA2", "#1F8A7A", "#E2822E", "#F2B23A", "#EEF2EE", "#B8C4C2", "#DC7C80", "#101E22"
B = L_.Short(250, 503, 0.00162, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def copperajah(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); H = lambda n, P, bone, c: b.add(n, hull([np.array(at(*p)) for p in P], merge=3), c, bone, fuse=False, surface="shell")
    # the bulk, standing up
    A("trunk", tube([at(296, 226, -0.02), at(322, 266, -0.02), at(352, 322, -0.03), at(362, 352, -0.03)], [82 * Q, 102 * Q, 106 * Q, 92 * Q], seg=40, per=9))
    # the hind pillars; the forelegs in the air
    for n_, bn, L, R in (("hindA", "hindL", [(300, 384, 0.075), (286, 430, 0.09), (280, 478, 0.09)], (54, 44, 39)), ("hindB", "hindR", [(396, 380, -0.02), (398, 430, 0.0), (399, 484, 0.0)], (56, 43, 38)), ("foreA", "legL", [(222, 286, 0.06), (170, 316, 0.105), (154, 354, 0.125)], (32, 41, 40)), ("foreB", "legR", [(318, 284, 0.08), (288, 312, 0.15), (281, 352, 0.17)], (36, 44, 43))):
        A(n_, tube([at(*p) for p in L], [r * Q for r in R], seg=30, per=9), bn)
    # the head and the hood of a trunk that comes over from the brow
    A("skull", ell(at(318, 142, 0.055), (72 * Q, 66 * Q, 62 * Q), sub=5), "head"); A("jaw", tube([at(290, 168, 0.06), at(250, 182, 0.09), at(236, 194, 0.1)], [46 * Q, 34 * Q, 21 * Q], seg=26, per=7), "head")
    TR = [(290, 118, 0.07), (238, 92, 0.085), (180, 74, 0.095), (128, 86, 0.1), (90, 134, 0.105), (86, 176, 0.11), (96, 204, 0.112)]; RR = [40, 36, 46, 55, 60, 65, 66]
    for i, s in enumerate((-1, 1)):
        A(f"hood{i}", tube([at(x, y, d + s * 0.034 * w) for (x, y, d), w in zip(TR, (0.3, 0.5, 0.8, 1, 1.15, 1.2, 1.2))], [r * Q for r in RR], seg=32, per=9), "head")
    for i, (x, y, d, r) in enumerate(((42, 238, 0.1, 25), (58, 254, 0.17, 27), (92, 264, 0.2, 27), (126, 258, 0.195, 28), (156, 238, 0.16, 28), (160, 232, 0.09, 28), (130, 256, 0.03, 28), (84, 260, 0.02, 28), (96, 250, 0.11, 34))):
        A(f"hem{i}", ell(at(x, y, d), (r * Q, r * Q, 32 * Q), sub=4), "head", TEAL)
    # the turban: a cap of two slabs and a bun behind
    H("cap", [(268, 104, 0.06), (272, 92, 0.13), (350, 122, 0.145), (376, 108, 0.05), (366, 74, 0.05), (352, 70, 0.125), (284, 58, 0.115), (290, 50, 0.05), (330, 104, -0.04), (322, 60, -0.03), (280, 84, 0.0)], "head", GREENLT); H("captop", [(288, 62, 0.1), (298, 46, 0.09), (352, 60, 0.1), (366, 76, 0.07), (346, 60, 0.0), (300, 46, 0.02), (290, 66, 0.02), (350, 80, 0.12)], "head", GREEN)
    H("capgold", [(284, 80, 0.132), (300, 50, 0.105), (336, 62, 0.118), (316, 70, 0.134), (306, 84, 0.139), (290, 92, 0.136), (310, 66, 0.1)], "head", YELLOW)
    for i, (x, y, d, r) in enumerate(((384, 112, 0.05, 30), (392, 132, 0.0, 32), (360, 92, -0.04, 32), (318, 92, -0.055, 32))):
        P = [np.array(at(x, y, d)) + np.array(v) * r * Q for v in ((1, 0.3, 0.2), (-1, -0.2, 0.1), (0.3, 1, 0.1), (-0.2, -1, 0.2), (0.4, 0.3, 0.9), (-0.4, -0.4, 0.85), (0.3, -0.5, -0.8), (-0.5, 0.4, -0.7), (0.8, -0.6, 0.4), (-0.7, 0.7, 0.5))]; b.add(f"bun{i}", hull(P, merge=3), (GREEN, GREENLT)[i % 2], "head", fuse=False, surface="shell")
    # the tusks, cut blunt
    for n_, p, q, d0, d1 in (("tuskR", (300, 176), (236, 122), 0.13, 0.175), ("tuskL", (214, 172), (164, 128), 0.02, 0.03)):
        a, e = np.array(at(*p, d0)), np.array(at(*q, d1)); d = unit(*(e - a)); s = unit(*np.cross(d, N)); f = np.cross(d, s); b.add(n_, hull([a + (s * u + f * v) * 17 * Q for u, v in ((1, 0.4), (0.4, 1), (-1, 0.4), (-0.4, 1), (0, -1), (0.9, -0.5), (-0.9, -0.5))] + [e + (s * u + f * v) * 11 * Q + d * w * Q for u, v, w in ((1, 0.8, -10), (-1, 0.8, 4), (1, -0.8, -10), (-1, -0.8, 4))], merge=2), WHITE, "head", fuse=False, surface="shell")
    # the ears
    EAR = [(346, 164), (366, 152), (396, 166), (430, 176), (456, 184), (444, 206), (420, 226), (398, 246), (376, 250), (358, 216), (346, 190)]
    for s, bn, d in ((1, "earR", 0.135), (-1, "earL", -0.05)):
        pad(b, B, "ear" + bn, EAR, (lambda u, v, s=s, d=d: d + s * 0.02 * smoothstep(-60, 40, np.asarray(u, float))), GREENLT, bn, thick=0.028)
    H("eargold", [(362, 150, 0.14), (400, 164, 0.168), (386, 192, 0.182), (346, 188, 0.166), (352, 168, 0.172), (372, 170, 0.18), (370, 170, 0.14)], "earR", YELLOW)
    for i, (s0, d) in enumerate(((1, 0.16), (-1, -0.055))):    # the heavy green lid
        k.add(f"lid{i}", hull([np.array(at(x, y, d + s0 * e)) for x, y, e in ((276, 128, 0.0), (290, 118, 0.004), (314, 114, 0.004), (336, 120, -0.004), (330, 130, 0.0), (306, 127, 0.011), (286, 130, 0.008), (306, 118, -0.02))], merge=3), GREEN, "head", fuse=False, surface="metal")
    A("tail", tube([at(446, 312, -0.05), at(470, 338, -0.055), at(480, 352, -0.055)], [12 * Q, 6 * Q, 6 * Q], seg=14), "tail"); A("tailball", ell(at(486, 360, -0.055), (15 * Q, 15 * Q, 16 * Q), sub=4), "tail", TEAL)
    # what is painted: the bright underside of the hood, the slits, the breast and belly, the nails, the copper showing through
    X = lambda P: B.back(P)[0]; poly = lambda O, front=0.0, soft=1.6: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front)); HD = ["skull", "hood", "jaw", "hem"]
    b.paint(poly([(190, 92), (214, 98), (262, 96), (300, 112), (346, 124), (352, 150), (334, 158), (296, 152), (274, 150), (262, 178), (240, 180), (214, 176), (188, 140), (164, 112), (170, 98)], -1), ORANGE, on=HD); b.paint(poly([(166, 28), (184, 28), (186, 42), (168, 38)], -1), YELLOW, on=HD); b.paint(poly([(262, 96), (290, 104), (322, 110), (350, 118), (356, 136), (340, 146), (318, 144), (300, 116), (280, 112)], -1), YELLOW, on=["skull", "hood"])
    for cx, cy, w, h in ((29, 186, 8.5, 46), (63, 168, 12.5, 63), (108, 188, 10.5, 43)):
        O = [(cx + w * (1 - abs(t) ** 1.7) * s, cy + h * t) for s, T in ((1, np.linspace(-1, 1, 11)), (-1, np.linspace(1, -1, 11)[1:-1])) for t in T]; b.paint(poly(O, 0.05, 1.2), WHITE, on=HD)
    b.paint(poly([(212, 178), (262, 178), (258, 198), (240, 208), (220, 206)], 0.03), PINK, on=["jaw"])
    b.paint(poly([(204, 196), (222, 206), (258, 200), (274, 200), (270, 220), (284, 240), (274, 262), (282, 280), (262, 300), (232, 330), (262, 372), (322, 380), (338, 328), (372, 330), (380, 358), (412, 366), (416, 390), (378, 398), (372, 440), (318, 440), (240, 390), (190, 330), (196, 280), (208, 262), (200, 238), (210, 220)], -0.02), TEAL, on=["trunk"])
    for O in ([(424, 224), (440, 262), (452, 300), (470, 330), (468, 352), (446, 318), (430, 284), (428, 252)], [(396, 238), (406, 242), (404, 264), (412, 282), (420, 264), (424, 270), (412, 300), (398, 280)], [(456, 218), (470, 240), (474, 262), (462, 246)]):
        b.paint(poly(O, -1, 1.2), ORANGE, on=["trunk"])
    for n_, cx, y0, w, back in (("hindA", 280, 420, 38, 0), ("hindB", 399, 428, 37, 0), ("foreA", 154, 292, 40, 0), ("foreB", 280, 284, 44, 0)):
        t0 = y0; fr = {"hindA": 0.07, "hindB": -0.02, "foreA": 0.1, "foreB": 0.14}[n_]; J = [(cx - w * 1.3, y0 + 100), (cx - w * 1.3, y0 + 44), (cx - w * 0.95, y0 + 24), (cx - w * 0.66, y0 + 4), (cx - w * 0.36, y0 + 18), (cx, y0), (cx + w * 0.36, y0 + 18), (cx + w * 0.66, y0 + 6), (cx + w * 0.95, y0 + 26), (cx + w * 1.3, y0 + 46), (cx + w * 1.3, y0 + 100)]; yb = y0 + (72 if "fore" in n_ else 66); b.paint(poly(J, fr), ORANGE, on=[n_])
        for j, (o, ww, yy) in enumerate(((-0.62, 0.24, 36), (-0.02, 0.3, 26), (0.6, 0.25, 36))):
            K = [(cx + (o - ww) * w, yb + 8), (cx + (o - ww) * w, y0 + yy + 8), (cx + (o - ww * 0.4) * w, y0 + yy), (cx + (o + ww * 0.4) * w, y0 + yy), (cx + (o + ww) * w, y0 + yy + 8), (cx + (o + ww) * w, yb + 8)]; b.paint(poly(K, fr, 1.2), WHITE, on=[n_])
        if "fore" in n_:
            b.paint(lambda P, yb=yb: smoothstep(yb + 4, yb + 8, X(P)[:, 1]), GREENDK, on=[n_])
    b.paint(lambda P: 0.5 * smoothstep(0.0, -0.13, P @ N), GREENDK, on=["trunk", "skull", "hood"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 120) / 34) ** 2 - ((X(P)[:, 1] - 42) / 14) ** 2), GREENLT, on=["hood"])
    ob = b.build(voxel=0.0072, smooth=4, band=0.004, wband=0.04); C.share(ob, "head", "body", 0.7)
    for t in ("legR", "legL", "hindL", "hindR"):
        C.share(ob, t, "body", 0.8)
    EYE = [(-1.0, 0.0), (-0.4, 0.22), (0.4, 0.2), (1.0, 0.05), (0.7, -0.5), (0.0, -0.8), (-0.7, -0.6)]
    def look(u, v):
        c = np.tile(srgb("#F2F2EC"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.36, (v + 0.1) / 0.62); c[q < 1] = srgb(INK); c[np.hypot((u + 0.16) / 0.1, (v - 0.08) / 0.14) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(304, 131, 0.07), N * 0.97 - E * 0.1), (at(304, 131, 0.05), -N * 0.94 - E * 0.3)], (0.034, 0.019), EYE, look, YELLOW, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    copperajah(*args())
