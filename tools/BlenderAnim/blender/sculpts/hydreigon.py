# Hydreigon (No. 635) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hydreigon.py -- <the export's Hydreigon.glb> <out.glb>
# From its two pictures: a blue dragon that hangs in the air on six dark ribbons of wings. The head thrust forward on a
# dark neck, its jaws open, a crimson ruff of eight long blades standing round it; two dark arms that end in small heads of
# their own, each with a ruff; a dark ragged mantle over the shoulders, blue below it with two crimson bands down the
# belly that run into the tail; two limp legs. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted
BLUE, BLUELT, BLUEDK, DARK, DARKLT, CRIMSON, CRIMDK, MOUTH, TONGUE, INK = "#5C97CE", "#7FB4E0", "#3A6EA2", "#5F564F", "#7A7068", "#C01E68", "#8A1450", "#7A2A3E", "#F08A84", "#17131A"
B = U.Board(296, 545, 0.0013, 0.03); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at


def blade(k, name, L, R, d, bone, colour, thick=0.4):
    """A ribbon or a ruff's blade: a tube along places of the picture, flat to it, drawn to a point."""
    P = [at(x, y, e) for (x, y), e in zip(L, d if hasattr(d, "__len__") else [d] * len(L))]; k.add(name, outward(squash(tube(P, [r * Q for r in R], seg=16, per=6), P, thick)), colour, bone, fuse=False, surface="skin")


def squash(shape, P, f):
    """A tube pressed flat to the picture about its own line."""
    V, F = shape; V = np.array(V); L = np.array(C.spline(P, per=10)); i = np.argmin(((V[:, None] - L[None]) ** 2).sum(2), 1); o = (V - L[i]) @ B.N; return V - np.outer(o * (1 - f), B.N), F


def hydreigon(src, out):
    k = Kit(src, coat="skin"); b = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone)
    A("trunk", tube([at(222, 210, 0.0), at(256, 262, 0.0), at(276, 312, 0.0), at(284, 352, 0.0)], [66 * Q, 72 * Q, 62 * Q, 34 * Q], seg=36, per=8)); A("neck", tube([at(224, 212, 0.02), at(170, 212, 0.04), at(120, 232, 0.06)], [50 * Q, 39 * Q, 33 * Q], seg=26, per=8), c=DARK)
    A("tail", tube([at(284, 342, 0.0), at(294, 400, 0.01), at(296, 452, 0.015), at(306, 486, 0.015)], [36 * Q, 28 * Q, 21 * Q, 15 * Q], seg=26, per=8), "tail")
    for t, L, d in (("R", [(328, 300), (352, 350), (358, 396)], 0.04), ("L", [(234, 322), (226, 362), (218, 402)], -0.03)):
        A("leg" + t, tube([at(x, y, d) for x, y in L], [36 * Q, 25 * Q, 15 * Q], seg=22, per=8))
        for i, q in enumerate(((-12, 40), (4, 44), (16, 34))):
            e = L[-1]; A(f"rag{t}{i}", tube([at(*e, d), at(e[0] + q[0] * 0.6, e[1] + q[1] * 0.55, d), at(e[0] + q[0], e[1] + q[1], d)], [13 * Q, 9 * Q, 0.8 * Q], seg=12, per=5))
    # the shoulders and the arms, each with a head of its own
    A("shR", tube([at(256, 208, 0.05), at(300, 206, 0.075), at(326, 224, 0.075)], [44 * Q, 41 * Q, 30 * Q], seg=26, per=8), "armR", DARK); A("shL", tube([at(196, 228, -0.01), at(166, 276, 0.02), at(134, 310, 0.05)], [40 * Q, 25 * Q, 22 * Q], seg=22, per=8), "armL", DARK)
    A("handR", tube([at(306, 202, 0.12), at(280, 200, 0.165), at(260, 208, 0.185)], [34 * Q, 28 * Q, 17 * Q], seg=24, per=8), "armR"); A("chinR", tube([at(314, 230, 0.11), at(306, 266, 0.14), at(288, 286, 0.165)], [24 * Q, 23 * Q, 14 * Q], seg=20, per=6), "armR")
    A("handL", tube([at(118, 312, 0.055), at(74, 330, 0.075), at(44, 344, 0.085)], [27 * Q, 24 * Q, 13 * Q], seg=24, per=8), "armL"); A("chinL", tube([at(112, 336, 0.05), at(92, 372, 0.065), at(74, 388, 0.07)], [19 * Q, 16 * Q, 8 * Q], seg=20, per=6), "armL")
    # the head: a round snout, a ridge over each eye, the jaw hung open
    A("skull", ell(at(104, 218, 0.09), (45 * Q, 40 * Q, 40 * Q), sub=5), "head"); A("snout", tube([at(94, 226, 0.1), at(68, 250, 0.115), at(52, 264, 0.12)], [31 * Q, 25 * Q, 17 * Q], seg=26, per=8), "head"); A("jaw", tube([at(128, 236, 0.085), at(120, 276, 0.095), at(98, 298, 0.105), at(82, 296, 0.11)], [20 * Q, 21 * Q, 16 * Q, 8 * Q], seg=22, per=8), "head"); A("ridge", tube([at(136, 194, 0.115), at(104, 196, 0.135), at(76, 222, 0.14)], [7 * Q, 10 * Q, 6 * Q], seg=14, per=8), "head")
    b.add("maw", ell(at(104, 268, 0.115), (27 * Q, 21 * Q, 36 * Q), rot=(0, 24, 0)), MOUTH, "head", carve=True); b.add("mawR", ell(at(280, 246, 0.185), (29 * Q, 21 * Q, 38 * Q), rot=(0, 16, 0)), MOUTH, "armR", carve=True); b.add("mawL", ell(at(68, 366, 0.09), (27 * Q, 14 * Q, 30 * Q), rot=(0, 34, 0)), MOUTH, "armL", carve=True)
    for n, p, r, bone in (("t0", (108, 284, 0.104), (17, 9, 15), "head"), ("t1", (290, 264, 0.155), (17, 9, 13), "armR"), ("t2", (84, 376, 0.072), (13, 7, 9), "armL")):
        k.add(n, ell(at(*p), tuple(x * Q for x in r)), TONGUE, bone, fuse=False, surface="skin")
    for i, (x, y, s, d) in enumerate(((72, 266, 1, 0.142), (90, 260, 1, 0.146), (90, 296, -1, 0.128))):
        p = np.array(at(x, y, d)); e = p - np.array([0, 0, 17 * Q * s]); k.add(f"tooth{i}", outward(tube([p + (0, 0, 0.004 * s), (p + e) / 2, e], [5.5 * Q, 4 * Q, 0.4 * Q], seg=12)), "#F4F2EC", "head", fuse=False, surface="shell")
    # colour: the ragged mantle, the crimson bands of the belly down the tail, the tail's dark rag
    X = lambda P: B.back(P)[0]; rag = lambda x: 268 + 26 * (2 * np.abs(((x - 186) / 44) % 1 - 0.5) * 2 - 1); b.paint(lambda P: smoothstep(3, -3, X(P)[:, 1] - rag(X(P)[:, 0])), DARK, on=["trunk", "sh", "neck"])
    for O in ([(186, 270), (200, 296), (226, 356), (208, 344)], [(240, 292), (270, 280), (306, 326), (326, 366), (286, 372), (258, 330)], [(262, 366), (292, 368), (296, 420), (310, 486), (274, 470), (270, 410)]):
        b.paint(painted(B, O, ease=False), CRIMSON, on=["trunk", "tail"])
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, P @ B.N), BLUEDK, on=["trunk", "leg", "tail", "skull"]); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 1] - 190) / 16) ** 2), DARKLT, on=["neck", "sh"]); b.paint(lambda P: 0.55 * np.exp(-((X(P)[:, 0] - 96) / 30) ** 2 - ((X(P)[:, 1] - 206) / 18) ** 2), BLUELT, on=["skull", "ridge"])
    for i, q in enumerate(((286, 536), (300, 552), (318, 540))):
        A(f"end{i}", tube([at(302, 480, 0.015), at((302 + q[0]) / 2, (490 + q[1]) / 2, 0.015), at(*q, 0.015)], [15 * Q, 10 * Q, 0.8 * Q], seg=12, per=5), "tail", DARK)
    for x, y, r in ((312, 196, 11), (90, 314, 10)):
        b.paint(lambda P, x=x, y=y, r=r: smoothstep(1.12, 0.92, np.hypot((X(P)[:, 0] - x) / (r * 1.25), (X(P)[:, 1] - y) / (r * 0.95))) * (P @ B.N > 0.03), DARK, on=["hand"])
    tree = b.skin(0.0068, 4); Z.seams(k, tree, [[(254, 316), (276, 306), (294, 304)], [(268, 340), (290, 330), (312, 332)], [(268, 396), (282, 400), (296, 398)], [(270, 428), (286, 434), (300, 430)]], 0, "body", 0.0019)
    # the ruffs
    c = (112, 212); R8 = [((92, 178), (12, 118), 13), ((104, 172), (56, 96), 15), ((120, 170), (92, 84), 17), ((142, 172), (156, 100), 17), ((152, 188), (204, 164), 15), ((156, 206), (194, 206), 12), ((90, 196), (8, 196), 14), ((152, 222), (188, 250), 11)]
    for i, (p, q, r) in enumerate(R8):
        m = ((p[0] + q[0]) / 2 + (q[1] - p[1]) * 0.05, (p[1] + q[1]) / 2 - (q[0] - p[0]) * 0.05); blade(k, f"ruff{i}", [((p[0] + c[0]) / 2, (p[1] + c[1]) / 2), p, m, q], [r * 0.7, r, r * 0.92, 0.8], [0.06, 0.062, 0.06 - 0.006 * (i % 2), 0.05], "head", CRIMSON if i % 2 == 0 else "#AE1A5E", 0.45)
    for i, (p, q, r) in enumerate((((292, 184), (272, 142), 12), ((306, 184), (304, 136), 12), ((322, 194), (336, 160), 11), ((282, 194), (242, 182), 10), ((326, 236), (352, 226), 9))):
        blade(k, f"rr{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.85, 0.7], 0.115, "armR", CRIMSON, 0.55)
    for i, (p, q, r) in enumerate((((98, 304), (32, 286), 10), ((110, 298), (56, 264), 11), ((122, 294), (92, 254), 11), ((80, 314), (16, 306), 9), ((122, 348), (118, 392), 8))):
        blade(k, f"rl{i}", [p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), q], [r, r * 0.85, 0.7], 0.045, "armL", CRIMSON, 0.55)
    # the six wings: ribbons that part into two points
    W = [("wingR", [(286, 184), (340, 120), (400, 54), (452, 10)], (424, 48), (478, 28), -0.05), ("wingR", [(300, 192), (372, 142), (440, 104), (510, 88)], (452, 116), (528, 122), -0.06), ("wingR", [(318, 218), (376, 214), (440, 212), (506, 204)], (440, 220), (500, 248), -0.055),
         ("wingL", [(200, 178), (180, 120), (138, 78), (76, 48)], (138, 74), (58, 60), -0.09), ("wingL", [(196, 190), (172, 158), (140, 142), (104, 130)], (140, 140), (112, 146), -0.1), ("wingL", [(222, 176), (218, 142), (214, 112)], (216, 140), (228, 112), -0.08)]
    for i, (bone, L, p, q, d) in enumerate(W):
        w = (21, 22, 20, 21, 13, 11)[i]; n = len(L); blade(k, f"wing{i}", L, [w * 0.62, w * 0.9, w, 1.0][:n] if n == 4 else [w, w * 0.9, 1.0], [d + 0.02, d, d, d - 0.01][:n], bone, DARK if i % 2 == 0 else DARKLT, 0.4)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); blade(k, f"tip{i}", [((L[-2][0] * 1.4 + p[0] * 0.6) / 2, (L[-2][1] * 1.4 + p[1] * 0.6) / 2), p, m, q], [w * 0.7, w * 0.72, w * 0.5, 0.8], d - 0.004, bone, DARK if i % 2 == 0 else DARKLT, 0.42)
    ob = b.build(voxel=0.0062, smooth=4, band=0.004, wband=0.035); C.share(ob, "armR", "body", 0.75); C.share(ob, "armL", "body", 0.75); C.share(ob, "head", "body", 0.8)
    EYE = [(-1.0, -0.5), (-0.4, 0.1), (0.3, 0.6), (0.95, 0.9), (1.0, 0.1), (0.5, -0.7), (-0.4, -0.9)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u - 0.06) / 0.52, (v + 0.08) / 0.6); c[q < 1] = srgb("#E0307A"); c[q < 0.42] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(104, 226, 0.09), B.N * s - B.E * 0.34 + np.array([0, 0, 0.1])) for s in (1, -1)], (0.0255, 0.0195), EYE, look, BLUE, rimwide=1.15, cut=(0.12, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    hydreigon(*args())
