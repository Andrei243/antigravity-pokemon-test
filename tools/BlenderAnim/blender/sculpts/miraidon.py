# Miraidon (No. 1008) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/miraidon.py -- <the export's Miraidon.glb> <out.glb>
# From its two pictures: a dragon that is a machine, afloat in its Ultimate Mode. A lit throat like a sail with white
# lightning across it and a yellow edge, a slender violet neck behind; a pale mask of a face under a black visor and
# antlers that are bolts; thighs like two engines, thin jointed arms with folding claws, and a cable of a tail that
# ends in a spark. In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash; blade = sibling("eternatus").blade
VIOLET, VIOLETLT, VIOLETDK, LILAC, LILACDK, YELLOW, SKY, GLOW, STEEL, STEELDK, BLACK, BLACKLT, INK = "#46369A", "#6A58C4", "#2C2168", "#9C90DC", "#7266B8", "#F2E468", "#6CC4EC", "#F4FCFF", "#D2D0DC", "#9A98AC", "#26243A", "#444260", "#15131F"
B = L_.Short(262, 508, 0.0021, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def bolt(b, name, L, W, d, bone, cols):
    """Lightning: a flat crooked blade along L, a colour a stretch."""
    P = [np.array(at(x, y, e)) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]
    for i in range(len(P) - 1):
        a, c = P[i], P[i + 1]; dr = unit(*(c - a)); s = unit(*np.cross(dr, N)); w0, w1 = W[i] * Q, W[i + 1] * Q; e = dr * w0 * 0.35
        for r, (g_, h, cc) in enumerate(((1.0, 0.0055, cols[i]), (1.45, 0.003, SKY))):
            b.add(f"{name}{i}{r}", hull([a - e + s * w0 * g_ * u + N * h * v for u in (1, -1) for v in (1, -1)] + [c + dr * w1 * 0.3 + s * max(w1, 0.0006) * g_ * u + N * h * v for u in (1, -1) for v in (1, -1)], merge=1), cc, bone, fuse=False, surface="plastic")


def miraidon(src, out):
    k = Kit(src, coat="plastic"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=VIOLET: b.add(n, s, c, bone)
    # the neck behind, the lit throat before it, the violet keel
    A("neck", tube([at(286, 142, 0.0), at(306, 158, -0.006), at(310, 188, -0.014), at(298, 222, -0.018), at(282, 262, -0.012), at(268, 292, 0.0)], [17 * Q, 17 * Q, 19 * Q, 24 * Q, 28 * Q, 26 * Q], seg=26, per=9), "neck"); A("throat", tube([at(276, 176, 0.012), at(254, 196, 0.02), at(244, 234, 0.024), at(250, 272, 0.018), at(262, 300, 0.008)], [18 * Q, 34 * Q, 40 * Q, 31 * Q, 13 * Q], seg=34, per=10), c=LILAC); A("keel", tube([at(250, 280, 0.0), at(268, 306, -0.006), at(284, 322, -0.01)], [30 * Q, 26 * Q, 21 * Q], seg=26, per=8)); A("waist", tube([at(276, 314, -0.004), at(288, 338, -0.004), at(296, 352, -0.01)], [21 * Q, 24 * Q, 25 * Q], seg=24, per=7), c=STEEL)
    # the thighs: engines, their pipes and their folded feet
    for t, bn, c, r, ax, d in (("L", "legL", (242, 352), 41, (0.35, -1), 0.055), ("R", "legR", (350, 364), 45, (-0.25, -1), 0.035)):
        a = unit(*(E * ax[0] + UP * ax[1])); m = np.array(at(*c, d)); A("thigh" + t, tube([m - a * 20 * Q, m, m + a * 24 * Q], [r * 0.86 * Q, r * Q, r * 0.72 * Q], seg=32, per=9), bn)
        f = m + a * (r * 0.98) * Q; blade(b, "foot" + t, f - E * 14 * Q + N * 0.01, f + E * 26 * Q + N * 0.03 - UP * 2 * Q, 9 * Q, 10 * Q, UP, bn, STEEL, mid=0.4, blunt=0.3); blade(b, "footb" + t, f - E * 6 * Q - N * 0.01, f + E * 18 * Q - N * 0.02 - UP * 6 * Q, 8 * Q, 9 * Q, UP, bn, STEELDK, mid=0.4, blunt=0.3); b.add("hub" + t, lathe(m + E * (r * 0.62 if t == "R" else -r * 0.62) * Q + N * 0.02, unit(*(E * (1 if t == "R" else -1) + N * 0.6)), [(0, r * 0.52 * Q), (r * 0.34 * Q, r * 0.48 * Q), (r * 0.4 * Q, r * 0.3 * Q), (0, r * 0.2 * Q)], seg=28), VIOLETLT, bn, fuse=False, surface="metal")
    bolt(b, "stripe", [(384, 334), (376, 356), (392, 378)], [3.5, 3.5, 2.5], 0.125, "legR", [GLOW, GLOW])
    # the fins at its back
    blade(b, "fin", at(326, 314, -0.03), at(358, 268, -0.045), 13 * Q, 8 * Q, E, "body", BLACK, mid=0.45); blade(b, "fin2", at(318, 308, -0.05), at(340, 262, -0.075), 12 * Q, 7 * Q, E, "body", BLACKLT, mid=0.45)
    for s, d in ((1, 0.03), (-1, -0.055)):
        P = [at(268, 292, d * 0.6), at(284, 262, d), at(306, 240, d), at(330, 238, d), at(340, 256, d), at(366, 270, d)]; b.add(f"scarf{s}", outward(squash(tube(P, [w * Q for w in (12, 15, 14, 11, 7, 1.5)], seg=16, per=9), P, 0.6)), VIOLET if s > 0 else VIOLETDK, "body", fuse=False, surface="plastic")
        blade(b, f"wing{s}", at(278, 282, d * 1.2), at(312, 246, d * 1.35), 9 * Q, 5 * Q, UP, "body", SKY, mid=0.5)
    # the arms: a lit upper joint, a violet sleeve, claws that fold
    for t, bn, S, d in (("L", "armL", [(244, 284), (222, 298), (206, 316), (176, 320), (138, 314)], (0.05, 0.07, 0.08, 0.085, 0.085)), ("R", "armR", [(292, 280), (306, 296), (324, 322), (342, 336), (352, 338)], (0.075, 0.1, 0.12, 0.14, 0.15))):
        A("upper" + t, tube([at(*p, e) for p, e in zip(S[:3], d)], [11 * Q, 13 * Q, 12 * Q], seg=18, per=8), bn, LILAC); A("sleeve" + t, tube([at(*p, e) for p, e in zip(S[2:], d[2:])], [13 * Q, 17 * Q, 15 * Q], seg=22, per=8), bn)
    for i, (p, q, d, c, w) in enumerate((((144, 302), (94, 286), 0.09, STEEL, 9), ((144, 312), (98, 298), 0.105, STEEL, 9), ((142, 320), (106, 314), 0.098, STEEL, 8), ((140, 308), (112, 296), 0.115, BLACK, 5), ((140, 312), (118, 306), 0.07, STEELDK, 9))):
        blade(b, f"clawL{i}", at(*p, d), at(*q, d + 0.004), w * Q, w * 0.8 * Q, UP, "armL", c, mid=0.4)
    for i, (p, q, d, c, w) in enumerate((((346, 350), (356, 316), 0.165, STEEL, 9), ((358, 352), (372, 312), 0.17, STEEL, 9), ((370, 350), (384, 312), 0.16, STEEL, 9), ((344, 342), (340, 352), 0.175, STEEL, 10), ((352, 340), (366, 338), 0.182, BLACK, 6))):
        blade(b, f"clawR{i}", at(*p, d), at(*q, d + 0.006), w * Q, w * 0.85 * Q, E, "armR", c, mid=0.4, blunt=0.35 if i < 3 else 0.0)
    # the head: a pale mask, the black visor over it, a disc at its ear
    A("mask", ell(at(290, 136, 0.006), (29 * Q, 25 * Q, 24 * Q), sub=5), "head", STEEL); A("snout", tube([at(280, 144, 0.008), at(266, 151, 0.012), at(256, 154, 0.014)], [20 * Q, 14 * Q, 9 * Q], seg=22, per=8), "head", STEEL)
    P = [at(256, 138, 0.012), at(264, 114, 0.01), at(278, 86, 0.006), at(296, 60, 0.0), at(308, 52, -0.002)]; b.add("visor", outward(squash(tube(P, [w * Q for w in (6, 17, 21, 17, 8)], seg=24, per=9), P, 1.1)), BLACK, "head", fuse=False, surface="shell"); P = [at(270, 112, 0.044), at(284, 84, 0.044), at(298, 62, 0.034)]; b.add("shine", outward(squash(tube(P, [w * Q for w in (1, 4.5, 1)], seg=12, per=8), P, 0.5)), BLACKLT, "head", fuse=False, surface="shell")
    for s in (1, -1):
        b.add(f"ear{s}", lathe(at(314, 134, 0.006 + s * 0.026), N * s, [(0, -0.01), (12 * Q, -0.01), (12 * Q, 0.008), (8 * Q, 0.014), (0, 0.014)], seg=24), VIOLETLT, "head", fuse=False, surface="metal")
    BC = [YELLOW, YELLOW, LILAC, GLOW, GLOW, GLOW]
    for s, bn in ((1, "earR"), (-1, "earL")):
        e = lambda *v: [s * x for x in v]
        if s < 0:
            bolt(b, "antA", [(272, 122), (250, 100), (257, 78), (243, 50), (250, 6)], [7, 7, 6, 4.5, 0.4], (0.02, 0.022, 0.024, 0.024, 0.024), bn, BC); bolt(b, "antB", [(270, 118), (262, 98), (272, 76), (276, 48)], [6, 5, 4, 0.4], (-0.006, -0.012, -0.02, -0.024), bn, [YELLOW, LILAC, GLOW])
        else:
            bolt(b, "antC", [(302, 124), (324, 94), (346, 76), (341, 54), (364, 38), (390, 10)], [8, 7.5, 6.5, 5.5, 4, 0.4], (0.0, -0.01, -0.016, -0.02, -0.024, -0.026), bn, BC); bolt(b, "antD", [(306, 128), (332, 112), (354, 100), (360, 82), (376, 66)], [7, 6, 5, 4, 0.4], (0.016, 0.02, 0.022, 0.022, 0.022), bn, [YELLOW, LILAC, GLOW, GLOW])
    # the tail: a jointed cable, lit along its middle, a spark at its end
    TL = [(334, 356, -0.02), (352, 392, -0.02), (342, 408, -0.02), (308, 412, -0.018), (268, 420, -0.014), (240, 440, -0.01), (230, 468, -0.006), (242, 490, -0.004), (274, 500, -0.002), (312, 500, 0.0)]; A("tail", tube([at(*p) for p in TL], [w * Q for w in (13, 11.5, 10, 9.5, 9.5, 9.5, 9, 7.5, 6, 4)], seg=20, per=10), "tail", STEEL); bolt(b, "spark", [(306, 502), (338, 480), (366, 482), (380, 462), (416, 458)], [9, 9, 7, 5, 0.4], 0.0, "tail", [YELLOW, LILAC, GLOW, GLOW])
    # what is painted: the yellow edge, the lit stretch of the cable, the lightning over the throat
    X = lambda P: B.back(P)[0]; poly = lambda O, front=0.0, soft=1.2: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(288, 150), (304, 150), (318, 166), (316, 192), (304, 214), (288, 232), (276, 252), (270, 284), (252, 282), (256, 246), (264, 224), (280, 206), (296, 188), (298, 170)], -1), YELLOW, on=["neck", "throat"]); b.paint(poly([(342, 398), (342, 424), (300, 426), (268, 432), (250, 448), (242, 470), (216, 470), (222, 440), (246, 414), (290, 398)], -1), YELLOW, on=["tail"])
    b.paint(lambda P: smoothstep(400, 394, X(P)[:, 1]), VIOLET, on=["tail"]); b.paint(lambda P: np.maximum(np.exp(-((X(P)[:, 1] - 338) / 1.6) ** 2), np.exp(-((X(P)[:, 1] - 372) / 1.6) ** 2)), VIOLETDK, on=["thigh"])
    b.paint(lambda P: 0.45 * smoothstep(250, 214, X(P)[:, 0]), LILACDK, on=["throat"]); b.paint(lambda P: 0.5 * smoothstep(0.0, -0.08, P @ N), VIOLETDK, on=["neck", "keel", "thigh", "sleeve"]); b.paint(lambda P: smoothstep(1.0, 0.8, np.hypot((X(P)[:, 0] - 282) / 21, (X(P)[:, 1] - 141) / 9.5)) * (np.abs((P - np.array(at(282, 141, 0.006))) @ N) > 0.012), BLACK, on=["mask"])
    tree = b.skin(0.0062, 4); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    ST = [[(296, 180), (276, 170), (256, 170), (236, 178)], [(276, 210), (268, 194), (248, 190), (222, 204)], [(262, 236), (246, 222), (226, 222), (212, 236)], [(258, 262), (244, 248), (226, 250), (214, 262)], [(260, 292), (244, 276), (232, 276)]]
    n0 = len(ST); Z.seams(k, tree, [[(255, 157), (268, 159), (284, 156), (296, 148)]], 0, "head", 0.0016)
    from mathutils import Vector
    for i, L in enumerate(ST):
        P = np.array(C.spline([(*p, 0) for p in L], per=10))[:, :2]
        for s in (1, -1):
            H = [tree.ray_cast(Vector(np.array(at(x, y, 0)) + N * s * 0.4), Vector(-N * s))[0] for x, y in P]; H = [np.array(h) + N * s * 0.0008 for h in H if h is not None]; m = len(H)
            b.add(f"flash{i}{s}", outward(tube(H, [Q * (0.7 + 3.0 * math.sin(math.pi * min(1, (j + 0.6) / m)) ** 0.7) for j in range(m)], seg=8, per=1)), GLOW, "body", fuse=False, surface="plastic")
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034); C.share(ob, "tail", "body", 0.6)
    for t in ("armR", "armL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, -0.3), (-0.3, 0.3), (0.5, 0.7), (1.0, 0.6), (0.8, -0.3), (0.0, -0.75), (-0.7, -0.7)]
    def look(u, v):
        c = np.tile(srgb("#F4F6EE"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.42, v / 0.62); c[q < 1] = srgb("#B4D84C"); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(283, 141, 0.006), N * s * 0.97 - E * 0.22) for s in (1, -1)], (0.027, 0.0185), EYE, look, STEEL, rimwide=1.2, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    miraidon(*args())
