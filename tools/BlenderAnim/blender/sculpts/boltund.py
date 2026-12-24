# Boltund (No. 836) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/boltund.py -- <the export's Boltund.glb> <out.glb>
# From its two pictures: a dog in the middle of the best run of its life. Stretched out flat with its tongue going, a white face in a yellow
# mane, green coat over long springing legs, bolts of yellow at the rump and a tail like a whip crack. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, YEL, YELLT, YELDK, WHITE, WHITEDK, MOUTH, TONGUE, IRIS, INK = "#56705E", "#84A08C", "#364A3E", "#ECC63E", "#FAE490", "#B08E1E", "#F8F8F6", "#C6C8D0", "#A83A46", "#EE8A94", "#A8DC5A", "#17131A"
B = L_.Short(250, 492, 0.00196, 0.76); Q = B.q; SL = lambda x: -0.61 * B.k * (x - B.X0) * B.q; at = lambda x, y, d: B.at(x, y, d + SL(x)); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def boltund(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(150, 200, 0.0), (180, 236, 0.0), (220, 262, 0.0)], [50, 62, 58], 40)); A("loin", T([(210, 256, 0.0), (270, 238, 0.0), (330, 226, 0.0)], [58, 44, 50], 38)); A("neck", T([(148, 206, 0.0), (112, 176, 0.0), (90, 150, 0.0)], [50, 44, 44], 34), "head", YEL); A("head", ell(at(80, 144, 0.0), (47 * Q, 41 * Q, 44 * Q), sub=5), "head", YEL); A("snout", T([(64, 162, 0.0), (36, 174, 0.0), (14, 176, 0.0)], [31, 21, 14], 28), "head", WHITE); J("nose", ell(at(6, 172, 0.0), (9 * Q, 10 * Q, 8 * Q), sub=3), "head", GREENDK, "skin"); A("jaw", T([(76, 194, 0.0), (48, 210, 0.0)], [23, 10], 24), "head", WHITE); J("tongue", T([(66, 196, 0.0), (40, 208, 0.0), (18, 216, 0.0), (14, 222, 0.0)], [15, 14, 12, 6], 22), "head", TONGUE, "skin")
    for s, (u, v) in ((1, (194, 104)), (-1, (160, 92))): J(f"ear{s}", T([(106 + 6 * s, 116, 0.046 * s), (136 + 8 * s, 112, 0.074 * s), (u, v, 0.082 * s)], [23, 20, 1.2], 24), "head", YEL, "fur"); J(f"earin{s}", T([(118 + 8 * s, 126, 0.066 * s), (136 + 8 * s, 126, 0.090 * s), (u - 22, v + 16, 0.088 * s)], [7, 12, 1], 18), "head", GREENDK, "fur")
    for i, (x, y, u, v, z) in enumerate(((136, 150, 160, 142, 0.02), (144, 164, 172, 160, 0.03), (148, 176, 176, 180, 0.03), (136, 150, 162, 146, -0.03), (148, 170, 176, 170, -0.035), (128, 140, 148, 126, 0.0))): J(f"mane{i}", T([(x, y, z), ((x + u) / 2, (y + v) / 2 - 1, z * 1.3), (u, v, z * 1.3)], [18, 11, 0.9], 18), "head", YEL, "fur")
    # legs in full stretch
    A("legR", T([(150, 240, -0.05), (120, 290, -0.07), (128, 330, -0.075), (108, 388, -0.075)], [44, 29, 19, 17], 28), "legR"); A("footR", T([(108, 388, -0.075), (90, 422, -0.075), (52, 426, -0.075), (32, 420, -0.075)], [18, 20, 24, 17], 24), "legR", WHITE); A("legL", T([(196, 250, 0.065), (236, 300, 0.09), (256, 314, 0.095), (226, 316, 0.105), (190, 320, 0.11)], [54, 34, 23, 21, 18], 30), "legL"); A("footL", T([(200, 318, 0.108), (164, 334, 0.115), (156, 364, 0.115), (160, 378, 0.115)], [19, 21, 23, 16], 24), "legL", WHITE)
    A("hindL", T([(330, 238, 0.065), (366, 282, 0.085), (398, 312, 0.085), (440, 356, 0.08)], [58, 45, 24, 15], 32), "hindL"); A("hfootL", T([(430, 344, 0.08), (456, 376, 0.08), (470, 392, 0.08)], [16, 22, 19], 24), "hindL", YEL); A("hindR", T([(306, 246, -0.06), (306, 288, -0.08), (346, 300, -0.085), (366, 326, -0.085)], [50, 40, 22, 15], 30), "hindR"); A("hfootR", T([(358, 316, -0.085), (376, 346, -0.085), (380, 362, -0.085)], [16, 20, 16], 24), "hindR", YEL)
    # bolts at the rump, the whip of a tail
    for i, (x, y, u, v, z, c) in enumerate(((286, 208, 348, 158, 0.02, YEL), (276, 212, 334, 172, 0.04, YEL), (300, 206, 356, 172, 0.045, YEL), (336, 206, 388, 156, 0.012, GREEN), (346, 214, 396, 176, 0.035, GREEN), (346, 222, 390, 196, 0.045, GREEN), (290, 208, 350, 164, -0.03, YEL), (340, 210, 392, 164, -0.03, GREEN))): J(f"bolt{i}", T([(x, y, z), ((x + u) / 2 + 2, (y + v) / 2 + 3, z * 1.2), (u, v, z * 1.2)], [19, 13, 0.9], 20), "body", c, "fur")
    J("tail", T([(356, 208, 0.0), (400, 198, 0.0), (446, 214, 0.0), (490, 206, 0.0), (520, 184, 0.0)], [13, 14, 13, 9, 0.9], 22), "tail", YEL, "fur"); J("tailb", T([(400, 198, 0.008), (440, 208, 0.012), (468, 200, 0.012), (478, 184, 0.012)], [8, 9, 7, 0.9], 18), "tail", YEL, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    P2 = lambda O: (lambda P: smoothstep(1.2, -1.2, U.apart(X(P), O))); b.paint(P2([(112, 130), (190, 150), (196, 208), (230, 214), (290, 196), (300, 212), (230, 236), (188, 236), (176, 268), (188, 300), (150, 310), (110, 250)]), YEL, on=["chest", "loin", "legR"]); b.paint(P2([(104, 190), (140, 196), (156, 230), (160, 272), (146, 290), (120, 262), (112, 226)]), WHITE, on=["chest", "neck", "legR"]); b.paint(P2([(50, 130), (62, 110), (92, 108), (100, 124), (88, 140), (112, 170), (122, 206), (90, 214), (60, 190), (30, 190)]), WHITE, on=["head", "neck", "jaw"])
    b.paint(P2([(52, 194), (64, 188), (96, 178), (92, 194), (72, 206), (56, 206)]), MOUTH, on=["head", "neck", "jaw", "snout"]); [b.paint(lambda P, x=x, y=y, nx=nx, ny=ny: smoothstep(1.2, -1.2, np.abs((X(P)[:, 0] - x) * nx + (X(P)[:, 1] - y) * ny) - 13) * (X(P)[:, 1] > 298), YEL, on=[n]) for n, x, y, nx, ny in (("legR", 128, 330, -0.2, 0.98), ("legL", 222, 316, 0.98, -0.1))]; b.paint(lambda P: smoothstep(-1.2, 1.2, X(P)[:, 1] - 344 - 0.2 * (118 - X(P)[:, 0])), WHITE, on=["legR"]); b.paint(lambda P: 0.4 * smoothstep(250, 310, X(P)[:, 1]), GREENDK, on=["loin", "hind"])
    b.build(voxel=0.0068, smooth=4, band=0.003, wband=0.034)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        q = np.hypot(u + 0.05, v); c = np.tile(srgb(WHITE), (len(u), 1)); c[q < 0.84] = srgb(IRIS); c[q < 0.44] = srgb(INK); c[np.hypot(u + 0.22, v - 0.2) < 0.17] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(74, 150, 0.0), N * 0.93 - E * 0.36), (at(74, 150, 0.0), -N * 0.93 - E * 0.36)], (0.031, 0.036), EYE, look, WHITE, rimwide=1.0, cut=(0.25, 0.35), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    boltund(*args())
