# Anorith (No. 347) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/anorith.py -- <the export's Anorith.glb> <out.glb>
# From its two pictures: a thing that swam before there were fish. A green shield with a banded black back, eight feathers
# of white tipped with red to row by, eyes on stalks, two hooked arms before it and two dark quills behind; its back is
# tipped toward the viewer as the pictures show it. In their pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREEN, GREENLT, GREENDK, BLACK, BLACKLT, RED, WHITE, WHITEDK, INK = "#8EC0A4", "#BEE2CC", "#5C8E74", "#46444C", "#6E6C78", "#E04058", "#F6F6F8", "#C6C8D4", "#17131A"
B = L_.Short(280, 494, 0.002, 0.88); Q = B.q; LEAN = 0.62; at = lambda x, y, d: B.at(x, y, d + LEAN * (y - 330) * B.q); E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def anorith(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREEN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("shield", ell(at(280, 226, 0.0), (84 * Q, 46 * Q, 88 * Q), rot=(0, 0, 32), sub=5)); A("rump", T([(290, 170, 0.0), (300, 142, 0.0)], [44, 14], 28)); A("head", T([(262, 296, 0.0), (250, 326, 0.012), (240, 350, 0.02)], [62, 60, 30], 36), "head"); A("stalks", T([(160, 316, 0.01), (250, 322, 0.0), (368, 332, 0.01)], [11, 20, 11], 20), "head")
    for s, x, y in (("L", 146, 318), ("R", 374, 334)):
        A("ball" + s, ell(at(x, y, 0.016), (30 * Q, 29 * Q, 30 * Q), sub=5), "head", WHITEDK)
    # the hooked arms
    for s, L in (("R", [(304, 366, 0.0), (322, 402, 0.02), (334, 436, 0.035)]), ("L", [(212, 366, 0.0), (190, 400, 0.02), (178, 434, 0.035)])):
        A("arm" + s, T(L, [21, 27, 23], 24), "arm" + s); w = 1 if s == "R" else -1; x, y, d = L[2]; J("fore" + s, T([(x + w * 2, y - 14, d + 0.004), (x, y + 18, d + 0.012), (x - w * 10, y + 42, d + 0.012)], [24, 20, 9], 22), "arm" + s, GREENLT, "shell"); J("hook" + s, T([(x - w * 6, y + 34, d + 0.012), (x - w * 16, y + 50, d + 0.012), (x - w * 32, y + 60, d + 0.006)], [11, 8, 0.8], 16), "arm" + s, BLACK, "shell"); J("cuff" + s, T([(L[0][0] + w * 2, 356, 0.012), (L[0][0] + w * 8, 382, 0.02)], [22, 9], 18), "arm" + s, BLACK, "shell")
    # the feathers, four to a side, the tips red
    for s, root, tips in (("R", ((334, 176), (342, 200), (346, 226), (344, 254)), ((438, 176), (470, 206), (488, 246), (490, 300))), ("L", ((222, 176), (214, 200), (208, 228), (206, 258)), ((158, 184), (118, 208), (80, 232), (64, 274)))):
        for i, (p, q) in enumerate(zip(root, tips)):
            p, q = np.array(p, float), np.array(q, float); v = q - p; L = np.hypot(*v); v = v / L; w = np.array([-v[1], v[0]]); h = 17 + i * 1.5; O = [p - v * 20 + w * 9, p + v * L * 0.35 + w * h * 0.9, p + v * L * 0.72 + w * h, q, p + v * L * 0.72 - w * h, p + v * L * 0.35 - w * h * 0.9, p - v * 20 - w * 9]; RD = [p + v * L * 0.56, p + v * L * 0.74 + w * (h + 5), q + v * 6, p + v * L * 0.74 - w * (h + 5)]
            pad(b, B, f"oar{s}{i}", [tuple(o) for o in O], lambda u, y, i=i: LEAN * (y - 330) * B.q + 0.004 + 0.007 * i, WHITE, "body", thick=0.018, fields=[([tuple(o) for o in RD], RED)])
    for s, p, q in ((-1, (290, 146), (264, 66)), (1, (306, 148), (364, 72))):
        m = ((p[0] + q[0]) / 2 - s * 2, (p[1] + q[1]) / 2); P = [at(*p, -0.004), at(*m, 0.0), at(*q, 0.0)]; sibling("hydreigon").B = B; J(f"quill{s}", sibling("hydreigon").squash(tube(P, [6 * Q, 13 * Q, 1 * Q], seg=20, per=9), P, 0.7), "tail", BLACK, "shell")
    for s, x, y, bn in ((1, 322, 300, "legR"), (-1, 212, 300, "legL"), (1, 330, 210, "hindR"), (-1, 224, 206, "hindL")):
        A(f"foot{bn}", T([(x, y, -0.03), (x + s * 14, y + 14, -0.075), (x + s * 16, y + 20, -0.10)], [22, 15, 9], 20), bn)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N - LEAN * (B.back(P)[0][:, 1] - 330) * Q; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (dep(P) > front))
    BK = [(268, 156), (300, 146), (322, 164), (336, 210), (338, 248), (330, 276), (212, 270), (216, 232), (232, 188)]; MK = [(212, 288), (232, 270), (268, 264), (306, 270), (326, 290), (326, 320), (290, 342), (240, 364), (208, 332), (200, 308)]; b.paint(poly(BK, 0.0), BLACK, on=["shield", "rump", "head"]); b.paint(poly(MK, 0.0), BLACK, on=["head", "shield"])
    b.paint(poly([(214, 286), (228, 284), (246, 318), (244, 334), (226, 330), (212, 310)], 0.0), RED, on=["head", "shield"]); b.paint(poly([(306, 290), (318, 296), (316, 320), (296, 336), (270, 336), (280, 310)], 0.0), RED, on=["head", "shield"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.06, dep(P)), GREENDK, on=["shield", "head", "arm"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(230, 190), (278, 176), (324, 184)], [(218, 220), (276, 204), (334, 214)], [(214, 250), (274, 236), (336, 246)]], 0.0, "body", 0.0026)
    b.build(voxel=0.006, smooth=4, band=0.003, wband=0.026)
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; EYE = [(math.cos(t), math.sin(t)) for t in a]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot(u + 0.25, v - 0.35) < 0.3] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(374, 334, 0.016), N * 0.97 + UP * 0.12 + E * 0.05), (at(146, 318, 0.016), N * 0.97 + UP * 0.12 - E * 0.05)], (0.036, 0.036), EYE, look, WHITEDK, rimwide=1.0, cut=(0.2, 0.45), shut=0.95, lw=0.2); k.export(out)


if __name__ == "__main__":
    anorith(*args())
