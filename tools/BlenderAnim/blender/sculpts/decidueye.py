# Decidueye sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/decidueye.py -- <the export's Decidueye.glb> <out.glb>
# From its 3D picture, laid out in its pixels, read in a mirror so that it faces as the others do, on the plane the game's front
# camera sees (hypno.py's View; solgaleo.py's flat, roll and line): an owl of an archer at full draw. One wing is thrown wide,
# a dozen long brown feathers under a tan arm with three pale fingers, an arrow of orange heads along it; the other hangs
# as a cloak to the ground. A ragged green hood over a masked face with ember eyes, a pale quill in it like a hat's
# feather, a green mantle tied at the throat by an orange bow whose strings end in leaves; a slim pale body on talons.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, args, sibling

so_ = sibling("solgaleo"); hy, lx, lock, so, ball, limb, Z, plume, Head, pane, laid, Flank, flat, line, oval, roll = so_.hy, so_.lx, so_.lock, so_.so, so_.ball, so_.limb, so_.Z, so_.plume, so_.Head, so_.pane, so_.laid, so_.Flank, so_.flat, so_.line, so_.oval, so_.roll
GREEN, GREENLT, GREENDK, TAN, TANLT, TANDK, CREAM, CREAMDK, WHITE, ORANGE, ORANGEDK, NAVY, EMBER, INK = "#14A876", "#22C28C", "#0B5A44", "#C98A52", "#E3A668", "#A66C3C", "#EDE7D6", "#CFC5AC", "#F8F6EE", "#F2643A", "#C2401F", "#17324A", "#C98634", "#10202C"
q = 0.0016
V = hy.View(q, 300, 494, flip=True)
K = lambda X: -0.3 * (np.asarray(X, float) - 300) * q                        # the whole stands a little turned, its open wing toward you
H = Head(V, V(330, 240, 0.045), 14)
FACE = Flank(V, H)
O = unit(*(V.N + 0.17 * Z))


def at(X, Y, d=0.0):
    return V(X, Y, float(K(X)) + d)


def on(o):
    return lambda X, Y, l: flat(V, X, Y, K(X) + o + np.asarray(l))


def rolls(b, n, t, L, c, **kw):
    roll(b, V, n, t, [(X, Y, float(K(X)) + d, w) for X, Y, d, w in L], c, **kw)


def leaves(b, n, t, L, c, f=0.4, **kw):
    plume(b, V, n, t, [(X, Y, float(K(X)) + d, w) for X, Y, d, w in L], c, f=f, fuse=False, **{"seg": 12, **kw})


def blade(b, name, bone, root, tip, w, o, front, back, tipped=None, blunt=0.75, n=22, m=9):
    """A feather with a round end from root to tip, w half its width; tipped: the colour of its last fifth."""
    r, t = np.array(root, float), np.array(tip, float); a = unit(*(t - r), 0)[:2]; s = np.array([-a[1], a[0]]); E = [(0.0, 0.3), (0.3, 0.8), (0.66, 1.0), (0.88, 0.92), (0.965, blunt), (1.0, 0.0)]; L = np.linalg.norm(t - r)
    def look(X, Y):
        v = ((X - r[0]) * a[0] + (Y - r[1]) * a[1]) / L; C = np.tile(srgb(front), (len(X), 1)) * (1 - 0.14 * smoothstep(0.6, 0.2, v))[:, None]
        if tipped:
            k = smoothstep(0.735, 0.765, v)[:, None]; C = C * (1 - k) + srgb(tipped) * k
        return C
    pane(b, name, bone, on(o), [tuple(r + (t - r) * v + s * w * u) for v, u in E], [tuple(r + (t - r) * v - s * w * u) for v, u in E], 0.007, 0.007, look, n=n, m=m, back=back)


def add_body(b):
    b.add("trunk", hy.turned(V, [(280, 0), (290, 30), (315, 38), (340, 36), (366, 37), (388, 38), (404, 22), (410, 0)], lambda y: 303 + 17 * smoothstep(330, 395, y), deep=0.82), CREAM, "body")
    limb(b, V, "legR", "legR", [(300, 380, 0.01, 25), (305, 404, 0.02, 20), (307, 430, 0.02, 15), (305, 452, 0.02, 16), (303, 468, 0.02, 14)], CREAM); limb(b, V, "legL", "legL", [(346, 380, -0.02, 25), (356, 404, -0.02, 20), (360, 430, -0.02, 15), (361, 454, -0.02, 16), (362, 470, -0.02, 14)], CREAM)
    for t, X, Y, d, T in (("R", 303, 472, 0.02, [((250, 476), (242, 492), 0.06), ((270, 480), (262, 497), 0.09), ((296, 482), (290, 500), 0.1)]), ("L", 362, 474, -0.02, [((348, 484), (345, 503), 0.06), ((370, 484), (368, 501), 0.07), ((386, 478), (392, 498), 0.03)])):
        for i, (k, e, z) in enumerate(T):
            a = "leg" + t; limb(b, V, f"toe{t}{i}", a, [(X, Y, d, 10), ((X + k[0]) / 2, (Y + k[1]) / 2 - 2, (d + z) / 2, 8), (*k, z, 6)], CREAM, seg=14); roll(b, V, f"claw{t}{i}", a, [(*k, z, 4.6), ((k[0] * 0.35 + e[0] * 0.65), (k[1] + e[1]) / 2 - 2, z + 0.006, 4.2), (*e, z + 0.006, 0.6)], NAVY, seg=10)
        limb(b, V, "spur" + t, "leg" + t, [(X, Y, d, 9), (X + 16, Y + 6, d - 0.02, 7), (X + (30 if t == "R" else 18), Y + 7, d - 0.035, 4)], CREAM, seg=12)
    for t, X, Y, d in (("R", 305, 458, 0.02), ("L", 361, 463, -0.02)):
        for i in range(8):
            a = 2 * math.pi * i / 8; e = V.E * math.cos(a) + V.N * math.sin(a); c = V(X, Y, d); lock(b, f"cuff{t}{i}", [c + e * 0.018 + Z * 0.03, c + e * 0.03 + Z * 0.008, c + e * 0.034 - Z * 0.012], [0.011, 0.012, 0.0009], e, CREAM, "leg" + t, f=0.4, fuse=False, seg=10)
    b.paint(lambda P: 0.7 * smoothstep(330, 300, V.pic(P)[1]), CREAMDK, on=["trunk"]); b.paint(lambda P: 0.6 * smoothstep(-0.0, -0.06, P @ V.N - K(V.pic(P)[0])), CREAMDK, on=["trunk", "leg"])


def add_wing(b):
    """The wing drawn wide: feathers, the sheet over their roots, the arm and its three fingers."""
    hub = (262, 262); T = [((38, 243), 23), ((50, 279), 23), ((65, 319), 23), ((92, 352), 23), ((126, 385), 23), ((166, 414), 23), ((224, 441), 23), ((268, 457), 24)]
    R = [(150, 196), (168, 208), (186, 220), (204, 234), (222, 248), (238, 262), (254, 274), (272, 286)]
    for i, ((t, w), r) in enumerate(zip(T, R)):
        blade(b, f"quill{i}", "wingR", r, t, w, 0.004 * (i % 2) - 0.002 * i, TAN, TANLT, blunt=0.62)
    pane(b, "sheet", "wingR", on(0.008), [(292, 300), (268, 262), (222, 232), (168, 194), (118, 168)], [(292, 300), (284, 372), (236, 372), (180, 334), (134, 286), (104, 232), (118, 168)], 0.012, 0.012, lambda X, Y: np.tile(srgb(TAN), (len(X), 1)), n=34, m=17, back=TANLT)
    blade(b, "finger0", "wingR", (140, 170), (57, 126), 15, 0.018, TANLT, TANLT, WHITE); blade(b, "finger2", "wingR", (150, 190), (46, 173), 18, 0.004, TAN, TANLT, WHITE); blade(b, "finger1", "wingR", (160, 188), (86, 153), 14.5, 0.034, TANLT, TANLT, WHITE)
    rolls(b, "arm", "wingR", [(276, 262, 0.01, 17), (222, 227, 0.016, 13), (170, 190, 0.02, 12), (128, 160, 0.02, 11), (104, 146, 0.018, 7)], TANLT)
    M = [([(118, 209), (124, 220), (135, 225), (120, 227), (110, 230), (113, 218)], ORANGE), ([(142, 231), (150, 241), (162, 246), (150, 250), (137, 254), (140, 242)], ORANGE), ([(168, 251), (175, 262), (187, 265), (176, 270), (164, 276), (166, 263)], ORANGE), ([(194, 270), (202, 279), (215, 281), (205, 287), (192, 294), (193, 282)], ORANGE), ([(223, 284), (229, 293), (241, 296), (234, 303), (226, 309), (223, 296)], ORANGE), ([(250, 298), (256, 305), (264, 307), (259, 316), (254, 310)], ORANGE)]
    o = on(0.0); laid(b, "head", "wingR", BVH(b, ("sheet", "quill")), lambda X, Y, l: flat(V, X, Y, K(X)), O, M, lift=0.0024)


def BVH(b, names):
    """A tree of loose pieces already added, by the beginnings of their names."""
    from mathutils.bvhtree import BVHTree
    W, F = [], []
    for p in b.k.parts:
        if p["name"].startswith(names):
            F += [[i + len(W) for i in f] for f in p["F"]]; W += [tuple(v) for v in p["V"]]
    return BVHTree.FromPolygons(W, F)


def add_cloak(b):
    pane(b, "cloak", "wingL", on(0.052), [(316, 304), (348, 306), (382, 326), (408, 384), (436, 438), (462, 468), (474, 489)], [(316, 304), (342, 366), (380, 424), (420, 474), (442, 497), (458, 501), (474, 489)], 0.03, 0.022, lambda X, Y: srgb(TANDK) + (srgb(TANLT) - srgb(TANDK)) * smoothstep(-0.05, 0.5, (np.asarray(X) - 316) / 160 + 0.35)[:, None], n=44, m=21, back=TAN)
    laid(b, "dapple", "wingL", BVH(b, ("cloak",)), on(0.0), O, [(oval(376, 357, 5, 12.5, -27), WHITE), (oval(402, 422, 4.5, 9.5, -35), WHITE), (oval(354, 338, 3, 6, -30), WHITE)], lift=0.0022)
    laid(b, "dappleb", "wingL", BVH(b, ("cloak",)), on(0.0), -V.N, [(oval(376, 362, 5, 12.5, -27), WHITE), (oval(402, 420, 4.5, 9.5, -35), WHITE)], lift=0.0022)
    leaves(b, "under0", "wingL", [(366, 380, 0.0, 9), (396, 440, 0.0, 10), (425, 488, 0.0, 0.7)], GREENDK); leaves(b, "under1", "wingL", [(362, 390, -0.02, 8), (376, 430, -0.02, 8), (380, 466, -0.02, 0.7)], GREENDK)
    for i, L in enumerate(([(316, 372, -0.055, 9), (326, 420, -0.06, 12), (321, 448, -0.055, 10), (320, 468, -0.05, 1)], [(328, 372, -0.05, 9), (344, 414, -0.055, 11), (350, 448, -0.05, 0.8)], [(302, 372, -0.06, 9), (296, 416, -0.065, 12), (290, 450, -0.06, 0.8)])):
        leaves(b, f"tail{i}", "body", L, GREEN if i == 0 else GREENDK, 0.35)


def add_hood(b):
    b.add("hoodball", ball(at(320, 222, -0.012), (49 * q, 0.082, 44 * q), V.E, Z), GREEN, "head"); b.add("hoodneck", ball(at(312, 262, -0.018), (42 * q, 0.068, 26 * q), V.E, Z), GREEN, "head"); b.add("mantle", ball(at(306, 286, -0.008), (56 * q, 0.08, 23 * q), V.E, Z), GREEN, "body")
    b.paint(lambda P: 0.6 * smoothstep(245, 275, V.pic(P)[1]), GREENDK, on=["hood"])
    h = lambda n, L, c=GREEN: leaves(b, n, "head", L, c, 0.42)
    for i, (L, c) in enumerate((([(326, 188, 0.03, 13), (298, 192, 0.036, 13), (274, 181, 0.03, 0.8)], GREEN), ([(306, 204, 0.045, 14), (284, 211, 0.045, 13), (262, 202, 0.03, 0.8)], GREEN), ([(300, 224, 0.045, 13), (280, 234, 0.045, 12), (261, 230, 0.03, 0.8)], GREEN), ([(302, 244, 0.04, 14), (286, 256, 0.04, 13), (270, 262, 0.03, 0.8)], GREEN),
        ([(318, 186, 0.052, 17), (330, 204, 0.08, 16), (328, 224, 0.094, 9), (337, 240, 0.092, 0.8)], GREENLT), ([(304, 200, 0.055, 15), (306, 224, 0.08, 14), (308, 242, 0.088, 8), (314, 257, 0.085, 0.8)], GREEN), ([(330, 184, 0.045, 16), (352, 206, 0.075, 15), (362, 228, 0.076, 8), (367, 248, 0.07, 0.8)], GREENLT), ([(336, 184, 0.02, 15), (362, 206, 0.035, 14), (374, 226, 0.03, 8), (379, 244, 0.02, 0.8)], GREEN),
        ([(360, 210, 0.0, 12), (374, 238, 0.0, 11), (376, 267, 0.0, 0.8)], GREENDK), ([(350, 236, 0.02, 12), (360, 260, 0.02, 10), (360, 284, 0.02, 0.8)], GREENDK), ([(330, 180, 0.0, 9), (346, 184, 0.0, 8), (341, 179, 0.0, 0.8)], GREEN))):
        h(f"tuft{i}", L, c)
    for i, a in enumerate(np.linspace(100, 260, 9)):                 # the hood's points behind
        r = math.radians(a); e = V.E * math.sin(r) * -1 + V.N * math.cos(r); c = at(318, 240, -0.012); lock(b, f"nape{i}", [c + e * 0.07 + Z * 0.035, c + e * 0.09 - Z * 0.012, c + e * 0.1 - Z * (0.055 + 0.012 * (i % 2))], [0.022, 0.024, 0.001], e, GREEN if i % 2 else GREENLT, "head", f=0.4, fuse=False, seg=10)
    m = lambda n, L, c=GREEN: leaves(b, n, "body", L, c, 0.4)
    for i, (L, c) in enumerate((([(272, 270, 0.04, 17), (244, 248, 0.045, 14), (216, 221, 0.035, 0.8)], GREENLT), ([(274, 280, 0.05, 13), (248, 272, 0.055, 10), (228, 261, 0.05, 0.8)], GREEN), ([(276, 292, 0.055, 12), (256, 293, 0.055, 9), (236, 293, 0.05, 0.8)], GREEN), ([(334, 282, 0.06, 20), (364, 304, 0.09, 18), (386, 326, 0.09, 9), (402, 345, 0.085, 0.8)], GREEN), ([(330, 292, 0.075, 14), (350, 314, 0.1, 12), (364, 335, 0.098, 0.8)], GREENLT), ([(322, 300, 0.075, 12), (334, 318, 0.09, 10), (345, 332, 0.088, 0.8)], GREEN), ([(350, 276, 0.03, 13), (370, 290, 0.035, 10), (383, 305, 0.03, 0.8)], GREEN))):
        m(f"cape{i}", L, c)
    for i, a in enumerate(np.linspace(105, 255, 9)):
        r = math.radians(a); e = -V.E * math.sin(r) + V.N * math.cos(r); c = at(306, 292, -0.008); lock(b, f"capeb{i}", [c + e * 0.07 + Z * 0.02, c + e * 0.098 - Z * 0.025, c + e * 0.11 - Z * (0.075 + 0.015 * (i % 2))], [0.022, 0.024, 0.001], e, GREEN if i % 2 else GREENDK, "body", f=0.4, fuse=False, seg=10)
    leaves(b, "stem", "head", [(338, 192, 0.02, 8), (328, 178, 0.02, 6), (322, 170, 0.02, 1)], ORANGE, 0.6); rolls(b, "quillstem", "head", [(330, 184, 0.018, 3), (320, 162, 0.018, 2.6), (308, 144, 0.018, 2)], WHITE, seg=8)
    leaves(b, "vane0", "head", [(328, 180, 0.02, 3), (314, 166, 0.022, 12.5), (296, 158, 0.022, 9), (281, 151, 0.02, 0.8)], WHITE, 0.3); leaves(b, "vane1", "head", [(318, 149, 0.018, 3), (302, 139, 0.02, 11), (288, 134, 0.02, 9), (277, 140, 0.018, 1)], WHITE, 0.3)


def add_bow(b):
    c = (291, 293, 0.092)
    for i, (X, Y) in enumerate(((263, 272), (326, 280), (261, 311), (321, 319))):
        leaves(b, f"petal{i}", "body", [(c[0], c[1], c[2], 9), ((c[0] * 0.45 + X * 0.55), (c[1] * 0.45 + Y * 0.55), c[2] + 0.004, 12.5), (X, Y, c[2] - 0.012, 1)], ORANGE, 0.42)
    for i, L in enumerate(([(275, 283), (308, 303)], [(305, 284), (279, 302)])):
        rolls(b, f"stitch{i}", "body", [(*L[0], 0.104, 0.8), (c[0], c[1], 0.112, 1.5), (*L[1], 0.104, 0.8)], ORANGEDK, seg=8)
    rolls(b, "string0", "body", [(270, 300, 0.08, 2.4), (246, 313, 0.09, 2.4), (222, 318, 0.09, 2.6)], GREEN, seg=8); leaves(b, "leaf0", "body", [(226, 318, 0.09, 2), (210, 318, 0.092, 9), (196, 318, 0.092, 8), (176, 321, 0.09, 0.8)], GREENLT)
    rolls(b, "string1", "body", [(314, 310, 0.085, 2.4), (326, 332, 0.105, 2.4), (342, 348, 0.108, 2.6)], GREEN, seg=8); leaves(b, "leaf1", "body", [(338, 344, 0.108, 2), (352, 354, 0.112, 11), (366, 366, 0.11, 9), (382, 381, 0.106, 0.8)], GREENLT)


def add_face(b):
    b.add("face", H.ball(0, 0.028, -0.004, (0.047, 0.05, 0.043)), CREAM, "head"); b.add("beak", H.tube([(0, 0.066, -0.004, 0.012), (0, 0.086, -0.01, 0.0095), (0, 0.09, -0.024, 0.002)], seg=14), NAVY, "head")
    def mask(P):
        s, f, z = H.back(P); return smoothstep(-0.002, 0.002, z + 0.016 - 0.62 * np.maximum(np.abs(s) - 0.012, 0) + 0.02 * smoothstep(0.012, 0.0, np.abs(s)))
    b.paint(mask, NAVY, on=["face"])


def decidueye(src, out):
    k = Kit(src, coat="fur"); b = lx.Beast(k); add_face(b); face = b.skin(0.0058); add_body(b); add_hood(b); add_wing(b); add_cloak(b); add_bow(b)
    for s in (1, -1):                                # the ember stripe between the brows and the beak, round each eye's inner side
        P = [H(s * u, f, z) for u, f, z in ((0.004, 0.0785, 0.022), (0.007, 0.0815, 0.008), (0.016, 0.079, -0.008), (0.028, 0.0725, -0.0165))]; Q = []
        for p in P:
            h = face.ray_cast(Vector(p + H.F * 0.1), Vector(-H.F))[0]; Q.append(np.array(h) if h is not None else p)
        b.add(f"stripe{s}", outward(tube(Q, [0.0012, 0.0036, 0.0036, 0.001], seg=8, per=5)), ORANGE, "head", fuse=False, surface="skin")
    b.build(voxel=0.0062, smooth=4, band=0.0036, wband=0.04)
    E = []
    for s in (1, -1):
        d = H.way(s * 0.2, 1, 0.0); p = H(s * 0.0205, 0.0, 0.005); h = face.ray_cast(Vector(p + d * 0.2), Vector(-d)); E.append((np.array(h[0]), d))
    L = [(-1.0, 0.05), (-0.4, 0.42), (0.4, 0.78), (1.0, 0.95), (0.98, 0.0), (0.6, -0.8), (-0.1, -0.95), (-0.75, -0.6)]
    hy.gaze(b, face, E, (0.0162, 0.0162), L, [(None, WHITE, None), (so.oval(0.62, 0.66, (-0.06, -0.08)), EMBER, None), (so.oval(0.24, 0.28, (-0.06, -0.06)), "#7A1E14", None), (so.oval(0.1, 0.1, (-0.2, 0.14)), "#FFFFFF", None)], INK, brow=(0.1, 0.4), rim=1.12, line=0.32, fine=0.008, base=0.0035, shut="#F2A070")
    k.export(out)


if __name__ == "__main__":
    decidueye(*args())
