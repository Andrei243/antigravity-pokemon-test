# Kyurem (No. 646) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kyurem.py -- <the export's Kyurem.glb> <out.glb>
# From its two pictures: a hunched grey dragon half cased in ice. A long low neck thrust forward to a head of cut ice with a
# yellow blade on its brow, a hollow eye and small teeth; two broken wings of ice, the near one great and flaring with two
# clear cones at its edge; a collar of ice round the breast and a long shard before the shoulder; two legs that bear it, two
# small arms, and a stump of a tail fanned in ice. Laid out in the picture's pixels on lugia.py's Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, hull, smoothstep, unit, outward, srgb, args, sibling

Z = sibling("zekrom"); L_, U, C, D, g, painted = Z.L_, Z.U, Z.C, Z.D, Z.g, Z.painted
GREY, LIGHT, DARK, SEAM, CLAW = "#7C7E88", "#9A9CA6", "#56585F", "#3A3B42", "#E3E5EA"
ICE, ICELT, ICEDK, YELLOW, CONE, INK, SOCKET = "#A9DDEA", "#D6F2F7", "#6FB4CC", "#F2D22E", "#EEF4F4", "#15161B", "#33383F"
B = U.Board(270, 548, 0.00125, 0.0); Q = B.q; at = B.at
Z.B, Z.Q, Z.at = B, Q, at                                                               # zekrom.py's seams on this board

FACE = [(14, 412, 0.09), (30, 386, 0.112), (30, 384, 0.066), (76, 338, 0.13), (76, 336, 0.045), (118, 330, 0.128), (120, 330, 0.05), (128, 372, 0.13), (128, 372, 0.05), (86, 398, 0.138), (86, 398, 0.045), (46, 404, 0.115), (46, 404, 0.066)]


def ice(k, name, P, bone, merge=5.0, tone=1.0):
    """A piece of cut ice, the hull of places (X, Y, depth), each face pale or deep by the light on it."""
    V, F = hull([at(*p) for p in P], merge=merge); c = np.zeros((len(V), 3)); l = unit(-0.15, -0.55, 0.8)
    for f in F:
        n = unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])); c[f] = D.ramp([n @ l], [(-0.7, ICEDK), (0.1, ICE), (0.85, ICELT)])[0] * tone
    k.bird.add(name, (V, F), None, bone, tint=np.clip(c, 0, 1), fuse=False, surface="shell")


def fan(k, name, O, ridge, d, bone, thick=20):
    """A broad pane of ice from an outline, cut in facets that rise to a ridge point on both faces."""
    O = [(x, y) for x, y in O]; n = len(O); e = d if callable(d) else (lambda x, y: d); t = thick * Q; V = [at(x, y, e(x, y) + t * 0.18) for x, y in O] + [at(x, y, e(x, y) - t * 0.18) for x, y in O] + [at(ridge[0], ridge[1], e(*ridge) + t * 0.5), at(ridge[0], ridge[1], e(*ridge) - t * 0.5)]
    F = [[i, (i + 1) % n, 2 * n] for i in range(n)] + [[n + (i + 1) % n, n + i, 2 * n + 1] for i in range(n)] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)]; P, G, c = [], [], []; l = unit(-0.15, -0.55, 0.8); W = np.array(V); mid = W.mean(0)
    W, F = outward((W, F))
    for i, f in enumerate(F):
        q = W[f]; m = unit(*np.cross(q[1] - q[0], q[2] - q[0])); G.append(list(range(len(P), len(P) + len(f)))); P += list(q); c += [D.ramp([m @ l + 0.12 * (i % 3 - 1)], [(-0.8, ICEDK), (0.1, ICE), (0.85, ICELT)])[0]] * len(f)
    k.bird.add(name, (np.array(P), G), None, bone, tint=np.array(c), fuse=False, surface="shell")


def cone(k, name, p, q, d, bone, r=11):
    a, e = np.array(at(*p, d)), np.array(at(*q, d)); k.add(name, outward(tube([a, a + (e - a) * 0.5, e], [r * Q, r * 0.62 * Q, r * 0.06 * Q], seg=18, per=5)), CONE, bone, fuse=False, surface="shell"); k.add(name + "core", ell(a + (e - a) * 0.02, (r * 1.16 * Q,) * 3, sub=3), "#EBCB62", bone, fuse=False, surface="shell")


def kyurem(src, out):
    k = Kit(src, coat="skin"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone)
    A("trunk", tube([at(210, 322, 0.03), at(262, 324, 0.025), at(320, 334, 0.01), at(378, 352, -0.02), at(424, 338, -0.04)], [50 * Q, 80 * Q, 84 * Q, 74 * Q, 42 * Q], seg=38, per=8)); A("neck", tube([at(250, 306, 0.02), at(206, 300, 0.03), at(160, 322, 0.06), at(116, 356, 0.088)], [54 * Q, 43 * Q, 34 * Q, 22 * Q], seg=28, per=8))
    # two legs that bear it, the near one forward of the far; two small arms
    for t, L, R, d in (("hindR", [(392, 396), (408, 438), (392, 480), (398, 522)], [62, 38, 23, 25], 0.075), ("hindL", [(262, 396), (236, 430), (238, 466), (222, 502)], [50, 31, 19, 21], -0.03)):
        A("leg" + t, tube([at(x, y, d) for x, y in L], [r * Q for r in R], seg=24, per=8), t); e = L[-1]
        for i, (x, y, z) in enumerate((((-40, 14, 0.035), (-2, 20, 0.05), (32, 16, 0.02)) if t == "hindR" else ((-44, 6, 0.02), (-14, 14, 0.035), (22, 10, 0.02)))):
            p, q = at(e[0] + x * 0.35, e[1] + y * 0.2, d + z * 0.5), at(e[0] + x, e[1] + y, d + z); A(f"toe{t}{i}", tube([at(*e, d), p, q], [18 * Q, 15 * Q, 11 * Q], seg=14, per=5), t); v = np.array(q) - np.array(p); k.add(f"claw{t}{i}", outward(tube([q, q + v * 0.55 + (0, 0, 0.004), q + v * 1.0 + (0, 0, -0.004)], [11.5 * Q, 8.5 * Q, 1 * Q], seg=14, per=5)), CLAW, t, fuse=False, surface="shell")
    for t, L, d in (("legR", [(312, 352), (346, 388), (354, 420), (336, 452)], 0.135), ("legL", [(196, 356), (174, 380), (150, 402), (136, 424)], 0.05)):
        A("arm" + t, tube([at(x, y, d) for x, y in L], [24 * Q, 15.5 * Q, 14.5 * Q, 14 * Q], seg=20, per=8), t); p = np.array(at(*L[-1], d)); v = unit(*(p - np.array(at(*L[-2], d))))
        for i, a in enumerate((-0.45, 0.0, 0.45)):
            w = np.cross(B.N, v); u = unit(*(v * math.cos(a) + w * math.sin(a))); k.add(f"nail{t}{i}", outward(tube([p, p + u * 0.03, p + u * 0.058], [9 * Q, 6.5 * Q, 0.8 * Q], seg=12, per=5)), CLAW, t, fuse=False, surface="shell")
    V, F = hull([at(*p) for p in FACE], merge=5); shell = BVHTree.FromPolygons([tuple(v) for v in V], F); k.eyeat = []
    for i, (x, y, s) in enumerate(((78, 376, 1), (66, 376, -1))):
        d = unit(*(B.N * s - B.E * 0.25)); p, n, _, _ = shell.ray_cast(Vector(np.array(at(x, y, 0.09)) + d * 0.3), Vector(-d)); p, n = np.array(p), unit(*n)
        u = unit(*np.cross((0, 0, 1.0), n)); w = np.cross(n, u); S = ell((0, 0, 0), (0.0275, 0.0195, 0.0105), sub=5); b.add(f"socket{i}", (p + S[0][:, :1] * u + S[0][:, 1:2] * w + S[0][:, 2:3] * n, S[1]), SOCKET, "body"); k.eyeat.append((p + n * 0.0105, n))
    X = lambda P: B.back(P)[0]; b.paint(lambda P: 0.6 * smoothstep(0.02, -0.12, P @ B.N) + 0.4 * smoothstep(420, 520, X(P)[:, 1]), DARK, on=["trunk", "neck", "leg", "toe", "arm"]); b.paint(lambda P: 0.6 * np.exp(-((X(P)[:, 1] - 288) / 20) ** 2) * (X(P)[:, 0] < 340), LIGHT, on=["trunk", "neck"])
    tree = b.skin(0.0068, 4); Z.seams(k, tree, [[(222, 280), (236, 312), (226, 350)], [(290, 272), (306, 330), (296, 388)], [(352, 292), (358, 340), (346, 400)], [(166, 292), (178, 320), (168, 352)]], 0, "body"); Z.seams(k, tree, [[(372, 336), (398, 372), (420, 420)], [(420, 372), (424, 410), (408, 450)]], 0, "hindR")
    # the head of cut ice: the crown swept back, the long upper jaw, the under jaw, the yellow blade, teeth
    ice(k, "face", FACE, "body")
    ice(k, "jaw", [(26, 420, 0.095), (34, 414, 0.11), (34, 414, 0.075), (92, 402, 0.132), (92, 402, 0.05), (128, 372, 0.128), (130, 374, 0.052), (118, 414, 0.12), (118, 414, 0.06), (72, 426, 0.105), (72, 426, 0.08)], "body", tone=0.94)
    ice(k, "horn", [(82, 344, 0.125), (84, 340, 0.05), (124, 330, 0.12), (126, 336, 0.05), (138, 362, 0.105), (138, 362, 0.055), (134, 272, 0.09), (158, 234, 0.078), (160, 240, 0.074), (152, 300, 0.08)], "body"); ice(k, "brow", [(12, 404, 0.095), (24, 390, 0.108), (22, 350, 0.095), (28, 318, 0.09), (30, 318, 0.084), (50, 362, 0.112), (48, 362, 0.065), (22, 390, 0.075)], "body")
    V, F = hull([at(*p) for p in ((36, 380, 0.13), (44, 366, 0.142), (64, 352, 0.146), (62, 288, 0.1), (56, 286, 0.094), (40, 332, 0.11), (52, 372, 0.12), (60, 340, 0.08), (40, 370, 0.08))], merge=5); k.add("yellow", (V, F), YELLOW, "body", fuse=False, surface="shell")
    for i, (x, y, L) in enumerate(((44, 402, 9), (54, 401, 12), (65, 400, 12), (76, 399, 9))):
        p = np.array(at(x, y, 0.13 - 0.0004 * (76 - x))); k.add(f"tooth{i}", outward(tube([p + (0, 0, 0.005), p - (0, 0, L * 0.5 * Q), p - (0, 0, L * Q)], [4.5 * Q, 3.6 * Q, 0.4 * Q], seg=10)), "#F6F8F8", "body", fuse=False, surface="shell")
    for i, (p, q, r) in enumerate((((132, 316), (140, 268), 13), ((164, 288), (170, 252), 12), ((188, 276), (200, 246), 12))):
        ice(k, f"spine{i}", [(p[0] - r, p[1], 0.05), (p[0] + r, p[1], 0.05), (p[0], p[1] - 4, 0.075), (p[0], p[1] - 4, 0.02), (q[0], q[1], 0.045)], "body")
    # the wings of broken ice: a flaring pane on a thick arm, clear cones at its edge; a smaller one behind the neck
    ice(k, "armpane", [(258, 292, 0.07), (260, 288, 0.0), (306, 204, 0.06), (310, 202, 0.03), (330, 262, 0.085), (330, 262, 0.0), (314, 306, 0.095), (300, 306, 0.02), (352, 226, 0.06), (352, 226, 0.02)], "wingR")
    fan(k, "paneR", [(306, 268), (336, 226), (352, 212), (376, 150), (396, 70), (406, 104), (436, 62), (470, 66), (496, 112), (512, 166), (500, 222), (460, 208), (424, 206), (372, 246), (336, 284)], (440, 142), lambda x, y: 0.05 - 0.00012 * (x - 306), "wingR", 34)
    cone(k, "coneA", (474, 96), (524, 66), 0.03, "wingR"); cone(k, "coneB", (496, 180), (548, 156), 0.028, "wingR")
    fan(k, "paneL", [(162, 172), (188, 154), (204, 192), (216, 172), (238, 226), (252, 262), (232, 276), (196, 262), (166, 218)], (200, 216), -0.075, "wingL", 24); cone(k, "coneC", (166, 188), (140, 178), -0.07, "wingL", 9)
    # the shard before the shoulder, the collar round the breast, the ice of the tail
    ice(k, "shard", [(282, 300, 0.12), (318, 300, 0.13), (318, 306, 0.095), (286, 300, 0.09), (304, 400, 0.138), (290, 432, 0.13), (276, 416, 0.128), (274, 356, 0.13), (300, 350, 0.145)], "body")
    for i, L in enumerate(([(196, 330), (206, 366), (228, 396), (258, 412)], [(258, 412), (288, 408), (316, 392)], [(330, 296), (352, 322), (364, 356), (356, 392)])):
        for j, (p, q) in enumerate(zip(L, L[1:])):
            e = unit(q[0] - p[0], q[1] - p[1], 0)[:2]; o = np.array([-e[1], e[0]]) * 11; P = []
            for c in (p, q):
                for g_ in (-1, 1):
                    h = tree.ray_cast(Vector(at(*(np.array(c) + o * g_), 0.8)), Vector(-B.N))[0]
                    if h is not None:
                        P += [np.array(h) + B.N * 0.014, np.array(h) - B.N * 0.02]
            if len(P) > 5:
                V, F = hull(P, merge=5); c = np.tile(srgb(ICELT if (i + j) % 2 else ICE), (len(V), 1)); b.add(f"collar{i}{j}", (V, F), None, "body", tint=c, fuse=False, surface="shell")
    A("tail", tube([at(412, 330, -0.045), at(444, 308, -0.055), at(460, 296, -0.06)], [36 * Q, 27 * Q, 18 * Q], seg=20, per=6), "tail", DARK)
    ice(k, "tailcap", [(438, 276, -0.02), (438, 280, -0.09), (478, 270, -0.03), (480, 274, -0.085), (492, 300, -0.055), (470, 334, -0.03), (468, 334, -0.085), (446, 322, -0.02)], "tail")
    fan(k, "tailA", [(434, 270), (438, 238), (470, 246), (500, 228), (490, 262), (478, 292), (456, 288)], (466, 262), -0.05, "tail", 22); fan(k, "tailB", [(462, 314), (492, 306), (520, 288), (508, 328), (488, 362), (462, 374), (470, 344)], (490, 330), -0.045, "tail", 22)
    ob = b.build(voxel=0.0066, smooth=4, band=0.004, wband=0.035)
    for t in ("wingR", "wingL"):
        C.share(ob, t, "body", 0.35)
    C.share(ob, "tail", "body", 0.5); C.share(ob, "legR", "body", 0.75); C.share(ob, "legL", "body", 0.75)
    return k, b, ob


def eyes(k, b):
    """The hollow eye set in the ice, on a small smooth plate before the facets."""
    EYE = [(-1.0, -0.55), (-0.3, 0.05), (0.45, 0.6), (1.0, 0.85), (0.92, 0.0), (0.4, -0.6), (-0.4, -0.85)]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); q = np.hypot((u - 0.02) / 0.56, (v + 0.06) / 0.6); c[q < 1] = srgb("#F2C92C"); c[q < 0.42] = srgb(INK); return c
    D.eyes5(b, k.name, k.eyeat, (0.0215, 0.0145), EYE, look, SOCKET, ICELT, rim=INK, rimwide=1.3, cut=(0.12, 0.5), shut=1.0, lw=0.24)


if __name__ == "__main__":
    src, out = args(); k, b, ob = kyurem(src, out); eyes(k, b); k.export(out)
