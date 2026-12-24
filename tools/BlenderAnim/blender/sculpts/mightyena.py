# Mightyena (No. 262) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mightyena.py -- <the export's Mightyena.glb> <out.glb>
# From its two pictures: a wolf in its winter coat. Grey underneath and black over all of its back, the hair hanging ragged
# from brow to hip, black stockings, a tail like smoke; red eyes in a barred mask and a lip lifted off its teeth. In the
# picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
GREY, GREYLT, GREYDK, BLACK, BLACKLT, RED, YELLOW, NOSE, MOUTH, WHITE, INK = "#C4C8D0", "#E6E8EE", "#888C9A", "#3A3A44", "#5E5E6C", "#DC2E3E", "#F2C83C", "#C8404A", "#8E3040", "#FAFAF8", "#17131A"
B = L_.Short(275, 548, 0.0018, 0.82); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def shag(J, n, c, d, r, count, size, bone, colour, up=None, lift=0.35, flat=1.0, seed=0):
    """A ring of pointed tufts round c, lying along d (a direction) with their tips outward by lift."""
    d = unit(*d); s = unit(*np.cross(d, (0.3, 0.1, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.2, 0.0))); t = np.cross(d, s); c = np.array(c); rs = np.random.RandomState(seed)
    for i in range(count):
        a = i * 2 * math.pi / count + 0.2 * rs.rand(); v = s * math.cos(a) + t * math.sin(a) * flat; w = size * (0.85 + 0.35 * rs.rand()); J(f"{n}{i}", tube([c + v * r * 0.75 - d * w * 0.5, c + v * r * (0.98 + lift * 0.25) + d * w * 0.25, c + v * r * (1 + lift * 0.6) + d * w], [w * 0.42, w * 0.32, 0.0014], seg=12, per=6), bone, colour, "fur")


def mightyena(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=GREY: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("chest", T([(150, 262, 0.0), (180, 312, 0.0), (232, 332, 0.0)], [56, 78, 80], 44)); A("trunk", T([(232, 326, 0.0), (300, 326, 0.0), (370, 322, 0.0)], [76, 68, 62], 40)); A("neck", T([(130, 196, 0.0), (146, 250, 0.0)], [48, 58], 34), "head"); A("skull", ell(at(116, 172, 0.0), (52 * Q, 50 * Q, 46 * Q), sub=5), "head"); A("snout", T([(98, 190, 0.0), (72, 208, 0.0), (54, 218, 0.0)], [36, 24, 14], 28), "head"); A("jaw", T([(104, 206, 0.0), (82, 226, 0.0), (68, 230, 0.0)], [30, 16, 10], 24), "head")
    for s, x, tx in ((1, 138, 148), (-1, 84, 66)):
        z = 0.062 * s; O = [(x - 22, 148), (x - 14, 108), (tx, 64), (x + 18, 104), (x + 20, 146), (x, 162)] if s > 0 else [(x - 18, 150), (x - 26, 112), (tx, 68), (x + 8, 106), (x + 18, 146), (x, 162)]; I = [(x - 10, 142), (x - 3, 112), (tx - 1, 84), (x + 10, 112), (x + 8, 142)]; pad(b, B, "ear" + ("R" if s > 0 else "L"), O, lambda u, v, z=z: z * 0.8, GREY, "ear" + ("R" if s > 0 else "L"), thick=0.03, fields=[(I, BLACK)])
    for n, L, R, bn in (("foreR", [(222, 368, 0.07), (240, 430, 0.085), (242, 500, 0.085), (238, 524, 0.09)], (50, 32, 27, 27), "legR"), ("foreL", [(178, 360, -0.055), (182, 420, -0.07), (160, 476, -0.07), (150, 496, -0.065)], (46, 30, 25, 25), "legL"), ("hindR", [(376, 350, 0.055), (402, 398, 0.075), (424, 432, 0.075), (412, 474, 0.08), (406, 492, 0.085)], (56, 42, 28, 24, 24), "hindR"), ("hindL", [(330, 350, -0.065), (336, 404, -0.085), (342, 432, -0.09), (322, 464, -0.09), (314, 474, -0.085)], (50, 36, 26, 22, 22), "hindL")):
        A(n, T(L, R, 28), bn); x, y, d = L[-1]
        for i in (-1, 0, 1):
            A(f"toe{n}{i}", T([(x - 4, y + 8, d + i * 0.016), (x - 20, y + 13, d + 0.006 + i * 0.024)], [16, 12], 18), bn, BLACK); J(f"claw{n}{i}", T([(x - 26, y + 12, d + 0.008 + i * 0.026), (x - 36, y + 15, d + 0.01 + i * 0.028), (x - 43, y + 23, d + 0.01 + i * 0.029)], [7, 5.5, 0.8], 12), bn, WHITE, "shell")
    # the black coat: tufts in rows from the brow to the hip, hanging back
    rows = [((150, 176), 34, 0), ((166, 212), 44, 1), ((190, 250), 56, 2), ((226, 282), 66, 3), ((272, 290), 64, 4), ((318, 292), 60, 5), ((360, 294), 56, 6)]
    for (x, y), r, i in rows:
        for j in range(-4, 5):
            a = j / 4 * 1.9; z = math.sin(a) * r * Q * 1.02; h = math.cos(a) * r * 0.95; p = (x + 4 * abs(j), y + (r * 0.5 if i < 3 else 34) - h); L = 58 + 6 * ((i + j) % 2) + (16 if abs(j) >= 3 else 0); u, v = (L * 0.86, L * (0.18 + 0.12 * abs(j))) if i > 1 else (L * 0.72, L * (0.5 + 0.05 * abs(j))); J(f"coat{i}_{j}", T([(p[0] - u * 0.35, p[1] - v * 0.3 + 6, z * 0.9), (p[0] + u * 0.3, p[1] + v * 0.3 - 2, z * 1.08), (p[0] + u, p[1] + v, z * 1.12)], [23, 17, 0.9], 9), "head" if i < 2 else "body", BLACK, "fur")
    for i, P in enumerate(([(376, 280, 0.0), (384, 214, 0.0), (420, 172, 0.0), (516, 138, 0.0)], [(382, 280, 0.0), (396, 220, 0.0), (430, 190, 0.0), (500, 178, 0.0)], [(372, 276, 0.0), (376, 206, 0.0), (396, 152, 0.0), (430, 112, 0.0)], [(378, 280, 0.02), (392, 214, 0.03), (426, 178, 0.03), (486, 150, 0.03)], [(378, 280, -0.02), (392, 214, -0.03), (426, 178, -0.03), (474, 128, -0.03)])):
        A(f"tail{i}", T(P, [18, 29, 28, 1], 24), "tail", BLACK)
    for i, (x, y, u, v) in enumerate(((122, 250, 2, 34), (134, 256, 10, 32))):
        J(f"beard{i}", T([(x + 8, y - 12, 0.03), (x + u * 0.4, y + v * 0.5, 0.045), (x + u, y + v, 0.04)], [14, 10, 0.8], 12), "head", BLACK, "fur"); J(f"beardb{i}", T([(x + 8, y - 12, -0.03), (x + u * 0.4, y + v * 0.5, -0.045), (x + u, y + v, -0.04)], [14, 10, 0.8], 12), "head", BLACK, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    HD = ["skull", "snout", "neck", "jaw"]; tq = lambda P, c, n=6: np.abs(((np.arctan2(dep(P) - c[1], (X(P)[:, 0] - c[0]) * Q) * n / (2 * math.pi)) % 1) * 2 - 1); sock = lambda P: X(P)[:, 1] - 442 + 0.0 * dep(P) - 16 * (np.abs(((X(P)[:, 0] + dep(P) / Q) / 26 % 1) * 2 - 1) - 0.5) + 46 * smoothstep(0.0, -0.04, dep(P)) * 1.0; b.paint(lambda P: smoothstep(-1.4, 1.4, sock(P)), BLACK, on=["fore", "hind", "toe"]); b.paint(lambda P: 0.4 * smoothstep(0.02, -0.1, dep(P)), GREYDK, on=["chest", "trunk"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 306 + 0.0 * dep(P) + 0.3 * np.maximum(210 - X(P)[:, 0], 0)), BLACK, on=["trunk"])
    b.paint(lambda P: smoothstep(1.4, -1.4, U.apart(X(P), [(110, 124), (132, 126), (150, 150), (166, 210), (178, 250), (210, 252), (200, 180), (170, 120), (140, 112)])), BLACK, on=HD + ["chest"]); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(82, 158), (96, 140), (112, 132), (122, 138), (108, 152), (96, 168), (84, 176)])), BLACK, on=HD); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(118, 176), (138, 190), (142, 206), (126, 198)])), BLACK, on=HD); b.paint(lambda P: smoothstep(1.3, -1.3, U.apart(X(P), [(70, 224), (96, 212), (124, 206), (126, 220), (104, 230), (82, 232)])), MOUTH, on=HD); b.paint(lambda P: 0.5 * np.exp(-((X(P)[:, 0] - 176) / 30) ** 2 - ((X(P)[:, 1] - 326) / 30) ** 2) * (dep(P) > 0), GREYLT, on=["chest"])
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    for s in (1, -1):
        for i, (x, y, l) in enumerate(((92, 212, 13), (112, 207, 13), (104, 228, -12))):
            h = tree.ray_cast(Vector(np.array(at(x, y + l * 0.3, 0.0)) + N * 0.3 * s), Vector(-N * s))[0]; h = np.array(h); J(f"fang{s}{i}", tube([h - N * s * 0.005 + UP * l * 0.4 * Q, h + N * s * 0.003, h + N * s * 0.002 - UP * l * 0.9 * Q], [5.5 * Q, 4.5 * Q, 0.7 * Q], seg=10, per=5), "head", WHITE, "shell")
    b.add("nose", outward(ell(at(47, 218, 0.0), (11 * Q, 12 * Q, 9 * Q))), NOSE, "head", fuse=False, surface="skin")
    b.build(voxel=0.0066, smooth=4, band=0.003, wband=0.034)
    EYE = [(-1.0, -0.45), (-0.3, 0.3), (0.6, 0.8), (1.0, 0.7), (0.7, -0.4), (0.1, -0.95), (-0.6, -0.9)]
    def look(u, v):
        c = np.tile(srgb(RED), (len(u), 1)); c[u > 0.42] = srgb(YELLOW); c[np.hypot((u + 0.05) / 0.16, (v + 0.05) / 0.55) < 1] = srgb(INK); c[np.hypot(u + 0.22, v - 0.22) < 0.12] = srgb(WHITE); return c
    L_.eyes(b, k, B, [(at(100, 184, 0.0), N * 0.96 - E * 0.22 + UP * 0.1), (at(100, 184, 0.0), -N * 0.96 - E * 0.22 + UP * 0.1)], (0.0275, 0.0245), EYE, look, GREY, rimwide=1.12, cut=(0.2, 0.5), shut=1.0, lw=0.24); k.export(out)


if __name__ == "__main__":
    mightyena(*args())
