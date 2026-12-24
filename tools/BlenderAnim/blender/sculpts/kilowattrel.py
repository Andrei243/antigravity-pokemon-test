# Kilowattrel (No. 941) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kilowattrel.py -- <the export's Kilowattrel.glb> <out.glb>
# From its two pictures: a frigate bird on the wind, a long low body hung between two scythes of wings. A gold sack of a
# throat full of charge, a red hooked bill, gold linings torn into black flight feathers, a tail like a pair of shears.
# In the picture's pixels (512) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad; blade = sibling("eternatus").blade; squash = sibling("hydreigon").squash
BLACK, BLACKLT, BLACKDK, BLUE, GOLD, GOLDLT, GOLDDK, RED, REDDK, WHITE, INK = "#2A3040", "#465064", "#1A1E2A", "#3E5272", "#EEC034", "#FADC6C", "#BC8E20", "#A03844", "#742530", "#F4F6F8", "#101218"
B = L_.Short(262, 492, 0.0019, 0.74); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def kilowattrel(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone)
    # the long body, the throat
    A("trunk", tube([at(172, 346, 0.0), at(206, 350, 0.0), at(250, 358, 0.0), at(292, 366, 0.0), at(326, 368, 0.0), at(352, 366, 0.0)], [24 * Q, 34 * Q, 42 * Q, 36 * Q, 20 * Q, 8 * Q], seg=30, per=9)); A("head", ell(at(146, 344, 0.0), (28 * Q, 26 * Q, 25 * Q), sub=5), "head"); A("nape", tube([at(148, 344, 0.0), at(178, 348, 0.0)], [24 * Q, 26 * Q], seg=24), "head"); A("sack", tube([at(168, 372, 0.006), at(198, 394, 0.008), at(228, 398, 0.006), at(252, 390, 0.0)], [26 * Q, 48 * Q, 52 * Q, 40 * Q], seg=34, per=9), c=GOLD)
    # the bill, hooked
    for n_, P, R, c in (("bill", [(132, 350), (114, 358), (98, 366), (88, 378), (90, 392)], (13, 11, 9, 7, 1), RED), ("billb", [(136, 362), (118, 370), (104, 376)], (9, 7, 4), REDDK)):
        b.add(n_, outward(squash(tube([at(*p, 0.0) for p in P], [r * Q for r in R], seg=20, per=9), [at(*p, 0.0) for p in P], 0.8)), c, "head", fuse=False, surface="shell")
    # the wings: black scythes lined with gold
    NEAR = [(214, 340), (228, 300), (234, 250), (230, 212), (218, 188), (262, 156), (320, 122), (372, 98), (430, 78), (472, 68), (511, 62), (478, 80), (436, 100), (463, 95), (430, 112), (396, 132), (418, 129), (390, 144), (362, 160), (386, 158), (356, 178), (334, 206), (314, 242), (300, 290), (290, 350), (252, 356)]
    NG = [(222, 190), (266, 159), (324, 125), (376, 101), (426, 81), (394, 100), (360, 122), (334, 148), (316, 172), (346, 164), (330, 192), (310, 232), (298, 282), (288, 346), (262, 346), (258, 296), (248, 246), (238, 212)]
    FAR = [(150, 362), (120, 352), (96, 336), (76, 314), (52, 338), (28, 366), (12, 402), (0, 444), (16, 424), (32, 408), (30, 420), (48, 402), (62, 392), (62, 402), (82, 384), (104, 378), (140, 380)]
    FG = [(76, 318), (54, 342), (32, 368), (16, 400), (36, 386), (52, 372), (46, 384), (70, 372), (98, 366), (124, 368), (118, 356), (96, 342)]
    yy = lambda v: np.asarray(v, float)
    near = lambda u, v: 0.034 + 0.085 * smoothstep(340, 70, yy(v)); far = lambda u, v: -0.03 - 0.075 * smoothstep(140, 10, np.asarray(u, float))
    pad(b, B, "wingnear", NEAR, near, BLACK, "wingR", thick=0.02, fields=[(NG, GOLD)], step=5.0); pad(b, B, "wingfar", FAR, far, BLACK, "wingL", thick=0.018, fields=[(FG, GOLD)], step=4.0)
    for n_, L, R, bn, f in (("edge", [(222, 334), (236, 286), (238, 236), (224, 194)], (15, 11, 9, 5), "wingR", near), ("edgef", [(140, 362), (116, 350), (96, 334), (80, 318)], (11, 8, 6, 3), "wingL", far)):
        P = [at(x, y, float(f(x, y))) for x, y in L]; b.add(n_, outward(tube(P, [r * Q for r in R], seg=16, per=9)), BLACK, bn, fuse=False, surface="fur")
    # the shears of a tail, the feet tucked up
    for i, (p, q, w, d) in enumerate((((322, 360), (503, 327), 10, 0.014), ((326, 366), (424, 370), 9, 0.02), ((322, 362), (490, 336), 9, -0.018), ((326, 368), (420, 374), 8, -0.022))):
        blade(b, f"tail{i}", at(*p, d), at(*q, d * 2.2), w * Q, w * 0.7 * Q, UP, "tail", BLACK if i % 2 == 0 else BLACKLT, mid=0.3)
    for t, d in (("L", -0.026), ("R", 0.03)):
        b.add("shank" + t, outward(tube([at(318, 372, d * 0.8), at(334, 380, d), at(346, 382, d)], [7 * Q, 7 * Q, 8 * Q], seg=14, per=7)), RED, "leg" + t, fuse=False, surface="shell")
        for i, (x, y) in enumerate(((364, 372), (366, 386), (350, 398))):
            b.add(f"toe{t}{i}", outward(tube([at(344, 382, d), at((344 + x) / 2 + 2, (382 + y) / 2 - 2, d), at(x, y, d)], [7.5 * Q, 7 * Q, 1.5 * Q], seg=14, per=7)), RED if i % 2 else REDDK, "leg" + t, fuse=False, surface="shell")
    # painted: the torn edge of the breast, the blue rump, the gold about the eye
    X = lambda P: B.back(P)[0]
    def edge(P):
        x, y = X(P)[:, 0], X(P)[:, 1]; b0 = np.interp(x, [120, 152, 176, 206, 240, 276, 300], [358, 356, 364, 374, 386, 396, 410]); t = ((x - 150) / 21) % 1.0; return y - (b0 + 13 * (t - 0.5))
    b.paint(lambda P: smoothstep(-1.2, 1.2, edge(P)) * (X(P)[:, 0] < 296) * (X(P)[:, 0] > 134), GOLD, on=["sack", "trunk", "nape", "head"]); b.paint(lambda P: smoothstep(1.2, -1.2, edge(P)) * (X(P)[:, 0] > 150) * (X(P)[:, 0] < 300) * (X(P)[:, 1] > 340), BLACK); b.paint(lambda P: smoothstep(256, 262, X(P)[:, 0] - 0.35 * (X(P)[:, 1] - 360)), BLUE, on=["trunk"]); b.paint(lambda P: 0.55 * smoothstep(404, 446, X(P)[:, 1]), GOLDDK, on=["sack"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 196) / 16) ** 2 - ((X(P)[:, 1] - 392) / 10) ** 2), GOLDLT, on=["sack"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 324) / 7) ** 2), BLACKLT, on=["trunk", "head", "nape"])
    b.paint(lambda P: smoothstep(1.1, 0.9, np.hypot((X(P)[:, 0] - 147) / 10, (X(P)[:, 1] - 331) / 4)) * (np.abs(P @ N) > 0.006), GOLD, on=["head"])
    ob = b.build(voxel=0.0056, smooth=4, band=0.004, wband=0.03); C.share(ob, "head", "body", 0.8)
    a = np.linspace(0, 2 * math.pi, 17)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb("#8AC4EC"), (len(u), 1)); q = np.hypot(u, v); c[q < 0.74] = srgb(WHITE); c[np.hypot(u + 0.12, v) < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(144, 343, 0.0), N * s * 0.94 - E * 0.3) for s in (1, -1)], (0.0138, 0.0138), EYE, look, BLACKLT, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    kilowattrel(*args())
