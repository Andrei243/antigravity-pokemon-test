# Snover (No. 459) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/snover.py -- <the export's Snover.glb> <out.glb>
# From its two pictures: a small fir under snow that is glad to see somebody. An egg of a body, snow above and bark
# below with a zigzag where they meet, a pleated cap of snow with three peaks, and hands like green boughs, the one
# waved high; pale startled eyes just under the brim. snoverf.py builds the female by the same function. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g
SNOW, SHADE, LINE, BARK, BARKDK, CRACK, FOOT, TEAL, TEALLT, TEALDK, INK = "#F2F5F9", "#C4CEDC", "#A2AAB8", "#B08A76", "#8C6A58", "#6E5042", "#CC9E88", "#3E8E88", "#62B0A6", "#2A6862", "#4E5C64"
B = L_.Short(274, 546, 0.0019, 0.8); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def snover(src, out, female=False):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=SNOW: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="fur": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the egg of it; the feet
    A("egg", tube([at(262, 326, 0.0), at(261, 372, 0.0), at(261, 420, 0.0), at(261, 456, 0.0)], [79 * Q, 91 * Q, 101 * Q, 88 * Q], seg=44, per=9))
    for t, L, d in (("L", ((204, 498), (182, 518), (156, 534)), (0.04, 0.056, 0.066)), ("R", ((322, 500), (354, 522), (382, 540)), (0.02, 0.024, 0.026))):
        A("foot" + t, tube([at(*p, e) for p, e in zip(L, d)], [35 * Q, 26 * Q, 5 * Q], seg=24, per=9), "leg" + t, FOOT)
    # the cap: a wide cone under three peaks, its pleats drawn on it
    c = np.array(at(268, 336, 0.0)); prof = [(0, 0.02), (84 * Q, 0.012), (108 * Q, -0.004), (106 * Q, 0.012), (74 * Q, 0.105), (50 * Q, 0.165), (0, 0.18)]; b.add("brim", lathe(c, UP, prof, seg=52), SNOW, "head", fuse=False, surface="fur")
    PK = [((272, 282), (276, 196), 50, 0.0), ((240, 290), (246, 206), 42, 0.026), ((300, 290), (304, 206), 42, 0.016), ((268, 290), (282, 212), 44, -0.045)]
    for i, (p, q, r, d) in enumerate(PK):
        J(f"peak{i}", tube([at(*p, d), at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d * 0.8), at(*q, d * 0.5)], [r * Q, r * 0.6 * Q, 3 * Q], seg=26, per=9), "head", SNOW)
    for i in range(14):
        a = 2 * math.pi * (i + 0.5) / 14; o = E * math.cos(a) + N * math.sin(a); J(f"pleat{i}", tube([c + o * 107.5 * Q + UP * 0.008, c + o * 90.5 * Q + UP * 0.06, c + o * 74.5 * Q + UP * 0.105], [1.8 * Q, 1.6 * Q, 0.5 * Q], seg=8, per=5), "head", LINE)
    # the arms: a sleeve of snow, a hand like a bough of three
    A("armL", tube([at(188, 376, 0.03), at(150, 402, 0.056), at(116, 436, 0.076)], [27 * Q, 29 * Q, 32 * Q], seg=24, per=9), "armL"); A("armR", tube([at(334, 372, 0.0), at(376, 344, 0.012), at(420, 314, 0.026)], [27 * Q, 29 * Q, 32 * Q], seg=24, per=9), "armR")
    for t, bn, p, r, PR, d in (("L", "armL", (94, 456), 36, [((58, 446), (36, 440)), ((74, 486), (62, 506)), ((112, 490), (122, 516))], 0.084), ("R", "armR", (452, 296), 39, [((444, 248), (434, 212)), ((490, 262), (516, 238)), ((494, 304), (524, 306))], 0.034)):
        A("hand" + t, ell(at(*p, d), (r * 1.1 * Q, r * 0.85 * Q, r * Q), sub=5), bn, TEAL)
        for i, (m, e) in enumerate(PR):
            A(f"prong{t}{i}", tube([at(*p, d), at(*m, d + 0.006 * (i - 1)), at(*e, d + 0.01 * (i - 1))], [r * 0.7 * Q, r * 0.56 * Q, 2 * Q], seg=20, per=9), bn, TEAL)
        u = np.array(PR[1][1], float) - np.array(p); u = u / np.linalg.norm(u); w = np.array((-u[1], u[0])); LF = [np.array(p) - u * r * 0.35 + w * r * 0.1, np.array(p) + u * r * 0.3 + w * r * 0.42, np.array(p) + u * r * 0.95]; J("sprig" + t, tube([at(*q, d + r * (0.86, 0.8, 0.62)[i] * Q) for i, q in enumerate(LF)], [5 * Q, 11 * Q, 1 * Q], seg=16, per=9), bn, TEALLT, "leaf")
    A("tail", tube([at(330, 468, -0.05), at(372, 474, -0.08), at(400, 466, -0.09), at(424, 456, -0.094)], [30 * Q, 32 * Q, 22 * Q, 2 * Q], seg=22, per=9), "body", TEAL); A("tailb", tube([at(352, 478, -0.07), at(388, 494, -0.086), at(408, 502, -0.09)], [26 * Q, 18 * Q, 2 * Q], seg=20, per=9), "body", TEAL)
    # snow over bark, and the zigzag they meet in
    X = lambda P: B.back(P)[0]; ax = np.array(at(261, 420, 0.0)); ANG = lambda P: np.arctan2((P - ax) @ E, (P - ax) @ N); tri = lambda t: np.abs((t % 1.0) - 0.5) * 4 - 1; ZIG = lambda P, y0, h, n, ph: X(P)[:, 1] - (y0 + h * tri(ANG(P) / (2 * math.pi) * n + ph))
    up = lambda P: ZIG(P, 414, 18, 6, 0.42); low = lambda P: ZIG(P, 482, 14, 6, 0.42)
    b.paint(lambda P: 0.42 * smoothstep(0.0, -0.12, P @ N), SHADE, on=["egg", "arm"])
    if female:
        b.paint(lambda P: smoothstep(-1.4, 1.4, low(P)), BARK, on=["egg"]); b.paint(lambda P: smoothstep(3.4, 2.0, np.abs(up(P))), LINE, on=["egg"])
    else:
        b.paint(lambda P: smoothstep(-1.4, 1.4, up(P)), BARK, on=["egg"]); b.paint(lambda P: smoothstep(3.6, 2.2, np.abs(low(P))), CRACK, on=["egg"])
    b.paint(lambda P: 0.5 * smoothstep(492, 540, X(P)[:, 1]), BARKDK, on=["egg"])
    from mathutils import Vector
    for n_, cx, cy, r, s in (("armL", 108, 444, 40, (-0.65, 0.76)), ("armR", 432, 306, 44, (0.84, -0.54))):   # the sleeve's edge, in points
        b.paint(lambda P, cx=cx, cy=cy, s=s: smoothstep(-1.2, 1.2, (X(P)[:, 0] - cx) * s[0] + (X(P)[:, 1] - cy) * s[1] + 9 + 7 * tri(((X(P)[:, 0] - cx) * -s[1] + (X(P)[:, 1] - cy) * s[0]) / 24)), TEAL, on=[n_])
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.06, P @ N), TEALDK, on=["hand", "prong", "tail"])
    b.paint(lambda P: 0.7 * smoothstep(352, 336, X(P)[:, 1]), SHADE, on=["egg"])
    for t, x, s in (("L", 176, -1), ("R", 362, 1)):
        b.paint(lambda P, x=x, s=s: smoothstep(1.8, 0.8, np.abs((X(P)[:, 0] - x) * s - 0.5 * (X(P)[:, 1] - 520))), BARKDK, on=["foot" + t])
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.036)
    for t in ("armL", "armR", "legL", "legR"):
        C.share(ob, t, "body", 0.85)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb("#F8FBFC"), (len(u), 1)); q = np.hypot((u - 0.05) / 0.56, (v + 0.04) / 0.72); c[q < 1] = srgb("#4C9C98"); c[q < 0.55] = srgb("#2C6462"); return c
    L_.eyes(b, k, B, [(at(270, 364, 0.0), N * 0.99 + E * 0.05), (at(208, 362, 0.0), N * 0.88 - E * 0.47)], (0.0225, 0.0315), EYE, look, SNOW, rimwide=1.14, cut=(0.12, 0.5), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    snover(*args())
