# Golisopod (No. 768) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/golisopod.py -- <the export's Golisopod.glb> <out.glb>
# From its two pictures: a swordsman of the sea bed gone to seed. A hunched carapace of three plates studded with green, long violet feelers
# crossed over a face that is all shadow, thin idle arms folded at the waist and two huge ones armoured to the claw. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
SHELL, SHELLLT, SHELLDK, MAUVE, MAUVEDK, VIOLET, VIOLETDK, GREEN, CLAW, CLAWLT, INK, WHITE = "#CCD8CE", "#EEF6F0", "#92A298", "#A0868C", "#6E565E", "#9454AC", "#623474", "#4E8276", "#47484C", "#6E7074", "#17131A", "#FAFAFA"
B = L_.Short(290, 548, 0.00186, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def golisopod(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=MAUVE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("trunk", T([(270, 200, 0.0), (278, 280, 0.0), (284, 350, 0.0), (292, 400, 0.0)], [70, 50, 46, 58], 38)); A("face", ell(at(184, 276, 0.012), (44 * Q, 38 * Q, 28 * Q), sub=5), "head", "#3A3640"); CL = lambda n, G, r, bone: J(n, T(G, r, 22), bone, CLAW, "shell")
    # the carapace: three bells, each coming out of the mouth of the one behind it
    fw = unit(*(-E * 0.80 - UP * 0.60)); tp = unit(*(UP - fw * (UP @ fw)))
    BL = (("bellC", (286, 196), 88, "body"), ("bellB", (238, 224), 71, "body"), ("bellA", (204, 248), 55, "head"))
    for n, (x, y), r, bn in BL:
        m_ = np.array(at(x, y, 0.0)); J(n, lathe(m_ - fw * r * 1.12 * Q, fw, [(0, 0)] + [(r * f * Q, r * z * Q) for f, z in ((0.34, 0.04), (0.62, 0.16), (0.84, 0.38), (0.96, 0.66), (1.0, 0.9), (1.05, 1.12), (0.97, 1.16), (0.86, 1.04))] + [(0, r * 0.98 * Q)], seg=56), bn, SHELL, "shell")
        for i, a_ in enumerate((-0.95, 0.0, 0.95)):
            v = tp * math.cos(a_) + N * math.sin(a_); g_ = np.cross(fw, v); p = m_ - fw * r * 0.22 * Q + v * r * 0.985 * Q; h_ = r * 0.20; J(f"stud{n}{i}", hull([p + fw * h_ * 0.7 * Q + g_ * w * h_ * Q + v * z * Q for w in (-1, 1) for z in (-6, 1)] + [p - fw * h_ * 1.1 * Q + v * z * Q for z in (-6, 0)] + [p + v * 5 * Q], merge=1), bn, GREEN, "shell")
    J("helm", ell(at(190, 256, 0.004), (42 * Q, 40 * Q, 28 * Q), sub=5), "head", SHELL, "shell")
    # green studs: triangles on the plates
    def stud(n, x, y, z, w, h, bone, sd=1):
        p = np.array(at(x, y, z)); J(n, hull([p + E * a * w * Q + UP * b_ * h * Q + N * c_ * Q * sd for a, b_, c_ in ((-1, -0.8, 0), (1, -0.8, 0), (0.1, 1, 0), (-0.8, -0.7, 6), (0.8, -0.7, 6), (0.1, 0.8, 6), (0, 0, -20))], merge=1), bone, GREEN, "shell")
    # horns off the back
    for i, (L, r) in enumerate((([(224, 170, 0.06), (206, 130, 0.075), (204, 92, 0.07)], 24), ([(276, 130, 0.0), (280, 96, 0.0), (298, 66, 0.0)], 20), ([(354, 160, -0.05), (396, 140, -0.06), (420, 112, -0.06), (418, 72, -0.055)], 25), ([(372, 196, 0.02), (420, 190, 0.02), (444, 168, 0.02), (444, 138, 0.02)], 21), ([(236, 164, -0.07), (218, 126, -0.10), (222, 92, -0.10)], 22), ([(346, 136, 0.07), (380, 110, 0.095), (392, 78, 0.10)], 19), ([(388, 224, -0.05), (430, 230, -0.07), (452, 216, -0.07)], 18))): J(f"horn{i}", T(L, [r] + [r * 0.72] * (len(L) - 2) + [1.5], 22), "body", SHELL, "shell")
    # the feelers crossed on its face
    J("mask", T([(150, 276, 0.03), (168, 288, 0.052), (196, 288, 0.066), (222, 270, 0.075)], [5, 9, 8, 4], 18), "head", VIOLET, "shell"); J("maskb", T([(150, 262, 0.02), (158, 282, 0.042), (164, 308, 0.045)], [4, 9, 1], 18), "head", VIOLET, "shell"); J("maskc", T([(170, 284, 0.05), (182, 296, 0.06), (190, 306, 0.055)], [7, 5, 1], 14), "head", VIOLET, "shell"); J("feelA", T([(162, 282, 0.045), (152, 250, 0.045), (152, 212, 0.045), (158, 156, 0.045)], [8, 7, 6, 0.9], 16), "head", VIOLET, "shell"); J("feelB", T([(206, 280, 0.072), (224, 252, 0.088), (240, 216, 0.10), (262, 164, 0.10)], [8, 7, 6, 0.9], 16), "head", VIOLET, "shell")
    # the great near arm: shoulder, three tiers of armour, two claws
    J("upR", T([(336, 236, 0.09), (376, 254, 0.125), (416, 272, 0.13)], [20, 22, 24], 24), "armR", SHELL, "shell"); d = unit(*(-UP * 0.97 + E * 0.05)); d = unit(*(np.array(at(430, 420, 0.13)) - np.array(at(454, 270, 0.13)))); s = unit(*np.cross(d, N)); u = np.cross(d, s); sh = lambda c, r, f=1.0: [np.array(c) + (s * a * 1.0 + u * b_ * 0.86) * r * f * Q for a, b_ in ((1, 0.35), (0.6, 0.95), (-0.5, 0.95), (-1, 0.4), (-1, -0.4), (-0.5, -0.95), (0.6, -0.95), (1, -0.35))]
    for i, (y0, y1, r0, r1, x) in enumerate(((258, 318, 48, 62, 452), (300, 364, 54, 68, 458), (344, 408, 52, 62, 446))):
        a_, c_ = np.array(at(x, y0, 0.13)), np.array(at(x - 8, y1, 0.13)); stone(b, f"tier{i}", sh(a_, r0) + sh(c_, r1), "armR", SHELL, SHELLLT, SHELLDK, 2); [stud(f"tstud{i}{j}", x - 6 + dx, (y0 + y1) / 2 + 6, 0.13 + (0.128 if dx < 20 else 0.10), 14, 15, "armR") for j, dx in enumerate((-22, 34))]; stud(f"tstudb{i}", x, (y0 + y1) / 2 + 6, 0.13 - 0.125, 14, 15, "armR", -1)
    A("handR", T([(442, 396, 0.13), (412, 424, 0.145), (392, 440, 0.15)], [38, 32, 24], 28), "armR"); CL("clawR0", [(374, 420, 0.165), (352, 450, 0.18), (336, 474, 0.175)], [17, 13, 1], "armR"); CL("clawR1", [(414, 436, 0.16), (402, 470, 0.175), (390, 498, 0.17)], [18, 14, 1], "armR"); CL("clawR2", [(440, 428, 0.12), (444, 456, 0.12), (440, 480, 0.12)], [13, 10, 1], "armR")
    # the far one, seen past the head
    J("upL", T([(232, 236, -0.09), (180, 248, -0.13), (136, 262, -0.14)], [22, 28, 30], 24), "armL", SHELL, "shell"); a_, c_ = np.array(at(160, 250, -0.14)), np.array(at(108, 288, -0.13)); d3 = unit(*(c_ - a_)); s = unit(*np.cross(d3, N)); u = np.cross(d3, s); [stone(b, f"tierL{i}", sh(a_ + (c_ - a_) * f0, r) + sh(a_ + (c_ - a_) * (f0 + 0.55), r * 1.12), "armL", SHELL, SHELLLT, SHELLDK, 2) for i, (f0, r) in enumerate(((0.0, 34), (0.4, 37)))]; A("handL", T([(112, 286, -0.13), (92, 304, -0.12), (78, 314, -0.115)], [32, 28, 20], 26), "armL"); CL("clawL0", [(66, 304, -0.10), (36, 322, -0.09), (8, 348, -0.09)], [15, 12, 1], "armL"); CL("clawL1", [(88, 326, -0.10), (68, 352, -0.09), (46, 386, -0.09)], [16, 13, 1], "armL")
    # thin arms folded
    for i, L in enumerate(([(300, 246, 0.095), (324, 292, 0.13), (286, 336, 0.15)], [(322, 244, 0.10), (346, 290, 0.14), (322, 338, 0.16)], [(220, 280, 0.05), (196, 306, 0.075), (172, 314, 0.08)])): J(f"thin{i}", T(L, [8, 8, 7], 16), "body", SHELL, "shell"); x, y, z = L[2]; CL(f"thinc{i}", [(x + 2, y - 4, z), (x - 6, y + 18, z + 0.006), (x - 10, y + 42, z + 0.004)], [10, 8, 1], "body")
    # hips in plates, legs
    J("beltR", T([(344, 336, 0.075), (312, 352, 0.10), (262, 352, 0.10), (222, 330, 0.07)], [17, 18, 18, 10], 22), "body", SHELL, "shell"); [stone(b, f"apron{i}", [np.array(at(x, y, z)) for x, y in ((206 + 2 * i, 344 + 36 * i), (272 - 6 * i, 352 + 36 * i), (272 - 8 * i, 392 + 38 * i), (204 + 2 * i, 386 + 38 * i)) for z in (0.095, 0.115 + 0.004 * (2 - i))], "body", SHELL, SHELLLT, SHELLDK, 1) for i in range(3)]
    J("thighR", ell(at(352, 392, 0.06), (66 * Q, 54 * Q, 64 * Q), sub=5), "legR", SHELL, "shell"); J("garter", T([(310, 344, 0.10), (302, 392, 0.125), (318, 434, 0.115)], [6, 7, 5], 16), "legR", VIOLET, "shell"); J("shinR", T([(384, 430, 0.075), (416, 466, 0.085), (432, 500, 0.09)], [20, 14, 15], 22), "legR", MAUVE, "shell"); stone(b, "bootR", [np.array(at(x, y, z)) for x, y, z in ((406, 482, 0.055), (446, 480, 0.055), (406, 482, 0.12), (446, 480, 0.12), (424, 520, 0.065), (458, 514, 0.065), (424, 520, 0.12), (458, 514, 0.12), (448, 536, 0.09))], "legR", SHELL, SHELLLT, SHELLDK, 1); CL("toeR", [(442, 516, 0.095), (456, 534, 0.10), (462, 548, 0.10)], [15, 12, 1.5], "legR")
    J("thighL", ell(at(200, 382, -0.07), (48 * Q, 46 * Q, 52 * Q), sub=5), "legL", SHELL, "shell"); J("shinL", T([(188, 416, -0.07), (182, 446, -0.07)], [18, 13], 20), "legL", MAUVE, "shell"); stone(b, "bootL", [np.array(at(x, y, z)) for x, y, z in ((162, 440, -0.10), (200, 442, -0.10), (162, 440, -0.04), (200, 442, -0.04), (170, 474, -0.095), (198, 474, -0.095), (170, 474, -0.045), (198, 474, -0.045))], "legL", SHELL, SHELLLT, SHELLDK, 1); CL("toeL", [(184, 470, -0.07), (178, 492, -0.06), (166, 512, -0.055)], [14, 11, 1.5], "legL"); J("tail", T([(320, 390, -0.08), (356, 420, -0.12), (392, 434, -0.13)], [44, 30, 1.5], 26), "tail", SHELL, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: 0.55 * smoothstep(1.6, 0.3, np.abs(((X(P)[:, 1] - 260) % 30) - 15)), MAUVEDK, on=["trunk"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.1, dep(P)), MAUVEDK, on=["trunk", "hand"])
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.98, -0.35), (0.0, 0.2), (0.98, 0.65), (0.7, -0.2), (0.1, -0.65), (-0.6, -0.7)]
    def look(u, v):
        c = np.tile(srgb("#2A2630"), (len(u), 1)); q = np.abs(u + 0.02) * 1.5 + np.abs(v + 0.05) * 2.6; c[q < 0.62] = srgb("#C8B4E0"); return c
    L_.eyes(b, k, B, [(at(200, 274, 0.05), N * 0.95 + E * 0.15 - UP * 0.1), (at(158, 274, 0.03), N * 0.6 - E * 0.78 - UP * 0.1)], (0.040, 0.030), EYE, look, "#77707E", rimwide=1.0, cut=(0.2, 0.3), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    golisopod(*args())
