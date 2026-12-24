# Feraligatr sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/feraligatr.py -- <the export's Feraligatr.glb> <out.glb>
# From its 3D picture, laid out in its pixels on the plane the game's front camera sees (skeledirge.py's Low): a wall of crocodile. The
# shoulders stand as high as the brow; under them a barrel of a belly on two enormous thighs; the arms swing wide
# and hang from the elbow, plated above and below it, with a handful of white claws each. The jaws are thrown open on a pink tongue,
# and from between the eyes a red crest like broken glass runs back over the head, stands again on the hump and once more on the tail.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, unit, args, sibling, spline

nf = sibling("nidoranf"); U = sibling("latias").U; Low, hy, lx, so, Z, oval, line, eyes_at, across, claws = nf.Low, nf.hy, nf.lx, nf.so, nf.Z, nf.oval, nf.line, nf.eyes_at, nf.across, nf.claws
BLUE, BLUEDK, BLUELT, PLATE, SAND, SANDDK, CREST, CRESTDK, MAW, TONGUE, WHITE, AMBER, INK = "#3AA2D2", "#1E6C9C", "#78CDEC", "#46ACD9", "#F0D888", "#C4A250", "#EC5468", "#BE3248", "#6E1C2A", "#EC8A8A", "#F7F7F6", "#E0A020", "#14141C"
q = 0.00202
ARML = [(250, 176, -30, 40), (204, 166, -34, 27), (164, 170, -30, 23), (128, 186, -24, 23), (100, 208, -18, 22), (82, 236, -12, 20), (72, 262, -8, 20)]
ARMR = [(318, 172, 8, 40), (350, 176, 18, 26), (386, 180, 26, 23), (412, 194, 32, 23), (430, 218, 38, 22), (444, 244, 42, 21), (453, 266, 44, 20)]


def cuff(V, n, bone, L, s, e, grow=1.035):
    """A plate round a limb from s to e of its length, standing a little off it."""
    A = np.array(L, float); W = np.concatenate([spline(A[:, :3], n=41), spline([(r, 0, 0) for r in A[:, 3]], n=41)[:, :1]], 1); t = np.linspace(0, 1, len(W)); P = [[np.interp(u, t, W[:, j]) for j in range(4)] for u in np.linspace(s, e, 5)]
    V.roll(n, bone, [(x, y, d, r * g) for (x, y, d, r), g in zip(P, (0.98, grow, grow + 0.01, grow, 0.98))], PLATE, seg=20, per=3, surface="scales")


def crest(V, n, bone, O_, d, thick=6.5):
    tip = lambda X, Y: srgb(CREST) + (srgb(CRESTDK) - srgb(CREST)) * (0.7 * smoothstep(min(p[1] for p in O_) + 40, max(p[1] for p in O_), np.asarray(Y)))[:, None]; V.sail(n, bone, O_, tip, d, thick, fine=9, surface="shell")


def add_body(b, V):
    V.lump("belly", "body", 276, 346, 0, (96, 84, 80), BLUE, 0, sub=5, fuse=True); V.flesh("chest", "body", [(280, 300, 0, 78), (292, 250, -2, 66), (302, 206, -6, 56), (308, 168, -12, 46), (312, 140, -18, 32), (316, 122, -22, 18)], BLUE, seg=32)
    V.flesh("tail", "tail", [(318, 344, -30, 66), (364, 334, -52, 52), (402, 326, -72, 36), (430, 316, -88, 20), (450, 306, -98, 6)], BLUE, seg=24)
    V.lump("thighR", "legR", 368, 350, 26, (60, 73, 58), BLUE, 0, sub=5, fuse=True); V.flesh("shinR", "legR", [(376, 402, 36, 38), (386, 440, 44, 28), (396, 470, 52, 27), (404, 484, 58, 23)], BLUE, seg=22); V.lump("thighL", "legL", 186, 350, 2, (57, 68, 54), BLUE, 0, sub=5, fuse=True); V.flesh("shinL", "legL", [(186, 400, 8, 36), (180, 440, 14, 27), (172, 466, 20, 26), (164, 478, 26, 22)], BLUE, seg=22)
    V.flesh("armL", "armL", ARML, BLUE, seg=22); V.flesh("armR", "armR", ARMR, BLUE, seg=22)
    for n, bone, L in (("pL", "armL", ((0.28, 0.35), (0.38, 0.45), (0.62, 0.69), (0.72, 0.79))), ("pR", "armR", ((0.22, 0.29), (0.32, 0.39), (0.60, 0.67), (0.70, 0.77)))):
        for i, (s, e) in enumerate(L):
            cuff(V, f"{n}{i}", bone, ARML if bone == "armL" else ARMR, s, e)
    for n, bone, F in (("L", "armL", [((60, 262, 2, 9), (50, 280, 6, 7.5), (44, 291, 8, 6.5)), ((66, 266, 8, 9), (57, 286, 13, 7.5), (52, 297, 15, 6.5)), ((74, 268, 10, 9), (67, 289, 16, 7.5), (62, 301, 18, 6.5)), ((82, 268, 6, 9), (76, 290, 10, 7.5), (71, 304, 12, 6.5)), ((88, 258, 4, 9), (97, 276, 8, 8), (91, 293, 10, 6.5))]), ("R", "armR", [((444, 268, 54, 9), (444, 288, 60, 7.5), (446, 299, 62, 6.5)), ((452, 270, 56, 9), (453, 288, 62, 7.5), (455, 298, 64, 6.5)), ((460, 266, 54, 9), (463, 284, 58, 7.5), (464, 295, 60, 6.5)), ((466, 262, 48, 9), (471, 278, 50, 7.5), (472, 289, 52, 6.5)), ((436, 254, 54, 9), (423, 272, 60, 8), (423, 290, 62, 6.5))])):
        for i, L in enumerate(F):
            V.flesh(f"finger{n}{i}", bone, L, BLUE, seg=12); x, y, d, r = L[-1]; ux, uy = np.array(L[-1][:2], float) - L[-2][:2]; V.leaf(f"claw{n}{i}", bone, [(x, y - 2, d + 1, 6.5), (x + ux * 0.4, y + 7, d + 2, 5.5), (x + ux * 0.9, y + 17, d + 2, 0.8)], WHITE, 0.85, seg=10, surface="shell")
    claws(V, "toeR", "legR", (((386, 486, 74), (384, 503, 92)), ((404, 488, 80), (408, 505, 100)), ((420, 484, 74), (430, 501, 90))), w=10); claws(V, "toeL", "legL", (((148, 480, 42), (134, 494, 56)), ((164, 484, 48), (154, 500, 66)), ((180, 482, 46), (174, 498, 62))), w=10)
    X, Y, D = lambda P: V.pic(P)[0], lambda P: V.pic(P)[1], V.deep; sun = lambda c, r, k: (lambda P: k * np.exp(-(((np.stack(V.pic(P), 1) - c) / r) ** 2).sum(1)) * (D(P) > 0)); on = ["belly", "chest", "tail", "thigh", "shin", "arm", "finger"]
    b.paint(lambda P: 0.55 * smoothstep(0, -80, D(P)), BLUEDK, on=["belly", "chest", "tail", "thigh"]); b.paint(lambda P: 0.55 * smoothstep(372, 424, Y(P)) * smoothstep(470, 430, Y(P)), BLUEDK, on=["belly", "thigh", "shin"]); b.paint(sun((376, 336), (28, 40), 0.7), BLUELT, on=["thighR"]); b.paint(sun((182, 334), (24, 34), 0.5), BLUELT, on=["thighL"]); b.paint(sun((290, 300), (44, 22), 0.6), BLUELT, on=["chest", "belly"]); b.paint(lambda P: 0.5 * smoothstep(284, 262, Y(P)) * smoothstep(320, 296, X(P)) * (D(P) > 0), BLUEDK, on=["chest"])
    crest(V, "fan1", "body", [(272, 128), (275, 90), (279, 55), (283, 49), (288, 55), (297, 79), (315, 50), (328, 28), (332, 25), (335, 30), (333, 80), (330, 136), (318, 148), (290, 146)], lambda X, Y: -4 - 0.45 * (np.asarray(X, float) - 272)); crest(V, "fan2", "tail", [(383, 304), (384, 265), (398, 274), (397, 250), (399, 222), (405, 244), (411, 270), (425, 275), (437, 297), (432, 316), (408, 324)], lambda X, Y: -66 - 0.4 * (np.asarray(X, float) - 383))
    for i, (x, y, d) in enumerate(((330, 172, -52), (336, 214, -64), (340, 256, -74))):          # down its back
        V.leaf(f"spine{i}", "body", [(x - 8, y + 6, d + 12, 15), (x + 2, y - 6, d - 4, 11), (x + 12, y - 22, d - 20, 0.9)], CREST, 0.45, seg=12, surface="shell")


def add_head(b, V):
    V.lump("skull", "head", 250, 156, 26, (48, 42, 48), BLUE, 0, sub=5, fuse=True); V.lump("cheek", "head", 262, 196, 12, (44, 46, 42), BLUE, 0, sub=4, fuse=True); V.flesh("muzzle", "head", [(246, 172, 40, 34), (222, 180, 56, 30), (198, 188, 72, 28), (186, 194, 80, 26)], BLUE, seg=26); V.lump("browR", "head", 244, 138, 54, (24, 20, 18), BLUE, -20, sub=3, fuse=True); V.lump("browL", "head", 202, 142, 38, (18, 22, 20), BLUE, 0, sub=3, fuse=True); V.lump("snub", "head", 188, 190, 88, (31, 22, 18), BLUE, 0, sub=4, fuse=True)
    D = V.deep; Y = lambda P: V.pic(P)[1]; b.paint(lambda P: 0.5 * smoothstep(20, -30, D(P)), BLUEDK, on=["skull", "cheek"]); b.paint(lambda P: 0.5 * smoothstep(196, 218, Y(P)), BLUEDK, on=["muzzle", "snub"]); b.paint(lambda P: 0.65 * np.exp(-(((np.stack(V.pic(P), 1) - (192, 180)) / (22, 10)) ** 2).sum(1)), BLUELT, on=["muzzle", "snub"])
    V.lump("jaw", "head", 239, 214, 30, (59, 57, 48), SAND, -12, sub=5, surface="scales"); crest(V, "fan0", "head", [(198, 172), (193, 140), (191, 100), (190, 62), (194, 57), (200, 64), (209, 82), (214, 50), (220, 22), (224, 13), (229, 22), (238, 45), (245, 73), (257, 56), (262, 64), (263, 118), (262, 140), (232, 162), (210, 176)], lambda X, Y: 70 - 0.95 * (np.asarray(X, float) - 192), 6.0)


def depth(V, tree, X, Y):
    h = tree.ray_cast(tuple(V.at(X, Y, 160)), tuple(-V.N)); return float(V.deep(np.array([h[0]]))[0])


def feraligatr(src, out):
    k = Kit(src, coat="scales"); b = lx.Beast(k); V = Low(b, q, 262, 496, slope=-0.24); add_head(b, V); face = b.skin(0.0092, 4); add_body(b, V); tree = b.skin(0.0100, 4); jaw = V.tree("jaw")
    V.marks("maw", "head", jaw, [([(182, 224), (200, 214), (226, 206), (250, 194), (268, 180), (277, 173), (276, 194), (264, 224), (248, 248), (234, 260), (219, 264), (203, 257), (190, 243)], MAW)], d=160, lift=0.9, fine=6); V.marks("tongue", "head", jaw, [([(192, 222), (215, 212), (245, 200), (266, 184), (268, 200), (257, 226), (243, 248), (229, 258), (215, 258), (203, 246)], TONGUE)], d=160, lift=2.2, fine=6)
    V.marks("nostril", "head", face, [(line((166, 203), (169, 206), (171, 210), w=2.0), INK), (line((193, 209), (194, 205), (197, 202), w=2.0), INK)], d=170, lift=0.9, fine=5)
    for i, (x, y, X_, Y_, t, w) in enumerate(((276, 176, 276, 191, face, 6.5), (254, 192, 257, 209, face, 6.5), (210, 211, 209, 225, face, 5.5), (161, 203, 159, 212, face, 4.5), (185, 236, 183, 228, jaw, 5), (189, 250, 184, 243, jaw, 5), (257, 236, 258, 226, jaw, 5), (250, 249, 254, 240, jaw, 6))):
        d = depth(V, t, x, y); V.leaf(f"tooth{i}", "head", [(x, y, d - 2, w), ((x + X_) / 2, (y + Y_) / 2, d + 3, w * 0.85), (X_, Y_, d + 4, 0.8)], WHITE, 0.8, seg=10, surface="shell")
    from sculptkit import polygon
    m = (248, 384); PL = [(195, 306), (203, 322), (222, 345), (238, 364), (262, 353), (290, 340), (309, 331), (308, 360), (311, 387), (285, 396), (250, 409), (222, 396), (204, 378), (192, 350), (190, 325)]; r = 82.0; h = np.array(V.at(m[0], m[1], depth(V, tree, *m))); k.decal(h, V.N, (r * V.q if hasattr(V, "q") else r * q, r * V.q if hasattr(V, "q") else r * q), SAND, eps=0.0045, rings=20, segs=180, outline=polygon([((x - m[0]) / r, (m[1] - y) / r) for x, y in PL]))
    V.marks("seam", "under", tree, [(line((238, 364), (238, 380), (244, 396), (250, 408), w=1.4), "#8E7430")], d=160, lift=2.0, fine=6)
    BIB = [(197, 312), (205, 328), (223, 350), (238, 368), (262, 358), (290, 345), (305, 338), (304, 360), (306, 383), (283, 392), (250, 404), (224, 391), (208, 375), (196, 350), (194, 328)]; b.paint(lambda P: smoothstep(3, -1, U.apart(np.stack(V.pic(P), 1), BIB)) * (V.deep(P) > 0), SAND, on=["belly", "chest"])      # the hide under the plate, so that none of its blue shows through
    b.build(voxel=0.0122, smooth=4, band=0.006, wband=0.06)
    hy.gaze(b, face, eyes_at(V, face, ((250, 149, 0.15),)) + [across(V, face, 238, 150, tip=0.8, turn=-0.5)], (18 * q, 17 * q), [(-1.0, -0.98), (-0.72, -0.15), (-0.25, 0.7), (0.22, 1.0), (0.66, 0.6), (1.0, -0.02), (0.1, -0.5)], [(None, WHITE, None), (so.oval(0.30, 0.52, (-0.24, 0.0)), AMBER, None), (so.oval(0.12, 0.30, (-0.24, -0.02)), INK, None)], INK, brow=(0.1, 0.55), rim=1.16, line=0.35, fine=0.0150, base=0.0022)
    k.export(out)


if __name__ == "__main__":
    feraligatr(*args())
