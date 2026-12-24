# Regidrago (No. 895) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regidrago.py -- <the export's Regidrago.glb> <out.glb>
# From its two pictures: a dragon that never got past its jaws. A ball of raw crimson on two stub feet with seven blue marks for a face, and for
# arms the two halves of a dragon's skull, the upper with its horns and empty sockets, the lower saw-toothed and red inside.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
SHELL, SHELLLT, SHELLDK, CRIM, CRIMLT, CRIMDK, DOT, INK = "#3E605C", "#6C908A", "#243C3A", "#E01858", "#F85E8E", "#980E3A", "#2EA0EC", "#17131A"
B = L_.Short(272, 548, 0.00196, 0.86); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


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


def regidrago(src, out):
    k = Kit(src, coat="scales"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=CRIM: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    P3 = lambda G: [np.array(at(*p)) for p in G]; A("ball", ell(at(240, 372, 0.0), (98 * Q, 98 * Q, 98 * Q), sub=6))
    for t, x, d in (("L", 206, 0.02), ("R", 274, 0.02)): A("leg" + t, T([(x, 456, d), (x, 482, d)], [25, 23], 28), "leg" + t); J("foot" + t, T([(x, 480, d), (x, 500, d + 0.004)], [25, 26], 28), "leg" + t, SHELL, "scales"); [J(f"claw{t}{i}", hull([np.array(at(x, 498, d)) + (E * math.cos(a) + N * math.sin(a)) * r * Q + UP * z * Q for a, r, z in ((i * 1.047 - 0.42, 26, 6), (i * 1.047 + 0.42, 26, 6), (i * 1.047, 29, -14), (i * 1.047, 12, 4), (i * 1.047, 33, 2))], merge=1), "leg" + t, SHELL, "shell") for i in range(6)]
    # the upper half: a skull on its nose, its horns above
    A("dome", T([(214, 300, -0.02), (170, 258, 0.02), (118, 290, 0.06), (96, 350, 0.09), (106, 420, 0.10), (126, 492, 0.10), (144, 548, 0.095)], [62, 84, 80, 60, 45, 25, 2], 46), "armL", SHELL); A("hornA", T([(150, 262, 0.0), (143, 178, -0.01), (142, 110, -0.01), (143, 92, -0.01)], [56, 30, 21, 13], 34), "armL", SHELL); A("hornB", T([(84, 290, 0.02), (66, 240, 0.0), (64, 212, 0.0)], [36, 20, 14], 28), "armL", SHELL); A("gum", T([(214, 330, 0.03), (176, 368, 0.055), (158, 420, 0.075), (146, 478, 0.09)], [44, 40, 30, 14], 32), "armL", CRIM)
    for i, (x, y, z, u, v, w, r) in enumerate(((236, 278, 0.125, 304, 312, 0.150, 42), (212, 338, 0.160, 278, 372, 0.200, 40), (186, 396, 0.172, 240, 430, 0.200, 34), (162, 452, 0.165, 204, 484, 0.180, 27))): J(f"fang{i}", hull(P3([(x - r, y - r, z - 0.03), (x - r, y + r * 0.9, z - 0.03), (x - 8, y - r * 0.9, z + 0.018), (x - 10, y + r * 0.8, z + 0.018), (u, v, w - 0.02), (x - 16, y, z + 0.024)]), merge=2), "armL", SHELL, "scales")
    J("tusk", hull(P3([(52, 400, 0.13), (84, 430, 0.165), (110, 470, 0.17), (140, 536, 0.14), (62, 430, 0.10), (106, 500, 0.11), (92, 452, 0.18)]), merge=1), "armL", SHELL, "scales"); J("tuskb", hull(P3([(112, 470, 0.17), (138, 478, 0.165), (204, 522, 0.13), (150, 520, 0.12), (120, 500, 0.11), (130, 486, 0.185)]), merge=1), "armL", SHELL, "scales")
    # the lower half: an arch, red within, toothed along its edge
    G = [(292, 330, 0.0), (318, 262, -0.01), (372, 252, -0.02), (424, 296, -0.02), (464, 356, -0.01), (500, 418, 0.0), (518, 452, 0.01)]; A("arch", T(G, [24, 40, 50, 48, 42, 26, 2], 40), "armR", SHELL); H = [(300, 318, 0.055), (330, 286, 0.070), (372, 296, 0.078), (412, 340, 0.072), (450, 398, 0.062), (490, 448, 0.045)]; J("lining", T(H, [16, 24, 30, 28, 22, 4], 28), "armR", CRIM, "skin")
    for i, (x, y, u, v) in enumerate(((330, 262, 340, 346), (380, 272, 380, 378), (424, 324, 418, 426), (466, 388, 466, 466))): J(f"saw{i}", hull(P3([(x - 27, y - 2, 0.128 - 0.012 * i), (x + 31, y + 26, 0.122 - 0.012 * i), (x + 12, y - 24, 0.050 - 0.010 * i), (u, v, 0.128 - 0.013 * i), (x + 4, y + 12, 0.156 - 0.014 * i)]), merge=1), "armR", SHELL, "scales")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    # sockets and seams
    for i, L in enumerate(([(150, 256), (166, 214), (194, 200), (222, 220), (228, 262), (218, 306), (192, 344)], [(150, 256), (156, 300), (172, 330), (192, 344)], [(74, 288), (64, 320), (66, 350), (78, 366)])): line(f"seam{i}", L, 0.0052, SHELLDK, "armL")
    b.paint(poly([(166, 236), (190, 212), (214, 226), (218, 262), (210, 298), (190, 330), (176, 312), (180, 270)], -9), SHELLDK, on=["dome"]); b.paint(lambda P: 0.35 * smoothstep(400, 470, X(P)[:, 1]), CRIMDK, on=["ball"]); zz = lambda P: 7 * np.abs(((X(P)[:, 0] / 22) % 1) * 2 - 1); [b.paint(lambda P, y=y: 0.7 * smoothstep(1.4, -0.2, np.abs(X(P)[:, 1] - y - zz(P))), CRIMDK, on=["ball"]) for y in (330, 424)]
    b.build(voxel=0.0070, smooth=4, band=0.003, wband=0.034)
    # no eyes: seven marks, the same whatever it feels
    k.eye_states(lambda state: [k.decal(np.array(at(x, y, 0.0)) + N * math.sqrt(max(0.0, 98 ** 2 - (x - 240) ** 2 - (y - 372) ** 2)) * Q, unit(*(E * (x - 240) - UP * (y - 372) + N * math.sqrt(max(0.0, 98 ** 2 - (x - 240) ** 2 - (y - 372) ** 2)))), (0.0125, 0.0135), DOT, eps=0.003, rings=5, segs=24) for x, y in ((250, 364), (278, 372), (304, 360), (258, 388), (296, 386), (277, 402), (276, 428))]); k.export(out)


if __name__ == "__main__":
    regidrago(*args())
