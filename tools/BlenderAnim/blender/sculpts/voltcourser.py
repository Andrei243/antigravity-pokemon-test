# Voltcourser (No. 2836 of our own, grown from Boltund) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/voltcourser.py -- <the export's Voltcourser.glb> <out.glb>
#
# From its drawing: Boltund grown into a courser: a greyhound's deep chest and drawn-in waist on long bent legs, a coat gone from
# yellow and green to charcoal and grey, with bolts of yellow down its neck, shoulder, flank and hip; a long narrow head, burning
# yellow eyes in a yellow mark, a ruff of fur points on its cheeks, great blades of ears swept back; a tail that is a lightning bolt
# in three steps with a lit point; and three bands of current round each leg (the new feature).
# Its marks are traced in the side view's own pixels, enlarged three times: px gives a place on the body from them, hx one on the head,
# which is drawn larger (HEAD) than the drawing's for the game's size.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, slab, srgb, inside, unit, spline, smoothstep, outward, sibling, args
_rt = sibling("raitenko")
beast_leg, beast_paw = _rt.beast_leg, _rt.beast_paw
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
lit_eyes = sibling("lelenui").lit_eyes
build_worn = sibling("scimitail").build_worn

DARK, DARK2, GREY, GREY2 = "#2E3334", "#3A4142", "#5A5A5C", "#6A6A6B"
YELLOW, GOLD, LIT, PALE = "#E6C93E", "#B8962C", "#F6E95A", "#FFF9B0"
NOSE, INK, CLAW = "#1C1D1E", "#15171A", "#6E7072"

S = 0.00045
NECK, HEAD = np.array([-0.222, 0.54]), 1.2


def px(X, Y):
    """A place (y, z) on the body from the side view's enlarged pixels."""
    return np.array([-0.15 + (X - 540) * S, 0.7185 - Y * S])


def hx(X, Y):
    return NECK + (px(X, Y) - NECK) * HEAD


def poly(P, at, edge=0.0035):
    """A mask of the side view: 1 inside the outline P (its pixels), whatever x is."""
    O = np.array([at(*p) for p in P])
    def mask(V):
        q = V[:, 1:3]; d = np.full(len(q), 1e9); odd = np.zeros(len(q), bool)
        for a, b in zip(O, np.roll(O, -1, axis=0)):
            e = b - a; t = np.clip(((q - a) @ e) / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * e, axis=1))
            c = (a[1] > q[:, 1]) != (b[1] > q[:, 1])
            odd ^= c & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
        return inside(np.where(odd, -d, d), edge)
    return mask


def side(tree, d=(-1.0, 0, 0), swap=False):
    """The body seen from its side (or along d): at(u, v, lift) for cutout. A ray that slips past takes the nearest skin, so that
    no corner is left in the air."""
    d = np.array(d, float)
    def at(u, v, l):
        P = []
        for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            m = np.array([a, 0, c]) if swap else np.array([0.0, a, c]); q = tree.ray_cast(tuple(m - d * 0.5), tuple(d), 0.5)
            if q[0] is None:
                q = tree.find_nearest(tuple(m - d * 0.03))
            P.append(np.array(q[0]) + (np.array(q[1]) * 0.5 - d * 0.5) * h)
        return np.array(P)
    return at


def trunk_tube(rows, wide):
    V, F = tube([(0, y, z) for y, z, _ in rows], [r for *_, r in rows], seg=26, per=6)
    return V * (wide, 1, 1), F


def add_body(b):
    b.add("trunk", trunk_tube([(-0.186, 0.362, 0.082), (-0.15, 0.338, 0.101), (-0.12, 0.332, 0.105), (-0.06, 0.34, 0.097), (-0.006, 0.364, 0.073), (0.04, 0.376, 0.063), (0.09, 0.37, 0.07), (0.128, 0.36, 0.066)], 0.8), DARK, "body")
    b.add("withers", ell((0, -0.13, 0.4), (0.05, 0.08, 0.045)), DARK, "body")
    n = lambda X, Y: (0, *px(X, Y))
    b.add("neck", tube([n(450, 790), n(405, 650), n(388, 520), n(385, 400)], [0.076, 0.063, 0.05, 0.05], seg=20), DARK, "head")
    beast_leg(b, "fore", "leg{s}", DARK, ((0.052, -0.146, 0.315), (0.045, 0.066, 0.118)), (4, 0, 0),
              [(0.06, -0.152, 0.27), (0.065, -0.136, 0.18), (0.068, -0.15, 0.1), (0.069, -0.16, 0.042)], [0.049, 0.033, 0.0265, 0.0285])
    beast_leg(b, "hind", "hind{s}", DARK, ((0.05, 0.118, 0.312), (0.047, 0.08, 0.105)), (-14, 0, 0),
              [(0.058, 0.108, 0.27), (0.066, 0.098, 0.205), (0.07, 0.168, 0.138), (0.071, 0.16, 0.044)], [0.063, 0.043, 0.028, 0.0285])
    beast_paw(b, "paw", "leg{s}", DARK, CLAW, (0.071, -0.176, 0.0), (0.041, 0.05, 0.029), claws=0.42)
    beast_paw(b, "hpaw", "hind{s}", DARK, CLAW, (0.073, 0.142, 0.0), (0.04, 0.049, 0.028), claws=0.42)
    b.paint(poly([(592, 985), (640, 942), (700, 872), (725, 815), (800, 766), (900, 722), (1050, 712), (1092, 770), (1112, 920), (1165, 1040), (1206, 1200), (1130, 1185), (1050, 1130), (960, 1070), (860, 1090), (740, 1200), (592, 1200)], px), GREY, on=["trunk", "hindmass", "hind"])
    b.paint(poly([(362, 380), (356, 560), (322, 700), (322, 850), (352, 890), (372, 1010), (420, 1110), (420, 1300), (100, 1300), (100, 380)], px), GREY, on=["trunk", "neck", "foremass"])
    # The elbow's points of fur, the breast's, the crest on the withers
    for i, (y, z, d, L) in enumerate(((-0.118, 0.215, (0.1, 0.8, -0.35), 0.045), (-0.115, 0.19, (0.1, 0.8, -0.6), 0.038))):
        d = unit(*d); p = np.array((0.066, y, z)); b.add(f"elbow{i}", lick([p - d * 0.02, p + d * L * 0.4, p + d * L], [0.015, 0.013, 0.001], (1, 0, 0), 0.6), DARK, "leg{s}", fuse=False, mirror=True)
    for i, (X, Y, x, L) in enumerate(((282, 600, 0.0, 0.066), (278, 640, 0.03, 0.06), (278, 640, -0.03, 0.06), (280, 720, 0.012, 0.066), (286, 740, 0.044, 0.058), (286, 740, -0.044, 0.058), (300, 830, 0.0, 0.06))):
        y, z = px(X, Y); p = np.array([x, y + abs(x) * 0.5, z]); d = unit(x * 4, -0.5, -1)
        b.add(f"breast{i}", lick([p - d * 0.012 + (0, 0.012, 0), p + d * L * 0.45, p + d * L + (0, -0.006, 0)], [0.015, 0.0145, 0.001], (0.0, 0.8, -0.5), 0.5), GREY if i % 3 else GREY2, "body" if i > 2 else "head", fuse=False)
    for i, (X, Y, U, V, x) in enumerate(((520, 590, 580, 545, 0.0), (545, 600, 640, 532, 0.012), (560, 612, 660, 556, -0.014), (580, 628, 686, 578, 0.018), (590, 634, 682, 606, -0.02))):
        p, q = np.array([x * 0.6, *px(X, Y)]), np.array([x * 1.6, *px(U, V)]); m = (p + q) / 2 + (0, 0, -0.004)
        b.add(f"crest{i}", lick([p - (q - p) * 0.35, p, m, q], [0.013, 0.016, 0.012, 0.001], (1, 0, 0), 0.75), DARK2 if i % 2 else DARK, "body", fuse=False)


BOLTS = {
    "neck": ("head", [(485, 410), (497, 480), (425, 588), (440, 590), (386, 650), (345, 760), (325, 852), (320, 800), (334, 730), (366, 642), (332, 640), (400, 545), (460, 470)]),
    "shoulder": ("leg{s}", [(538, 606), (592, 640), (586, 700), (545, 760), (475, 822), (548, 803), (484, 900), (458, 1022), (445, 940), (458, 872), (397, 895), (438, 800), (500, 730), (532, 680)]),
    "withers": ("body", [(645, 642), (708, 650), (708, 703), (822, 658), (735, 722), (664, 763), (674, 700)]),
    "flank": ("body", [(1050, 633), (1098, 648), (990, 676), (1056, 713), (900, 724), (800, 768), (728, 818), (704, 872), (640, 945), (592, 984), (592, 938), (656, 883), (691, 830), (712, 793), (800, 733), (900, 698), (978, 695), (928, 672), (1000, 653)]),
    "hip": ("hind{s}", [(1155, 678), (1200, 714), (1213, 765), (1184, 830), (1150, 876), (1202, 848), (1208, 950), (1172, 1092), (1176, 960), (1160, 895), (1112, 925), (1107, 830), (1088, 762), (1056, 718), (1112, 756), (1133, 820), (1140, 866), (1172, 790), (1176, 740)]),
    "rump": ("hind{s}", [(1252, 822), (1268, 900), (1218, 1026), (1236, 920)]),
}


def add_bolts(b, tree):
    at = side(tree)
    for nm, (bone, P) in BOLTS.items():
        O = np.array([px(*p) for p in P]); b.add("bolt" + nm, cutout(at, O, 0.0036, 0.009, 0.015), YELLOW, bone, fuse=False, mirror=True)
    # The nape's band, seen from behind
    atn = side(tree, (0, -1.0, 0), swap=True)
    b.add("nape", cutout(atn, [(-0.042, 0.485), (0, 0.532), (0.042, 0.485), (0.044, 0.45), (0.016, 0.487), (0, 0.497), (-0.016, 0.487), (-0.044, 0.45)], 0.0036, 0.009, 0.015), YELLOW, "head", fuse=False)


def add_bands(b):
    """Three bands of current round each leg: slanting arcs, open at both ends, some with a spark flying off; a leg's are one lit piece."""
    for bone, L, R, rows in (
            ("leg{s}", [(0.065, -0.136, 0.19), (0.0675, -0.148, 0.12), (0.069, -0.158, 0.05)], [0.034, 0.0275, 0.028], ((0.02, 0.34), (0.36, 0.64), (0.68, 0.92))),
            ("hind{s}", [(0.069, 0.142, 0.165), (0.0705, 0.168, 0.13), (0.071, 0.163, 0.05)], [0.033, 0.0285, 0.0285], ((0.0, 0.3), (0.34, 0.62), (0.68, 0.92)))):
        C = spline(L, n=60); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); rad = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 3), R)
        Vs, Fs, n = [], [], 0
        def place(t, a, o):
            i = int(np.clip(t, 0, 1) * 59); x = np.array([1.0, 0, 0]) - T[i] * T[i][0]; x = unit(*x); y = np.cross(T[i], x)
            return C[i] + (x * math.cos(a) + y * math.sin(a)) * (rad[i] + o)
        for j, (t0, t1) in enumerate(rows):
            for a0, sweep, w, o in (((4.8 if bone[0] == "l" else 3.5) + 0.3 * j, 4.35, 0.0068, 0.0065),):
                q = np.linspace(0, 1, 15); P = [place(t0 + (t1 - t0) * s + 0.05 * math.sin(9 * s + j), a0 + sweep * s, o + 0.004 * abs(math.sin(8 * s))) for s in q]
                P[0] = P[0] + np.array([0.0, 0.012, 0.012]) * (1 if j != 1 else 0.6)
                V, F = tube(P, w * np.interp(q, [0, 0.12, 0.5, 0.88, 1], [0.12, 0.85, 1, 0.8, 0.1]), seg=6, per=2); Vs.append(V); Fs += [[i + n for i in f] for f in F]; n += len(V)
            if j == 0:                                                              # a spark that flies off the topmost
                p = place((t0 + t1) / 2, 0.35, 0.007); V, F = tube([p, p + (0.012, 0.012, 0.018), p + (0.01, 0.02, 0.026), p + (0.024, 0.036, 0.055)], [0.006, 0.0055, 0.005, 0.0008], seg=6, per=2); Vs.append(V); Fs += [[i + n for i in f] for f in F]; n += len(V)
        V = np.vstack(Vs); b.add("band" + bone[0], outward((V, Fs)), LIT, bone, fuse=False, mirror=True, glow=LIT, surface="skin")


def add_tail(b):
    """The bolt in three steps, in a plane that runs back and out to +X; its last point lit, the dark running into it in teeth."""
    e = unit(0.62, 0.785, 0); z = np.array([0, 0, 1.0]); o = np.array([0.0, 0.16, 0.3765]); k = 0.00052
    q = lambda P: [((x - 1230) * k, (775 - y) * k) for x, y in P]
    B = q([(1130, 690), (1200, 712), (1412, 905), (1396, 762), (1520, 806), (1438, 595), (1500, 555), (1590, 520), (1540, 600), (1606, 555), (1580, 622), (1553, 660), (1630, 934), (1468, 868), (1492, 1026), (1255, 850), (1130, 800)])
    P = q([(1492, 556), (1750, 408), (1575, 628), (1536, 640), (1560, 590), (1530, 606), (1548, 556)])
    n = np.cross(e, z); b.add("tail", slab(B, o, e, z, 0.03), DARK, "tail", fuse=False)
    # a ridge down each face, so that the steps read as a blade and not a board
    for g in (1, -1):
        b.add(f"tailridge{g}", slab(q([(1200, 745), (1430, 950), (1425, 800), (1572, 855), (1480, 610), (1520, 585), (1545, 640), (1600, 895), (1448, 835), (1465, 985), (1240, 805)]), o + n * 0.0105 * g, e, z, 0.0125), DARK2, "tail", fuse=False)
    b.add("tailtip", slab(P, o, e, z, 0.036), LIT, "tail", fuse=False, glow=LIT)
    b.add("tailheart", slab(q([(1560, 540), (1690, 452), (1590, 570)]), o, e, z, 0.041), PALE, "tail", fuse=False, glow=PALE)


def add_head(b):
    h = lambda X, Y, x=0.0: np.array([x * HEAD, *hx(X, Y)]); r = lambda *a: tuple(np.array(a) * HEAD)
    b.add("skull", ell(h(305, 290), r(0.045, 0.062, 0.041), rot=(-14, 0, 0)), DARK, "head")
    V, F = tube([h(255, 330), h(175, 380), h(105, 425), h(58, 442)], np.array([0.043, 0.0325, 0.0245, 0.0155]) * HEAD, seg=20); b.add("muzzle", (V * (0.84, 1, 1), F), DARK, "head")
    b.add("jaw", tube([h(300, 400), h(190, 440), h(110, 462)], np.array([0.026, 0.019, 0.014]) * HEAD, seg=16), GREY, "head")
    b.add("cheek", ell(h(345, 350, 0.024), r(0.028, 0.045, 0.034)), GREY, "head", mirror=True)
    b.add("browf", tube([h(170, 330, 0.014), h(205, 288, 0.03), h(275, 255, 0.04)], np.array([0.009, 0.0125, 0.009]) * HEAD, seg=12), DARK, "head", mirror=True)
    F_ = [(10, 420), (72, 400), (130, 374), (178, 350), (235, 345), (262, 352), (285, 322), (330, 302), (480, 300), (480, 440), (392, 470), (300, 540), (10, 540)]
    b.paint(lambda P: poly([(-60, -60), (460, -60), (440, 300), (330, 302), (285, 322), (262, 352), (235, 345), (178, 350), (130, 374), (72, 400), (-60, 440)], hx)(P) * smoothstep(-0.17, -0.19, P[:, 1]) * smoothstep(0.5, 0.52, P[:, 2]), DARK, on=["cheek"])
    b.paint(lambda P: poly(F_, hx)(P) * smoothstep(-0.17, -0.19, P[:, 1]), GREY, on=["skull", "muzzle", "cheek", "jaw", "browf"])
    b.add("nose", ell(h(46, 432), r(0.0165, 0.0135, 0.012), sub=3), NOSE, "head", fuse=False, surface="skin")
    # The ruff on the cheeks: broad points thrown back, one gold line on the longest
    for i, (X, Y, U, V_, x, x1, w, c) in enumerate(((385, 318, 490, 258, 0.034, 0.05, 0.0125, GREY), (380, 340, 545, 322, 0.04, 0.066, 0.0145, GREY2), (372, 372, 512, 394, 0.038, 0.06, 0.0135, GREY), (345, 395, 440, 440, 0.034, 0.05, 0.0125, GREY2), (310, 405, 372, 478, 0.026, 0.036, 0.0115, GREY))):
        p, q = h(X, Y, x), h(U, V_, x1); d = q - p
        b.add(f"ruff{i}", lick([p - d * 0.4, p, p + d * 0.5 + (0.004, 0, 0), q], np.array([w * 0.9, w * 1.15, w * 0.8, 0.001]) * HEAD, (1, 0.2, 0), 0.5), c, "head", fuse=False, mirror=True)
    # The ears: great blades swept back and a little out, cupped, their linings on the outer face
    def ear(u, v, l):
        """u, v: the side view's pixels a hundredth each; l out of its outer face."""
        u, v, l = (np.asarray(q, float) for q in (u, v, l)); X, Y = u * 100, v * 100; o = NECK + (np.stack([-0.15 + (X - 540) * S, 0.7185 - Y * S], -1) - NECK) * HEAD
        t = np.clip((X - 300) / 600, 0, 1); mid = np.interp(X, [300, 420, 600, 800, 908], [215, 190, 130, 100, 98]); c = (Y - mid) / 60
        x = 0.03 + 0.074 * t + 0.006 * c * c * (1 - t) - 0.012 * c * (1 - t)
        return np.stack([x * HEAD + l * 0.96, o[..., 0] - l * 0.2, o[..., 1]], -1)
    E = lambda P: [(x / 100, y / 100) for x, y in P]
    for nm, P, c, l, s in (("ear", [(262, 262), (300, 205), (380, 145), (470, 98), (560, 72), (680, 57), (790, 66), (908, 100), (782, 106), (840, 132), (740, 142), (640, 163), (684, 174), (640, 196), (560, 216), (470, 238), (438, 262), (395, 290), (320, 300)], DARK, 0.011, 0.018),
                           ("earin", [(372, 215), (440, 150), (540, 104), (690, 76), (800, 82), (690, 112), (600, 150), (655, 176), (560, 204), (460, 228), (400, 256)], GREY, 0.0142, 0.006),
                           ("earlow", [(378, 212), (430, 165), (500, 135), (588, 122), (518, 166), (562, 172), (450, 205), (408, 238), (412, 215), (386, 226)], YELLOW, 0.0172, 0.006),
                           ("eartip", [(600, 136), (690, 92), (740, 76), (700, 70), (800, 72), (912, 100), (780, 102), (690, 114)], YELLOW, 0.0172, 0.006)):
        b.add(nm, cutout(ear, E(P), l, s, 0.42), c, "head", fuse=False, mirror=True)
    return h


def add_face(b, tree):
    """The yellow mark round the eye and up to the ear; the mouth; flecks of gold in the cheeks."""
    at = side(tree); Q = lambda P: [tuple(hx(*p)) for p in P]
    M = [(118, 388), (158, 345), (176, 306), (205, 277), (240, 264), (284, 252), (300, 234), (366, 208), (308, 252), (290, 264), (268, 300), (276, 326), (240, 345), (182, 348)]
    b.add("mark", cutout(at, Q(M), 0.0026, 0.008, 0.012), YELLOW, "head", fuse=False, mirror=True)
    b.add("lip", cutout(at, Q([(62, 470), (100, 468), (150, 452), (180, 430), (228, 418), (232, 426), (190, 440), (156, 462), (104, 480), (66, 480)]), 0.0024, 0.007, 0.012), INK, "head", fuse=False, mirror=True)
    for i, P in enumerate(([(352, 312), (392, 318), (384, 332), (424, 336), (360, 352), (376, 336), (358, 330)], [(300, 402), (330, 385), (352, 374), (372, 372), (360, 386), (384, 390), (342, 400), (336, 412), (304, 416), (322, 402)])):
        b.add(f"fleck{i}", cutout(at, Q(P), 0.0026, 0.008, 0.012), YELLOW, "head", fuse=False, mirror=True)


ALMOND = [(-1.12, -0.62), (-0.7, 0.02), (-0.2, 0.5), (0.35, 0.8), (1.05, 0.98), (0.9, 0.25), (0.55, -0.4), (0.0, -0.78), (-0.6, -0.82)]


def look(u, v):
    """A burning eye: gold at its rim, yellow, nearly white at its heart, a slit of a pupil."""
    u, v = np.asarray(u, float), np.asarray(v, float); r = np.hypot(u - 0.05, v)
    c = ramp(np.clip(r, 0, 1.2), [(0, "#FFFBC8"), (0.4, "#FFEB62"), (0.8, "#F3C92C"), (1.2, "#D89A1C")])
    c[((u + 0.02) / 0.15) ** 2 + ((v + 0.02) / 0.62) ** 2 < 1] = srgb(INK)
    return c


def voltcourser(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); h = add_head(b)
    tree = b.skin(0.0062, 4); add_bolts(b, tree); add_face(b, tree)
    add_bands(b); add_tail(b)
    build_worn(b, ("bolt", "nape", "crest"), voxel=0.0062, smooth=4, band=0.005, wband=0.045)
    n = unit(0.8, -0.6, 0.1); y, z = hx(222, 312); q = tree.ray_cast(tuple((0.4, y, z)), (-1, 0, 0))[0]
    lit_eyes(b, np.array(q), n, (0.0235, 0.0175), ALMOND, look, INK, rim=INK, rimwide=1.26, glow="#FFEB62", cut=(0.3, 0.45), thick=0.24, lift=0.0018)
    k.export(out)


if __name__ == "__main__":
    voltcourser(*args())
