# Boldore (No. 525) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/boldore.py -- <the export's Boldore.glb> <out.glb>
# From its two pictures: a landslide that got up. A cut boulder with a keel of rock down its face, two hexagons of gold burning
# either side of it, red ore standing out of its back and hanging from its jaw, and two great blocks to walk on. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
ROCK, ROCKLT, ROCKDK, ORE, ORELT, OREDK, GOLD, INK = "#34447C", "#5A6CA6", "#222B54", "#E8643E", "#F89C72", "#A83A22", "#F6CC4E", "#17131A"
B = L_.Short(280, 548, 0.00195, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def shard(p, q, r, tip=0.35, n=6):
    p, q = np.array(p), np.array(q); d = q - p; L = np.linalg.norm(d); d = d / L; s = unit(*np.cross(d, N * 0.9 + UP * 0.3 + E * 0.1)); t = np.cross(d, s); R = lambda f, w: [p + d * L * f + (s * math.cos(a) + t * math.sin(a)) * r * Q * w for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    return R(0, 0.8) + R(0.5, 1.0) + R(1 - tip * 0.4, 0.62) + R(1.0, 0.3)


def boldore(src, out):
    k = Kit(src, coat="shell"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=ROCK: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    body = [np.array(at(x, y, d)) for x, y, d in ((282, 196, 0.0), (214, 220, 0.06), (352, 216, 0.06), (214, 222, -0.07), (350, 218, -0.07), (160, 276, 0.10), (404, 272, 0.10), (158, 280, -0.10), (406, 276, -0.10), (128, 344, 0.10), (438, 340, 0.10), (128, 346, -0.11), (438, 342, -0.11), (220, 300, 0.185), (344, 298, 0.185), (282, 262, 0.17), (196, 384, 0.19), (366, 382, 0.19), (282, 396, 0.215), (180, 440, 0.12), (386, 436, 0.12), (284, 458, 0.13), (180, 442, -0.10), (388, 438, -0.10), (284, 456, -0.15), (214, 316, -0.19), (350, 312, -0.19), (284, 380, -0.20))]; m = np.mean(body, axis=0); A("core", hull([m + (p - m) * 0.985 for p in body], merge=4)); stone(b, "boulder", body, "body", ROCK, ROCKLT, ROCKDK, 4)
    keel = [np.array(at(x, y, d)) for x, y, d in ((283, 154, 0.13), (283, 168, 0.18), (252, 216, 0.17), (314, 216, 0.17), (250, 270, 0.19), (314, 268, 0.19), (283, 230, 0.245), (283, 300, 0.265), (256, 316, 0.19), (308, 316, 0.19), (281, 382, 0.24), (281, 376, 0.20), (268, 200, 0.05), (298, 200, 0.05))]; stone(b, "keel", keel, "head", ROCK, ROCKLT, ROCKDK, 3)
    for i, (p, q, r, bn) in enumerate((((232, 250, 0.03), (208, 190, 0.05), 28, "body"), ((340, 246, 0.03), (370, 190, 0.05), 28, "body"), ((176, 306, 0.03), (126, 226, 0.05), 28, "body"), ((394, 300, 0.03), (448, 238, 0.05), 28, "body"), ((250, 290, -0.12), (226, 214, -0.18), 26, "body"), ((330, 290, -0.12), (356, 212, -0.18), 26, "body"), ((290, 330, -0.16), (292, 270, -0.27), 26, "body"), ((206, 382, 0.165), (200, 458, 0.19), 21, "head"), ((270, 392, 0.195), (270, 464, 0.215), 22, "head"), ((354, 382, 0.165), (350, 460, 0.19), 21, "head"))):
        stone(b, f"ore{i}", shard(at(*p), at(*q), r), bn, ORE, ORELT, OREDK)
    for t, x0, x1, y0, y1, d, fx, bn in (("L", 40, 176, 338, 490, 0.05, 112, "legL"), ("R", 388, 524, 324, 480, 0.03, 458, "legR")):
        w = 1 if t == "L" else -1; a, z = (x0, x1) if t == "L" else (x1, x0); P = [(a + w * 14, y0 + 22, 0.10), (z - w * 20, y0, 0.09), (a + w * 14, y0 + 24, -0.08), (z - w * 20, y0 + 4, -0.08), (a, y0 + 66, 0.10), (z, y0 + 60, 0.11), (a, y0 + 66, -0.08), (z, y0 + 60, -0.08), (a + w * 28, y1 - 8, 0.08), (z - w * 22, y1, 0.09), (a + w * 28, y1 - 8, -0.05), (z - w * 22, y1, -0.05), ((a + z) / 2, y0 + 70, 0.14)]; stone(b, "block" + t, [np.array(at(x, y, d + e)) for x, y, e in P], bn, ROCK, ROCKLT, ROCKDK, 4); stone(b, "foot" + t, shard(at(fx, y1 - 28, d + 0.015), at(fx + w * 4, 548 if t == "L" else 542, d + 0.03), 33, 0.5), bn, ORE, ORELT, OREDK); A("hip" + t, T([((a + z) / 2 + w * 30, (y0 + y1) / 2 - 20, d), ((a + z) / 2 + w * 120, 380, 0.0)], [34, 40], 20), bn)
    stone(b, "footB", shard(at(320, 420, -0.12), at(318, 512, -0.14), 36, 0.5), "hindR", ORE, OREDK, OREDK); stone(b, "footC", shard(at(240, 420, -0.12), at(236, 512, -0.14), 34, 0.5), "hindL", ORE, OREDK, OREDK)
    b.build(voxel=0.0072, smooth=1, band=0.003, wband=0.03)
    EYE = [(-1.0, 0.35), (-0.5, 0.95), (0.1, 0.8), (1.0, -0.2), (0.6, -0.95), (-1.0, -0.95)]
    def look(u, v):
        O = np.array(EYE) * [0.72, 0.6] + [-0.36, 0.0]; d = U.apart(np.stack([np.atleast_1d(u), np.atleast_1d(v)], 1), [tuple(p) for p in O]); c = np.tile(srgb(GOLD), (len(np.atleast_1d(u)), 1)); c[d < 0] = srgb(INK); return c
    L_.eyes(b, k, B, [(at(313, 332, 0.1), N * 0.95 + E * 0.3), (at(250, 332, 0.1), N * 0.95 - E * 0.3)], (0.054, 0.066), EYE, look, "#5A6A9C", rimwide=1.12, cut=(0.35, 0.5), shut=0.85, lw=0.2, lift=0.009); k.export(out)


if __name__ == "__main__":
    boldore(*args())
