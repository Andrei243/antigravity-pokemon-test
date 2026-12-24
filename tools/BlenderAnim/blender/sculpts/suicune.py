# Suicune sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/suicune.py -- <the export's Suicune.glb> <out.glb>
# From its 3D picture, a side view whose pixels all of it is traced in: a lean greyhound of a beast in mid stride, deep in
# the breast and drawn up at the loins, on long legs that taper to small paws. From between its eyes one great crystal of a
# crest sweeps up and back, a horn laid back at either side of it; behind it a violet mane streams over the whole back in
# two rows of billows, one great wave and then another, to a torn tip; two white ribbons leave the rump, turn over behind
# it and run forward along the flanks. White muzzle, throat, breast and belly, white diamonds down each side.
# The mane streams a little to +X, so that both of the game's cameras see it from its side.
#
# WRITTEN TO BE GROWN FROM: the three beasts stand on what is here first (Side, limb, mass), raikou.py and entei.py.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, ribbon, outward, args, sibling

lx = sibling("luxio"); lock, so, ex, cutout = lx.lock, lx.so, lx.ex, lx.cutout
po = sibling("ponyta"); shared, crumbs = po.shared, po.crumbs


# ==== the three beasts' ========================================================================================================
class Side:
    """The pixels of a picture of a beast that looks left, seen from its side and a little from before it: S(X, Y, x) is the
    place on the model at x aside of its middle, S.pic(P) the pixels of places on it. q: metres a pixel; x0: the pixel over
    the model's middle; turn: how far the picture shows it from before, dip from above."""

    def __init__(S, q, x0, turn=0.37, dip=0.08, ground=500):
        S.q, S.x0, S.a, S.c, S.dip, S.g = q, x0, turn, math.sqrt(1 - turn * turn), dip, ground

    def __call__(S, X, Y, x=0.0):
        y = ((X - S.x0) * S.q - S.a * x) / S.c; return np.array([x, y, (S.g - Y) * S.q + S.dip * (S.c * x - S.a * y - 0.06)])

    def line(S, pts):
        return [S(*p) for p in pts]

    def foot(S, X, x):
        p = S(X, S.g, x); p[2] = 0.0; return p

    def flank(S, P, x=0.09):
        """The pixels a place on either flank has, straight from the side as if it lay x out: for marks painted on it."""
        return (S.a * x + S.c * P[:, 1]) / S.q + S.x0, S.g - (P[:, 2] - S.dip * (S.c * x - S.a * P[:, 1] - 0.06)) / S.q

    def pic(S, P, both=True):
        """both: the far side is read as the near one's mirror."""
        x = np.abs(P[:, 0]) if both else P[:, 0]
        return (S.a * x + S.c * P[:, 1]) / S.q + S.x0, S.g - (P[:, 2] - S.dip * (S.c * x - S.a * P[:, 1] - 0.06)) / S.q


def limb(b, S, name, bone, pts, colour, flat=1.0):
    """A leg by the picture: at each side's own (X, Y, x, half its width in pixels), from the shoulder or the hip to the ankle."""
    def make(s):
        V, F = tube(S.line([p[:3] for p in pts[s]]), np.array([p[3] for p in pts[s]]) * S.q, seg=20, per=6); m = np.median(V[:, 0]); V[:, 0] = m + (V[:, 0] - m) * flat; return V * (1 if s == "R" else -1, 1, 1), F if s == "R" else [f[::-1] for f in F]
    b.each(name, make, colour, bone)


def mass(b, S, name, bone, X, Y, x, r, colour, rot=(0, 0, 0), **kw):
    """A round mass by the picture: r its half sizes (aside in metres, along and up in pixels)."""
    b.add(name, ell(S(X, Y, x), (r[0], r[1] * S.q, r[2] * S.q), rot=rot), colour, bone, **kw)


def reweigh(ob, frm, to, share):
    """Of what hangs on one bone in a finished piece, a share by place is handed to another (loose pieces have one bone each)."""
    P = np.array([v.co for v in ob.data.vertices]); s = np.clip(share(P), 0, 1); A, B = (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n) for n in (frm, to))
    for v, t in zip(ob.data.vertices, s):
        w = {g.group: g.weight for g in v.groups}; m = w.get(A.index, 0.0) * float(t)
        if m > 1e-4:
            A.add([v.index], w[A.index] - m, "REPLACE"); B.add([v.index], w.get(B.index, 0.0) + m, "REPLACE")


def swept(P, share, y0=-0.1):
    """Places behind y0 lie aslant, the further back the further to +X: what streams back is seen from its side."""
    P = np.array(P, float); P[..., 0] += share * np.maximum(P[..., 1] - y0, 0) ** 1.15; return P


# ==== Suicune ==================================================================================================================
BLUE, WHITE, MANE, MANEDK, MANELT = "#58B4C2", "#DDE5EA", "#C29EE4", "#9E78CA", "#D8BCF0"
CREST, CRESTLT, CRESTDK, RED, INK = "#0E86B0", "#3CCBEF", "#0A648C", "#D8262E", "#16222C"
S = Side(0.0024, 244)
FORE = {"R": [(196, 292, 0.075, 36), (208, 345, 0.085, 27), (228, 392, 0.088, 17), (236, 440, 0.088, 12.5), (236, 482, 0.088, 12.5)],
        "L": [(160, 300, -0.06, 32), (136, 362, -0.08, 21), (112, 408, -0.085, 14), (82, 450, -0.085, 11.5), (64, 474, -0.085, 12)]}
HIND = {"R": [(342, 300, 0.07, 42), (360, 345, 0.085, 33), (396, 386, 0.09, 17.5), (415, 425, 0.09, 12.5), (416, 480, 0.09, 12.5)],
        "L": [(318, 305, -0.06, 40), (308, 352, -0.08, 27), (306, 400, -0.088, 15), (293, 436, -0.088, 12), (276, 470, -0.088, 12)]}
HEAD = 1.12


def add_body(b):
    mass(b, S, "chest", "body", 184, 298, 0, (0.092, 40, 46), BLUE, rot=(-10, 0, 0))
    b.add("middle", tube(S.line([(190, 292), (245, 294), (300, 294), (335, 298)]), np.array([42, 34, 33, 38]) * S.q, seg=24), BLUE, "body")
    mass(b, S, "rump", "body", 338, 294, 0, (0.088, 36, 40), BLUE)
    b.add("neck", tube(S.line([(182, 285), (146, 268), (112, 252)]), np.array([37, 30, 25]) * S.q), BLUE, "head")
    limb(b, S, "fore", "leg{s}", FORE, BLUE); limb(b, S, "hind", "hind{s}", HIND, BLUE)
    for name, bone, at in (("forepaw", "leg{s}", {"R": S.foot(230, 0.088), "L": S.foot(54, -0.085)}), ("hindpaw", "hind{s}", {"R": S.foot(410, 0.09), "L": S.foot(268, -0.088)})):
        lx.paw(b, name, {s: at[s] * (1 if s == "R" else -1, 1, 1) for s in "RL"}, (0.042, 0.049, 0.029), BLUE, bone)
    # white: the throat and the breast, the belly, the inner side of every leg's upper half
    THROAT = [(40, 262), (100, 262), (128, 276), (150, 296), (172, 314), (177, 340), (170, 372), (120, 420), (20, 420)]
    b.paint(lambda P: lx.poly_mask(*S.pic(P), THROAT, edge=1.8), WHITE, on=["chest", "neck"])
    b.paint(lambda P: lx.poly_mask(*S.pic(P), [(175, 335), (232, 326), (268, 322), (330, 318), (340, 400), (170, 400)], edge=1.8) * inside(np.abs(P[:, 0]) - 0.075, 0.004), WHITE, on=["chest", "middle", "rump"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.07 + 0.36 * np.maximum(0.36 - P[:, 2], 0), 0.004), WHITE, on=["fore", "hind"])
    for O in ([(236, 268), (264, 283), (242, 300), (222, 288)], [(207, 297), (228, 312), (214, 336), (193, 334)], [(318, 262), (346, 270), (326, 292), (304, 276)], [(350, 286), (373, 304), (360, 334), (340, 328)],
              [(300, 292), (314, 304), (302, 318), (290, 306)], [(364, 332), (380, 326), (384, 350), (369, 344)]):
        b.paint(lambda P, O=O: lx.poly_mask(*S.flank(P), O, edge=1.4) * inside(0.058 - np.abs(P[:, 0]), 0.004), WHITE)
    for bone, O in (("fore", [(222, 366), (233, 378), (228, 394), (215, 382)]), ("hind", [(382, 356), (397, 364), (398, 382), (384, 378)])):
        b.paint(lambda P, O=O: lx.poly_mask(*S.flank(P), O, edge=1.4) * (P[:, 0] > 0.085), WHITE, on=[bone + "R"])


def add_head(b):
    b.look(S(128, 258), yaw=-14, size=HEAD)
    mass(b, S, "skull", "head", 108, 252, 0, (0.06, 26, 25), BLUE)
    b.add("snout", tube(S.line([(100, 255), (76, 263), (57, 267)]), np.array([21, 14.5, 10]) * S.q), WHITE, "head")
    mass(b, S, "jaw", "head", 88, 272, 0, (0.034, 24, 9), WHITE)
    lock(b, "beard", S.line([(92, 276), (92, 290), (97, 300)]), np.array([8, 5.5, 0.8]) * S.q, (1, 0, 0), WHITE, "head", f=0.7)
    b.paint(lambda P: lx.poly_mask(*S.pic(P), [(30, 240), (72, 240), (92, 236), (96, 258), (112, 268), (124, 275), (140, 300), (30, 300)], edge=1.8), WHITE, on=["skull", "snout", "jaw", "neck"])


def add_crest(b):
    """The crystal, six-sided and drawn to a point, two bright faces down its front; a horn laid back at either side."""
    L = S.line([(70, 256), (80, 228), (104, 178), (140, 130), (170, 100), (188, 84)]); W = np.array([0.021, 0.038, 0.057, 0.05, 0.031, 0.004]); D = np.array([5, 15, 23, 22, 14, 2]) * S.q
    P = spline(L, n=40); t = np.linspace(0, 1, 40); w, d = (np.interp(t, np.linspace(0, 1, 6), Z) for Z in (W, D)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, (1.0, 0, 0))
    HEX = [(0.0, -1.0), (0.42, -0.72), (0.95, -0.06), (1.0, 0.06), (0.5, 0.78), (0.0, 0.9), (-0.5, 0.78), (-1.0, 0.06), (-0.95, -0.06), (-0.42, -0.72)]
    if (N[:, 1] < 0).mean() > 0.5:
        N = -N                                                       # toward the back, so that the first of HEX looks forward
    ring = []
    for (u0, v0), (u1, v1) in zip(HEX, HEX[1:] + HEX[:1]):
        ring += [(u0 + (u1 - u0) * i / 6, v0 + (v1 - v0) * i / 6) for i in range(6)]
    ring = np.array(ring); V = P[:, None] + np.outer(w, ring[:, 0])[..., None] * np.array([1.0, 0, 0]) + (d[:, None] * ring[:, 1][None])[..., None] * N[:, None]
    V, F = outward(ex.solid(V)); u = np.abs(V[:, 0]); near = ((V[:, None] - P[None]) ** 2).sum(2).argmin(1); u = u / w[near]; f = ((V - P[near]) * N[near]).sum(1) / d[near]
    m = inside(np.abs(u - 0.32) - 0.15, 0.07) * inside(f + 0.35, 0.1) * inside(0.05 - near / 39, 0.03) + inside(np.abs(f - 0.12) - 0.13, 0.08) * inside(0.62 - u, 0.08); m = np.clip(m, 0, 1)[:, None]
    dk = (inside(0.1 - u, 0.06) * inside(f + 0.4, 0.1))[:, None]; C = srgb(CREST) * (1 - m) + srgb(CRESTLT) * m; C = C * (1 - dk) + srgb(CRESTDK) * dk
    b.add("crest", (V, F), None, "head", tint=C, fuse=False, surface="shell")
    lock(b, "horn", S.line([(80, 234, 0.032), (99, 220, 0.056), (125, 203, 0.075), (155, 185, 0.084)]), np.array([6.5, 11, 9.5, 1]) * S.q, (1, 0, 0), CREST, "head", f=0.5, fuse=False, mirror=True, seg=14, surface="shell")


def add_mane(b):
    """Two rows of billows: the upper narrow, the lower broad enough to lie over both shoulders."""
    U = [(112, 226), (150, 196), (195, 158), (222, 158), (248, 184), (290, 168), (335, 158), (356, 172), (380, 198), (405, 200), (424, 208), (448, 184)]; UR = [14, 26, 34, 32, 20, 26, 31, 27, 13, 11, 6, 0.8]
    D = [(112, 238), (150, 232), (188, 240), (215, 238), (246, 220), (292, 204), (332, 210), (356, 222), (380, 232), (404, 228), (420, 220), (438, 204)]; DR = [16, 27, 39, 38, 25, 27, 32, 26, 20, 15, 9, 0.8]
    b.add("core", (swept(tube(S.line([(150, 212), (200, 202), (250, 200), (300, 186), (350, 192)]), np.array([16, 18, 17, 17, 14]) * S.q)[0], 0.42), tube(S.line([(150, 212), (200, 202), (250, 200), (300, 186), (350, 192)]), np.array([16, 18, 17, 17, 14]) * S.q)[1]), MANEDK, "body")
    for name, L, R, wide, col in (("top", U, UR, 0.95, MANE), ("low", D, DR, 1.12, MANE)):
        V, F = tube(S.line(L), np.array(R) * S.q, seg=26, per=7); V[:, 0] *= wide; b.add(name, (swept(V, 0.42), F), col, "body")
    def furrow(P):
        """How deep a place lies between the two rows."""
        Q = np.array(P, float); Q[:, 0] -= 0.42 * np.maximum(Q[:, 1] + 0.1, 0) ** 1.15; X, Y = S.pic(Q); m = np.interp(X, [112, 150, 190, 220, 250, 292, 335, 360, 380, 405, 424], [232, 212, 202, 196, 202, 186, 182, 196, 214, 214, 214]); return X, Y - m
    b.paint(lambda P: np.exp(-(furrow(P)[1] / 7) ** 2) * 0.8, MANEDK)
    b.paint(lambda P: 0.75 * smoothstep(0.02, 0.1, P[:, 2] - S(0, 0)[2] * 0 - np.interp(P[:, 1], [-0.35, -0.12, 0.0, 0.1, 0.22, 0.35, 0.5], [0.66, 0.78, 0.76, 0.72, 0.77, 0.7, 0.66])), MANELT)
    b.paint(lambda P: 0.7 * smoothstep(14, 40, furrow(P)[1]), MANEDK)
    b.k.weigh = shared(lambda P: 1 - smoothstep(-0.3, -0.16, P[:, 1]), "body", "head", 0.85)
    crumbs(b.k.build(voxel=0.0088, smooth=4, name="mane", wband=0.05))


def add_ribbons(b):
    NEAR = [(352, 268, 0.03), (392, 266, 0.07), (432, 250, 0.10), (462, 226, 0.13), (458, 204, 0.15), (432, 224, 0.165), (400, 272, 0.18), (360, 330, 0.19), (320, 380, 0.195), (290, 408, 0.2), (266, 402, 0.205), (280, 358, 0.205), (304, 308, 0.205), (306, 276, 0.2), (274, 274, 0.2), (232, 302, 0.2), (198, 344, 0.195), (177, 392, 0.185), (166, 438, 0.17)]
    FAR = [(352, 268, -0.03), (392, 262, -0.07), (430, 246, -0.10), (450, 226, -0.13), (436, 212, -0.15), (404, 232, -0.17), (366, 284, -0.185), (330, 336, -0.19), (296, 372, -0.195), (268, 372, -0.2), (266, 336, -0.2), (268, 300, -0.2), (238, 278, -0.2), (190, 276, -0.19), (140, 284, -0.17), (98, 306, -0.15), (72, 350, -0.135), (76, 410, -0.12)]
    for name, L, face in (("near", NEAR, (0.72, -0.68, 0.1)), ("far", FAR, (0.1, -0.98, 0.1))):
        n = len(L); w = np.interp(np.linspace(0, 1, n), [0, 0.08, 0.8, 1], [0.03, 0.054, 0.05, 0.003]); b.add(name, ribbon(S.line(L), w, 0.012, face=unit(*face), per=14), WHITE, "tail", fuse=False, surface="cloth")
    reweigh(b.build(name="ribbons"), "tail", "body", lambda P: 0.85 * (1 - smoothstep(0.12, 0.42, P[:, 1])))


def add_face(b, tree):
    p = so.Face(tree, S(58, 262), (0, -1, 0.35)); b.add("nose", cutout(p.at, [(-0.011, 0.005), (0, 0.0075), (0.011, 0.005), (0.006, -0.005), (0, -0.0075), (-0.006, -0.005)], 0.0035, 0.008, 0.008), "#8FA6B4", "head", fuse=False, surface="skin")
    for s in (1, -1):
        p = so.Face(tree, S(74, 271, 0.03), (1, -0.35, -0.1), s); b.add(f"mouth{s}", cutout(p.at, so.stroke([(-0.04, -0.002), (-0.014, -0.004), (0.012, 0.004), (0.03, 0.013)], 0.0052), 0.003, 0.008, 0.009), INK, "head", fuse=False, surface="skin")


EYE = [(-1.1, -0.55), (-0.5, 0.2), (0.25, 0.75), (1.1, 1.0), (1.05, 0.1), (0.6, -0.6), (0.0, -0.9), (-0.6, -0.85)]


def add_eyes(b, tree):
    ex.eyes_of(b, tree, S(88, 250, 0.045), unit(0.82, -0.56, 0.12), (0.027, 0.0215), EYE, [(None, "#F2F5F7", None), (so.oval(0.46, 0.8, (-0.22, -0.05)), RED, None), (so.oval(0.2, 0.42, (-0.26, -0.05)), INK, None), (so.oval(0.13, 0.17, (-0.42, 0.22)), "#FFFFFF", None)],
               INK, brow=(-0.06, 0.75), rim=1.12, line=0.3, fine=0.016, base=0.006)


def suicune(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k)
    add_body(b); add_head(b); tree = b.skin(0.0064); add_face(b, tree); add_crest(b); b.ahead()
    b.build(voxel=0.0078, smooth=5, band=0.004, wband=0.05)
    add_mane(b); add_ribbons(b)
    b.again(); add_eyes(b, tree); b.ahead()
    k.export(out)


if __name__ == "__main__":
    suicune(*args())
