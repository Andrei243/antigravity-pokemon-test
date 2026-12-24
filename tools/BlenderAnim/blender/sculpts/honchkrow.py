# Honchkrow (No. 430) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/honchkrow.py -- <the export's Honchkrow.glb> <out.glb>
# From its two pictures: a crime boss of a crow. A broad brimmed hat that ends in torn feathers, a white beard spilling
# down a barrel of a breast, one wing flung wide to show its scarlet lining and the other folded over its belly like a
# coat; a red burst of a tail behind. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash; blade = sibling("eternatus").blade
NAVY, NAVYLT, NAVYDK, RED, REDDK, WHITE, SHADE, YELLOW, YELLOWDK, LEG, LEGLT, INK = "#2C4478", "#466498", "#1C2C52", "#C8303C", "#8A1E2C", "#F0F0F2", "#BCC0CE", "#F2D460", "#C49E30", "#55575F", "#7A7D86", "#15151C"
B = L_.Short(290, 548, 0.0019, 0.76); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour, shade, flat=0.5, surface="fur"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=18, per=9), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * (0.8 * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8))))[:, None]; b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def honchkrow(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=NAVY: b.add(n, s, c, bone); J = lambda n, s, bone, c, m="shell": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    # the barrel, the breeches, the head
    A("breast", tube([at(326, 312, 0.0), at(340, 356, 0.0), at(356, 398, 0.0), at(352, 428, 0.0)], [44 * Q, 76 * Q, 82 * Q, 58 * Q], seg=38, per=9)); A("rump", tube([at(384, 408, -0.02), at(428, 420, -0.03)], [58 * Q, 26 * Q], seg=26)); A("legL", tube([at(326, 440, 0.03), at(333, 474, 0.036)], [36 * Q, 19 * Q], seg=24), "legL"); A("legR", tube([at(376, 440, 0.0), at(379, 474, 0.0)], [36 * Q, 19 * Q], seg=24), "legR"); A("head", ell(at(324, 284, 0.01), (37 * Q, 37 * Q, 32 * Q), sub=5), "head")
    # the hat: a creased crown, a brim that sweeps up into torn feathers
    tilt = unit(*(UP + E * 0.05 - N * 0.10)); A("crown", tube([at(336, 254, 0.0), at(338, 232, 0.0), at(343, 214, 0.0)], [38 * Q, 35 * Q, 24 * Q], seg=28, per=8), "head", NAVYLT)
    b.add("brim", lathe(at(328, 258, 0.002), tilt, [(0, -0.012), (48 * Q, -0.013), (74 * Q, -0.003), (90 * Q, 0.013), (92 * Q, 0.018), (74 * Q, 0.006), (44 * Q, 0.0), (0, 0.004)], seg=48), NAVY, "head", fuse=False, surface="fur"); J("band", tube([np.array(at(337, 250, 0.0)) + (E * math.cos(a) + N * math.sin(a)) * 38.5 * Q for a in np.linspace(0, 2 * math.pi, 33)], [4 * Q] * 33, seg=10, per=1), "head", NAVYDK, "fur")
    for i, (L, R, d) in enumerate((([(372, 262), (416, 268), (450, 262), (474, 240)], [22, 20, 12, 1], 0.03), ([(370, 268), (412, 282), (446, 280), (462, 264)], [20, 18, 10, 1], 0.05), ([(374, 264), (420, 272), (448, 270), (468, 252)], [20, 18, 11, 1], -0.02), ([(368, 268), (406, 284), (430, 290)], [18, 15, 1], 0.0))):
        lock(b, f"plume{i}", L, R, d, "head", NAVY, NAVYDK, 0.4)
    # the bill, the beard
    J("bill", tube([at(306, 282, 0.03), at(282, 284, 0.036), at(262, 290, 0.036), at(248, 298, 0.034)], [17 * Q, 15 * Q, 10 * Q, 1 * Q], seg=22, per=9), "head", YELLOW); J("billb", tube([at(304, 294, 0.028), at(282, 298, 0.032), at(264, 300, 0.032)], [12 * Q, 9 * Q, 2 * Q], seg=18, per=8), "head", YELLOWDK)
    for i, (L, R, d) in enumerate((([(306, 316), (276, 342), (256, 386), (234, 426)], [15, 36, 27, 1], (0.044, 0.07, 0.072, 0.06)), ([(322, 320), (308, 354), (290, 396), (276, 430)], [15, 34, 24, 1], (0.05, 0.088, 0.098, 0.09)), ([(338, 318), (346, 350), (336, 388)], [15, 32, 1], (0.05, 0.092, 0.106)), ([(348, 312), (366, 342), (366, 376)], [16, 28, 1], (0.05, 0.1, 0.116)), ([(294, 314), (262, 336), (240, 376)], [15, 28, 1], (0.02, 0.02, 0.014)), ([(326, 312), (324, 336), (312, 376)], [22, 32, 1], (-0.044, -0.085, -0.1)), ([(348, 308), (364, 334), (370, 364)], [20, 28, 1], (-0.036, -0.08, -0.1)), ([(306, 312), (284, 336), (268, 370)], [20, 28, 1], (-0.03, -0.056, -0.066)))):
        lock(b, f"beard{i}", L, R, d, "head", WHITE, SHADE, 0.62)
    # the wing flung out: long blue fingers behind, scarlet before
    for i, (t, w) in enumerate((((52, 226), 19), ((36, 276), 20), ((50, 332), 20), ((84, 366), 19), ((124, 394), 18), ((166, 408), 17), ((206, 408), 16))):
        r = np.array((280, 330 + 5 * i)); t = np.array(t, float); m = r + (t - r) * 0.45 + np.array((0, -16 + 4 * i)); lock(b, f"far{i}", [tuple(r), tuple(m), tuple(r + (t - r) * 0.8 + (0, -8 + 2 * i)), tuple(t)], [16, w * 1.25, w, 3], (-0.02, -0.06 + 0.003 * i, -0.09 + 0.004 * i, -0.105 + 0.004 * i), "wingL", NAVYLT if i % 2 else NAVY, NAVYDK, 0.34)
    for i, (t, w) in enumerate((((126, 246), 15), ((112, 286), 16), ((120, 324), 16), ((144, 352), 15), ((184, 376), 14))):
        r = np.array((278, 332 + 6 * i)); t = np.array(t, float); m = r + (t - r) * 0.5 + np.array((0, -8 + 3 * i)); lock(b, f"farred{i}", [tuple(r), tuple(m), tuple(t)], [15, w * 1.2, 1], (0.0, -0.036 + 0.003 * i, -0.062 + 0.003 * i), "wingL", RED, REDDK, 0.34)
    # the wing folded over it like a coat, its tips showing by the tail
    A("coat", tube([at(372, 320, 0.05), at(390, 366, 0.092), at(408, 412, 0.088), at(440, 440, 0.06)], [38 * Q, 56 * Q, 50 * Q, 26 * Q], seg=30, per=9), "wingR")
    for i, (r, t, w) in enumerate((((398, 436), (478, 356), 11), ((408, 440), (492, 376), 12), ((412, 446), (502, 402), 12), ((412, 452), (506, 426), 13), ((404, 456), (490, 450), 13))):
        r, t = np.array(r, float), np.array(t, float); lock(b, f"tip{i}", [tuple(r), tuple(r + (t - r) * 0.5 + (4, 8)), tuple(t)], [13, w * 1.15, 2], (0.07 - 0.006 * i, 0.064 - 0.004 * i, 0.044), "wingR", NAVYLT if i % 2 else NAVY, NAVYDK, 0.45)
    # the red burst of its tail
    c = np.array(at(462, 396, -0.03))
    for i in range(20):
        z = 1 - 2 * (i + 0.5) / 20; a = i * 2.39996; s = math.sqrt(1 - z * z); w = unit(*(E * (0.35 + s * math.cos(a)) + N * s * math.sin(a) + UP * (z + 0.05))); blade(b, f"burst{i}", c + w * 4 * Q, c + w * 46 * Q, 11 * Q, 8 * Q, np.cross(w, N + UP * 0.1), "tail", RED if i % 3 else REDDK, mid=0.5)
    # the shanks and talons
    for t, x, y, d, TO in (("L", 333, 490, 0.038, [((296, 510), (262, 526), 0.06), ((312, 518), (284, 540), 0.09), ((328, 522), (318, 544), 0.1), ((350, 506), (362, 510), 0.0)]), ("R", 379, 492, 0.0, [((352, 518), (334, 540), 0.034), ((374, 526), (366, 547), 0.056), ((392, 524), (396, 546), 0.05), ((396, 508), (408, 512), -0.03)])):
        J("shank" + t, tube([at(x, y - 18, d), at(x, y + 6, d), at(x - 2, y + 18, d + 0.004)], [11 * Q, 9.5 * Q, 11 * Q], seg=16, per=7), "leg" + t, LEG)
        for i, (m, e, dd) in enumerate(TO):
            J(f"toe{t}{i}", tube([at(x - 2, y + 16, d), at(*m, (d + dd) / 2 + 0.008), at(*e, dd)], [10 * Q, 8.5 * Q, 7 * Q], seg=14, per=8), "leg" + t, LEGLT if i % 2 else LEG); v = np.array(e, float) - np.array(m); v = v / np.linalg.norm(v); blade(b, f"claw{t}{i}", at(*(np.array(e) - v * 5), dd), at(*(np.array(e) + v * 14 + (0, 2)), dd + 0.004), 6 * Q, 5.5 * Q, E, "leg" + t, WHITE, mid=0.3)
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.5 * smoothstep(0.0, -0.1, P @ N), NAVYDK, on=["breast", "rump", "head", "crown"]); b.paint(lambda P: 0.4 * np.exp(-((X(P)[:, 0] - 384) / 20) ** 2 - ((X(P)[:, 1] - 342) / 24) ** 2) * (P @ N > 0.05), NAVYLT, on=["coat"]); b.paint(lambda P: smoothstep(1.08, 0.94, np.hypot((X(P)[:, 0] - 322) / 21, (X(P)[:, 1] - 286) / 16)) * (np.abs(P @ N - 0.01) > 0.012), WHITE, on=["head"])
    b.paint(lambda P: smoothstep(304, 309, X(P)[:, 1]) * smoothstep(1.5, -1.5, X(P)[:, 1] - (334 + 46 * smoothstep(0.0, 0.1, P @ N) - 0.0035 * (X(P)[:, 0] - 316) ** 2 * (P @ N > 0) + 5 * np.sin(X(P)[:, 0] / 5.0))) * (X(P)[:, 0] < 400), WHITE, on=["breast", "head"])
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.036); C.share(ob, "head", "body", 0.75); C.share(ob, "legL", "body", 0.85); C.share(ob, "legR", "body", 0.85)
    EYE = [(-1.0, 0.0), (0.0, 0.3), (1.0, 0.5), (0.9, -0.2), (0.2, -0.8), (-0.6, -0.6)]
    def look(u, v):
        c = np.tile(srgb("#FAF6F4"), (len(u), 1)); q = np.hypot((u + 0.05) / 0.46, (v + 0.08) / 0.62); c[q < 1] = srgb(RED); c[q < 0.5] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(322, 286, 0.01), N * s * 0.95 - E * 0.3) for s in (1, -1)], (0.03, 0.026), EYE, look, "#8E94A8", rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    honchkrow(*args())
