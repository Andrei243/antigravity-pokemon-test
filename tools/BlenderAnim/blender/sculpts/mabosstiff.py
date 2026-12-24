# Mabosstiff (No. 943) sculpted again from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mabosstiff.py -- <the export's Mabosstiff.glb> <out.glb>
# From its two pictures: the head of the family. A great sad mastiff with silver swept back from the brow and all down its spine, white eyebrows
# like moustaches over tired amber eyes, a black beard to its chest, and a black cloak of fur in rags along the flank.
# In the picture's pixels (560) on latias.py's shortened Board.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, smoothstep, unit, outward, srgb, args, sibling

L_ = sibling("latias"); U, C, D, g, pad = L_.U, L_.C, L_.D, L_.g, L_.pad
BROWN, BROWNLT, BROWNDK, BLACK, BLACKLT, SILVER, SILVERLT, SILVERDK, NOSE, AMBER, INK = "#84705E", "#AC9886", "#564636", "#3A3430", "#5E5650", "#C6C4C8", "#EEECF2", "#8C8A94", "#ECA43A", "#F0A83C", "#17131A"
B = L_.Short(270, 532, 0.00178, 0.84); Q = B.q; at = B.at; E, N, UP = unit(*B.E), B.N, np.array([0, 0, 1.0])


def mabosstiff(src, out):
    k = Kit(src, coat="fur"); b = k.bird = g.Bird(k); A = lambda n, s, bone="body", c=BROWN: b.add(n, s, c, bone); T = lambda L, R, sg=28: tube([at(*p) for p in L], [r * Q for r in R], seg=sg, per=9); J = lambda n, s, bone, c, m="skin": b.add(n, outward(s), c, bone, fuse=False, surface=m)
    tuft = lambda n, x, y, u, v, d, r, bone, col, e=0.0, bow=2: J(n, T([(x, y, d), ((x + u) / 2 + bow, (y + v) / 2 + bow, d + 0.010 + e / 2), (u, v, d + e)], [r, r * 0.72, 0.9], 14), bone, col, "fur")
    A("chest", T([(180, 250, 0.08), (250, 226, 0.02), (330, 214, -0.04)], [90, 104, 92], 44)); A("rump", T([(330, 214, -0.05), (420, 216, -0.11)], [92, 86], 42)); A("neck", T([(210, 200, 0.07), (150, 176, 0.11)], [88, 84], 40), "head"); A("head", ell(at(118, 166, 0.13), (98 * Q, 84 * Q, 86 * Q), sub=6), "head"); A("muzzle", ell(at(96, 218, 0.185), (56 * Q, 44 * Q, 42 * Q), sub=5), "head", BLACK); J("nose", hull([np.array(at(x, y, z)) for x, y, z in ((62, 224, 0.262), (72, 216, 0.278), (104, 216, 0.284), (114, 222, 0.268), (106, 240, 0.280), (88, 244, 0.286), (74, 240, 0.276), (88, 218, 0.24), (88, 240, 0.25))], merge=4), "head", NOSE, "skin")
    # silver hair, brows
    for i, (L, R) in enumerate((([(104, 130, 0.262), (78, 88, 0.19), (100, 48, 0.09), (160, 44, 0.03), (232, 74, -0.01)], (3, 30, 40, 38, 14)), ([(104, 132, 0.268), (106, 78, 0.21), (140, 40, 0.10), (200, 54, 0.04), (270, 84, -0.01)], (3, 26, 40, 34, 12)), ([(108, 130, 0.262), (142, 86, 0.20), (182, 62, 0.10), (232, 78, 0.04), (280, 92, 0.0)], (3, 26, 36, 28, 10)))): J(f"mane{i}", T(L, R, 30), "head", SILVER, "fur")
    for i, L in enumerate(([(108, 122, 0.268), (124, 148, 0.290), (160, 156, 0.272), (204, 150, 0.222), (220, 166, 0.200)], [(96, 124, 0.266), (84, 146, 0.282), (56, 152, 0.250), (32, 168, 0.196), (22, 186, 0.170)])): J(f"brow{i}", T(L, [4, 13, 15, 11, 1.2], 22), "head", SILVERLT, "fur")
    J("spine", T([(220, 74, 0.02), (300, 96, -0.03), (380, 104, -0.08), (440, 112, -0.115), (466, 140, -0.13)], [16, 22, 20, 18, 14], 26), "body", SILVER, "fur"); J("tail", T([(462, 132, -0.13), (484, 186, -0.14), (510, 236, -0.145), (558, 282, -0.145)], [16, 18, 15, 1], 24), "tail", SILVER, "fur"); J("tailb", T([(466, 150, -0.125), (490, 210, -0.13), (508, 252, -0.13)], [12, 12, 1], 18), "tail", SILVERDK, "fur")
    for s, L in ((1, [(196, 116, 0.13), (238, 130, 0.15), (250, 184, 0.175), (230, 240, 0.19)]), (-1, [(48, 110, 0.07), (12, 126, 0.07), (0, 170, 0.085), (16, 214, 0.10)])): V, F = T(L, [20, 31, 33, 9], 26); V = np.array(V); o = np.array(at(*L[1])); V = V - N * ((V - o) @ N)[:, None] * 0.62; J(f"ear{s}", (V, F), "head", BROWN, "fur")
    # the beard, the ruff at the chest
    for i, (x, y, u, v, d, r) in enumerate(((52, 240, 34, 318, 0.19, 24), (70, 262, 60, 348, 0.22, 26), (150, 262, 178, 366, 0.225, 30), (178, 244, 214, 348, 0.195, 26), (126, 270, 150, 352, 0.235, 24), (44, 210, 24, 262, 0.16, 18), (196, 214, 214, 292, 0.17, 22))): tuft(f"beard{i}", x, y, u, v, d, r, "head", BLACK)
    J("chin", T([(94, 262, 0.226), (86, 304, 0.222), (98, 348, 0.21), (122, 384, 0.19)], [16, 25, 28, 16], 28), "head", BROWN, "fur"); [tuft(f"ruff{i}", x, y, u, v, d, r, "body", BROWN) for i, (x, y, u, v, d, r) in enumerate(((132, 372, 144, 452, 0.17, 26), (164, 372, 180, 446, 0.17, 26), (110, 356, 124, 420, 0.17, 22), (232, 330, 274, 420, 0.12, 24)))]
    # legs
    for t, L, fx, fy, d, bn, r in (("L", [(228, 270, 0.085), (226, 370, 0.110), (212, 460, 0.120)], 204, 498, 0.130, "legL", 1.0), ("R", [(156, 330, 0.03), (160, 400, 0.02), (156, 444, 0.02)], 150, 462, 0.03, "legR", 0.80), ("hL", [(430, 260, -0.03), (440, 330, -0.02), (438, 390, -0.02)], 428, 412, -0.015, "hindL", 0.92), ("hR", [(350, 300, -0.14), (346, 370, -0.16), (340, 394, -0.16)], 334, 404, -0.155, "hindR", 0.72)): A("leg" + t, T(L, [72 * r, 56 * r, 46 * r], 36), bn); A("foot" + t, ell(at(fx, fy, d), (55 * r * Q, 50 * r * Q, 30 * r * Q), sub=5), bn); [J(f"toe{t}{i}", ell(at(fx - 12 * r + 28 * i * r, fy + 5, d + (0.072 - 0.012 * abs(i)) * r), (18 * r * Q, 19 * r * Q, 21 * r * Q), sub=3), bn, BROWN, "fur") for i in (-1, 0, 1)]
    X = lambda P: B.back(P)[0]; dep = lambda P: P @ N; poly = lambda O, front=0.0, soft=1.3: (lambda P: smoothstep(soft, -soft, U.apart(X(P), O)) * (P @ N > front))
    b.paint(lambda P: smoothstep(1.4, -1.4, X(P)[:, 1] - 140 - 66 * (1 - np.abs((((X(P)[:, 0] + 0.35 * X(P)[:, 1]) / 44) % 1) * 2 - 1))) * smoothstep(222, 228, X(P)[:, 0]), BLACK, on=["chest", "rump"]); b.paint(poly([(70, 112), (138, 112), (150, 146), (166, 194), (204, 212), (214, 250), (180, 290), (120, 296), (40, 280), (28, 214), (62, 190)], 0.05), BLACK, on=["head", "neck", "muzzle"]); b.paint(poly([(330, 290), (356, 250), (380, 262), (384, 316), (350, 322)], -9), BLACK, on=["legR", "leghR", "rump", "chest"]); b.paint(lambda P: 0.4 * smoothstep(420, 490, X(P)[:, 1]), BROWNDK, on=["leg", "foot"])
    [b.paint(lambda P, x=x, y=y, r=r: smoothstep(0.08, -0.08, np.hypot((X(P)[:, 0] - x) / r, (X(P)[:, 1] - y) / 22) - 1) * (P @ N > 0.08), BROWN, on=["head"]) for x, y, r in ((160, 172, 30), (64, 172, 22))]
    b.build(voxel=0.0080, smooth=5, band=0.0032, wband=0.040)
    EYE = [(-0.95, 0.10), (-0.4, 0.42), (0.3, 0.30), (0.98, -0.05), (0.6, -0.62), (0.0, -0.80), (-0.6, -0.55)]
    def look(u, v):
        c = np.tile(srgb("#4A4038"), (len(u), 1)); c[np.hypot((u + 0.15) / 0.34, (v + 0.02) / 0.50) < 1] = srgb(AMBER); c[np.hypot((u + 0.15) / 0.12, (v + 0.02) / 0.36) < 1] = srgb("#FFF0C0"); c[v < -0.50] = srgb(SILVERLT); return c
    L_.eyes(b, k, B, [(at(156, 178, 0.2), N * 0.95 + E * 0.24), (at(66, 176, 0.2), N * 0.86 - E * 0.50)], (0.039, 0.033), EYE, look, BROWNLT, rimwide=1.05, cut=(0.25, 0.2), shut=0.9, lw=0.22); k.export(out)


if __name__ == "__main__":
    mabosstiff(*args())
