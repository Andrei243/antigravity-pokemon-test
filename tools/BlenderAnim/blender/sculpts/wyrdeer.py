# Wyrdeer (No. 899) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/wyrdeer.py -- <the export's Wyrdeer.glb> <out.glb>
# From its two pictures: an old stag with a snowstorm of a beard. A grey coat over four white stockings, a long teardrop of white from cheek to
# knee ending in a curl, stern white brows over a red nose, and gold antlers bent like tuning forks with a black orb caught in
# each. In the picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREY, GREYLT, GREYDK, WHITE, WHITEDK, GOLD, GOLDLT, GOLDDK, ORB, NOSE, NOSEDK, HOOF, INK = "#BEBCC0", "#DCDAE0", "#848088", "#F8F8FA", "#C8C8D4", "#F0CC6A", "#FCE8A8", "#B88C2C", "#46384C", "#9C5048", "#64302C", "#48464E", "#17131A"
B = L_.Short(290, 548, 0.00176, 0.86); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


def wyrdeer(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    def limb(t, L, R, bone, col): A("limb" + t, T(L, R, 28), bone, col)
    def tuft(n, x, y, u, v, d, r, bone, col, e=0.0): J(n, T([(x, y, d), ((x + u) / 2 + 2, (y + v) / 2, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 13), bone, col, "fur")
    A("body", T([(258, 340, 0.04), (212, 338, -0.06), (166, 340, -0.16)], [60, 57, 58], 42)); A("neck", T([(262, 330, 0.06), (288, 262, 0.10), (292, 232, 0.11)], [58, 48, 44], 36), "head"); A("head", ell(at(292, 226, 0.13), (42 * Q, 42 * Q, 42 * Q), sub=5), "head"); A("muzzle", ell(at(288, 252, 0.16), (29 * Q, 36 * Q, 26 * Q), sub=4), "head"); J("nose", T([(289, 236, 0.222), (288, 252, 0.236), (286, 266, 0.232)], [7, 15, 12], 26), "head", NOSE, "skin")
    # beard, brows, ears
    J("beard", T([(296, 236, 0.075), (297, 262, 0.11), (298, 288, 0.127), (299, 314, 0.134), (302, 340, 0.134), (306, 366, 0.13), (310, 388, 0.127), (314, 404, 0.125)], [46, 60, 65, 66, 60, 44, 27, 12], 48), "head", WHITE, "fur"); J("curl", T([(312, 396, 0.13), (320, 416, 0.135), (328, 408, 0.135), (324, 396, 0.135)], [15, 11, 7, 1], 22), "head", WHITE, "fur"); [J(f"cheek{w}", T([(292 + 30 * w, 222, 0.13), (292 + 42 * w, 250, 0.14), (292 + 40 * w, 284, 0.15)], [6, 22, 20], 24), "head", WHITE, "fur") for w in (-1, 1)]
    for w in (-1, 1): J(f"brow{w}", T([(290 + 6 * w, 224, 0.208), (290 + 20 * w, 210, 0.206), (290 + 34 * w, 204, 0.180)], [4.5, 7, 1], 18), "head", WHITE, "fur"); J(f"browt{w}", T([(290 + 20 * w, 212, 0.200), (290 + 30 * w, 212, 0.19), (290 + 40 * w, 214, 0.165)], [5, 5, 0.9], 16), "head", WHITE, "fur"); J(f"ear{w}", T([(292 + 34 * w, 208, 0.10), (292 + 58 * w, 212, 0.09), (292 + 88 * w, 208, 0.075)], [11, 14, 0.9], 22), "ear" + ("R" if w > 0 else "L"), GREY, "fur"); J(f"earin{w}", T([(292 + 46 * w, 214, 0.117), (292 + 60 * w, 215, 0.111), (292 + 76 * w, 212, 0.090)], [4, 7, 0.9], 16), "ear" + ("R" if w > 0 else "L"), GREYDK, "fur")
    # the gold antlers
    from sculptkit import tube as tb
    for w in (-1, 1):
        x_ = lambda o: 292 + o * w; bar = lambda n, L, R: J(n, T(L, R, 18), "head", GOLD, "shell"); bar(f"stem{w}", [(x_(18), 196, 0.11), (x_(28), 180, 0.11), (x_(32), 170, 0.11)], [8, 8.5, 9])
        bar(f"in{w}", [(x_(30), 176, 0.11), (x_(24), 146, 0.105), (x_(22), 116, 0.10)], [9, 8.6, 8.4]); bar(f"inb{w}", [(x_(22), 118, 0.10), (x_(48), 98, 0.09), (x_(76), 80, 0.08)], [8.4, 8, 7.6]); bar(f"inc{w}", [(x_(76), 82, 0.08), (x_(88), 50, 0.075), (x_(98), 22, 0.07)], [7.6, 7.2, 6.6]); bar(f"ind{w}", [(x_(74), 84, 0.08), (x_(70), 98, 0.082)], [7, 6]); bar(f"low{w}", [(x_(30), 176, 0.11), (x_(66), 174, 0.10), (x_(100), 168, 0.09)], [9, 8.6, 8.4]); bar(f"out{w}", [(x_(100), 170, 0.09), (x_(104), 140, 0.085), (x_(108), 112, 0.08)], [8.4, 8, 7.6]); bar(f"outb{w}", [(x_(106), 114, 0.08), (x_(130), 88, 0.075), (x_(156), 64, 0.07)], [7.6, 7.2, 6.6]); bar(f"outc{w}", [(x_(120), 102, 0.078), (x_(114), 86, 0.076)], [6.8, 5.8]); J(f"orb{w}", ell(at(x_(56), 154, 0.11), (15 * Q, 15 * Q, 15 * Q), sub=4), "head", ORB, "shell")
    # tail, legs
    A("tail", T([(150, 330, -0.18), (144, 306, -0.22)], [36, 43], 34), "tail", WHITE); J("tailt", T([(122, 296, -0.23), (108, 288, -0.235), (112, 268, -0.235)], [16, 10, 0.9], 20), "tail", WHITE, "fur")
    for t, L, hx, hy, d, bn, kn in (("L", [(240, 352, 0.09), (236, 400, 0.115), (238, 440, 0.12), (242, 512, 0.125)], 248, 530, 0.13, "legL", 440), ("R", [(292, 360, 0.02), (298, 404, 0.03), (300, 440, 0.03), (300, 500, 0.035)], 306, 518, 0.04, "legR", 440), ("hL", [(168, 350, -0.10), (146, 404, -0.09), (144, 446, -0.09), (148, 498, -0.09)], 150, 508, -0.085, "hindL", 0), ("hR", [(186, 358, -0.19), (196, 410, -0.21), (190, 450, -0.21), (190, 490, -0.21)], 196, 500, -0.205, "hindR", 0)):
        limb(t, L, [50, 26, 18, 14], bn, GREY); kn and A("knee" + t, ell(at(L[2][0], kn - 4, L[2][2] + 0.004), (22 * Q, 22 * Q, 20 * Q), sub=4), bn); J("hoof" + t, T([(hx - 3, hy - 16, d), (hx, hy - 2, d + 0.004), (hx + 2, hy + 9, d + 0.007)], [15, 18, 19], 24), bn, HOOF, "shell"); [J(f"fet{t}{i}", T([(L[3][0] - 10, L[3][1] - 34 + 14 * i, L[3][2] + e), (L[3][0] - 22, L[3][1] - 36 + 14 * i, L[3][2] + e), (L[3][0] - 28, L[3][1] - 50 + 14 * i, L[3][2] + e)], [9, 6, 0.9], 14), bn, WHITE, "fur") for i, e in enumerate((-0.006, 0.0, 0.006))]
    dep = lambda P: P @ N; [b.paint(lambda P, y=y: smoothstep(-1.2, 1.2, X(P)[:, 1] - y), WHITE, on=[n]) for n, y in (("limbL", 452), ("limbR", 450), ("limbhL", 440), ("limbhR", 446))]; b.paint(lambda P: 0.45 * smoothstep(362, 396, X(P)[:, 1]), WHITE, on=["body"]); [b.paint(lambda P, O=O: smoothstep(1.2, -1.2, U.apart(X(P), O)) * (dep(P) > -0.14), WHITE, on=["body", "limbhL"]) for O in ([(180, 350), (186, 330), (194, 318), (196, 332), (190, 352), (184, 358)], [(206, 336), (212, 320), (216, 322), (214, 338), (208, 346)])]
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-0.95, -0.35), (-0.2, 0.1), (0.6, 0.45), (0.95, 0.3), (0.6, -0.45), (-0.2, -0.75)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.12) / 0.45, (v + 0.12) / 0.55); c[q < 1] = srgb("#5C5A66"); c[q < 0.6] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(270, 226, 0.17), N * 0.93 - E * 0.36), (at(312, 226, 0.17), N * 0.93 + E * 0.36)], (0.021, 0.017), EYE, look, GREYLT, rimwide=1.1, cut=(0.15, 0.2), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    wyrdeer(*args())
