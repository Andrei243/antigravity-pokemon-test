# Dachsbun (No. 927) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dachsbun.py -- <the export's Dachsbun.glb> <out.glb>
# From its two pictures: a dog out of a very good oven. Golden brown all over with a darker crust where the heat caught it, two plaited rolls
# for ears, a muzzle the colour of the inside of the loaf, a collar of buns under a torn cream bib and a tail with a lick
# of cream. In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, CRUST, CRUSTLT, CRUSTDK, GOLD, GOLDLT, CREAM, CREAMDK, NOSE, WHITE, INK = "#CC5E26", "#EC8C52", "#8E3C1A", "#B45E30", "#64260E", "#F0A03C", "#F8C880", "#F8EA9C", "#D2BC60", "#4A342E", "#FAFAF6", "#17131A"
B = L_.Short(274, 506, 0.00190, 0.80); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def dachsbun(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    A("body", T([(190, 290, 0.04), (270, 288, 0.02), (360, 278, 0.0), (460, 286, -0.02)], [86, 82, 74, 78], 44)); A("head", ell(at(128, 188, 0.10), (102 * Q, 92 * Q, 84 * Q), sub=6), "head"); A("muzzle", T([(92, 206, 0.17), (52, 208, 0.215), (32, 204, 0.225)], [50, 38, 25], 32), "head", GOLD); J("nose", ell(at(22, 176, 0.245), (15 * Q, 12 * Q, 11 * Q), sub=4), "head", NOSE, "skin")
    # the plaited ears: a golden roll behind, three brown ones over it
    for s, x, y, d, bn in ((1, 262, 200, 0.115, "earL"), (-1, 58, 214, -0.015, "earR")):
        w = 1.0 if s > 0 else 0.86; n_ = N if s > 0 else -E * 0.4 + N * 0.5; J(f"roll{s}", T([(x - 26 * s, y - 72 * w, d - 0.01), (x + 14 * s, y - 40 * w, d), (x + 14 * s, y + 30 * w, d), (x - 22 * s, y + 84 * w, d + 0.005)], [34 * w, 58 * w, 56 * w, 34 * w], 24), bn, GOLD, "fur"); J(f"rollr{s}", T([(x - 12 * s, y - 74 * w, d + 0.006), (x + 20 * s, y - 40 * w, d + 0.010), (x + 20 * s, y + 30 * w, d + 0.010), (x - 8 * s, y + 80 * w, d + 0.012)], [34 * w, 54 * w, 52 * w, 34 * w], 24), bn, BROWN, "fur")
        for i, (dx, dy, r) in enumerate(((2, -52, 48), (24, -14, 40), (8, 22, 42), (28, 48, 36), (-2, 70, 34))): J(f"plait{s}{i}", ell(np.array(at(x + dx * s, y + dy * w, d + 0.062 + 0.010 * (i % 2))), (r * w * Q, 46 * w * Q, r * 0.86 * w * Q), sub=4), bn, CRUST, "shell")
    # the collar of buns, the bib
    for i, (x, y, z, r) in enumerate(((108, 348, 0.150, 66), (196, 356, 0.165, 62), (262, 322, 0.135, 58), (62, 320, 0.05, 50), (300, 290, 0.02, 60), (210, 330, -0.11, 60))): J(f"bun{i}", ell(at(x, y, z - 0.012), (r * Q, r * 0.88 * Q, r * 0.80 * Q), sub=4), "body", BROWN, "shell"); J(f"bunc{i}", ell(at(x - 3, y - 2, z - 0.002), (r * 0.95 * Q, r * 0.86 * Q, r * 0.70 * Q), sub=4), "body", CRUST, "shell")
    for i, (x, y, u, v, z, r) in enumerate(((60, 278, 40, 366, 0.215, 20), (88, 284, 82, 366, 0.245, 21), (116, 286, 134, 384, 0.265, 23), (146, 284, 174, 366, 0.262, 21), (172, 280, 222, 342, 0.245, 21), (166, 272, 176, 248, 0.235, 12))): J(f"bib{i}", T([(x, y, z - 0.03), ((x + u) / 2, (y + v) / 2 + 4, z), (u, v, z - 0.012)], [r * 0.86, r * 0.70, 0.9], 14), "head", CREAM, "fur")
    # legs
    for t, L, fx, fy, d, bn, r in (("L", [(272, 344, 0.075), (274, 400, 0.090), (270, 450, 0.095)], 256, 478, 0.105, "legL", 1.0), ("R", [(196, 360, -0.03), (184, 400, -0.045), (168, 428, -0.045)], 158, 448, -0.035, "legR", 0.86), ("hL", [(474, 324, 0.045), (488, 372, 0.070), (480, 412, 0.070)], 464, 434, 0.080, "hindL", 0.96), ("hR", [(420, 336, -0.09), (400, 380, -0.11), (392, 408, -0.11)], 380, 422, -0.10, "hindR", 0.84)): A("leg" + t, T(L, [54 * r, 45 * r, 38 * r], 34), bn); A("foot" + t, T([(L[2][0], fy - 8, d - 0.01), (fx - 10, fy, d + 0.01)], [35 * r, 32 * r], 28), bn); [J(f"nail{t}{i}", T([(fx - 34 * r + 17 * i * r, fy - 6, d + 0.040 + 0.018 * i), (fx - 40 * r + 17 * i * r, fy + 10, d + 0.050 + 0.020 * i), (fx - 38 * r + 17 * i * r, fy + 22, d + 0.050 + 0.020 * i)], [4, 5.5, 3], 12), bn, CREAM, "shell") for i in (-0.6, 0.3, 1.2)]
    # the tail
    J("tail", T([(436, 212, -0.02), (468, 204, -0.02), (496, 176, -0.02), (502, 142, -0.02)], [34, 38, 36, 22], 32), "tail", CRUST, "fur"); J("tailr", T([(452, 224, -0.012), (492, 206, -0.012), (520, 172, -0.012), (522, 140, -0.012)], [20, 24, 22, 14], 26), "tail", BROWN, "fur")
    for i, (L, r) in enumerate((([(496, 152, -0.01), (500, 114, -0.01), (520, 86, -0.01), (510, 50, -0.01)], 34), ([(500, 150, -0.01), (520, 126, -0.01), (540, 110, -0.01), (556, 86, -0.01)], 26), ([(490, 140, 0.0), (460, 124, 0.0), (436, 122, 0.0), (422, 92, 0.0)], 26), ([(480, 146, 0.01), (456, 146, 0.01), (436, 146, 0.01), (416, 134, 0.01)], 17), ([(484, 150, 0.02), (468, 160, 0.02), (452, 162, 0.02), (440, 162, 0.02)], 16), ([(492, 152, 0.02), (478, 166, 0.025), (458, 176, 0.025), (444, 192, 0.02)], 16))): J(f"lick{i}", T(L, [r, r * 0.95, r * 0.55, 0.9], 22), "tail", CREAM, "fur")
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(poly([(20, 170), (52, 176), (66, 206), (140, 222), (210, 200), (214, 280), (60, 290), (0, 240)], 0.0), GOLD, on=["head", "muzzle"]); b.paint(poly([(76, 100), (106, 102), (80, 124), (66, 160), (52, 176), (40, 160)], 0.0), GOLD, on=["head"]); b.paint(poly([(96, 104), (150, 94), (200, 108), (214, 130), (180, 134), (130, 128), (100, 128)], 0.0), CRUST, on=["head"]); b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 134) * (P @ N < 0.0), CRUST, on=["head"])
    b.paint(lambda P: 0.85 * smoothstep(226, 208, X(P)[:, 1]) * (X(P)[:, 0] > 270), CRUST, on=["body"]); b.paint(poly([(330, 352), (380, 336), (440, 322), (430, 350), (380, 372), (330, 384)], -9), CREAM, on=["body"]); [b.paint(lambda P, y=y: smoothstep(-1.2, 1.2, X(P)[:, 1] - y), GOLD, on=[n]) for n, y in (("footL", 496), ("footR", 464), ("foothL", 450), ("foothR", 436))]
    from mathutils import Vector
    tree = b.skin(0.007, 4); on = lambda x, y: (lambda h: 0.0 if h is None else 0.6 - (Vector(at(x, y, 0.6)) - h).length)(tree.ray_cast(Vector(at(x, y, 0.6)), Vector(-N))[0]); Z = sibling("zekrom"); Z.B, Z.Q, Z.at = B, Q, at
    def line(n, pts, r, col, bone, s=1, up=0.0006, rays=None):
        R = [tree.ray_cast(Vector(np.array(at(x, y, 0.0)) + N * 0.5 * s), Vector(-N * s))[0] for x, y in pts]; R = [np.array(p) + N * s * up for p in R if p is not None]; J(n, tube(R, [r] * len(R), seg=8, per=5), bone, col)
    line("mouth", [(14, 214), (30, 224), (50, 222), (72, 232), (98, 230)], 0.0030, CRUST, "head"); [J(f"brow{i}", ell(np.array(tree.ray_cast(Vector(np.array(at(x, y, 0.6))), Vector(-N))[0]) , (r * Q, 7 * Q, r * 0.72 * Q), sub=4), "head", CRUST, "shell") for i, (x, y, r) in enumerate(((140, 124, 20), (72, 122, 14)))]
    b.build(voxel=0.0084, smooth=4, band=0.003, wband=0.036)
    EYE = [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    def look(u, v):
        c = np.tile(srgb(INK), (len(u), 1)); c[np.hypot((u + 0.05) / 0.52, (v + 0.52) / 0.34) < 1] = srgb("#8A6A62"); c[np.hypot((u + 0.05) / 0.52, (v - 0.42) / 0.36) < 1] = srgb("#FFFFFF"); return c
    L_.eyes(b, k, B, [(at(114, 172, 0.15), N * 0.95 + E * 0.18), (at(56, 160, 0.13), N * 0.78 - E * 0.62)], (0.0275, 0.033), EYE, look, BROWN, rimwide=1.0, cut=(0.25, 0.4), shut=1.05, lw=0.22); k.export(out)


if __name__ == "__main__":
    dachsbun(*args())
