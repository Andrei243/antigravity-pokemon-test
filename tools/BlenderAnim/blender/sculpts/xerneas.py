# Xerneas (No. 716) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/xerneas.py -- <the export's Xerneas.glb> <out.glb>
# From its two pictures, at rest as the 3D one shows it: a tall stag, slender as a drawing. A long blue neck over a collar
# that turns up in two horns, a fine blue head, and antlers that sweep out in seven long pale branches; a narrow dark
# body on four thin legs edged in light, one of them lifted; a plume of a tail. The pictures face right and are mirrored (M).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, painted = L_.U, L_.C, L_.D, L_.g, L_.painted; squash = sibling("hydreigon").squash
BLUE, BLUELT, BLUEDK, DARK, DARKLT, BLACK, PALE, PALELT, INK = "#3558B8", "#5B80DC", "#223A80", "#3E424E", "#5C616E", "#282B34", "#BFE2F2", "#E6F6FC", "#141722"
B = U.Board(290, 545, 0.0014, 0.0); Q = B.q; M = lambda X: 560 - X; at = lambda X, Y, d=0.0: B.at(M(X), Y, d)


def horn(k, name, L, R, d, colour=PALE, bone="head", seg=14):
    P = [at(x, y, e) for (x, y), e in zip(L, d)]; V, F = outward(tube(P, [r * Q for r in R], seg=seg, per=8)); S = np.array(C.spline(P, per=20)); i = np.argmin(((np.array(V)[:, None] - S[None]) ** 2).sum(2), 1) / (len(S) - 1); c = srgb(colour) + (srgb(PALELT) - srgb(colour)) * smoothstep(0.35, 0.95, i)[:, None]; k.bird.add(name, (V, F), None, bone, tint=c, fuse=False, surface="shell")


LIGHTS = ("#F05050", "#F6A03C", "#FAD850", "#6CC86C", "#58A0F0", "#B46CDC", "#F07AB0")


def xerneas(src, out, active=False):
    """active: the Active Mode, its pale parts turned to cream-gold and every tine's end lit in a colour of its own."""
    PALE_ = "#F6E8A8" if active else PALE
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=DARK: b.add(n, s, c, bone)
    A("trunk", tube([at(210, 322, -0.01), at(262, 326, 0.0), at(312, 314, 0.0)], [34 * Q, 32 * Q, 37 * Q], seg=30, per=8)); A("neck", tube([at(318, 308, 0.0), at(318, 264, 0.0), at(310, 222, 0.0), at(302, 190, 0.0)], [37 * Q, 24 * Q, 18.5 * Q, 19 * Q], seg=26, per=8), c=BLUE)
    # the legs: long thighs, thin shins, small pointed hooves; the far fore leg lifted
    LG = (("legR", [(300, 330), (298, 372), (304, 408), (318, 474), (330, 528)], [27, 17, 11.5, 9.5, 9], [0.03, 0.045, 0.05, 0.055, 0.06]), ("legL", [(330, 326), (366, 336), (394, 344), (380, 392), (352, 436)], [23, 14, 11, 8.5, 7.5], [-0.03, -0.035, -0.035, -0.03, -0.025]), ("hindR", [(214, 326), (206, 372), (192, 412), (190, 462), (188, 500)], [35, 21, 11, 9, 8.5], [0.025, 0.04, 0.045, 0.045, 0.045]), ("hindL", [(232, 326), (240, 376), (246, 418), (260, 456), (271, 486)], [30, 18, 11, 8.5, 8], [-0.03, -0.045, -0.05, -0.05, -0.05]))
    for n, L, R, d in LG:
        P = [np.array(at(x, y, e)) for (x, y), e in zip(L, d)]; A(n, tube(P, [r * Q for r in R], seg=22, per=8), n); v = unit(*(P[-1] - P[-2])); e = P[-1]
        k.add("hoof" + n, outward(tube([e - v * 0.012, e + v * 0.004, e + v * 0.017, e + v * 0.026], [R[-1] * 1.05 * Q, R[-1] * 1.4 * Q, R[-1] * 1.05 * Q, 2.0 * Q], seg=16, per=5)), BLACK, n, fuse=False, surface="shell")
    # the head: a fine wedge, a pale brow line, two ears laid back under the antlers
    A("skull", ell(at(296, 184, 0.006), (27 * Q, 21 * Q, 20 * Q), rot=(0, 0, 0), sub=5), "head", BLUE); A("muzzle", tube([at(304, 188, 0.008), at(326, 192, 0.012), at(341, 196, 0.014)], [17 * Q, 10 * Q, 5 * Q], seg=20, per=8), "head", BLUE)
    for i, d in enumerate((0.03, -0.022)):
        A(f"ear{i}", tube([at(284, 178, d), at(262, 170, d * 1.3), at(242, 158, d * 1.5)], [11 * Q, 9 * Q, 1.2 * Q], seg=16, per=6), "head", BLUE)
    # the antlers
    S1, S2 = 0.03, -0.022
    HO = (([(290, 172), (246, 156), (204, 132), (150, 94), (80, 34)], [10, 11, 10, 8.5, 1], [S1, 0.05, 0.065, 0.075, 0.08]), ([(226, 146), (178, 136), (136, 112), (96, 40)], [9, 8.5, 8, 1], [0.055, 0.075, 0.085, 0.085]), ([(214, 138), (190, 104), (182, 82), (168, 52)], [9, 8, 7, 1], [0.06, 0.055, 0.05, 0.045]),
          ([(300, 168), (288, 132), (290, 104), (316, 54)], [9, 8.5, 8, 1], [S1, 0.03, 0.03, 0.035]), ([(306, 168), (312, 126), (340, 84), (362, 32)], [10, 10, 9, 1], [0.0, -0.01, -0.02, -0.025]), ([(308, 168), (334, 128), (386, 82), (432, 32)], [10, 11, 9.5, 1], [S2, -0.035, -0.05, -0.055]), ([(312, 172), (350, 138), (416, 96), (482, 46)], [10, 11, 9.5, 1], [S2, -0.05, -0.075, -0.085]))
    for i, (L, R, d) in enumerate(HO):
        horn(k, f"antler{i}", L, R, d, PALE_)
        if active:
            for j, f in ((0, 0.62), (1, 0.12)): (x0, y0), (x1, y1) = L[-2], L[-1]; p = np.array(at(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, d[-2] + (d[-1] - d[-2]) * f)); w = (R[-2] * (1 - f) + R[-1] * f) * 1.35 * Q; C_ = LIGHTS[(i * 2 + j * 3) % 7]; k.add(f"tine{i}{j}", ell(p, (w, w, w * 1.25), sub=3), C_, "head", fuse=False, surface="shell", glow=C_)
    for i, (p, q, r, d) in enumerate((((288, 164), (286, 126), 9, 0.045), ((302, 166), (312, 128), 9, 0.025), ((314, 166), (334, 132), 9, 0.005))):
        A(f"crest{i}", tube([at(*p, d), at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d), at(*q, d)], [r * Q, r * 0.95 * Q, 1.2 * Q], seg=14, per=6), "head", BLUEDK)
    # the collar, turned up in two horns, a pale blaze down it
    for i, L in enumerate(([(322, 306, 0.03), (284, 318, 0.055), (258, 304, 0.06), (250, 276, 0.055)], [(322, 306, 0.015), (356, 316, 0.0), (378, 304, -0.01), (383, 280, -0.012)])):
        A(f"collar{i}", tube([at(*p) for p in L], [30 * Q, 23 * Q, 13 * Q, 1.2 * Q], seg=20, per=8), "body", BLUE)
    A("bib", tube([at(320, 300, 0.024), at(316, 344, 0.03)], [25 * Q, 9 * Q], seg=20), "body", BLUE)
    # the tail, a plume of four ragged feathers
    for i, (L, R, d) in enumerate((([(222, 306), (186, 288), (156, 246), (142, 208)], [13, 22, 18, 1], -0.01), ([(214, 308), (176, 298), (142, 270), (122, 242)], [13, 23, 17, 1], 0.006), ([(212, 312), (170, 312), (142, 300), (122, 280)], [12, 19, 14, 1], 0.012), ([(224, 304), (202, 280), (184, 248), (176, 226)], [11, 15, 11, 1], -0.018))):
        P = [at(x, y, d) for x, y in L]; k.add(f"plume{i}", outward(squash(tube(P, [r * Q for r in R], seg=18, per=7), P, 0.55)), DARK if i % 2 == 0 else BLACK, "tail", fuse=False, surface="fur")
    X = lambda P: np.stack([560 - B.back(P)[0][:, 0], B.back(P)[0][:, 1]], 1); b.paint(lambda P: 0.55 * smoothstep(0.0, -0.08, P @ B.N), BLACK, on=["trunk", "leg", "hind"]); b.paint(lambda P: 0.6 * smoothstep(0.0, -0.07, P @ B.N), BLUEDK, on=["neck", "collar", "skull"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 306) / 7) ** 2) * (P @ B.N > 0), BLUELT, on=["neck"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 1] - 306) / 12) ** 2), DARKLT, on=["trunk"])
    tree = b.skin(0.0062, 4)                                                       # the light that edges it: cords laid on its near side
    for i, (L, bone, r) in enumerate((([(318, 296), (314, 318), (310, 350)], "body", 5.0), ([(322, 300), (326, 322), (322, 342)], "body", 3.4), ([(290, 340), (290, 380), (298, 410), (312, 474), (324, 522)], "legR", 3.4), ([(200, 350), (188, 404), (186, 460), (184, 498)], "hindR", 3.0))):
        S = np.array(C.spline([(*p, 0) for p in L], per=8))[:, :2]; H = [tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-B.N))[0] for x, y in S]; H = [np.array(p) for p in H if p is not None]; n = len(H); k.add(f"light{i}", outward(tube(H, [r * Q * min(1, 0.2 + 5 * min(j, n - 1 - j) / n) for j in range(n)], seg=10, per=1)), PALE_, bone, fuse=False)
    for i, (L, bone, d) in enumerate((([(364, 326), (398, 334), (400, 350), (386, 394), (358, 438)], "legL", (-0.022, -0.024, -0.024, -0.02, -0.016)),)):
        k.add(f"edge{i}", outward(tube([at(x, y, e) for (x, y), e in zip(L, d)], [1 * Q, 4.5 * Q, 4.5 * Q, 3.6 * Q, 1.5 * Q], seg=12, per=8)), PALE_, bone, fuse=False)
    horn(k, "browline", [(276, 170), (300, 180), (322, 190)], [4, 4.5, 0.8], [0.032, 0.0335, 0.022], PALE_)
    ob = b.build(voxel=0.0055, smooth=4, band=0.004, wband=0.03)
    for t in ("legR", "legL", "hindR", "hindL"):
        C.share(ob, t, "body", 0.85)
    C.share(ob, "head", "body", 0.7); EYE = [(-1.0, -0.5), (-0.4, 0.0), (0.3, 0.45), (1.0, 0.8), (0.9, 0.0), (0.4, -0.6), (-0.4, -0.8)]
    def look(u, v):
        c = np.tile(srgb("#F0F6FA"), (len(u), 1)); q = np.hypot((u - 0.0) / 0.46, (v + 0.08) / 0.66); c[q < 1] = srgb("#62B4E4"); c[np.hypot(u / 0.44, (v + 0.08) / 0.16) < 1] = srgb(INK); c[np.hypot(u / 0.14, (v + 0.08) / 0.6) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(304, 187, 0.006), B.N * s - B.E * 0.34 + np.array([0, 0, 0.08])) for s in (1, -1)], (0.0215, 0.0135), EYE, look, BLUE, rimwide=1.14, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    xerneas(*args())
