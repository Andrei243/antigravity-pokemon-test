# Illumise (No. 314) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/illumise.py -- <the export's Illumise.glb> <out.glb>
# From its two pictures: Volbeat's partner, who has never been shy. A purple bob with two great curls round a wide blue
# smile, a yellow kerchief over a pleated front, a black coat with purple at every hem and two yellow quills for feelers.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, PURPLE, PURPLELT, PURPLEDK, BLACK, BLACKLT, YELLOW, WING, IRIS, WHITE, INK = "#7CC2DE", "#B4E4F2", "#4E92B2", "#B496CC", "#D6C0E6", "#7E6298", "#3E3C44", "#66646E", "#F6D662", "#D8E8F4", "#2E86B8", "#FAFAF8", "#17131A"
B = L_.Short(285, 548, 0.0019, 0.92); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def illumise(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLACK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("coat", T([(296, 340, 0.0), (300, 400, 0.0), (303, 446, 0.0)], [84, 88, 88], 44)); A("neck", T([(288, 280, 0.0), (292, 330, 0.0)], [56, 70], 32)); A("face", ell(at(283, 250, 0.045), (90 * Q, 66 * Q, 74 * Q), sub=5), "head", BLUE); A("bob", ell(at(285, 238, -0.035), (118 * Q, 84 * Q, 92 * Q), sub=5), "head", PURPLE)
    J("fringe", T([(196, 300, 0.055), (172, 276, 0.05), (166, 232, 0.045), (186, 188, 0.045), (232, 162, 0.05), (285, 154, 0.052), (338, 162, 0.05), (384, 188, 0.045), (404, 232, 0.045), (398, 276, 0.05), (374, 300, 0.055)], [14, 20, 21, 21, 20, 19, 20, 21, 21, 20, 14], 26), "head", PURPLE)
    for s, x in (("L", 186), ("R", 376)):
        w = 1 if s == "L" else -1; J("curl" + s, T([(x - w * 16, 262, 0.07), (x + w * 6, 264, 0.095), (x + w * 14, 284, 0.108), (x, 300, 0.108), (x - w * 14, 290, 0.10), (x - w * 4, 280, 0.115)], [17, 19, 19, 19, 17, 13], 22), "head", PURPLE)
    for s, p, q in (("L", (238, 210), (170, 120)), ("R", (308, 210), (362, 120))):
        J("quill" + s, T([(*p, 0.085), ((p[0] * 0.55 + q[0] * 0.45), (p[1] * 0.55 + q[1] * 0.45), 0.095), (*q, 0.09)], [8, 14.5, 3.5], 20), "ear" + s, YELLOW)
    # arms and legs like pointed mittens, a purple hem to each
    def hem(n, c, d, r, bn, w=11):
        d = unit(*d); s = unit(*np.cross(d, N + UP * 0.2)); t = np.cross(d, s); o = np.array(at(*c)); J(n, tube([o + (s * math.cos(a) + t * math.sin(a)) * r * Q for a in np.linspace(0, 2 * math.pi, 24)], [w * Q] * 24, seg=16, per=2), bn, PURPLE)
    A("armL", T([(224, 346, 0.02), (184, 352, 0.05), (156, 376, 0.065), (152, 400, 0.07)], [34, 32, 25, 8], 26), "armL"); hem("hemL", (204, 348, 0.034), E * 0.95 - N * 0.25 + UP * 0.1, 36, "armL"); A("armR", T([(378, 342, 0.0), (410, 344, -0.01), (444, 350, -0.015)], [32, 26, 7], 26), "armR"); hem("hemR", (394, 342, -0.005), E, 34, "armR")
    for s, x, y, w in (("L", 236, 548, -1), ("R", 352, 544, 1)):
        A("leg" + s, T([(x + 8 * -w, 476, 0.01), (x, 512, 0.02), (x - 4 * -w * 0, y, 0.028)], [44, 34, 8], 28), "leg" + s); hem("hem" + s + "leg", (x + 6 * -w, 482, 0.012), UP + E * 0.42 * w, 51, "leg" + s, 12)
    for i, (O, d, bn) in enumerate((([(220, 320), (170, 296), (118, 284), (124, 318), (150, 344), (206, 348)], -0.085, "wingL"), ([(360, 310), (404, 280), (446, 268), (444, 300), (416, 334), (366, 340)], -0.085, "wingR"), ([(222, 340), (180, 344), (142, 360), (166, 384), (212, 380)], -0.10, "wingL"), ([(360, 336), (404, 338), (440, 350), (420, 374), (370, 376)], -0.10, "wingR"))):
        pad(b, B, f"wing{i}", O, lambda u, v, d=d: d - 0.00012 * abs(u - 285), WING, bn, thick=0.014)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    BO = ["coat", "neck"]; b.paint(poly([(236, 330), (384, 326), (382, 420), (368, 436), (290, 444), (266, 434), (252, 400)], 0.03), BLUE, on=BO); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 346 + 9 * np.abs(np.sin((X(P)[:, 0] - 304) / 38 * math.pi / 2)) - 9) * (dep(P) > 0.02) * (X(P)[:, 0] > 232) * (X(P)[:, 0] < 386), YELLOW, on=BO); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 262) / 30) ** 2 - ((X(P)[:, 1] - 200) / 12) ** 2) * (dep(P) > 0), BLUELT, on=["face"]); b.paint(lambda P: 0.45 * smoothstep(0.0, -0.1, dep(P)), PURPLEDK, on=["bob"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    Z.seams(k, tree, [[(286, 356), (294, 400), (304, 440)], [(336, 356), (346, 396), (350, 436)]], 0.0, "body", 0.0026); Z.seams(k, tree, [[(252, 288), (262, 298), (270, 301), (279, 298), (288, 288)], [(268, 277), (271, 280)]], 0.0, "head", 0.0026)
    b.build(voxel=0.0064, smooth=4, band=0.003, wband=0.032)
    EYE = [tuple(p[:2]) for p in C.spline([(x, y, 0) for x, y in ((-0.8, 0.35), (-0.1, 0.85), (0.95, 0.95), (0.75, 0.0), (0.35, -0.8), (-0.35, -1.0), (-0.85, -0.5))], per=3, closed=True)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[(u + v > 1.15)] = srgb(PURPLE); q = np.hypot((u + 0.2) / 0.52, (v + 0.12) / 0.78); c[q < 1] = srgb(IRIS); c[np.hypot((u + 0.2) / 0.2, (v + 0.12) / 0.44) < 1] = srgb(INK); c[np.hypot(u + 0.34, v - 0.3) < 0.13] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(316, 254, 0.0), N * 0.95 + E * 0.3), (at(234, 252, 0.0), N * 0.95 - E * 0.3)], (0.0385, 0.044), EYE, look, BLUE, rimwide=1.06, cut=(0.3, 0.4), shut=0.9, lw=0.2); k.export(out)


if __name__ == "__main__":
    illumise(*args())
