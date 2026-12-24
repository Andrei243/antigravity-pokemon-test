# Blaziken sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/blaziken.py -- <the export's Blaziken.glb> <out.glb>
# From its 3D picture, read in a mirror so that it looks the game's way, and laid out in its pixels on the plane the front camera
# sees (hypno.py's View): a fighting hawk in the air of a flying knee. One leg is a long straight thrust to the ground, the other
# drawn up with the knee before it, both red to a torn edge and below it in wide gold plumes; a small waist; a cream ruff
# torn over breast and shoulders; one arm swung out behind with its grey talons spread. A narrow red face, hooked and
# glaring, two thin horns in a V off the beak's root, and from the crown a mane as long as its back that streams behind.
# His female (blazikenf.py) has a shorter mane and horns: blaziken(src, out, hair).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z, plume = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z, sc.plume
RED, REDDK, REDLT, CREAM, CREAMDK, GOLD, GOLDDK, GREY, GREYDK, INK = "#CE3022", "#A32015", "#DF4A36", "#E6DCAE", "#C9BB86", "#EAB026", "#C98C14", "#8D8380", "#5F5654", "#17120F"
CLAW, SCLERA, BLUE = "#E3E6E8", "#F2C428", "#2560C0"
V = hy.View(0.00225, 272, 497, flip=True)
H = sc.Head(V, V(279, 112, 0.06), 60, 4, 1.1)

TORN_R = [(120, 412), (163, 395), (184, 379), (186, 398), (227, 364), (227, 408), (262, 372), (262, 540), (40, 540), (40, 430)]
TORN_L = [(296, 290), (349, 278), (344, 314), (382, 292), (384, 318), (418, 277), (440, 300), (440, 440), (220, 440), (220, 320)]


def add_legs(b):
    limb(b, V, "legR", "legR", [(260, 258, 0.02, 34), (236, 306, 0.045, 34), (207, 362, 0.055, 33.5), (188, 402, 0.055, 35), (177, 430, 0.05, 40), (174, 442, 0.047, 41)], RED, seg=26)
    limb(b, V, "legL", "legL", [(288, 260, -0.02, 32), (330, 250, 0.0, 33), (372, 246, 0.02, 32), (394, 258, 0.025, 30), (388, 280, 0.03, 30), (370, 308, 0.03, 36), (358, 326, 0.03, 40)], RED, seg=26)
    # the plumes' torn hems: tips all round each foot, the ones in front longest
    for t, tips, c, dd in (("R", [(105, 457, 0.02), (112, 441, -0.03), (120, 470, 0.09), (124, 482, 0.0), (146, 498, 0.1), (165, 494, -0.03), (185, 503, 0.09), (201, 491, -0.02), (212, 488, 0.07), (229, 472, 0.02), (222, 456, -0.04), (133, 494, -0.05)], (166, 440), 0.045),
                           ("L", [(269, 334, 0.03), (276, 322, -0.03), (290, 355, 0.1), (306, 374, 0.05), (308, 366, -0.05), (334, 397, 0.1), (349, 392, -0.05), (366, 409, 0.06), (389, 404, 0.03), (374, 396, -0.05), (384, 384, 0.09), (296, 346, -0.05)], (352, 334), 0.03)):
        for i, (X, Y, d) in enumerate(tips):
            a, q = np.array(c, float), np.array([X, Y], float); m = a + (q - a) * 0.52; n = a + (q - a) * 0.78
            plume(b, V, f"torn{t}{i}", "leg" + t, [(*(a + (q - a) * 0.2), dd + d * 0.35, 13), (*m, dd + d * 0.9, 15), (*n, dd + d * 1.05, 9.5), (X, Y, dd + d, 0.8)], RED, f=0.62, seg=14)
    for t, P_ in (("R", [((150, 474), (138, 492), 0.12), ((174, 480), (170, 500), 0.135), ((196, 474), (203, 492), 0.115)]), ("L", [((300, 334), (276, 344), 0.085), ((312, 358), (298, 378), 0.1), ((334, 376), (326, 400), 0.09)])):
        for i, (p, q, d) in enumerate(P_):
            b.add(f"claw{t}{i}", outward(tube(V.line([(*p, d - 0.03), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d + 0.004), (*q, d + 0.008)]), np.array([8, 7.5, 0.8]) * V.q, seg=12, per=5)), CLAW, "leg" + t, fuse=False, surface="shell")
    for t, O in (("R", TORN_R), ("L", TORN_L)):
        own = ["leg" + t, "torn" + t]
        b.paint(lambda P, O=O: lx.poly_mask(*V.pic(P), O, edge=1.3), GOLD, on=own)
    b.paint(lambda P: 0.75 * smoothstep(V(0, 440)[2], V(0, 492)[2], P[:, 2]), GOLDDK, on=["legR", "tornR"]); b.paint(lambda P: 0.75 * smoothstep(V(0, 345)[2], V(0, 400)[2], P[:, 2]), GOLDDK, on=["legL", "tornL"])


def add_body(b, low):
    b.add("waist", hy.turned(V, [(190, 0), (196, 14), (212, 20), (228, 23), (246, 29), (262, 33), (280, 30), (294, 16), (299, 0)], lambda y: 270 + 3 * smoothstep(210, 250, y), deep=0.95), RED, "body")
    for i, L in enumerate(([(246, 262, -0.05, 16), (222, 262, -0.09, 14), (190, 255, -0.12, 0.8)], [(248, 272, -0.05, 15), (232, 282, -0.09, 11), (214, 281, -0.11, 0.8)], [(256, 268, -0.07, 15), (240, 288, -0.11, 10), (228, 298, -0.13, 0.8)])):
        plume(b, V, f"rump{i}", "body", L, RED, f=0.5)
    b.paint(lambda P: 0.6 * smoothstep(V(0, 262)[2], V(0, 300)[2], P[:, 2]), REDDK, on=["waist"])
    # the ruff over breast and shoulders, torn below, and the gold wedge it opens on
    blob(b, V, "ruff", "body", 250, 172, 0.0, (39, 26, 0.105), CREAM, tilt=0); blob(b, V, "ruffl", "body", 256, 194, 0.0, (42, 27, 0.108), CREAM)
    for i, (p, q, d) in enumerate((((222, 196), (207, 242), 0.0), ((228, 204), (221, 240), 0.05), ((238, 204), (238, 231), 0.085), ((251, 204), (252, 226), 0.1), ((264, 200), (264, 220), 0.105), ((290, 190), (307, 224), 0.03), ((284, 196), (297, 221), 0.07), ((232, 204), (228, 236), -0.07), ((252, 206), (252, 236), -0.09), ((274, 202), (278, 230), -0.08), ((292, 194), (298, 224), -0.04))):
        plume(b, V, f"rag{i}", "body", [(*p, d * 0.7, 12), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, d, 11), (*q, d * 1.02, 0.8)], CREAM, f=0.6, seg=12)
    b.paint(lambda P: lx.poly_mask(*V.pic(P), [(279, 174), (293, 203), (287, 224), (264, 203)], edge=1.2) * (P @ V.N > 0.02), GOLD, on=["waist", "ruff", "rag"])
    b.paint(lambda P: 0.7 * smoothstep(V(0, 190)[2], V(0, 236)[2], P[:, 2]), CREAMDK, on=["ruff", "rag"])


def add_arms(b):
    limb(b, V, "armR", "armR", [(226, 171, 0.085, 19), (196, 174, 0.115, 13.5), (168, 181, 0.13, 14), (159, 193, 0.135, 12.5)], RED)
    limb(b, V, "wristR", "armR", [(160, 191, 0.135, 12.5), (148, 211, 0.14, 11.5), (138, 229, 0.145, 12), (128, 238, 0.147, 14)], GREY)
    for i, L in enumerate(([(122, 233), (106, 236), (99, 246), (98, 258)], [(127, 244), (123, 257), (123, 274)], [(138, 236), (149, 249), (152, 263), (152, 280)])):
        limb(b, V, f"fingerR{i}", "armR", [(x, y, 0.15 + 0.02 * (i == 1), r) for (x, y), r in zip(L, (9.5, 9, 8.5, 7) if len(L) == 4 else (9.5, 8.8, 7))], GREY, seg=14)
    limb(b, V, "armL", "armL", [(286, 168, -0.075, 14), (287, 205, -0.115, 12), (292, 236, -0.11, 11)], RED)
    limb(b, V, "wristL", "armL", [(292, 234, -0.11, 11), (300, 262, -0.085, 10.5), (306, 284, -0.07, 11)], GREY)
    for i, L in enumerate(([(302, 286), (298, 302)], [(306, 288), (308, 309)], [(311, 285), (319, 301)])):
        limb(b, V, f"fingerL{i}", "armL", [(*L[0], -0.07, 7.5), (*L[1], -0.055, 6)], GREY, seg=12)
    for y0, x0 in ((197, 156), (211, 148), (225, 140)):       # three seams round the bandage
        d = unit(-0.5, 0.87, 0)[:2]; b.paint(lambda P, c=(x0, y0), d=d: 0.9 * inside(np.abs((np.stack(V.pic(P), 1) - c) @ d) - 0.7, 0.9), GREYDK, on=["wristR"])


def add_mane(b, hair):
    """The crown's cap and the three long locks that stream from it; hair: how far of his length they run."""
    def cut(L):
        A = np.array(L, float); S = spline(A[:, :3], n=33); r = np.interp(np.linspace(0, 1, 33), np.linspace(0, 1, len(A)), A[:, 3]); j = np.linspace(0, 32 * hair, 9); k = np.arange(33)
        Q = np.stack([np.interp(j, k, S[:, i]) for i in range(3)] + [np.interp(j / hair, k, r)], 1); return [tuple(q) for q in Q]
    b.add("cap", H.ball(0, -0.024, 0.034, (0.069, 0.072, 0.062)), CREAM, "head")
    for nm, L, w in (("top", [(272, 100, 0.035, 28), (238, 108, 0.01, 33), (196, 134, -0.02, 32), (150, 170, -0.035, 25), (116, 197, -0.04, 15), (92, 212, -0.045, 1)], 1.0), ("mid", [(252, 118, 0.0, 28), (212, 150, -0.04, 31), (166, 188, -0.065, 25), (124, 217, -0.075, 15), (91, 238, -0.08, 1)], 1.0),
                     ("low", [(244, 140, -0.04, 26), (212, 180, -0.085, 25), (180, 212, -0.095, 17), (142, 238, -0.095, 1)], 0.9)):
        P = cut(L); lock(b, nm, V.line(P), np.array([p[3] for p in P]) * V.q, V.N, CREAM, "head", f=0.95 * w)
    X = lambda P: V.pic(P)
    b.paint(lambda P: 0.75 * smoothstep(-10, 26, X(P)[1] - np.interp(X(P)[0], [90, 150, 200, 250], [222, 182, 148, 118])), CREAMDK, on=["top", "mid", "low"])
    b.k.weigh = sibling("ponyta").shared(lambda P: 1 - smoothstep(190, 262, X(P)[0]), "head", "body", 0.8)
    b.build(voxel=0.0078, smooth=3, name="mane", surface="fur", wband=0.05)


MASK = [(-0.056, 0.05), (0.03, -0.008), (0.066, -0.014), (0.2, -0.02), (0.2, -0.2), (0.012, -0.2), (0.004, -0.058), (-0.014, -0.044), (-0.05, -0.046), (-0.032, -0.024), (-0.074, 0.004), (-0.046, 0.017)]


def add_head(b, hair):
    A = lambda n, s, c=RED, **kw: b.add(n, s, c, "head", **kw)
    A("skull", H.ball(0, 0, 0, (0.064, 0.074, 0.074)), CREAM); A("neck", tube([V(262, 168, 0.0), H(0, -0.01, -0.03)], [0.06, 0.055]), CREAM)
    A("beak", H.tube([(0, 0.02, -0.006, 0.05), (0, 0.058, -0.022, 0.034), (0, 0.082, -0.042, 0.019), (0, 0.092, -0.06, 0.006)]))
    A("chin", H.tube([(0, 0.0, -0.055, 0.032), (0, 0.032, -0.083, 0.016), (0, 0.044, -0.094, 0.006)]))
    b.add("tongue", H.ball(0, 0.036, -0.064, (0.017, 0.022, 0.0085), tilt=30), "#C9646C", "head", fuse=False, surface="skin")
    b.paint(lambda P: lx.poly_mask(H.back(P)[1], H.back(P)[2], MASK, edge=0.0032), RED, on=["skull", "beak", "neck"])
    b.paint(lambda P: lx.poly_mask(H.back(P)[1], H.back(P)[2], [(0.014, -0.05), (0.06, -0.05), (0.045, -0.078), (0.016, -0.074)], edge=0.0026), "#7E2A33", on=["skull", "beak", "chin"])
    for t, s, q in (("R", 1, (266, 62, 0.15)), ("L", -1, (326, 76, 0.05))):
        p = H(0.024 * s, 0.066, -0.006); q = p + (V(*q) - p) * (0.2 + 0.8 * hair); lock(b, "horn" + t, [p, p * 0.6 + q * 0.4 + H.S * s * 0.016 + H.F * 0.018, q], [0.0125, 0.0105, 0.0012], V.N, RED, "head", f=0.8, fuse=False, seg=12, surface="shell")


GLARE = [(-1.08, -0.42), (-0.3, 0.28), (0.45, 0.92), (0.98, 0.98), (1.0, 0.1), (0.6, -0.72), (0.0, -0.98), (-0.62, -0.86)]


def places():
    return [(H(0.055 * s, 0.026, -0.004), H.way(s, 0.62, 0.04)) for s in (1, -1)]


def blaziken(src, out, hair=1.0):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_head(b, hair); tree = b.skin(0.0066); add_legs(b); add_body(b, hair); add_arms(b)
    sibling("ponyta").crumbs(b.build(voxel=0.0078, smooth=3, band=0.0045, wband=0.045), 30)
    add_mane(b, hair)
    hy.gaze(b, tree, places(), (0.034, 0.0285), GLARE, [(None, SCLERA, None), (so.oval(0.4, 0.52, (-0.24, -0.18)), BLUE, None), (so.oval(0.19, 0.27, (-0.28, -0.16)), INK, None), (so.oval(0.09, 0.11, (-0.42, 0.04)), "#FFFFFF", None)], INK, brow=(0.14, 0.62), rim=1.12, line=0.3, fine=0.011, base=0.006)
    k.export(out)


if __name__ == "__main__":
    blaziken(*args())
