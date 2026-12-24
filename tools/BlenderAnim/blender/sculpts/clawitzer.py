# Clawitzer (No. 693) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clawitzer.py -- <the export's Clawitzer.glb> <out.glb>
# From its two pictures: a cannon with a shrimp attached. The claw is the beast, a long blue snout with its own false eye and a yellow
# jaw dropped open, plated at the back in three collars; the pale small thing that aims it hangs on underneath. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
CYAN, CYANLT, CYANDK, NAVY, NAVYLT, NAVYDK, SOOT, GOLD, GOLDDK, EYE_, WHITE, INK = "#6CC0E8", "#A8E0F8", "#3E86B0", "#2E6CB4", "#6C9EDC", "#1C4276", "#4E4C54", "#F2C444", "#B88C1C", "#F6C23C", "#FAFAF8", "#17131A"
B = L_.Short(270, 404, 0.0020, 0.72); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def clawitzer(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=NAVY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the claw: its barrel, the snout drawn down to a hook, the plates behind
    A("barrel", T([(120, 280, 0.03), (176, 262, 0.02), (228, 246, 0.0), (270, 244, -0.02), (300, 250, -0.03)], [32, 48, 62, 65, 56], 44), "armR"); A("snout", T([(130, 278, 0.03), (92, 296, 0.035), (62, 310, 0.04), (46, 324, 0.04)], [38, 26, 19, 9], 34), "armR"); A("lip", T([(150, 318, 0.035), (120, 322, 0.04), (96, 322, 0.04)], [20, 13, 8], 24), "armR"); [J(f"tooth{i}{s}", T([(x, 316, 0.035 + 0.04 * s), (x + 2, 338, 0.035 + 0.042 * s)], [11, 0.9], 16), "armR", NAVY, "shell") for i, x in enumerate((104, 132)) for s in (1, -1)]
    ax = unit(*(np.array(at(330, 232, -0.05)) - np.array(at(236, 262, 0.0))))
    for i, (x, y, d, r, f) in enumerate(((262, 246, -0.01, 65, 1.12), (294, 244, -0.03, 59, 1.14), (324, 246, -0.045, 50, 1.16))):
        o = np.array(at(x, y, d)); J(f"plate{i}", lathe(o - ax * 10 * Q, ax, [(0, 0), (r * Q, 0), (r * f * Q, 34 * Q), (r * f * 0.92 * Q, 37 * Q), (0, 30 * Q)], seg=48), "armR", NAVY, "shell"); J(f"rim{i}", lathe(o + ax * 10 * Q, ax, [(0, 0), (r * (1 + (f - 1) * 0.6) * 1.02 * Q, 0), (r * f * 1.03 * Q, 15 * Q), (r * f * 0.95 * Q, 18 * Q), (0, 10 * Q)], seg=48), "armR", SOOT, "shell")
    [J(f"quill{i}", T([(330, 262 + 6 * i, -0.05 + z * 0.5), (368, (262 + v) / 2 + 6, -0.06 + z), (u, v, -0.07 + z)], [16, 10, 0.9], 18), "armR", c, "shell") for i, (u, v, z, c) in enumerate(((372, 262, 0.05, NAVY), (402, 300, 0.0, SOOT), (384, 332, 0.04, SOOT), (376, 244, -0.05, NAVY), (394, 316, -0.06, SOOT)))]
    # the jaw
    pad(b, B, "jaw", [(200, 316), (176, 336), (136, 342), (104, 344), (112, 354), (92, 352), (82, 362), (96, 372), (136, 370), (172, 356), (204, 342)], lambda u, v: 0.03 - 0.61 * B.k * (u - B.X0) * B.q, GOLD, "armR", thick=0.075); A("hinge", ell(at(206, 318, 0.02), (34 * Q, 40 * Q, 28 * Q), sub=5), "armR")
    # the false eyes on the snout and the feelers from them
    for s, (x, y, d), L in ((1, (176, 288, 0.092), [(196, 280, 0.11), (256, 252, 0.14), (330, 236, 0.15), (400, 244, 0.15), (446, 238, 0.145), (488, 216, 0.14)]), (-1, (140, 262, -0.06), [(160, 246, -0.08), (232, 214, -0.12), (300, 186, -0.14), (336, 152, -0.14)])): J(f"knob{s}", T([(x + 14, y - 4, d), (x, y, d + 0.012 * s), (x - 18, y + 8, d)], [21, 24, 9], 26), "armR", NAVYLT if s > 0 else NAVY, "shell"); J(f"feeler{s}", T(L, [8, 7.5, 7.5, 7, 5, 0.9][:len(L) - 1] + [0.9], 18), "armR", GOLD, "shell")
    # the shrimp itself
    A("head", ell(at(254, 308, 0.115), (40 * Q, 34 * Q, 33 * Q), sub=5), "head", CYAN); A("face", T([(236, 316, 0.125), (216, 328, 0.13), (206, 336, 0.13)], [24, 16, 9], 24), "head", CYAN); [J(f"spike{i}", T([(x, y, 0.125), (u, v, 0.13)], [9, 0.9], 14), "head", CYAN, "shell") for i, (x, y, u, v) in enumerate(((250, 284, 252, 266), (268, 284, 280, 268), (234, 292, 226, 278)))]; [J(f"beard{i}", T([(216, 332, 0.12 + 0.008 * i), (206, 342, 0.125 + 0.008 * i), (190 + 13 * i, 354 + 2 * i, 0.125 + 0.008 * i)], [7, 5, 0.8], 14), "head", CYAN, "shell") for i in range(3)]
    A("bodyb", T([(276, 318, 0.09), (304, 334, 0.08), (310, 362, 0.08), (290, 384, 0.09), (262, 386, 0.10)], [32, 34, 31, 24, 15], 34), "body", CYAN); L = [(276, 318, 0.09), (304, 334, 0.08), (310, 362, 0.08), (290, 384, 0.09), (262, 386, 0.10)]
    for i, (p, q, r) in enumerate(((L[0], L[1], 35), (L[1], L[2], 35.5), (L[2], L[3], 30), (L[3], L[4], 22))): a, c = np.array(at(*p)), np.array(at(*q)); v = unit(*(c - a)); J(f"ring{i}", lathe((a + c) / 2 - v * 4 * Q, v, [(0, 0), (r * Q, 0), ((r + 2.5) * Q, 3 * Q), (r * Q, 9 * Q), (0, 9 * Q)], seg=36), "body", SOOT, "shell")
    J("fanb", T([(262, 384, 0.105), (244, 374, 0.115), (228, 352, 0.115)], [13, 13, 0.9], 20), "tail", SOOT, "shell"); J("fanc", T([(262, 386, 0.095), (238, 384, 0.095), (216, 372, 0.095)], [12, 11, 0.9], 20), "tail", SOOT, "shell"); [J(f"foot{i}", T([(296 - 14 * i, 384, 0.10), (290 - 14 * i, 404, 0.105)], [7, 0.8], 12), "hindR", CYAN, "shell") for i in range(3)]
    J("armb", T([(296, 330, 0.12), (288, 338, 0.145), (268, 344, 0.155)], [15, 18, 17], 22), "legR", NAVY, "shell"); J("nail", T([(276, 341, 0.156), (254, 350, 0.166), (236, 354, 0.160)], [19, 15, 1], 20), "legR", GOLD, "shell")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    dep = lambda P: P @ N + 0.61 * B.k * (X(P)[:, 0] - B.X0) * B.q
    b.paint(lambda P: 0.45 * smoothstep(300, 330, X(P)[:, 1]), NAVYDK, on=["barrel", "snout", "lip", "hinge"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.16, dep(P)), NAVYDK, on=["barrel"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 200) / 50) ** 2 - ((X(P)[:, 1] - 206) / 20) ** 2), NAVYLT, on=["barrel"]); b.paint(lambda P: smoothstep(1.0, -1.0, U.apart(X(P), [(214, 318), (232, 304), (262, 304), (266, 314), (240, 324), (222, 328)])) * (dep(P) > 0.08), SOOT, on=["head", "face"])
    b.build(voxel=0.007, smooth=4, band=0.0032, wband=0.034)
    EYE = [(-0.95, 0.1), (0.0, 0.5), (0.95, 0.6), (0.7, -0.5), (0.0, -0.85), (-0.7, -0.6)]
    def look(u, v):
        c = np.tile(srgb("#F8E048"), (len(u), 1)); c[np.hypot((u + 0.1) / 0.3, (v + 0.05) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(236, 314, 0.16), N * 0.92 - E * 0.35), ] , (0.024, 0.019), EYE, look, "#77757F", rimwide=1.0, cut=(0.2, 0.4), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    clawitzer(*args())
