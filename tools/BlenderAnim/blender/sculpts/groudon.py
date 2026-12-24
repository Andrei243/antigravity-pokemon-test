# Groudon sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/groudon.py -- <the export's Groudon.glb> <out.glb>
# From its 3D picture, a side view read in a mirror so that it looks the game's way, and laid out in its pixels on the plane the
# front camera sees (hypno.py's View), its body aslant to that plane: a mountain that walks. A back arched like a bridge, all
# red plates parted by black seams over a grey belly, a row of white spikes down either flank; legs like pillars with a
# ringed boss on the thigh and three great claws; arms as heavy, a boss at each elbow, four claws hanging; a short tail
# that ends in a comb of four red fins. The head is carried low before it, a ridged red visor over a grey jaw full of
# teeth, two long plates hanging beside it, a round gold eye in a black mask.
# Turned some twenty degrees at rest, as arceus.py is, so that both cameras see it near its side.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

sc = sibling("sceptile"); hy, lx, lock, so, ball, limb, blob, cutout, Z = sc.hy, sc.lx, sc.lock, sc.so, sc.ball, sc.limb, sc.blob, sc.cutout, sc.Z
RED, REDDK, REDLT, GREY, GREYDK, WHITE, BLACK, GOLD = "#C81D34", "#971127", "#DC3148", "#8F827A", "#6D625B", "#DDE2E6", "#141214", "#F0CC1E"
q = 0.00207
V = hy.View(q, 250, 495, flip=True)
YAW = math.radians(62)
F = -V.E * math.sin(YAW) + V.N * math.cos(YAW); S = V.E * math.cos(YAW) + V.N * math.sin(YAW)          # the way it faces, its left side
O = V(250, 0) * (1, 1, 0)


def narrow(X):
    X = 172 - (172 - X) * 0.88 if X < 172 else X; return 250 + (X - 250) * 0.945


def drawn(X):
    X = 250 + (X - 250) / 0.945; return np.where(X < 172, 172 - (172 - X) / 0.88, X)


def M(X, Y, s=0.0):
    """A place seen at the pixel (X, Y) that lies s to its left of the middle plane; all of it a little shorter than
    drawn, the tail most, or it leaves the board."""
    X = narrow(X)
    a = (X - 250) * q                                             # along the picture, forward: f sin - s cos
    f = (a + s * math.cos(YAW)) / math.sin(YAW); d = f * math.cos(YAW) + s * math.sin(YAW); return V(X, Y, d)


def fold(P):
    """The pixels of places on the model, its far side read as the near one's mirror."""
    s = (P - O) @ S; X, Y = V.pic(P - np.outer(2 * np.minimum(s, 0), S)); return drawn(X), Y


def far(P):
    P = np.asarray(P, float); return P - np.outer(2 * ((P - O) @ S), S).reshape(P.shape)


def bar(b, name, bone, L, colour, seg=24, **kw):
    """A limb or a body along (X, Y, s, half its width in pixels)."""
    b.add(name, tube([M(*p[:3]) for p in L], np.array([p[3] for p in L]) * q, seg=seg, per=7), colour, bone, **kw)


def seam(b, L, on, half=2.7, near=None):
    """A black joint between the plates, along pixels of the near side; near: only on what lies nearer than that."""
    A = np.array(L, float)
    def f(P):
        X, Y = fold(P) if near is None else V.pic(P); X = X if near is None else drawn(X); Q = np.stack([X, Y], 1); d = np.full(len(P), 99.0)
        for a, c in zip(A, A[1:]):
            e = c - a; t = np.clip(((Q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(*(Q - a - t[:, None] * e).T))
        return inside(d - half, 1.5) * (1.0 if near is None else inside(near - P @ V.N, 0.01))
    b.paint(f, BLACK, on=on)


def spike(b, name, bone, base, tip, r, both=True):
    """A thick cone with a round foot sunk in the hide; both: its twin on the far side too."""
    p, t = M(*base), M(*tip); d = t - p; V_, F_ = outward(tube([p, p + d * 0.12, p + d * 0.42, p + d * 0.75, t], np.array([r * 0.86, r, r * 0.74, r * 0.34, 0.5]) * q, seg=16, per=4))
    b.add(name, (V_, F_), WHITE, bone, fuse=False, surface="shell")
    if both:
        b.add(name + "far", (far(V_), [f[::-1] for f in F_]), WHITE, bone, fuse=False, surface="shell")


def claw(b, name, bone, L, r):
    b.add(name, outward(tube([M(*p) for p in L], np.array([r * 0.8, r, r * 0.66, 0.5]) * q, seg=16, per=5)), WHITE, bone, fuse=False, surface="shell")


BELLY = [(120, 398), (196, 392), (196, 345), (212, 318), (240, 284), (262, 260), (300, 238), (345, 232), (386, 240), (420, 262), (430, 440), (60, 470), (30, 392), (80, 384)]


def add_body(b):
    bar(b, "trunk", "body", [(172, 362, 0, 50), (212, 336, 0, 66), (262, 291, 0, 78), (312, 246, 0, 69), (356, 216, 0, 47)], RED, seg=30)
    bar(b, "belly", "body", [(212, 356, 0, 50), (262, 338, 0, 62), (306, 296, 0, 55)], GREY); bar(b, "neck", "head", [(346, 222, 0, 48), (384, 220, 0, 40), (412, 230, 0, 36)], RED)
    bar(b, "tail", "tail", [(172, 372, 0, 48), (122, 380, 0, 38), (84, 374, 0, 31), (58, 364, 0, 24)], RED)
    for i, (x, s) in enumerate(((-24, 0.062), (-8, 0.021), (8, -0.021), (24, -0.062))):        # the comb
        X = 63 + x * 0.98; lock(b, f"fin{i}", [M(X + 22, 344, s), M(X + 5, 322, s * 1.05), M(X - 4, 296, s * 1.1), M(X + 1, 266, s * 1.12)], np.array([20, 21, 14, 0.8]) * q, S, RED, "tail", f=0.42)
    b.paint(lambda P: lx.poly_mask(*fold(P), BELLY, edge=1.5), GREY, on=["trunk", "belly", "neck", "tail"])
    b.paint(lambda P: 0.8 * smoothstep(V(0, 330)[2], V(0, 405)[2], P[:, 2]) * lx.poly_mask(*fold(P), BELLY, edge=1.5), GREYDK, on=["trunk", "belly", "tail"])
    for L in ([(323, 160), (318, 214)], [(319, 191), (286, 195), (274, 184)], [(398, 172), (372, 184), (361, 210)], [(254, 200), (250, 222), (222, 250), (214, 234)], [(222, 250), (227, 272)], [(183, 270), (194, 297), (178, 315), (160, 320)], [(194, 297), (203, 310)],
              [(262, 252), (246, 262), (232, 276)], [(226, 288), (212, 310)], [(200, 322), (182, 340)], [(142, 336), (100, 342), (68, 346), (52, 362)], [(90, 346), (78, 366), (80, 380)], [(116, 344), (110, 372), (122, 384)]):
        seam(b, L, ["trunk", "belly", "neck", "tail"])
    for i, (p, t, r, s, bone) in enumerate((((330, 224), (283, 232), 14, 0.142, "body"), ((362, 222), (322, 226), 14, 0.1, "body"), ((394, 238), (360, 236), 13, 0.082, "head"), ((236, 278), (193, 280), 14, 0.146, "body"), ((206, 314), (161, 317), 14, 0.132, "body"),
                                            ((112, 398), (66, 408), 13, 0.07, "tail"), ((84, 386), (44, 390), 11.5, 0.058, "tail"), ((60, 370), (18, 371), 11, 0.045, "tail"))):
        spike(b, f"spike{i}", bone, (*p, s), (*t, s + 0.02), r)


def add_legs(b):
    bar(b, "legR", "legR", [(172, 372, 0.12, 52), (168, 402, 0.15, 48), (163, 430, 0.155, 45), (161, 453, 0.155, 45)], RED, seg=26)
    b.add("bossR", ball(M(172, 393, 0.2), (0.069, 0.069, 0.05), S * 0 + F, Z), RED, "legR")
    bar(b, "legL", "legL", [(300, 372, -0.12, 46), (326, 398, -0.145, 41), (325, 428, -0.15, 38), (324, 450, -0.15, 38)], RED, seg=26)
    for t, X, Y, s, r in (("R", 160, 474, 0.155, 0.093), ("L", 323, 458, -0.15, 0.08)):
        c = M(X, Y, s); c[2] = 0.046; b.add("sole" + t, ball(c + F * 0.012, (r * 1.08, r, 0.046), F, Z), RED, "leg" + t)
    for t, c, y in (("R", ((128, 458, 122, 498), (160, 462, 158, 505), (190, 458, 200, 497)), 0.2), ("L", ((308, 452, 314, 492), (334, 450, 346, 488), (352, 440, 370, 474)), -0.105)):
        for i, (X, Y, u, v) in enumerate(c):
            claw(b, f"claw{t}{i}", "leg" + t, [(X, Y - 6, y), (X * 0.75 + u * 0.25, Y * 0.72 + v * 0.28, y + 0.02), (X * 0.35 + u * 0.65, Y * 0.35 + v * 0.65, y + 0.03), (u, v, y + 0.03)], 13)
    own = ["legR", "bossR"]; th = np.linspace(0, 2 * math.pi, 40); seam(b, [(172 + 34 * math.cos(a), 393 + 35 * math.sin(a)) for a in th], own, 2.9, near=0.0)
    for L in ([(146, 418), (122, 426), (128, 450)], [(171, 428), (161, 450)], [(192, 420), (203, 433), (192, 454)]):
        seam(b, L, own, near=0.0)
    for L in ([(312, 392), (322, 406), (340, 410), (352, 400)], [(322, 406), (318, 420), (326, 436)], [(341, 410), (346, 422), (342, 436)]):
        seam(b, L, ["legL"], near=-0.2)


def add_arms(b):
    bar(b, "armR", "armR", [(286, 246, 0.12, 36), (278, 266, 0.165, 35), (280, 298, 0.185, 36), (286, 330, 0.19, 36), (292, 342, 0.19, 32)], RED, seg=26)
    b.add("bossA", ball(M(267, 283, 0.232), (0.048, 0.046, 0.036), F, Z), RED, "armR")
    for i, L in enumerate(([(262, 346), (272, 366), (284, 382), (300, 397)], [(287, 348), (296, 372), (304, 392), (313, 410)], [(310, 336), (322, 356), (332, 374), (343, 394)], [(322, 314), (332, 330), (337, 344), (338, 362)])):
        claw(b, f"clawA{i}", "armR", [(*p, 0.2 + 0.012 * (1 - abs(i - 1)) - 0.03 * (i == 3)) for p in L], 13.5)
    own = ["armR", "bossA"]
    seam(b, [(248, 268), (252, 248), (270, 237), (276, 252), (288, 262), (290, 280), (280, 295), (262, 298), (247, 290), (244, 276)], own, near=0.05)
    for L in ([(260, 298), (254, 322), (261, 352)], [(270, 299), (276, 324), (284, 352)], [(279, 296), (296, 308), (306, 340)]):
        seam(b, L, own, near=0.05)
    bar(b, "armL", "armL", [(330, 268, -0.12, 34), (372, 288, -0.15, 31), (412, 302, -0.15, 31), (436, 318, -0.145, 32)], RED)
    b.paint(lambda P: inside(-((P - M(412, 302, -0.15)) @ unit(*(S * 0.85 - Z * 0.35 + F * 0.3))) - 0.008, 0.004), GREY, on=["armL"])
    for i, L in enumerate(([(462, 302), (474, 312), (482, 326), (488, 346)], [(426, 338), (425, 356), (426, 372), (429, 392)], [(446, 338), (448, 358), (448, 374), (447, 394)], [(462, 328), (470, 346), (473, 364), (472, 386)])):
        claw(b, f"clawB{i}", "armL", [(*p, -0.135 + 0.01 * i) for p in L], 12.5)


H = sc.Head(V, M(430, 230, 0.0), 62, 0, 1.02)
MASK = [(-0.034, 0.054), (0.022, 0.028), (0.066, 0.006), (0.108, -0.055), (0.08, -0.052), (0.09, -0.088), (0.044, -0.062), (0.018, -0.044), (0.008, -0.018), (-0.008, -0.006), (-0.006, 0.012), (-0.032, 0.034)]


def add_head(b):
    A = lambda n, s, c=RED, **kw: b.add(n, s, c, "head", **kw)
    A("skull", H.ball(0, -0.01, 0.0, (0.094, 0.1, 0.078))); A("visor", H.ball(0, 0.05, 0.012, (0.088, 0.112, 0.068), tilt=34)); A("nose", H.tube([(0, 0.09, -0.012, 0.052), (0, 0.137, -0.045, 0.03), (0, 0.153, -0.074, 0.012)]))
    for i, s in enumerate((0.078, 0.027, -0.027, -0.078)):       # the ridges that run up from the nose and stand off the brow in points
        lock(b, f"ridge{i}", H.line([(s * 0.3, 0.146, -0.028), (s * 0.7, 0.108, 0.036), (s * 1.0, 0.058, 0.093), (s * 1.12, 0.016, 0.152)]), np.array([0.017, 0.032, 0.036, 0.0015]) * H.k, H.S, RED, "head", f=0.52)
    for t, s in (("R", 1), ("L", -1)):                           # the plates that hang beside the jaw
        lock(b, "plate" + t, H.line([(0.092 * s, -0.045, 0.03), (0.113 * s, -0.07, -0.05), (0.116 * s, -0.092, -0.12), (0.112 * s, -0.103, -0.178)]), np.array([0.05, 0.034, 0.026, 0.016]) * H.k, H.way(s, 0, 0.1), RED, "head", f=0.45)
    A("jaw", H.tube([(0, -0.045, -0.055, 0.066), (0, 0.03, -0.083, 0.055), (0, 0.092, -0.105, 0.034), (0, 0.118, -0.112, 0.02)]), GREY)
    b.paint(lambda P: 0.8 * smoothstep(-0.09, -0.14, H.back(P)[2]), GREYDK, on=["jaw"])
    b.paint(lambda P: lx.poly_mask(H.back(P)[1], H.back(P)[2], MASK, edge=0.0032) * inside(0.03 - np.abs(H.back(P)[0]), 0.004), BLACK, on=["skull", "visor", "nose", "ridge"])
    b.paint(lambda P: inside(np.abs(H.back(P)[2] + 0.052 + 0.3 * (H.back(P)[1] - 0.02)) - 0.0045, 0.003) * inside(0.01 - H.back(P)[1], 0.004), BLACK, on=["jaw", "visor", "nose", "skull"])


def add_teeth(b, tree):
    from mathutils import Vector
    for s in (1, -1):
        for i in range(6):
            f = 0.03 + 0.019 * i; z = -0.052 - 0.3 * (f - 0.02); o = H(0, f, z); d = H.way(s, 0.12 + 0.12 * i, 0); h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d))[0]
            if h is not None:
                p = np.array(h) - d * 0.003; b.add(f"tooth{s}{i}", outward(tube([p + Z * 0.004, p - Z * 0.008, p - Z * 0.0225], [0.0088, 0.0082, 0.001], seg=10, per=3)), WHITE, "head", fuse=False, surface="shell")


ROUND = so.clip(so.oval(1.0, 1.0, n=48), 0.72, 0.3)


def places(tree):
    from mathutils import Vector
    R = []
    for s in (1, -1):
        d = H.way(s, 0.5, 0.1); o = H(0, 0.048, -0.02); h = tree.ray_cast(Vector(o + d * 0.4), Vector(-d))[0]; R.append((np.array(h), d))
    return R


def groudon(src, out):
    k = Kit(src, coat="skin"); b = lx.Beast(k)
    add_head(b); tree = b.skin(0.0072); add_teeth(b, tree); add_body(b); add_legs(b); add_arms(b)
    sibling("ponyta").crumbs(b.build(voxel=0.0083, smooth=4, band=0.004, wband=0.05), 30)
    hy.gaze(b, tree, places(tree), (0.0245, 0.0235), ROUND, [(None, GOLD, None), (so.oval(0.56, 0.56, (-0.05, 0.02)), BLACK, None), (so.oval(0.2, 0.2, (-0.12, 0.16)), "#FFFFFF", None)], BLACK, brow=(0.18, 0.55), rim=1.1, line=0.26, fine=0.019, base=0.006, shut="#8E8478")
    # built on the picture's plane, then all of it turned eight degrees back toward the way its bones look, which brings it
    # within the board and its limbs nearer to their joints
    import bpy
    a = math.radians(8); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            co = np.array([v.co for v in ob.data.vertices]) @ R.T; ob.data.vertices.foreach_set("co", co.ravel()); ob.data.update()
    k.export(out)


if __name__ == "__main__":
    groudon(*args())
