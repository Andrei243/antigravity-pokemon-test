# Smeargle (No. 235) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/smeargle.py -- <the export's Smeargle.glb> <out.glb>
# From its two pictures: a painter who is all brush. A beagle's face under a beret of its own skin, thin banded arms and
# a tail three times its length, brought right round the front so the hand can hold the wet green end like a pen. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
HIDE, HIDELT, HIDEDK, BROWN, BROWNDK, GREEN, GREENLT, TONGUE, WHITE, INK = "#E8DCCC", "#F8F2E8", "#B4A28E", "#8E4A30", "#5E2E1C", "#5C9A34", "#92C45C", "#E88A92", "#FCFCFA", "#17131A"
B = L_.Short(268, 546, 0.00182, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def smeargle(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=HIDE: b.add(n, s, c, bone); T = lambda L, R, sg=26: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("torso", T([(268, 300, 0.0), (268, 346, 0.0), (272, 392, 0.0), (272, 412, 0.0)], [36, 42, 56, 44], 36)); A("skull", ell(at(264, 214, 0.0), (66 * Q, 62 * Q, 62 * Q), sub=5), "head"); A("muzzle", T([(250, 226, 0.02), (216, 238, 0.05), (190, 242, 0.066)], [56, 50, 38], 36), "head")
    def beret(V):
        V = V.copy(); V[:, 2] = np.where(V[:, 2] < 0, V[:, 2] * 0.62, V[:, 2]); return V
    J("beret", ell(at(262, 156, -0.004), (90 * Q, 88 * Q, 50 * Q), deform=beret, sub=5), "head", HIDELT); J("stalk", T([(262, 122, -0.004), (264, 98, -0.004), (266, 72, -0.004)], [26, 11, 5]), "head", HIDELT)
    ear = lambda n, L, R, bn: J(n, sibling("hydreigon").squash(T(L, R, 22), [at(*p) for p in L], 0.5), bn, BROWN, "fur"); sibling("hydreigon").B = B; ear("earR", [(318, 176, 0.03), (340, 202, 0.045), (352, 236, 0.05), (350, 258, 0.048)], [12, 24, 24, 9], "earR"); ear("earL", [(196, 172, -0.10), (164, 184, -0.13), (148, 202, -0.14), (146, 214, -0.14)], [12, 20, 19, 8], "earL")
    J("tongue", sibling("hydreigon").squash(T([(206, 276, 0.07), (204, 294, 0.085), (206, 304, 0.085)], [13, 14, 8], 18), [at(206, 276, 0.07), at(204, 294, 0.085), at(206, 304, 0.085)], 0.5), "head", TONGUE); J("collar", T([(226, 288, 0.05), (262, 290, 0.075), (296, 276, 0.06), (306, 264, 0.03)], [10, 14, 14, 9], 18), "body", BROWN, "fur"); J("collarb", T([(306, 268, 0.03), (290, 284, -0.05), (250, 292, -0.07), (226, 288, 0.0), (226, 288, 0.05)], [12, 14, 14, 12, 10], 18), "body", BROWN, "fur")
    # the arms: one on the brush, one flung out
    A("armR", T([(292, 306, 0.04), (330, 316, 0.075), (372, 312, 0.10)], [18, 15, 16]), "armR"); A("palmR", ell(at(388, 300, 0.115), (20 * Q, 18 * Q, 20 * Q)), "armR")
    for i, (x, y, d) in enumerate(((400, 262, 0.13), (374, 296, 0.15), (384, 316, 0.15), (428, 306, 0.09))):
        A(f"fingR{i}", T([(388, 300, 0.115), ((388 + x) / 2, (300 + y) / 2, d), (x, y, d)], [13, 11, 10]), "armR")
    A("armL", T([(306, 340, -0.05), (344, 366, -0.08), (376, 384, -0.09)], [17, 14, 14]), "armL")
    for i, (x, y) in enumerate(((416, 358), (410, 384), (402, 412))):
        A(f"fingL{i}", T([(376, 384, -0.09), ((376 + x) / 2, (384 + y) / 2, -0.095), (x, y, -0.10)], [14, 11, 10]), "armL")
    # legs like boots
    for t, x, f, d in (("L", 242, 228, 0.02), ("R", 294, 298, 0.0)):
        A("leg" + t, T([(x, 424, d), (x - (x - f) * 0.4, 460, d + 0.004), (f, 500, d + 0.012), (f, 516, d + 0.018)], [22, 17, 31, 32]), "leg" + t)
        for i, u in enumerate((-24, -8, 8, 24)):
            A(f"toe{t}{i}", T([(f + u * 0.9, 524, d + 0.045), (f + u, 532, d + 0.074 - abs(u) * 0.0006)], [12, 10], 18), "leg" + t)
    # the tail and its brush
    P = [(226, 404, -0.04), (172, 384, -0.07), (110, 352, -0.05), (78, 318, 0.02), (106, 292, 0.09), (178, 312, 0.14), (258, 342, 0.155), (330, 336, 0.15), (388, 300, 0.145), (414, 266, 0.135), (432, 232, 0.12), (440, 196, 0.11), (430, 146, 0.10), (408, 104, 0.095)]; S = np.array(C.spline([at(*p) for p in P], per=9)); V, F = outward(tube([at(*p) for p in P], [q * Q for q in (15, 12, 11.5, 11.5, 11.5, 11.5, 11.5, 11.5, 12, 15, 29, 34, 24, 1.5)], seg=24, per=9)); i = np.argmin(((V[:, None] - S[None]) ** 2).sum(2), 1); s = i / 9.0; o = (V - S[i]); an = np.arctan2(o @ N, o @ E); w = smoothstep(-0.02, 0.02, s - 10.7 - 0.26 * np.abs(((an * 9 / (2 * math.pi)) % 1) * 2 - 1))[:, None]; b.add("tail", (V, F), None, "tail", tint=srgb(HIDE) * (1 - w) + srgb(GREEN) * w, fuse=False, surface="fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; band = lambda a, w: (lambda P: smoothstep(a + w + 1.2, a + w - 1.2, X(P)[:, 0]) * smoothstep(a - w - 1.2, a - w + 1.2, X(P)[:, 0]))
    for a in (322, 340):
        b.paint(band(a, 6), BROWN, on=["armR"])
    for a in (342, 358):
        b.paint(band(a, 5), BROWN, on=["armL"])
    b.paint(lambda P: smoothstep(464, 461, X(P)[:, 1]) * smoothstep(446, 449, X(P)[:, 1]), BROWN, on=["leg"]); b.paint(lambda P: 0.4 * smoothstep(0.0, -0.12, dep(P)), HIDEDK, on=["torso", "skull", "leg"]); b.paint(lambda P: 0.45 * smoothstep(262, 300, X(P)[:, 1]), HIDEDK, on=["muzzle", "skull"])
    for x, y, r in ((268, 372, 16), (246, 350, 7), (258, 340, 7), (274, 339, 7), (289, 348, 7)):
        b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.1, 0.92, np.hypot(X(P)[:, 0] - x, X(P)[:, 1] - y) / r) * (dep(P) < -0.02), BROWN, on=["torso"])
    from mathutils import Vector
    tree = b.skin(0.0068, 4); nn = (unit(*(N * 0.99 + UP * 0.05)), unit(*(-N * 0.45 - E * 0.86 + UP * 0.1))); pp = (at(276, 212, 0.0), at(236, 214, -0.03))
    for n, p in zip(nn, pp):
        h = np.array(tree.ray_cast(Vector(p + n * 0.4), Vector(-n))[0]); b.paint(lambda P, h=h: smoothstep(0.0635, 0.0605, np.linalg.norm((P - h) * [1, 1, 0.94], axis=1)), BROWN, on=["skull", "muzzle"])
    Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at; Z.seams(k, tree, [[(172, 240), (170, 248), (174, 253)], [(192, 244), (188, 251), (190, 257)]], 0.0, "head", 0.0022)
    b.build(voxel=0.0062, smooth=4, band=0.003, wband=0.03)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.2) / 0.16, (v + 0.02) / 0.42) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, list(zip(pp, nn)), (0.0465, 0.049), EYE, look, HIDE, rimwide=1.03, cut=(0.12, 0.45), shut=0.95, lw=0.17); k.export(out)


if __name__ == "__main__":
    smeargle(*args())
