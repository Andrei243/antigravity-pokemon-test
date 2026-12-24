# Quaxwell (No. 913) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/quaxwell.py -- <the export's Quaxwell.glb> <out.glb>
# From its two pictures: a duck in the middle of a dance class. A great swept helmet of blue hair with a pale brow like a
# visor, one wing thrown up beside it and one on its hip; a scalloped blue vest on a white body that is all hip, long
# legs crossed in yellow shoes. In the picture's pixels (512) on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g = L_.U, L_.C, L_.D, L_.g; squash = sibling("hydreigon").squash
BLUE, BLUELT, BLUEDK, TEAL, TEALDK, WHITE, SHADE, YELLOW, YELLOWDK, INK = "#2E7CD0", "#5CA2EA", "#1C5496", "#54C4D0", "#2F96A8", "#F0F2F6", "#C0C6D6", "#F4DC50", "#CCA62E", "#161B2A"
B = L_.Short(262, 508, 0.0016, 0.95); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def lock(b, name, L, R, d, bone, colour=BLUE, shade=BLUEDK, flat=0.6, surface="fur"):
    sibling("hydreigon").B = B; P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; V, F = outward(squash(tube(P, [r * Q for r in R], seg=20, per=9), P, flat)); S = np.array(C.spline(P, per=14)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); o = V - S[i]; o = o / np.maximum(1e-9, np.linalg.norm(o, axis=1))[:, None]; c = srgb(colour) + (srgb(shade) - srgb(colour)) * (0.7 * smoothstep(0.2, -0.9, o @ unit(*(N * 0.5 + UP * 0.8))))[:, None]; b.add(name, (V, F), None, bone, tint=c, fuse=False, surface=surface)


def quaxwell(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=WHITE: b.add(n, s, c, bone)
    # neck, breast, the hip
    A("trunk", tube([at(285, 176, 0.0), at(286, 206, 0.0), at(286, 238, 0.0), at(280, 268, 0.0), at(273, 294, 0.0), at(269, 318, 0.0), at(268, 338, 0.0)], [16 * Q, 23 * Q, 33 * Q, 42 * Q, 58 * Q, 66 * Q, 58 * Q], seg=34, per=9))
    # the legs, crossed
    A("legL", tube([at(256, 336, 0.02), at(262, 386, 0.034), at(266, 436, 0.044), at(268, 462, 0.046)], [40 * Q, 25 * Q, 23 * Q, 24 * Q], seg=24, per=9), "legL"); A("legR", tube([at(288, 336, -0.016), at(262, 380, -0.03), at(238, 412, -0.034), at(228, 432, -0.034)], [38 * Q, 22 * Q, 18 * Q, 18 * Q], seg=24, per=9), "legR")
    for t, bn, p, d, r, TO in (("L", "legL", (274, 472), 0.054, 31, ((244, 498, 0.08), (268, 502, 0.108), (300, 502, 0.112), (330, 492, 0.09))), ("R", "legR", (224, 430), -0.024, 24, ((206, 416, 0.0), (208, 440, 0.012), (214, 456, 0.014), (236, 454, 0.0)))):
        A("shoe" + t, ell(at(*p, d), (r * 1.05 * Q, r * 1.05 * Q, r * 0.72 * Q), sub=5), bn, YELLOW)
        for i, (x, y, e) in enumerate(TO):
            A(f"toe{t}{i}", tube([at(*p, d), at((p[0] + x) / 2, (p[1] + y) / 2 + 2, (d + e) / 2 + 0.006), at(x, y, e)], [r * 0.6 * Q, r * 0.46 * Q, r * 0.36 * Q], seg=16, per=7), bn, YELLOW)
        c = np.array(at(p[0] - (6 if t == "L" else -4), p[1] - 15, d - 0.006)); b.add("cuff" + t, outward(tube([c + (E * math.cos(a) + N * math.sin(a)) * r * 0.98 * Q for a in np.linspace(0, 2 * math.pi, 29)], [5.5 * Q] * 29, seg=12, per=1)), YELLOW, bn, fuse=False, surface="cloth")
        lock(b, "strap" + t, [(p[0] - r * 0.6, p[1] - 4), (p[0], p[1] - 2), (p[0] + r * 0.7, p[1] - 6)], [3, 8, 3], (d + r * 0.86 * Q, d + r * 1.02 * Q, d + r * 0.8 * Q), bn, BLUE, BLUEDK, 0.6)
    # the wing thrown up, the wing on its hip
    A("armL", tube([at(268, 224, 0.0), at(228, 214, 0.014), at(196, 196, 0.02), at(172, 164, 0.024), at(162, 136, 0.026)], [17 * Q, 18 * Q, 20 * Q, 20 * Q, 17 * Q], seg=22, per=9), "wingL"); A("armR", tube([at(308, 228, 0.0), at(340, 238, 0.0), at(354, 262, 0.004), at(348, 294, 0.01)], [16 * Q, 16 * Q, 15 * Q, 12 * Q], seg=20, per=9), "wingR")
    for i, (L, R, d) in enumerate((([(156, 140), (142, 92), (130, 46)], [20, 26, 15], 0.026), ([(154, 146), (128, 116), (116, 74)], [18, 24, 14], 0.014), ([(152, 152), (124, 148), (118, 178)], [18, 24, 13], 0.02), ([(160, 134), (174, 108), (182, 82)], [15, 15, 11], 0.036), ([(156, 156), (144, 182), (152, 214)], [18, 24, 9], 0.03))):
        lock(b, f"handL{i}", L, R, d, "wingL", BLUE if i % 2 == 0 else "#2873C6", BLUEDK, 0.7)
    for i, (L, R, d) in enumerate((([(350, 290), (370, 276), (382, 262)], [12, 17, 11], 0.004), ([(350, 296), (374, 296), (394, 292)], [12, 17, 10], 0.012), ([(350, 302), (374, 314), (394, 316)], [12, 17, 10], 0.018), ([(348, 304), (358, 326), (374, 338)], [12, 16, 9], 0.024), ([(344, 300), (340, 322), (338, 336)], [11, 13, 7], 0.026))):
        lock(b, f"handR{i}", L, R, d, "wingR", BLUE if i % 2 == 0 else "#2873C6", BLUEDK, 0.7)
    # the tail, blue over a pale band
    A("rump", tube([at(248, 304, -0.05), at(216, 302, -0.07)], [40 * Q, 24 * Q], seg=22))
    for i, (L, R, d) in enumerate((([(220, 302), (196, 268), (184, 240)], [19, 26, 14], -0.074), ([(218, 304), (182, 294), (158, 292)], [19, 25, 14], -0.078), ([(224, 300), (226, 272), (232, 256)], [16, 18, 10], -0.07))):
        lock(b, f"tail{i}", L, R, d, "body", BLUE, BLUEDK, 0.7)
    b.add("tailband", outward(tube([at(238, 280, -0.05), at(214, 286, -0.044), at(206, 304, -0.044), at(212, 324, -0.05)], [3 * Q, 5 * Q, 5 * Q, 3 * Q], seg=12, per=8)), TEAL, "body", fuse=False, surface="fur")
    # the head: the face, the bill, the helmet of hair
    A("face", ell(at(282, 152, 0.022), (47 * Q, 40 * Q, 37 * Q), sub=5), "head"); A("hair", ell(at(272, 84, 0.0), (82 * Q, 78 * Q, 76 * Q), sub=5), "head", BLUE); A("hairb", tube([at(236, 96, -0.03), at(218, 134, -0.02), at(214, 166, -0.004)], [48 * Q, 34 * Q, 7 * Q], seg=24, per=9), "head", BLUE); A("hairc", tube([at(300, 100, -0.05), at(312, 134, -0.054), at(312, 160, -0.04)], [48 * Q, 34 * Q, 9 * Q], seg=24, per=9), "head", BLUE)
    b.add("bill", outward(tube([at(291, 156, 0.078), at(294, 168, 0.1), at(298, 178, 0.112), at(308, 188, 0.114)], [13 * Q, 17 * Q, 14 * Q, 2 * Q], seg=22, per=9)), YELLOW, "head", fuse=False, surface="shell"); b.add("billb", outward(tube([at(290, 176, 0.082), at(294, 184, 0.096), at(300, 190, 0.1)], [14 * Q, 11 * Q, 3 * Q], seg=18, per=8)), YELLOWDK, "head", fuse=False, surface="shell")
    for i, (L, R, d) in enumerate((([(288, 152), (264, 130), (240, 128), (214, 98)], [10, 14, 13, 1], (0.1, 0.108, 0.104, 0.092)), ([(280, 144), (256, 126), (236, 116), (222, 104)], [8, 12, 10, 1], (0.102, 0.116, 0.114, 0.104)), ([(290, 152), (308, 134), (328, 128), (352, 88)], [10, 14, 13, 1], (0.1, 0.1, 0.084, 0.05)), ([(296, 144), (316, 126), (336, 108)], [8, 11, 1], (0.104, 0.102, 0.08)))):
        lock(b, f"visor{i}", L, R, d, "head", TEAL, TEALDK, 0.7)
    # what is painted: the vest with its scallops, the partings of the hair
    X = lambda P: B.back(P)[0]
    def hem(P):
        x, y = X(P)[:, 0], X(P)[:, 1]; u = np.abs(((x - 288) / 27 + 0.5) % 1.0 - 0.5) * 2; return y - (280 - 0.0022 * (x - 286) ** 2 * (P @ N > 0) - 11 * u ** 2)
    neck = lambda P: smoothstep(1.5, -1.5, U.apart(X(P), [(268, 190), (304, 190), (308, 222), (296, 246), (284, 246), (270, 222)])) * (P @ N > 0)
    b.paint(lambda P: 0.45 * smoothstep(0.0, -0.08, P @ N), SHADE, on=["trunk", "leg", "arm", "face"])
    b.paint(lambda P: smoothstep(8.5, 7.0, hem(P)) * (X(P)[:, 1] > 198) * (1 - neck(P)), TEAL, on=["trunk"]); b.paint(lambda P: smoothstep(1, -1, hem(P)) * smoothstep(198, 204, X(P)[:, 1]) * (1 - neck(P)), BLUE, on=["trunk"])
    b.paint(lambda P: 0.55 * smoothstep(0.02, -0.11, P @ N), BLUEDK, on=["hair"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 236) / 20) ** 2 - ((X(P)[:, 1] - 42) / 12) ** 2) * (P @ N > 0), BLUELT, on=["hair"])
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.034)
    for t in ("wingR", "wingL", "legR", "legL"):
        C.share(ob, t, "body", 0.85)
    EYE = [(-1.0, 0.35), (-0.3, 0.5), (0.5, 0.3), (1.0, -0.1), (0.6, -0.7), (-0.2, -0.85), (-0.8, -0.5)]
    def look(u, v):
        c = np.tile(srgb("#F8FAFC"), (len(u), 1)); q = np.hypot((u - 0.05) / 0.52, (v + 0.05) / 0.7); c[q < 1] = srgb("#2C78CC"); c[q < 0.5] = srgb(INK); c[np.hypot((u + 0.1) / 0.13, (v - 0.2) / 0.17) < 1] = 1.0; return c
    L_.eyes(b, k, B, [(at(259, 160, 0.03), N * 0.96 - E * 0.26), (at(320, 158, 0.03), N * 0.92 + E * 0.4)], (0.0225, 0.0205), [(-x, y) for x, y in EYE][::-1], look, WHITE, rimwide=1.16, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    quaxwell(*args())
