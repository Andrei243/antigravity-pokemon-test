# Coalossal (No. 839) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/coalossal.py -- <the export's Coalossal.glb> <out.glb>
# From its two pictures: a walking coal seam. Black rock in slabs at chest and thigh, a stub of a square jaw with the furnace showing behind
# broken teeth, a long shard at one shoulder, and on its back a burning heap of coal piled to a point. In the picture's
# pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
ROCK_, ROCKLT, ROCKDK, COAL, COALLT, COALDK, FIRE, FIRELT, EMBER, WHITE, RED, INK = "#54504E", "#827C78", "#2E2B2B", "#3A3030", "#6A4A44", "#221B1C", "#F0421C", "#FFB02E", "#8E1C18", "#FAFAF6", "#D83A2A", "#17131A"
B = L_.Short(276, 546, 0.00178, 0.88); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def rock(J, n, c, r, bone, base, light, dark, seed, count=15, up=1.0):
    """A boulder: a hull of points scattered on an ellipsoid, each face in its own light."""
    rs = np.random.RandomState(seed); i = np.arange(count) + 0.5; h = 1 - 2 * i / count; a = i * 2.39996 + rs.rand() * 6; s = np.sqrt(1 - h * h); D = np.stack([s * np.cos(a), s * np.sin(a), h], 1) + rs.normal(0, 0.13, (count, 3)); D = D / np.linalg.norm(D, axis=1)[:, None]
    stone(J, n, [np.array(c) + E * d[0] * r[0] * Q + N * d[1] * r[1] * Q + UP * d[2] * r[2] * Q for d in D], bone, base, light, dark, 6)


def coalossal(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ROCK_: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]; R_ = lambda n, x, y, d, rx, ry, rd, bone, seed, count=15: rock(b, n, at(x, y, d), (rx, rd, ry), bone, ROCK_, ROCKLT, ROCKDK, seed, count)
    A("body", ell(at(258, 350, -0.02), (112 * Q, 96 * Q, 124 * Q), sub=5), "body", ROCKDK); A("jawb", ell(at(218, 210, 0.07), (42 * Q, 34 * Q, 34 * Q), sub=4), "head", ROCKDK)
    # slabs of the trunk
    for i, (G, d) in enumerate((([(176, 278), (236, 266), (244, 330), (232, 366), (180, 364), (166, 320)], 0.135), ([(246, 266), (312, 262), (330, 300), (314, 358), (250, 366), (244, 320)], 0.135), ([(204, 382), (270, 372), (312, 380), (318, 420), (296, 462), (232, 466), (200, 430)], 0.15), ([(150, 300), (176, 300), (180, 372), (200, 392), (190, 440), (150, 410), (140, 350)], 0.075), ([(326, 280), (356, 290), (362, 360), (330, 392), (314, 370), (330, 320)], 0.075))): m_ = np.mean(G, axis=0); stone(b, f"slab{i}", P3([(x, y, d) for x, y in G] + [(x + (x - m_[0]) * 0.10, y + (y - m_[1]) * 0.10, d - 0.10) for x, y in G] + [(m_[0] - 8, m_[1] - 10, d + 0.030)]), "body", ROCK_, ROCKLT, ROCKDK, 3)
    R_("back", 262, 330, -0.10, 104, 112, 70, "body", 5, 20); R_("rump", 262, 440, -0.05, 104, 56, 92, "body", 9, 18)
    R_("ribR", 338, 322, 0.045, 38, 60, 60, "body", 8); R_("ribL", 170, 330, 0.03, 36, 56, 60, "body", 7); R_("mid", 246, 370, 0.075, 40, 30, 36, "body", 12)
    # shoulders with their shards, the arms
    R_("shR", 392, 214, 0.0, 56, 58, 54, "body", 3, 17); R_("shR2", 356, 236, 0.03, 40, 40, 46, "body", 14); stone(b, "shard", P3([(370, 200, 0.055), (426, 198, 0.050), (372, 196, -0.05), (424, 190, -0.05), (404, 100, 0.030), (438, 96, 0.026), (406, 100, -0.03), (436, 96, -0.03), (420, 54, 0.012), (434, 58, 0.010), (424, 54, -0.012), (396, 130, 0.045)]), "body", ROCK_, ROCKLT, ROCKDK, 3)
    R_("shL", 164, 246, -0.01, 34, 50, 50, "body", 21); stone(b, "earL", P3([(146, 226, 0.04), (190, 226, 0.03), (146, 226, -0.06), (190, 226, -0.06), (150, 146, 0.02), (186, 150, 0.02), (152, 146, -0.05), (184, 150, -0.05), (142, 190, 0.0), (194, 190, 0.0)]), "body", ROCK_, ROCKLT, ROCKDK, 3)
    R_("upR", 424, 250, 0.03, 34, 34, 34, "armR", 31); R_("foreR", 450, 278, 0.06, 40, 36, 38, "armR", 32); [R_(f"finR{i}", x, y, d, 15, 19, 14, "armR", 40 + i, 11) for i, (x, y, d) in enumerate(((478, 306, 0.075), (462, 316, 0.095), (440, 318, 0.10), (424, 300, 0.10)))]; R_("upL", 142, 284, 0.03, 32, 34, 34, "armL", 33); R_("foreL", 114, 306, 0.06, 40, 36, 38, "armL", 34); [R_(f"finL{i}", x, y, d, 15, 18, 14, "armL", 50 + i, 11) for i, (x, y, d) in enumerate(((84, 324, 0.07), (96, 338, 0.09), (116, 342, 0.10), (136, 326, 0.10)))]
    # legs
    R_("thR", 386, 398, 0.05, 66, 76, 62, "legR", 61, 20); R_("shinR", 384, 470, 0.05, 44, 36, 44, "legR", 62); R_("thL", 168, 416, 0.03, 50, 66, 56, "legL", 63, 20); R_("shinL", 178, 474, 0.035, 38, 34, 40, "legL", 64)
    for t, x, y, d in (("R", 384, 510, 0.06), ("L", 172, 500, 0.045)): R_("foot" + t, x, y, d, 54, 24, 46, "leg" + t, 70, 17); [R_(f"toe{t}{i}", x - 44 + 29 * i, y + 16, d + 0.070 - 0.006 * abs(i - 1.5), 17, 14, 17, "leg" + t, 74 + i, 11) for i in range(4)]
    # the head: a brow and a jaw with the furnace between
    stone(b, "brow", P3([(168, 188, 0.12), (184, 152, 0.10), (236, 138, 0.09), (262, 156, 0.075), (268, 206, 0.07), (178, 206, 0.185), (232, 208, 0.185), (184, 164, 0.17), (236, 156, 0.165), (172, 196, 0.17), (244, 196, 0.175), (258, 176, 0.13), (190, 150, 0.02), (250, 150, 0.0)]), "head", ROCK_, ROCKLT, ROCKDK, 2); stone(b, "jaw", P3([(178, 246, 0.17), (184, 262, 0.15), (236, 262, 0.15), (250, 236, 0.17), (180, 240, 0.195), (240, 240, 0.195), (270, 214, 0.08), (262, 250, 0.06), (180, 250, 0.09), (200, 264, 0.18), (228, 264, 0.18)]), "head", ROCK_, ROCKLT, ROCKDK, 2); R_("cheek", 264, 210, 0.075, 24, 38, 36, "head", 90)
    J("maw", ell(at(212, 224, 0.126), (42 * Q, 32 * Q, 19 * Q), sub=4), "head", FIRELT, "skin"); [J(f"tooth{i}", hull(P3([(x - w, y, 0.196), (x + w, y, 0.196), (x + 1, y + h, 0.190), (x - w, y, 0.170), (x + w, y, 0.170)]), merge=1), "head", ROCKDK, "shell") for i, (x, y, w, h) in enumerate(((190, 206, 6, 14), (208, 207, 6, 9), (226, 208, 6, 15), (198, 242, 6, -14), (218, 242, 6, -10), (234, 240, 5, -13)))]
    # the burning heap
    for i, (y, r) in enumerate(((190, 66), (150, 56), (110, 40), (72, 24), (44, 12))): J(f"fire{i}", ell(at(290 + i, y, -0.055), (r * Q, r * Q, 30 * Q), sub=4), "body", FIRE if i < 3 else EMBER, "skin")
    rs = np.random.RandomState(4); lev = 13
    for j in range(lev):
        y = 206 - j * 14.6; r = 80 * (1 - j / (lev - 0.4)) ** 0.82; n_ = max(1, int(r * 6.28 / 23)); 
        for i in range(n_):
            a = (i + 0.5 * (j % 2) + 0.25 * rs.rand()) * 2 * math.pi / n_; w = 10.5 + 4 * rs.rand(); hot = rs.rand() < 0.26 - 0.015 * j; c = np.array(at(290 + j * 0.3, y + 4 * rs.rand(), -0.055)) + (E * math.cos(a) + N * math.sin(a)) * r * Q; rock(b, f"coal{j}_{i}", c, (w, w, w * 0.92), "body", EMBER if hot else COAL, FIRE if hot else COALLT, "#5A1414" if hot else COALDK, 100 + 31 * j + i, 9)
    A("eyeR", ell(at(228, 178, 0.172), (19 * Q, 11 * Q, 15 * Q), sub=4), "head", ROCK_); A("eyeL", ell(at(186, 180, 0.172), (15 * Q, 11 * Q, 14 * Q), sub=4), "head", ROCK_)
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.build(voxel=0.0080, smooth=4, band=0.0035, wband=0.034)
    EYE = [(-0.98, -0.30), (-0.2, 0.15), (0.6, 0.62), (0.98, 0.70), (0.85, -0.45), (0.1, -0.72), (-0.7, -0.68)]
    def look(u, v):
        c = np.tile(srgb(WHITE), (len(u), 1)); c[np.hypot((u + 0.25) / 0.36, (v + 0.2) / 0.5) < 1] = srgb(INK); c[u > 0.62] = srgb(RED); return c
    L_.eyes(b, k, B, [(at(228, 178, 0.17), N * 0.97 + E * 0.1), (at(186, 180, 0.17), N * 0.97 - E * 0.24)], (0.024, 0.021), EYE, look, ROCKLT, rimwide=1.1, cut=(0.2, 0.25), shut=0.9, lw=0.24); k.export(out)


if __name__ == "__main__":
    coalossal(*args())
