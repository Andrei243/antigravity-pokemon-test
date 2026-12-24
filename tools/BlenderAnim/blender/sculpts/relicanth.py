# Relicanth (No. 369) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/relicanth.py -- <the export's Relicanth.glb> <out.glb>
# From its two pictures: a stone that remembers being a fish. A pale mask of a head with its eyes shut and a lip pushed
# out, brown flanks blotched like old bark with one red gem in them, fins like oars. The female's chin hangs the less.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
TAN, TANLT, TANDK, BROWN, BROWNLT, BROWNDK, RED, INK = "#C6AF92", "#E2D0B8", "#94805F", "#7C6E62", "#A09284", "#483E3A", "#E03C50", "#17131A"
B = L_.Short(280, 446, 0.0018, 0.8); Q = B.q; at = lambda x, y, d: B.at(x, y, d - 0.61 * B.k * (x - B.X0) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def relicanth(src, out, female=False):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(108, 288, 0.0), (168, 270, 0.0), (240, 262, 0.0), (310, 256, 0.0), (380, 256, 0.0), (446, 262, 0.0)], [66, 92, 90, 74, 58, 45], 48)); A("mask", ell(at(140, 272, 0.0), (86 * Q, 76 * Q, 94 * Q), sub=5), c=TAN); A("muzzle", T([(110, 296, 0.0), (72, 316, 0.0)], [58, 32], 30), c=TAN)
    c = 0.45 if female else 1.0; J("chin", hull([at(x, y, s * d) for x, y, d in ((88, 340, 0.05), (212, 292, 0.10), (196, 344, 0.09), (134, 344 + 66 * c, 0.05), (100, 344 + 50 * c, 0.04), (92, 344 + 20 * c, 0.045)) for s in (1, -1)], merge=3), "body", TAN, "shell")
    J("lip", T([(40, 312, 0.0), (52, 332, 0.0), (74, 344, 0.0), (104, 346, 0.0)], [7, 15, 19, 16], 26), "body", TANLT); J("lipR", T([(44, 314, 0.012), (72, 336, 0.045), (104, 330, 0.075)], [7, 11, 9], 18), "body", TANLT); J("lipL", T([(44, 314, -0.012), (72, 336, -0.045), (104, 330, -0.075)], [7, 11, 9], 18), "body", TANLT)
    sl = lambda u: -0.61 * B.k * (u - B.X0) * B.q
    pad(b, B, "tailfin", [(420, 224), (456, 212), (486, 180), (498, 200), (520, 232), (508, 268), (510, 300), (520, 344), (492, 382), (462, 324), (426, 302)], lambda u, v: sl(u), BROWN, "tail", thick=0.045, fields=[([(480, 222), (494, 218), (500, 262), (486, 278), (470, 262), (474, 240)], TAN)])
    def oar(n, O, z, bn, rib, col=BROWN, f=()):
        F = [([(rib[0][0], rib[0][1] - 1.6), (rib[1][0], rib[1][1] - 1.2 + s * 9), (rib[1][0], rib[1][1] + 1.2 + s * 9), (rib[0][0], rib[0][1] + 1.6)], BROWNDK) for s in (-1, 0, 1)]; pad(b, B, n, O, lambda u, v: sl(u) + (z(u, v) if callable(z) else z), col, bn, thick=0.03, fields=list(f) + F)
    pad(b, B, "crest", [(180, 192), (210, 164), (252, 134), (262, 164), (262, 200), (220, 204)], lambda u, v: sl(u), TAN, "body", thick=0.05); oar("dorsal", [(330, 204), (374, 168), (430, 126), (474, 112), (480, 128), (466, 148), (416, 184), (362, 212)], 0.0, "body", [(350, 204), (470, 124)], f=[([(400, 160), (436, 130), (476, 112), (486, 126), (460, 152), (430, 168), (420, 154), (404, 176)], TAN)]); oar("anal", [(330, 336), (372, 346), (430, 366), (484, 394), (498, 424), (478, 430), (424, 414), (366, 388), (330, 364)], 0.0, "body", [(350, 350), (488, 416)])
    for s, bn in ((1, "finR"), (-1, "finL")):
        oar("pec" + bn, [(166, 356), (204, 366), (230, 398), (244, 432), (222, 444), (190, 440), (168, 414), (158, 380)], lambda u, v, s=s: s * (0.10 + 0.0009 * (v - 356)), bn, [(180, 370), (218, 432)]); oar("pelv" + bn, [(268, 342), (306, 356), (336, 392), (350, 426), (326, 440), (294, 420), (266, 384), (256, 360)], lambda u, v, s=s: s * (0.055 + 0.0008 * (v - 342)), bn, [(276, 356), (328, 426)])
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N + 0.61 * B.k * (B.back(P)[0][:, 0] - B.X0) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    BO = ["body", "mask", "muzzle"]; edge = lambda P: 188 + 26 * smoothstep(210, 290, X(P)[:, 1]) - 20 * smoothstep(296, 360, X(P)[:, 1]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] - edge(P)), TAN, on=BO); b.paint(lambda P: smoothstep(-1.4, 1.4, X(P)[:, 0] - edge(P)), BROWN, on=BO)
    blob = lambda x, y, r, q: [(x + r * (1 + 0.24 * math.cos(5 * a + q)) * math.cos(a), y + r * 0.86 * (1 + 0.24 * math.cos(5 * a + q)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 31)[:-1]]
    for i, (x, y, r, q) in enumerate(((300, 212, 26, 0.3), (268, 196, 18, 2.0), (330, 206, 16, 1.1), (396, 232, 32, 0.8), (372, 276, 24, 2.4), (420, 262, 17, 0.2), (314, 306, 38, 1.7), (284, 280, 20, 0.6), (350, 318, 20, 2.9), (296, 340, 18, 1.2))):
        b.paint(lambda P, O=blob(x, y, r, q): smoothstep(1.4, -1.4, U.apart(X(P), O)), TAN, on=["body"])
    b.paint(lambda P: 0.4 * smoothstep(320, 360, X(P)[:, 1]), BROWNDK, on=["body"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 128) / 34) ** 2 - ((X(P)[:, 1] - 204) / 14) ** 2), TANLT, on=["mask"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        h = np.array(tree.ray_cast(Vector(np.array(at(247, 256, 0.0)) + N * 0.4 * s), Vector(-N * s))[0]); t = unit(*(E + N * 0.1)); J(f"gem{s}", hull([h + (E * math.cos(a) + UP * math.sin(a)) * 13 * Q + N * s * e for a in np.linspace(0, 2 * math.pi, 7)[:-1] for e in (-0.006, 0.007)] + [h + N * s * 0.011], merge=1), "body", RED, "shell")
        for L in ([(98, 218), (108, 232), (112, 244)], [(66, 306), (74, 300), (80, 292)]):
            P = [np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.4 * s), Vector(-N * s))[0]) + N * s * 0.0005 for x, y in L]; J(f"line{s}{L[0][0]}", tube(P, [0.0026, 0.003, 0.0014], seg=8, per=5), "body", INK)
    b.build(voxel=0.0066, smooth=4, band=0.0035, wband=0.034)
    SL_ = [(-1.0, 0.0), (0.0, 0.6), (1.0, 0.9), (1.05, -0.2), (0.0, -0.6), (-0.6, -0.4)]
    def look(u, v):
        return np.tile(srgb(INK), (len(u), 1))
    L_.eyes(b, k, B, [(at(130, 272, 0.0), N * 0.96 - E * 0.2 + UP * 0.05), (at(130, 272, 0.0), -N * 0.96 - E * 0.2 + UP * 0.05)], (0.044, 0.0048), SL_, look, TAN, rimwide=1.0, cut=(0.3, 0.3), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    relicanth(*args())
