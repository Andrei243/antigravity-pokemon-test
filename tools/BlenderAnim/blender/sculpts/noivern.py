# Noivern (No. 715) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/noivern.py -- <the export's Noivern.glb> <out.glb>
# From its two pictures: a wyvern built round its ears. Two great cups of sound on a small red-nosed face, a ruff of white, wings of
# violet hung from long black fingers and jade at the armpits, red claws at every end of it. In the picture's pixels (560)
# on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, VIOLET, VIOLETLT, VIOLETDK, JADE, JADEDK, RED, REDDK, CREAM, CREAMDK, YEL, INK = "#574C54", "#7E727C", "#362E34", "#8E66B4", "#B492D6", "#5E3E80", "#4CB69C", "#2A7E68", "#CE3A3A", "#8E2228", "#F2EEE6", "#C8C0B4", "#F4D23A", "#17131A"
B = L_.Short(275, 546, 0.0018, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def soft(P, n=2):
    """An outline with its corners rounded off."""
    P = [np.array(p, float) for p in P]
    for _ in range(n): P = [q for a, c in zip(P, P[1:] + P[:1]) for q in (a * 0.75 + c * 0.25, a * 0.25 + c * 0.75)]
    return [tuple(p) for p in P]


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def noivern(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(248, 316, 0.0), (252, 360, 0.0), (268, 410, 0.0)], [52, 54, 50], 38)); A("hips", ell(at(282, 420, 0.0), (52 * Q, 44 * Q, 42 * Q), sub=5)); A("neck", T([(242, 312, 0.0), (216, 278, 0.0), (194, 262, 0.0)], [38, 28, 32], 30), "head"); A("head", ell(at(192, 254, 0.0), (44 * Q, 42 * Q, 46 * Q), sub=5), "head"); A("snout", T([(178, 268, 0.0), (158, 286, 0.0), (148, 296, 0.0)], [32, 24, 16], 26), "head"); J("nose", T([(178, 238, 0.0), (160, 258, 0.0), (144, 282, 0.0), (140, 296, 0.0)], [7, 13, 17, 10], 24), "head", RED, "shell")
    # the ears: cups with rings within, tipped with points
    for t, c, d_, tp in (("L", (174, 214, -0.045), -E * 0.42 + N * 0.86 - UP * 0.05, (212, 160, -0.05)), ("R", (222, 222, 0.055), E * 0.10 + N * 0.95 - UP * 0.05, (268, 168, 0.045))):
        o = np.array(at(*c)); d = unit(*d_); up = unit(*(np.array(at(*tp)) - o)); up = unit(*(up - d * (up @ d))); s = np.cross(d, up); oval = lambda r, z, n_=40: [o + (s * math.cos(a) * r * 0.62 + up * math.sin(a) * r) * Q + d * z * Q for a in np.linspace(0, 2 * math.pi, n_ + 1)[:-1]]
        J("cup" + t, hull(oval(50, 4) + oval(54, -4) + oval(44, -22) + oval(22, -34), merge=6), "ear" + t, BROWN, "fur"); J("tip" + t, T([(c[0] + (tp[0] - c[0]) * 0.55, c[1] + (tp[1] - c[1]) * 0.55, c[2] - 0.012), ((c[0] * 0.2 + tp[0] * 0.8) - 2, (c[1] * 0.2 + tp[1] * 0.8), tp[2] - 0.012), (*tp[:2], tp[2] - 0.012)], [26, 13, 0.9], 22), "ear" + t, BROWN, "fur")
        for i, (r, z, col) in enumerate(((44, 6.2, JADE), (27, 8.0, JADEDK), (20, 9.6, JADE), (9, 11.0, INK))): J(f"ring{t}{i}", hull(oval(r, z - 3) + oval(r, z), merge=3), "ear" + t, col, "shell")
    # ruff
    shag(J, "ruff", at(246, 300, 0.0), -UP * 0.8 + E * 0.1, 46 * Q, 15, 0.062, "body", CREAM, lift=0.9, seed=3); shag(J, "ruffb", at(244, 288, 0.0), -UP * 0.4 + E * 0.35, 40 * Q, 13, 0.056, "body", CREAM, lift=1.4, seed=6); [J(f"mane{i}", T([(254, 296, z * 0.6), ((254 + u) / 2, (290 + v) / 2, z), (u, v, z)], [22, 15, 0.9], 18), "body", CREAM, "fur") for i, (u, v, z) in enumerate(((306, 238, 0.0), (322, 262, 0.035), (332, 288, 0.0), (322, 308, 0.04), (322, 262, -0.035), (320, 308, -0.04), (290, 236, 0.03)))]
    # wings: arm, fingers, the skin between them
    nw = lambda G: [nw(p) if isinstance(p[0], (tuple, list)) else (275 + (p[0] - 275) * 0.86, *p[1:]) for p in G] if isinstance(G, list) else tuple(nw([p])[0] if isinstance(p, tuple) else p for p in G)
    def wing(t, arm, panel, violet, spikes, claws, jade, d0, s):
        arm, panel, violet, spikes, claws = (nw(g_) for g_ in (arm, panel, violet, spikes, claws))
        f = lambda u, v: d0 + s * 0.00045 * abs(u - 250); A("arm" + t, T([(*p, f(*p)) for p in arm], [22, 16, 13, 14][:len(arm)], 22), "wing" + t); pad(b, B, "skin" + t, panel, f, BROWN, "wing" + t, thick=0.018); pad(b, B, "sail" + t, violet, lambda u, v: f(u, v) + 0.004, VIOLET, "wing" + t, thick=0.020, fields=[([violet[0], violet[1], violet[2], violet[-2], violet[-1]], VIOLETLT)])
        for i, (p, q, r) in enumerate(spikes): J(f"spike{t}{i}", T([(*p, f(*p) + 0.006), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, f(*q) + 0.008), (*q, f(*q) + 0.004)], [r, r * 0.8, 0.8], 16), "wing" + t, BROWN, "fur")
        for i, (p, q) in enumerate(claws): J(f"claw{t}{i}", T([(*p, f(*p) + 0.008), ((p[0] + q[0]) / 2 + 1, (p[1] + q[1]) / 2, f(*p) + 0.018), (*q, f(*p) + 0.014)], [7.5, 6.5, 0.8], 16), "wing" + t, RED, "shell")
        pad(b, B, "jade" + t, jade, d0 - 0.022, JADE, "body", thick=0.014)
    wing("L", [(216, 336), (156, 338), (112, 372), (90, 456)], [(196, 324), (150, 332), (116, 330), (92, 330), (78, 380), (72, 466), (104, 468), (118, 408), (150, 372), (196, 350)], [(58, 182), (34, 214), (18, 262), (14, 320), (30, 392), (60, 452), (78, 472), (84, 400), (82, 330), (72, 250)], [((88, 356), (80, 220), 10), ((108, 348), (112, 244), 10)], [((78, 458), (72, 506)), ((88, 462), (92, 508)), ((98, 460), (108, 500))], [(166, 352), (216, 344), (232, 392), (200, 374)], -0.05, -1)
    wing("R", [(284, 330), (352, 312), (420, 330), (392, 446)], [(284, 314), (320, 318), (372, 298), (424, 290), (470, 290), (478, 300), (444, 372), (412, 430), (402, 470), (370, 470), (358, 420), (330, 388), (300, 360)], [(552, 162), (520, 196), (490, 250), (466, 310), (430, 384), (400, 466), (440, 436), (490, 384), (528, 308), (546, 236)], [((424, 330), (440, 206), 11), ((462, 330), (502, 200), 11)], [((376, 462), (362, 510)), ((388, 466), (382, 514)), ((398, 462), (402, 506))], [(286, 352), (330, 372), (316, 398), (286, 394)], 0.05, 1)
    # legs, the barbed tail
    for t, L, FT, d in (("L", [(252, 424, -0.03), (204, 436, -0.04), (190, 452, -0.04), (212, 484, -0.04)], ((172, 508), (188, 516), (206, 512)), -0.04), ("R", [(300, 418, 0.03), (356, 456, 0.05), (398, 476, 0.05), (404, 512, 0.05)], ((396, 540), (412, 546), (428, 536)), 0.05)):
        A("leg" + t, T(L, [40, 28, 18, 13], 28), "leg" + t); x, y, _ = L[3]
        for i, (u, v) in enumerate(FT): z = d + 0.022 * (1 - abs(i - 1)) + 0.03; J(f"toe{t}{i}", T([(x, y, d), ((x + u) / 2, (y + v) / 2, z), (u, v - 4, z)], [12, 10, 9], 18), "leg" + t, BROWN, "fur"); J(f"nail{t}{i}", T([((x + u * 2) / 3, (y + v * 2) / 3 - 4, z + 0.008), (u, v - 4, z + 0.01), (u + (u - x) * 0.12, v + 5, z + 0.004)], [6, 9, 1], 16), "leg" + t, RED, "shell")
    A("tail", T([(306, 424, -0.045), (376, 440, -0.09), (440, 442, -0.12), (482, 446, -0.13), (524, 468, -0.14)], [30, 15, 10, 9, 0.9], 22), "tail"); [J(f"barb{i}", T([(x, y, -0.125), (x + 10, y - 10, -0.125), (u, v, -0.125)], [9, 7, 0.8], 14), "tail", BROWN, "fur") for i, (x, y, u, v) in enumerate(((466, 440, 474, 406), (492, 450, 506, 424), (478, 448, 494, 478)))]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(222, 322), (262, 322), (292, 372), (308, 420), (290, 450), (258, 446), (236, 402), (224, 360)], 0.0), VIOLET, on=["chest", "hips"]); b.paint(lambda P: 0.35 * smoothstep(0.02, -0.12, dep(P)), BROWNDK, on=["chest", "hips", "leg"]); b.paint(lambda P: 0.8 * smoothstep(-1.5, 1.5, X(P)[:, 1] - 288 + 0.35 * (X(P)[:, 0] - 160)) * (X(P)[:, 0] < 190), VIOLETDK, on=["snout"])
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.032)
    EYE = [(-0.95, -0.35), (0.0, 0.35), (0.95, 0.7), (0.9, 0.0), (0.4, -0.75), (-0.35, -0.8)]
    def look(u, v):
        c = np.tile(srgb(YEL), (len(u), 1)); c[np.hypot((u - 0.02) / 0.13, (v + 0.05) / 0.5) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(178, 276, 0.0), N * 0.92 - E * 0.4), (at(178, 276, 0.0), -N * 0.92 - E * 0.4)], (0.030, 0.026), EYE, look, BROWNLT, rimwide=1.05, cut=(0.2, 0.3), shut=0.95, lw=0.24); k.export(out)


if __name__ == "__main__":
    noivern(*args())
