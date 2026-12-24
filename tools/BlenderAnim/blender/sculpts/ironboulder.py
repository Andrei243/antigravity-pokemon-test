# Iron Boulder (No. 1022) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/ironboulder.py -- <the export's Iron Boulder.glb> <out.glb>
# From its two pictures: a wrecking ball on four pistons. A steel sphere with a black iris round a scowling face, a brow like a girder that
# runs out into two blades of orange light, two dark humps riding behind, and feet clamped in glowing bands. In the
# picture's pixels (560) on latias.py's shortened Board, the picture turned about.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
STEEL, STEELLT, STEELDK, DARK, DARKLT, DARKDK, GLOW, GLOWLT, GLOWDK, ORANGE, ORANGEDK, HOOF, INK = "#B8B8BE", "#E2E2E8", "#7C7C86", "#46393A", "#6E5E5E", "#2A2122", "#FFB22E", "#FFDC88", "#E08A10", "#EE6420", "#A43C0C", "#34323A", "#17131A"
B = L_.Short(286, 548, 0.00190, 0.80); Q = B.q; at = lambda x, y, d: B.at(560 - x, y, d); E = -unit(*B.E); N = B.N; UP = np.array([0, 0, 1.0]); MX = lambda P: [(560 - x, y) for x, y in P][::-1]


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


import sculptkit


def ironboulder(src, out):
    k = Kit(src, coat="metal"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=STEEL: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    X = lambda P: B.back(P)[0] * np.array([-1.0, 1.0]) + np.array([560.0, 0.0])
    P3 = lambda G: [np.array(at(*p)) for p in G]; C = np.array(at(312, 250, 0.0)); f = unit(*(E * 0.62 + N * 0.78 + UP * 0.02)); R = 148 * Q
    A("ball", ell(C, (R, R, R * 1.01), sub=6)); fe = unit(*np.cross(UP, f)); fu = np.cross(f, fe); A("face", ell(C + f * R * 0.50, (R * 0.60, R * 0.60, R * 0.60), sub=5), "head")
    A("humpA", ell(at(236, 150, -0.05), (62 * Q, 44 * Q, 74 * Q), sub=5), "body", DARK); A("humpB", ell(at(362, 142, -0.12), (44 * Q, 36 * Q, 46 * Q), sub=5), "body", DARK)
    # the girder of a brow and its two blades of light
    D = lambda n, G, bone="head", c=(DARK, DARKLT, DARKDK), mg=2: stone(b, n, P3(G), bone, *c, mg); G_ = (GLOW, GLOWLT, GLOWDK)
    D("browA", [(326, 132, 0.255), (326, 132, 0.215), (362, 140, 0.290), (362, 140, 0.245), (412, 186, 0.345), (412, 186, 0.290), (396, 202, 0.343), (396, 202, 0.290), (344, 172, 0.280), (344, 172, 0.235)]); D("browB", [(400, 180, 0.270), (400, 180, 0.215), (446, 206, 0.265), (446, 206, 0.205), (474, 204, 0.225), (474, 204, 0.175), (470, 218, 0.232), (470, 218, 0.180), (428, 216, 0.275), (428, 216, 0.215), (396, 202, 0.268)]); D("browC", [(462, 206, 0.225), (462, 206, 0.180), (500, 208, 0.15), (500, 208, 0.11), (516, 176, 0.11), (516, 176, 0.075), (480, 188, 0.185), (536, 236, 0.10), (530, 236, 0.07)])
    for i, (x, y, u, v, d) in enumerate(((352, 152, 372, 128, 0.255), (388, 176, 372, 138, 0.275), (454, 204, 478, 164, 0.21))): J(f"barb{i}", hull(P3([(x - 12, y + 8, d + 0.03), (x + 14, y + 10, d + 0.03), (x, y + 6, d - 0.03), (u, v, d - 0.005)]), merge=1), "head", DARK, "metal")
    D("bladeA", [(316, 118, 0.280), (316, 118, 0.260), (338, 124, 0.290), (338, 124, 0.268), (296, 150, 0.270), (296, 150, 0.250), (308, 190, 0.290), (308, 190, 0.268), (328, 160, 0.305), (328, 160, 0.280)], "head", G_); D("bladeA2", [(298, 156, 0.272), (298, 156, 0.252), (330, 158, 0.305), (330, 158, 0.282), (312, 196, 0.295), (312, 196, 0.272), (390, 274, 0.362)], "head", G_); D("bladeB", [(504, 174, 0.112), (504, 174, 0.092), (528, 188, 0.108), (528, 188, 0.088), (550, 236, 0.105), (550, 236, 0.085), (530, 238, 0.108), (530, 238, 0.088), (518, 200, 0.112)], "head", G_); D("bladeB2", [(530, 230, 0.108), (530, 230, 0.088), (551, 234, 0.105), (551, 234, 0.085), (536, 276, 0.108), (536, 276, 0.09), (512, 306, 0.115)], "head", G_)
    J("crest", ell(at(438, 194, 0.205), (30 * Q, 20 * Q, 16 * Q), sub=4), "head", GLOW, "metal")
    # hips with their orange levers, legs, bands
    for t, x, y, d, r in (("L", 200, 292, 0.150, 50), ("Lb", 112, 306, 0.075, 40), ("R", 446, 356, -0.02, 32)): bn = {"L": "legL", "Lb": "hindL", "R": "legR"}[t]; J("hip" + t, ell(at(x, y, d), (r * 0.95 * Q, r * 0.8 * Q, r * 1.2 * Q), sub=5), bn, STEEL, "metal")
    D("lever", [(124, 252, 0.150), (146, 240, 0.155), (178, 282, 0.215), (162, 306, 0.205), (124, 252, 0.11), (146, 240, 0.115), (178, 282, 0.17), (162, 306, 0.165), (128, 290, 0.185), (138, 270, 0.190)], "body", (ORANGE, "#FF9A5C", ORANGEDK)); J("spur", T([(150, 262, 0.12), (108, 266, 0.11), (74, 256, 0.10)], [15, 9, 1], 18), "body", STEEL, "metal")
    for t, xa, ya, x0, x, y1, w, d, bn in (("hL", 104, 336, 70, 66, 538, 54, 0.105, "hindL"), ("L", 206, 350, 200, 197, 546, 66, 0.170, "legL"), ("hR", 262, 380, 268, 268, 524, 46, -0.110, "hindR"), ("R", 452, 378, 450, 448, 530, 52, -0.015, "legR")):
        J("arm" + t, T([(xa, ya, d - 0.01), (x0, y1 - 142, d)], [27, 19], 24), bn, STEEL, "metal"); c = np.array(at(x, 0, d)); P_ = [c - UP * y * Q for y in (y1 - 160, y1 - 134, y1 - 104, y1 - 92, y1 - 88, y1 - 20, y1 - 4, y1)]; tb = []
        for y, r in ((y1 - 158, 0.30), (y1 - 140, 0.44), (y1 - 112, 0.52), (y1 - 100, 0.76), (y1 - 86, 0.80), (y1 - 6, 0.92), (y1, 0.80)): tb.append(([c - UP * y * Q + (E * math.cos(a) + N * math.sin(a) * 0.92) * w * r * Q for a in np.linspace(0, 2 * math.pi, 33)[:-1]]))
        n_ = 32; V = np.array(sum(tb, []) + [c - UP * (y1 - 160) * Q, c - UP * y1 * Q]); m_ = len(tb); F = [[i * n_ + j, i * n_ + (j + 1) % n_, (i + 1) * n_ + (j + 1) % n_, (i + 1) * n_ + j] for i in range(m_ - 1) for j in range(n_)] + [[m_ * n_, (j + 1) % n_, j] for j in range(n_)] + [[m_ * n_ + 1, (m_ - 1) * n_ + j, (m_ - 1) * n_ + (j + 1) % n_] for j in range(n_)]; J("piston" + t, (V, F), bn, STEEL, "metal")
        ring = lambda n, y0, y1_, r0, r1, col: J(n, sculptkit.outward(((lambda G: (np.array(sum(G, [])), [[i * 48 + j, i * 48 + (j + 1) % 48, ((i + 1) % 4) * 48 + (j + 1) % 48, ((i + 1) % 4) * 48 + j] for i in range(4) for j in range(48)]))([[c - UP * y * Q + (E * math.cos(a) + N * math.sin(a) * 0.92) * r * w * Q for a in np.linspace(0, 2 * math.pi, 49)[:-1]] for y, r in ((y0, r0), (y1_, r1), (y1_, r1 - 0.12), (y0, r0 - 0.12))]))), bn, col, "metal"); ring("bandA" + t, y1 - 92, y1 - 64, 0.87, 0.91, GLOW); ring("bandB" + t, y1 - 28, y1 + 1, 0.95, 0.99, GLOW)
        gg = f if t in ("L", "hL") else unit(*(E * 0.95 + N * 0.35)); s_ = unit(*np.cross(UP, gg)); q_ = lambda u, y, r: c - UP * y * Q + (gg * math.cos(u) + s_ * math.sin(u)) * w * r * Q; [J(f"strut{t}{s}", hull([q_(s * u, y, r) for u, y in ((0.02, y1 - 66), (0.36, y1 - 66), (0.60, y1 - 26), (0.95, y1 - 26)) for r in (0.86, 0.965)], merge=1), bn, GLOW, "metal") for s in (1, -1)]; J("hoof" + t, hull([q_(u, y, r) for u, y, r in ((-0.42, y1 + 1, 0.90), (0.42, y1 + 1, 0.90), (-0.30, y1 + 1, 1.16), (0.30, y1 + 1, 1.16), (-0.18, y1 - 34, 0.95), (0.18, y1 - 34, 0.95), (0.0, y1 - 38, 0.90), (0.0, y1 - 20, 1.06))], merge=2), bn, HOOF, "shell")
    dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    ang = lambda P: np.arccos(np.clip(((P - C) / np.linalg.norm(P - C, axis=1)[:, None]) @ f, -1, 1)); b.paint(lambda P: smoothstep(1.06, 1.04, ang(P)) * smoothstep(0.505, 0.525, ang(P)), DARK, on=["ball", "face"]); b.paint(lambda P: 0.7 * smoothstep(0.016, 0.004, np.abs(ang(P) - 1.36)), STEELDK, on=["ball"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    line("lip", [(396, 262), (408, 244), (430, 232), (452, 230), (466, 240)], 0.0066, DARK, "head"); line("lip2", [(396, 262), (416, 278), (444, 280), (464, 268)], 0.0030, STEELDK, "head"); line("seam", [(404, 240), (398, 224), (406, 210)], 0.0022, STEELDK, "head")
    b.build(voxel=0.0076, smooth=4, band=0.0032, wband=0.036)
    EYE = [(-0.95, -0.55), (-0.85, 0.15), (0.0, 0.45), (0.95, 0.85), (0.95, -0.50), (0.0, -0.75)]
    def look(u, v):
        c = np.tile(srgb(DARK), (len(u), 1)); q = np.hypot(u / 0.80, (v + 0.05) / 0.62); c[(q < 1) & ((np.abs(u) > 0.42) | (q > 0.72))] = srgb(GLOW); c[(np.abs(u) < 0.10) & (np.abs(v + 0.05) < 0.4)] = srgb(GLOW); return c
    L_.eyes(b, k, B, [(at(406, 218, 0.24), f * 0.9 + N * 0.3), (at(462, 222, 0.2), f * 0.75 + E * 0.6)], (0.036, 0.030), EYE, look, STEELLT, rimwide=1.0, cut=(0.15, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    ironboulder(*args())
