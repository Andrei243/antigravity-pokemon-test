# Druddigon (No. 621) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/druddigon.py -- <the export's Druddigon.glb> <out.glb>
# From its two pictures: a cave dragon caught coming out. A red rock of a head that bites, a blue hide set all over with red
# thorns, yellow plates down the front like steps, torn wings too small for it and one claw reaching. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BLUE, BLUELT, BLUEDK, RED, REDLT, REDDK, GOLD, GOLDDK, MOUTH, WHITE, INK = "#2C84A8", "#62B4D2", "#1A566E", "#D23A54", "#EE7A8A", "#8E2036", "#F2C862", "#BE9238", "#F0A8A0", "#FAFAF6", "#17131A"
B = L_.Short(290, 548, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def stone(b, n, P, bone, base, light, dark, merge=3, surface="shell"):
    """A block with flat faces from its corners, each face shaded by the way it looks."""
    V, F = hull(P, merge=merge); V = np.array(V); K = np.zeros((len(V), 3)); L = unit(*(N * 0.55 - E * 0.25 + UP * 0.6))
    for f in F:
        q = V[list(f)]; m = np.cross(q[1] - q[0], q[2] - q[0]); a = float(np.clip((m / max(1e-12, np.linalg.norm(m))) @ L, -1, 1)); K[list(f)] = srgb(base) * (1 - abs(a)) + srgb(light if a > 0 else dark) * abs(a)
    b.add(n, (V, F), None, bone, tint=K, fuse=False, surface=surface)


def sharp(P, f=0.12):
    """A line's corners kept: each is two points close by."""
    P = [np.array(p, float) for p in P]; O = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]): O += [p + (a - p) * f, p + (c - p) * f]
    return O + [P[-1]]


def ringed(c, rs, zs, n=10, q=0.2, sq=1.0):
    return [np.array(c) + (E * math.cos(a) + N * math.sin(a) * sq) * r * Q - UP * z * Q for r, z in zip(rs, zs) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1] + q]


def druddigon(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BLUE: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(262, 292, 0.0), (302, 336, 0.0), (326, 384, 0.0)], [58, 68, 72], 40)); A("belly", ell(at(326, 402, 0.0), (74 * Q, 72 * Q, 66 * Q), sub=5)); A("neck", T([(212, 270, 0.0), (250, 286, 0.0)], [46, 54], 32), "head"); A("tail", T([(362, 404, -0.02), (426, 414, -0.035), (484, 396, -0.045), (546, 344, -0.05)], [62, 46, 28, 1.5], 32), "tail")
    A("skull", ell(at(166, 236, 0.0), (60 * Q, 54 * Q, 46 * Q), sub=5), "head", RED); A("snout", T([(140, 238, 0.0), (106, 236, 0.0), (82, 236, 0.0)], [44, 34, 24], 28), "head", RED); A("jaw", T([(176, 278, 0.0), (150, 304, 0.0), (128, 316, 0.0)], [40, 27, 19], 26), "head", RED)
    def thorn(n, p, q, r, bone, col=RED):
        p, q = np.array(p), np.array(q); d = unit(*(q - p)); s = unit(*np.cross(d, N * 0.8 + UP * 0.3 + E * 0.2)); t = np.cross(d, s); stone(b, n, [p + (s * math.cos(a) + t * math.sin(a) * 0.7) * r * Q for a in np.linspace(0, 2 * math.pi, 6)[:-1]] + [q], bone, col, REDLT, REDDK, 2)
    # the crags of its head
    for i, (x, y, u, v, r) in enumerate(((92, 222, 74, 190, 15), (110, 214, 100, 184, 16), (132, 206, 130, 180, 17), (156, 202, 168, 174, 18), (184, 206, 214, 168, 20), (206, 226, 244, 208, 20), (216, 250, 256, 246, 20), (212, 274, 250, 284, 20), (196, 294, 222, 316, 18), (78, 238, 66, 224, 12), (130, 326, 108, 338, 13), (150, 322, 146, 342, 13), (174, 312, 180, 334, 14))):
        for s in ((0,) if i in (0, 1, 2, 9, 10, 11) else (1, -1)):
            z = 0.045 * s if i < 5 else 0.06 * s; thorn(f"crag{i}{s}", at(x, y + 4, z * 0.8), at(u, v, z * 1.5), r, "head")
    # steps of gold down its front
    for i, (x, y, r) in enumerate(((216, 296, 32), (228, 318, 36), (240, 342, 40), (252, 366, 44), (264, 392, 46), (278, 416, 44))):
        d = unit(*(np.array(at(278, 416, 0.0)) - np.array(at(216, 296, 0.0)))); s = N; t = np.cross(d, s); t = t if t @ E < 0 else -t; o = np.array(at(x, y, 0.0)) + t * 2 * Q; P = [o + (t * math.cos(a) * 1.0 + s * math.sin(a) * 1.35) * r * Q * w + d * z * Q for w, z in ((0.92, -12), (1.06, 8), (0.7, 14)) for a in np.linspace(-1.75, 1.75, 9)]; stone(b, f"step{i}", P, "body", GOLD, "#FCE6A4", GOLDDK, 2)
    # the wings, torn
    pad(b, B, "wingR", [(318, 268), (336, 214), (358, 206), (362, 188), (386, 190), (430, 136), (470, 164), (542, 168), (506, 206), (498, 250), (452, 244), (432, 296), (384, 272), (346, 282)], lambda u, v: -0.02 + 0.00035 * (u - 318), BLUE, "wingR", thick=0.018, fields=[([(330, 262), (432, 142), (438, 146), (338, 268)], BLUEDK), ([(330, 262), (536, 170), (538, 174), (334, 268)], BLUEDK)]); pad(b, B, "wingL", [(300, 262), (306, 206), (290, 208), (300, 172), (266, 134), (240, 94), (218, 132), (172, 128), (198, 160), (196, 186), (218, 190), (236, 226), (262, 250)], lambda u, v: -0.10 - 0.0004 * (300 - u), BLUE, "wingL", thick=0.018, fields=[([(290, 250), (238, 104), (242, 102), (298, 246)], BLUEDK)])
    # arms and legs
    def claws(n, p, dr, bone, r=12, L=34, sp=0.024):
        p = np.array(p); d = unit(*dr); s = unit(*np.cross(d, UP * 0.4 + N * 0.5)) if abs(d @ UP) > 0.5 else unit(*np.cross(d, UP))
        for i in (-1, 0, 1):
            v = unit(*(d + s * i * 0.42)); J(f"claw{n}{i}", tube([p + s * i * sp - v * 8 * Q, p + s * i * sp + v * L * 0.45 * Q + UP * 0.002, p + s * i * sp + v * L * Q - UP * 8 * Q], [r * Q, r * 0.8 * Q, 0.8 * Q], seg=16, per=7), bone, WHITE, "shell")
    A("armL", T([(262, 318, -0.07), (202, 364, -0.055), (134, 402, -0.03), (74, 418, -0.02)], [38, 31, 24, 24], 28), "armL"); claws("L", at(54, 424, -0.018), -E * 0.95 + N * 0.1, "armL", 14, 36); J("thumbL", T([(70, 408, -0.01), (62, 388, -0.006), (56, 366, -0.006)], [13, 11, 0.8], 16), "armL", WHITE, "shell")
    A("armR", T([(330, 330, 0.09), (352, 382, 0.13), (346, 430, 0.16), (316, 470, 0.175)], [42, 32, 27, 26], 28), "armR"); claws("R", at(306, 488, 0.18), -UP * 0.75 - E * 0.55 + N * 0.1, "armR", 13, 34)
    for n, L, d in (("R", [(360, 440, 0.05), (400, 470, 0.07), (396, 512, 0.09)], 0.10), ("L", [(268, 440, -0.05), (218, 456, -0.07), (212, 494, -0.05)], -0.04)):
        A("leg" + n, T(L, [58, 46, 30], 30), "leg" + n); x, y, _ = L[2]; A("foot" + n, T([(x, y + 8, d), (x - 18, y + 18, d + 0.02)], [28, 20], 24), "leg" + n); claws("f" + n, at(x - 22, y + 20, d + 0.03), -E * 0.6 + N * 0.75, "leg" + n, 13, 30, 0.032)
    # thorns set over the hide
    for i, (x, y, z, u, v, w, r, bn) in enumerate(((300, 292, 0.105, 310, 262, 0.15, 19, "body"), (366, 376, 0.15, 398, 364, 0.18, 16, "armR"), (362, 420, 0.175, 398, 406, 0.20, 16, "armR"), (344, 458, 0.19, 368, 452, 0.215, 14, "armR"), (404, 366, 0.0, 410, 318, 0.0, 18, "tail"), (440, 364, -0.015, 452, 304, -0.02, 18, "tail"), (472, 368, -0.03, 486, 314, -0.035, 16, "tail"), (504, 356, -0.04, 520, 316, -0.045, 12, "tail"), (420, 456, 0.105, 446, 440, 0.125, 16, "legR"), (418, 500, 0.115, 438, 490, 0.13, 13, "legR"), (186, 350, -0.045, 172, 320, -0.04, 15, "armL"), (150, 376, -0.03, 134, 350, -0.025, 13, "armL"), (112, 390, -0.02, 98, 368, -0.015, 12, "armL"), (340, 300, -0.10, 362, 280, -0.14, 18, "body"), (376, 336, -0.08, 404, 320, -0.11, 17, "body"))):
        thorn(f"thorn{i}", at(x, y, z), at(u, v, w), r, bn)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "snout", "jaw", "neck"]; OP = [(92, 262), (128, 256), (166, 258), (184, 270), (176, 296), (150, 306), (132, 300), (142, 282), (120, 272)]; b.paint(lambda P: 0.45 * smoothstep(0.02, -0.12, dep(P)), BLUEDK, on=["chest", "belly", "tail", "leg"]); b.paint(lambda P: 0.45 * smoothstep(430, 520, X(P)[:, 1]), BLUEDK, on=["belly", "leg"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 0] + 0.35 * (X(P)[:, 1] - 260) - 226), RED, on=["neck", "skull"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), OP)), MOUTH, on=HD)
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        for i, (x, y, l, r) in enumerate(((104, 258, 20, 8), (128, 254, 14, 6), (152, 256, 14, 6), (138, 304, -20, 8), (164, 298, -14, 6))):
            h = tree.ray_cast(Vector(np.array(at(x, y + l * 0.4, 0.0)) + N * 0.35 * s), Vector(-N * s))[0]; h = np.array(h); J(f"fang{s}{i}", tube([h - N * s * 0.006 + UP * l * 0.5 * Q, h + N * s * 0.004, h + N * s * 0.002 - UP * l * 0.8 * Q], [r * Q, r * 0.75 * Q, 0.7 * Q], seg=12, per=6), "head", WHITE, "shell")
    b.build(voxel=0.0068, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-1.0, -0.45), (-0.2, 0.2), (0.7, 0.75), (1.0, 0.8), (0.75, -0.35), (0.2, -0.9), (-0.6, -0.85)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); q = np.hypot((u + 0.05) / 0.42, (v + 0.15) / 0.62); c[q < 1] = srgb(GOLD); c[np.hypot((u + 0.05) / 0.12, (v + 0.15) / 0.45) < 1] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(144, 232, 0.0), N * 0.95 - E * 0.2 + UP * 0.12), (at(144, 232, 0.0), -N * 0.95 - E * 0.2 + UP * 0.12)], (0.0345, 0.0245), EYE, look, RED, rimwide=1.12, cut=(0.2, 0.5), shut=0.95, lw=0.22); k.export(out)


if __name__ == "__main__":
    druddigon(*args())
