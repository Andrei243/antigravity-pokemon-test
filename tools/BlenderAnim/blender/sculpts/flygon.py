# Flygon (No. 330) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/flygon.py -- <the export's Flygon.glb> <out.glb>
# From its two pictures: a dragonfly of a dragon, hanging in the air. Two great lozenges of wings, pale green in a broad red frame;
# a slender neck, a small round face under a dark green hood that runs out in two long feelers, red goggles over its eyes;
# a pear of a body with a dark patch on each thigh, small arms held to the breast, and a banded tail that curls under it to
# a fan of three red-framed blades.
# Laid out in the 3D picture's own pixels on the plane the front camera sees (lugia.py's Board).
# For others: pane (a flat blade in a frame, on that plane).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, inside, smoothstep, unit, srgb, spline, outward, args, sibling

lu = sibling("lugia"); nk = sibling("nidoking"); ramp = nk.ramp
LIME, LIMELT, LIMEDK, GREEN, GREENLT, GREENDK = "#A9CC6C", "#C6E48C", "#7FA04A", "#3E9334", "#58AE46", "#2C6E26"
RED, REDLT, REDDK, PANE, PANELT, INK = "#DA3C56", "#F0687C", "#A62640", "#A6C865", "#BBDB7C", "#1A1417"
CLAW = [(0, "#C4C8CE"), (0.5, "#DDE1E6"), (1, "#EDEFF2")]
B = lu.Board(258, 440, 0.0021, 0.03); Q = B.q
L = lambda pts, d=0.0: [B.at(p[0], p[1], (p[2] if len(p) > 2 else 0.0) + d) for p in pts]


def pane(b, name, O, I, bone, d=0.0, slope=(0.0, 0.0), root=(258, 240), thick=0.01, edge=0.005):
    """A blade in its frame: the outline O and the pane I in it, at the depth d and leaning by slope (a pixel out, a pixel up)."""
    def at(u, v, l):
        u, v, l = (np.ravel(q) for q in np.broadcast_arrays(u, v, l)); z = d + slope[0] * np.abs(u - root[0]) * Q + slope[1] * (root[1] - v) * Q; return np.outer((u - B.X0) * Q, B.E) + np.outer((B.ground - v) * Q + B.z0, (0, 0, 1.0)) + np.outer(z + l, B.N)
    far = max(math.hypot(x - root[0], y - root[1]) for x, y in O); tone = lambda P: ramp(np.clip(np.hypot(P[:, 0] - root[0], P[:, 1] - root[1]) / far, 0, 1), [(0, LIMEDK), (0.35, PANE), (1, PANELT)]); frame = lambda P: ramp(np.clip((P[:, 1] - 90) / 200, 0, 1), [(0, REDLT), (0.35, RED), (1, RED)])
    (V, F), C = nk.fr.cushion(at, O, frame, fields=[(I, tone)], thick=thick, edge=edge, round_=12.0, step=9.0); b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, surface="skin")


WL = [(247, 236), (228, 192), (196, 144), (151, 97), (98, 104), (12, 128), (56, 178), (101, 229), (150, 225), (186, 236), (222, 254), (246, 262)]
IN = lambda O: [(258 + (x - 258) * 0.86, y) for x, y in O]                                  # folded in a little: the whole span would not fit the cell
WLI = [(236, 244), (208, 190), (182, 150), (144, 117), (90, 123), (39, 138), (74, 177), (107, 211), (160, 211), (198, 226), (228, 242)]
WR = [(270, 238), (300, 210), (336, 186), (372, 170), (408, 161), (456, 196), (501, 242), (440, 258), (376, 281), (338, 265), (300, 259), (268, 260)]
WRI = [(278, 244), (318, 211), (358, 190), (403, 180), (440, 208), (475, 238), (425, 252), (381, 265), (340, 250), (300, 247)]
FAN = [([(278, 410), (271, 368), (298, 335), (305, 374)], [(280, 398), (277, 370), (294, 349), (298, 372)]), ([(278, 409), (306, 375), (348, 373), (320, 408)], [(286, 404), (308, 381), (334, 379), (317, 402)]), ([(278, 408), (320, 409), (347, 440), (305, 442)], [(287, 412), (317, 413), (335, 434), (307, 435)])]


def add_body(b):
    A = lambda n, P, r, bone="body", c=LIME, seg=18: b.add(n, tube(L(P), [x * Q for x in r], seg=seg, per=7), c, bone)
    A("trunk", [(266, 204, 0.0), (256, 232), (236, 266), (212, 296), (186, 306)], [16, 26, 45, 53, 46], seg=32); A("neck", [(268, 166, 0.03), (271, 186, 0.015), (266, 208, 0.0)], [14, 13, 16], "head", seg=22)
    b.add("thighL", ell(B.at(172, 304, 0.06), (43 * Q, 45 * Q, 42 * Q), rot=(0, 20, 0)), LIME, "legL"); A("shinL", [(150, 326, 0.075), (143, 352, 0.085), (145, 377, 0.09)], [20, 13, 11.5], "legL"); b.add("thighR", ell(B.at(243, 318, 0.0), (36 * Q, 45 * Q, 36 * Q)), LIME, "legR"); A("shinR", [(208, 334, 0.02), (196, 356, 0.03), (187, 379, 0.035)], [20, 12.5, 11], "legR")
    A("armR", [(268, 256, 0.035), (284, 276, 0.066), (292, 284, 0.082), (302, 276, 0.09), (312, 268, 0.1)], [9, 6.5, 6.8, 6, 8.5], "armR", seg=14); A("armL", [(238, 250, 0.075), (238, 270, 0.1), (244, 277, 0.112), (254, 265, 0.125), (260, 262, 0.13)], [9, 6.8, 6.8, 6, 8.5], "armL", seg=14)
    for t, P in (("R", ((321, 258), (322, 267), (322, 276))), ("L", ((265, 258), (270, 267), (257, 271)))):
        o = np.array([312, 268, 0.1]) if t == "R" else np.array([260, 262, 0.13])
        for i, (x, y) in enumerate(P):
            e = B.at(x, y, o[2] + 0.012); d = unit(*(e - B.at(*o))); nk.talon(b, f"claw{t}{i}", "arm" + t, e - d * 0.004, d, 0.0235, 0.0095, stops=CLAW)


def add_tail(b):
    P = [(172, 306, -0.02), (134, 322, -0.03), (118, 350, -0.03), (120, 380, -0.02), (142, 408, -0.01), (174, 426, 0.0), (210, 431, 0.0), (248, 424, 0.0), (282, 408, 0.0)]; S = spline(L(P), n=121); t = np.linspace(0, 1, 121); R = np.interp(t, np.linspace(0, 1, 9), [36, 27, 24.5, 21, 17.5, 14, 11, 8, 2.5]) * Q
    C = np.tile(srgb(LIME), (121, 1)); C = C * (1 - 0.25 * smoothstep(0.1, 0.6, t))[:, None] + srgb(LIMEDK) * (0.25 * smoothstep(0.1, 0.6, t))[:, None]
    for a, e in ((0.2, 0.31), (0.44, 0.53), (0.66, 0.74), (0.88, 1.01)):
        C[(t >= a) & (t < e)] = srgb(GREEN)
    (V, F), _ = nk.rh.turned(S, R, C, 26); C = np.repeat(C, 26, 0); b.add("tail", (V, F), None, "tail", tint=np.concatenate([C, C[:1], C[-1:]]), fuse=False, surface="skin")
    for i, (O, I) in enumerate(FAN):
        pane(b, f"fan{i}", O, I, "tail", d=0.004 * (i - 1), slope=(0.0, 0.0), root=(278, 409), thick=0.0075, edge=0.004)


def add_head(b):
    H = lambda X, Y, d: B.at(X, Y, 0.045 + d); b.add("skull", ell(H(265, 142, 0), (27 * Q, 29 * Q, 31 * Q)), LIME, "head"); b.add("muzzle", ell(H(262, 160, 0.032), (22 * Q, 20 * Q, 16 * Q)), LIME, "head"); b.add("hood", ell(H(266, 128, 0.0), (25 * Q, 30 * Q, 25 * Q)), GREEN, "head")
    for i, P in enumerate(([(262, 122, 0.0), (274, 102, -0.012), (312, 86, -0.03), (366, 77, -0.045), (428, 77, -0.055)], [(272, 124, 0.02), (296, 107, 0.02), (342, 95, 0.016), (398, 92, 0.01), (458, 110, 0.004)])):
        b.add(f"feeler{i}", tube([H(*p) for p in P], [20 * Q, 15 * Q, 9.5 * Q, 6.5 * Q, 2.6 * Q], seg=18, per=8), GREEN, "head")
    for s, X in ((1, 293), (-1, 238)):
        b.add(f"goggle{s}", ell(H(X, 145, 0.006), (17 * Q, 24 * Q, 26 * Q)), RED, "head")
    b.paint(lambda P: inside(B.back(P)[0][:, 1] - 154, 1.2) * (B.back(P)[1] > -0.4), GREEN, on=["skull", "hood"])


EYE = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]


def look(u, v):
    c = np.tile(srgb(RED), (len(u), 1)); w = np.hypot((u + 0.18) / 0.62, (v + 0.3) / 0.5) < 0.86; w &= v < 0.02 + 0.35 * u + 0.12; c[w] = srgb("#EFD9DC"); c[np.hypot((u + 0.3) / 0.27, (v + 0.32) / 0.42) < 1] = srgb(INK); c[np.abs(v - 0.1 - 0.35 * u) < 0.07 * (np.abs(u + 0.15) < 0.72)] = srgb("#6E1428"); c[np.hypot((u - 0.1) / 0.34, (v - 0.62) / 0.24) < 1] = srgb("#F9C3CB")
    return c


def flygon(src, out):
    k = Kit(src, coat="skin"); b = nk.Titan(k); b.hide = LIME; add_body(b); add_tail(b); add_head(b)
    for x in (255, 266):
        o = B.at(x, 160, 0.3); q = B.at(x, 160, 0.045 + 0.032 + 19 * Q * math.sqrt(1 - ((x - 262) / 22) ** 2)); b.add(f"nostril{x}", ell(q, (0.0042, 0.0042, 0.0036), sub=2), "#4C5F28", "head", fuse=False)
    pane(b, "wingL", IN(WL), IN(WLI), "wingL", d=-0.055, slope=(-0.05, 0.0)); pane(b, "wingR", IN(WR), IN(WRI), "wingR", d=-0.055, slope=(-0.05, 0.0))
    b.paint(lambda P: 0.5 * smoothstep(0.36, 0.16, P[:, 2]), LIMEDK, on=["trunk", "thigh", "shin"]); b.paint(lambda P: 0.4 * smoothstep(0.4, 0.62, P[:, 2]), LIMELT, on=["trunk", "neck", "muzzle"])
    b.paint(lambda P: inside(B.back(P)[0][:, 1] * -1 + 366 - 0.18 * (B.back(P)[0][:, 0] - 145), 1.5), GREEN, on=["shin"])
    patch = lambda O, near: (lambda P: inside(lu.apart(B.back(P)[0], O) * Q, 0.0035) * ((B.back(P)[1] - near) > 0)); b.paint(patch([(156, 280), (164, 268), (186, 265), (203, 270), (205, 284), (196, 317), (180, 314), (162, 300)], 0.05), GREEN, on=["thighL", "trunk"]); b.paint(patch([(276, 282), (290, 290), (288, 330), (262, 326), (270, 306)], -0.3), GREEN, on=["thighR", "trunk"])
    b.paint(lambda P: inside(np.hypot((B.back(P)[0][:, 0] - 180) / 26, (B.back(P)[0][:, 1] - 290) / 27) - 1, 0.12) * (B.back(P)[1] < -0.06), GREEN, on=["trunk", "thigh"])
    b.build(voxel=0.0068, smooth=4, band=0.004, wband=0.025)
    V, F, _ = k.surfaces[k.name]; T = BVHTree.FromPolygons(V.tolist(), F); E = []
    for s, X in ((1, 296), (-1, 235)):
        n = unit(*(B.N * 0.86 + B.E * s * 0.62)); p = nk.hit(T, B.at(X, 146, 0.05) + n * 0.4, -n)[0]; E.append((p, n))
    nk.eyes5(b, k.name, E, (0.033, 0.044), EYE, look, RED, "#4A0E1C", cut=(0.25, 0.5), shut=0.8, lw=0.2)
    k.export(out)


if __name__ == "__main__":
    flygon(*args())
