# Virizenith (No. 2640 of our own, grown from Virizion) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/virizenith.py -- <the export's Virizenith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2640-Virizenith.jpg) and the side view of its three-view sheet, whose
# own pixels its places are written in: Virizion grown into a tall dark-green antelope with a mane of leaves from its
# crown to its breast, bright at the throat; its horns two long blades of leaf edged in gold that sweep out, back and up;
# plates of bark set with leaves on shoulder, back and haunch; and a tail of leaves that opens into a great plume with
# buds in it. The frame (Sheet, Limb, metal, band) is cobaltarch.py's.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, boxy, tri, outward, sibling, args

cb = sibling("cobaltarch")
Bird, ramp, states, cutout, caster, lick, so = cb.Bird, cb.ramp, cb.states, cb.cutout, cb.caster, cb.lick, cb.so
Sheet, Limb, metal, band = cb.Sheet, cb.Limb, cb.metal, cb.band
vane = sibling("glacirune").vane
flap = sibling("muralist").flap
petal = sibling("musadon").petal
cling = sibling("prismaria").cling

COAT, SHADE, CREAM, SOCK, HOOF = "#33563F", "#223B2D", "#CFC49A", "#5A4C38", "#37322B"
DK, MID, LT, TIP = "#1F4C2E", "#2F7034", "#56983A", "#7FBB49"
BARK, GOLD, INLAY, INK = ("#6E5640", "#8F745A", "#46352A"), "#BFA55C", ("#56682F", "#73863F", "#38451F"), "#15140F"
Q = 1.101 / 639
S = Sheet(695, 680, Q)
HC, BIG = np.array([842.0, 262.0]), 1.35
hd = lambda X, Y, x=0.0: S(HC[0] + (X - HC[0]) * BIG, HC[1] + (Y - HC[1]) * BIG, x * BIG)

TRUNK = Limb(S, [(592, 410, 30, 0, 28), (614, 418, 53, 0, 48), (660, 432, 69, 0, 55), (710, 437, 75, 0, 60), (760, 434, 79, 0, 63), (802, 428, 66, 0, 57), (838, 425, 40, 0, 34)], ref=(0, 0, 1))
NECK = Limb(S, [(790, 402, 56, 0, 44), (808, 350, 44, 0, 36), (826, 300, 35, 0, 29), (844, 264, 29, 0, 25)])
FORE = Limb(S, [(794, 440, 46, 34, 33), (792, 488, 34, 40, 28), (788, 532, 25, 42, 22), (788, 560, 23, 43, 21), (791, 605, 17, 43, 17), (793, 640, 18, 43, 18)])
HIND = Limb(S, [(608, 436, 52, 30, 34), (602, 484, 45, 38, 32), (586, 524, 31, 41, 25), (564, 560, 21, 42, 20), (568, 605, 17, 42, 17), (572, 640, 18, 42, 18)])


def add_body(b):
    b.add("trunk", TRUNK.shape(28), COAT, "body"); b.add("neck", NECK.shape(24), COAT, "head")
    b.add("fore", FORE.shape(20, 5), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(20, 5), COAT, "hind{s}", mirror=True)
    # what the mane lies on
    for i, (X, Y, r, bn) in enumerate(((832, 395, (54, 53, 78), "body"), (800, 345, (54, 54, 56), "head"), (836, 335, (50, 42, 54), "head"), (822, 290, (40, 40, 36), "head"))):
        b.add(f"ruff{i}", ell(S(X, Y), np.array(r) * Q), DK, bn)
    b.add("skull", ell(hd(860, 244), np.array((21, 27, 23)) * Q * BIG), COAT, "head")
    b.add("face", tube([hd(862, 246), hd(884, 259), hd(904, 272)], np.array([19, 14.5, 12]) * Q * BIG), COAT, "head")
    b.add("jaw", tube([hd(858, 258), hd(880, 274), hd(900, 281)], np.array([15, 11, 9]) * Q * BIG), COAT, "head")
    z = lambda Y: S(0, Y)[2]
    b.paint(lambda P: inside(P[:, 2] - z(578) - 0.022 * tri(np.arctan2(P[:, 0], P[:, 1]) * 5), 0.004), SOCK, on=["fore", "hind"])
    b.paint(lambda P: inside(P[:, 2] - z(484), 0.006) * inside(np.abs(P[:, 0]) - 0.066, 0.008), CREAM, on=["trunk"])
    b.paint(lambda P: 0.45 * smoothstep(z(400), z(368), P[:, 2]) * (P[:, 1] > -0.1), "#4A7552", on=["trunk"])
    q = lambda P: (P - S(*HC)) / (Q * BIG)                                                # pale muzzle and chin
    b.paint(lambda P: inside(-(-q(P)[:, 1] - 48) - 0.35 * np.clip(-q(P)[:, 2] - 8, -20, 10), 1.6), CREAM, on=["face", "jaw"])
    for nm, bn, X, x0 in (("fore", "leg{s}", 794, 43), ("hind", "hind{s}", 573, 42)):
        for g in (-1, 1):
            xs = lambda f: x0 + 9.5 * g + 9 * f
            metal(b, f"{nm}hoof{g}", hull([S(X + a, Y, xs(f)) for a, Y, f in ((-15, 680, -1), (-15, 680, 1), (20, 680, -0.95), (24, 680, 0.6 * -g), (30, 680, 0.2 * -g), (-14, 650, -0.9), (-14, 650, 0.9), (10, 648, -0.85), (10, 648, 0.85), (16, 664, -0.9), (16, 664, 0.9))], merge=8), (HOOF, "#57514A", "#1F1C18"), bn, True, "shell")


def add_plates(b, tree):
    side = caster(tree, lambda X, Y: (S(X, Y, 130) + (0, 0, 0.03), unit(-1, 0, -0.23)))
    lay = lambda nm, O, l, t, bn, f=18.0: metal(b, nm, cutout(side, O, l, l + 0.012, f), t, bn, True, "shell")
    band(b, "saddle", TRUNK.at(tree), (-62, -30, 0, 30, 62), (30, 24, 20, 24, 30), (62, 62, 64, 62, 62), 0.009, 0.02, BARK, "body", nu=13, nv=6, surface="shell")
    for nm, bn, O, inner in (
            ("back", "body", [(646, 366), (690, 366), (742, 366), (740, 395), (744, 425), (750, 452), (725, 441), (700, 420), (674, 406), (668, 394), (646, 384)], [[(656, 384), (690, 377), (708, 386), (682, 394)], [(704, 405), (730, 405), (740, 428), (739, 442), (716, 427)]]),
            ("shoulder", "body", [(741, 340), (764, 362), (790, 376), (787, 360), (812, 385), (829, 418), (830, 446), (817, 466), (799, 441), (764, 421), (742, 402), (736, 388), (748, 380)], [[(760, 376), (784, 378), (800, 395), (808, 421), (795, 419), (768, 401)], [(811, 398), (823, 416), (824, 444), (815, 452), (808, 425)]]),
            ("spur", "body", [(762, 426), (790, 430), (807, 445), (807, 461), (785, 449), (768, 439)], [[(774, 433), (790, 436), (801, 448), (786, 444)]]),
            ("hip", "body", [(636, 362), (625, 380), (627, 396), (641, 415), (643, 440), (630, 452), (624, 486), (600, 508), (600, 482), (582, 456), (588, 402), (598, 408), (605, 424), (612, 384), (622, 368)], [[(623, 398), (634, 420), (632, 438), (612, 455), (611, 426)], [(591, 428), (600, 446), (612, 470), (608, 490), (590, 460)]])):
        e = 0.014 if nm in ("shoulder", "spur") else 0.0; lay(nm, O, 0.0145 + e, BARK, bn)
        for i, I in enumerate(inner):
            lay(f"{nm}leaf{i}", I, 0.0195 + e, INLAY, bn, 14.0)
    b.add("flank", cutout(side, [(655, 426), (668, 450), (690, 456), (722, 470), (752, 468), (752, 474), (700, 479), (655, 475)], 0.003, 0.016, 18.0), CREAM, "body", fuse=False, mirror=True)


def add_mane(b, tree):
    """Leaves in rows about the neck, the lowest first, each row lying over the one below; the brightest at the throat."""
    rs = np.random.RandomState(2640); n = 0
    rows = ((474, 834, 80, 7, 0.125), (450, 830, 105, 9, 0.13), (424, 826, 128, 11, 0.135), (396, 820, 160, 14, 0.135), (368, 812, 180, 15, 0.13), (342, 812, 180, 15, 0.125), (316, 816, 180, 14, 0.115), (292, 822, 180, 13, 0.1), (268, 826, 168, 11, 0.085), (246, 832, 150, 7, 0.07))
    for r, (Y, X, wide, count, L) in enumerate(rows):
        for i in range(count):
            a = math.radians(-wide + 2 * wide * (i + 0.5 * (r % 2)) / (count - (0 if wide == 180 else 1) + (0.5 if r % 2 and wide < 180 else 0)))
            if r > 6 and abs(math.degrees(a)) < (16, 50, 78)[r - 7]:
                continue                                                                    # the throat and the cheeks stay bare
            c = S(X, Y + rs.uniform(-6, 6)); o = np.array([math.sin(a), -math.cos(a), 0]); hit = tree.ray_cast(Vector(c + o * 0.35), Vector(-o))
            if hit[0] is None:
                continue
            p, m = np.array(hit[0]), np.array(hit[1]); back = (1 - math.cos(a)) / 2; d = np.array([math.sin(a) * 0.35, 0.95 * back ** 1.5, -1 + 0.45 * back]); d = unit(*(d - m * (d @ m))); l = L * rs.uniform(0.9, 1.15)
            k = np.clip((1 - back * 1.5) * (0.35 + 0.65 * smoothstep(480, 370, Y)) + rs.uniform(-0.14, 0.14), 0, 1)
            stops = [(0, srgb(DK)), (0.4, srgb(DK) * (1 - k) + srgb(MID) * k), (0.75, srgb(MID) * (1 - k) + srgb(LT) * k), (1, srgb(LT) * (1 - k) + srgb(TIP) * k)]
            hexed = [(t, "#%02X%02X%02X" % tuple(int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))) for v in col)) for t, col in stops]
            petal(b, f"mane{n}", p - d * l * 0.2 - m * 0.002, d, m, l, l * 0.4, hexed, "head" if Y < 400 else "body", curl=0.05 + 0.1 * back, thick=0.012); n += 1
    for i, (X, Y, x, d, L) in enumerate(((846, 262, 23, (0.25, -0.25, -0.35), 0.062), (850, 270, 22, (0.25, -0.4, -0.2), 0.06), (850, 280, 20, (0.2, -0.6, -0.15), 0.055), (838, 268, 25, (0.3, 0.1, -0.8), 0.07))):       # on the cheek
        petal(b, f"cheekleaf{i}", hd(X, Y, x), d, (1, -0.1, 0.3), L, L * 0.44, [(0, MID), (0.5, LT), (1, TIP)], "head", mirror=True, curl=0.05)
    for i, (X, Y, x, d) in enumerate(((838, 222, 0, (0, 0.35, 1)), (832, 226, 8, (0.5, 0.6, 0.8)), (832, 226, -8, (-0.5, 0.6, 0.8)), (826, 232, 0, (0, 1, 0.6)))):       # the tuft of its crown
        petal(b, f"crown{i}", hd(X, Y, x), d, (0, -0.6, 0.5), 0.075, 0.034, [(0, DK), (0.5, MID), (1, LT)], "head", curl=0.08)


def leafblade(b, name, pts, left, right, face, bone, thick=0.017, stops=((0, "#34602F"), (0.35, "#3F7238"), (1, "#5B8E45")), mirror=True, n=21, inner=0.8):
    """A long blade of leaf: a gold edge, green within and a rib down its middle, on both its faces."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); f = lambda w: np.interp(t, np.linspace(0, 1, len(w)), w)
    (V, F), a, g, sd = vane(L, f(left), f(right), face, thick * 0.62); b.add(name + "edge", (V, F), GOLD, bone, fuse=False, mirror=mirror, surface="leaf")
    cut = np.interp(t, [0, 0.9, 1], [1, 1, 0.4]); m = n - 1
    (V, F), a, g, sd = vane(L[:m], (f(left) * inner * cut)[:m], (f(right) * inner * cut)[:m], face, thick); b.add(name, (V, F), None, bone, tint=ramp(a, stops) * np.where(g > 0.5, 0.82, 1.0)[:, None] * np.where(g == 0, 0.72, 1.0)[:, None], fuse=False, mirror=mirror, surface="leaf")


def add_horns(b):
    old = lambda X, Y, x=0.0: S(HC[0] + (X - HC[0]) * 1.2, HC[1] + (Y - HC[1]) * 1.2, x * 1.2); step = globals()["hd"](850, 228) - old(850, 228); hd = lambda X, Y, x=0.0: old(X, Y, x) + step; BIG = 1.2
    # the root of each is round and dark; from its bend it is a blade
    P = [hd(850, 228, 12), hd(843, 200, 20), hd(826, 182, 34), hd(800, 172, 52), hd(772, 168, 68)]
    V, F = tube(P, np.array([11, 11.5, 12, 11.5, 7]) * Q * BIG, seg=14, per=5); b.add("hornroot", outward((V, F)), None, "head", tint=ramp((P[0][1] * -1 + V[:, 1] + 0.02) / 0.2, [(0, "#2E3A26"), (0.5, "#34502F"), (1, "#3F6B36")]), fuse=False, mirror=True, surface="leaf")
    w = Q * BIG; path = [hd(812, 176, 44), hd(780, 170, 64), hd(747, 166, 86), hd(722, 150, 106), hd(710, 122, 121), hd(710, 92, 124), hd(720, 62, 114)]
    up = np.array([5, 11, 15, 15, 14, 9, 0.2]) * w; low = np.array([6, 21, 24, 20, 15, 9, 0.2]) * w
    leafblade(b, "horn", path, up, low, (0.42, -0.85, 0.34), "head", thick=0.02)
    # the leaves that stand at each root
    leafblade(b, "hornleaf", [hd(866, 226, 14), hd(858, 196, 28), hd(838, 168, 42), hd(808, 146, 52)], np.array([3, 13, 13, 0.2]) * w, np.array([3, 13, 11, 0.2]) * w, (0.8, -0.6, 0.35), "head", thick=0.015, n=13)
    leafblade(b, "hornleaf2", [hd(871, 226, 11), hd(873, 206, 24), hd(868, 186, 33), hd(858, 168, 38)], np.array([2, 8, 8, 0.2]) * w, np.array([2, 9, 7, 0.2]) * w, (0.6, -0.8, 0.2), "head", thick=0.014, n=11)
    # the diadem of bark on the brow
    for i, (P, W, t) in enumerate((([(846, 216, 0), (866, 222, 0), (884, 240, 0), (894, 254, 0)], 11, ("#4E5528", "#6B7238")), ([(884, 236, 5), (872, 218, 13), (860, 204, 17)], 8, (BARK[0], BARK[1])), ([(884, 236, -5), (872, 218, -13), (860, 204, -17)], 8, (BARK[0], BARK[1])))):
        L = spline([hd(*p) + np.array([0, -0.004, 0.012]) for p in P], n=9); u = np.linspace(0, 1, 9); W = W * w * np.interp(u, [0, 0.35, 0.7, 1], [0.35, 1, 0.75, 0.03])
        (V, F), a, g, sd = vane(L, W, W, (0, -0.5, 0.85), 0.012); b.add(f"diadem{i}", (V, F), None, "head", tint=ramp(a, [(0, t[0]), (1, t[1])]) * np.where(g == 0, 0.75, 1.0)[:, None], fuse=False, surface="shell")


def add_face(b, tree):
    P = [hd(842, 236, 17), hd(832, 230, 30), hd(816, 221, 42), hd(798, 210, 50)]; n = unit(0.55, -0.75, 0.2)
    V, F = flap(P, [0.011, 0.024, 0.02, 0.002], 0.008, (0.1, 0.2, 1)); b.add("ear", (V, F), COAT, "head", fuse=False, mirror=True)
    V, F = flap([np.array(p) + n * 0.0062 for p in (hd(836, 233, 24), hd(828, 229, 33), hd(816, 222, 42), hd(804, 214, 48))], [0.006, 0.0155, 0.0125, 0.002], 0.0055, (0.1, 0.2, 1)); b.add("lining", (V, F), CREAM, "head", fuse=False, mirror=True)
    side = caster(tree, lambda X, Y: (hd(X, Y, 60) + (0, -0.05, 0), unit(-1, 0.4, 0)))
    for i, (O, col) in enumerate((([(853, 232), (862, 229), (876, 234), (888, 248), (897, 262), (889, 262), (878, 250), (868, 246), (856, 240)], CREAM), ([(856, 252), (864, 257), (876, 259), (884, 266), (872, 264), (862, 260)], "#8C7544"))):
        b.add(f"facemark{i}", cutout(side, O, 0.0025, 0.012, 6.0), col, "head", fuse=False, mirror=True)
    b.add("nose", ell(hd(913, 268), np.array((8.5, 7, 6)) * Q * BIG, sub=3), "#3A352C", "head", fuse=False, surface="skin")
    for s in (1, -1):
        L = spline([np.array(tree.find_nearest(Vector(hd(*p) * (s, 1, 1)))[0]) for p in ((916, 280, 0.5), (910, 283, 6), (900, 284, 10), (890, 283, 11.5))], n=12); b.add(f"mouth{s}", outward(tube(L, np.interp(np.linspace(0, 1, 12), [0, 0.6, 1], [0.0032, 0.0034, 0.0014]), seg=6, per=1)), "#3A2E22", "head", fuse=False)


def add_legleaves(b):
    for i, (X, Y, x, bn, L) in enumerate(((770, 552, 45, "leg{s}", 0.1), (772, 640, 45, "leg{s}", 0.07), (560, 556, 44, "hind{s}", 0.1), (550, 632, 44, "hind{s}", 0.07), (758, 498, 38, "leg{s}", 0.085))):
        for j, (d, g) in enumerate((((0.1, 0.55, 1), 1.0), ((0.45, 0.9, 0.55), 0.62))):
            petal(b, f"legleaf{i}{j}", S(X, Y, x), d, (1, -0.2, 0.1), L * g, L * 0.36 * g, [(0, MID), (0.5, LT), (1, TIP)], bn, mirror=True, curl=0.04)


TAILP = [(604, 398, 0), (574, 424, 4), (556, 470, 10), (544, 520, 22), (520, 562, 40), (482, 586, 58), (440, 588, 72)]


def add_tail(b):
    P = [S(*p) for p in TAILP]; b.add("tail", outward(tube(P, np.array([15, 11, 9, 8, 7.5, 7, 6]) * Q, seg=12, per=5)), COAT, "tail", fuse=False)
    L = spline(P, n=60); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n = 0
    for i, t in enumerate((0.02, 0.09, 0.16, 0.23, 0.3, 0.38, 0.47, 0.58)):                  # leaves down its root, over one another
        j = int(t * 59)
        for g in (-1, 0, 1):
            u = np.array([0.8 * g, 0.75, 0.5]); u = unit(*(u - T[j] * (u @ T[j]))); l = 0.125 - 0.05 * t
            petal(b, f"tailleaf{n}", L[j] + u * 0.008, T[j] * 1.0 + u * (0.32 + 0.1 * abs(g)), u, l, l * 0.38, [(0, DK), (0.4, MID), (1, LT if g else TIP)], "tail", curl=0.1); n += 1
    # the plume: it opens in a plane that both cameras see
    ex, N = unit(0.80, 0.60, 0), unit(0.5, -0.83, 0.15); o = S(462, 588, 66); at = lambda u, v, w=0: o + ex * u * Q + np.array([0, 0, v * Q]) + N * w * Q
    for i, (P, W, c) in enumerate((([(4, 0), (40, 42), (40, 108), (2, 176)], 24, (MID, LT, "#8FC552")), ([(-6, 0), (8, 45), (0, 96), (-34, 140)], 17, (MID, LT, TIP)), ([(6, 0), (56, 30), (74, 82), (56, 132)], 18, (DK, MID, LT)), ([(10, -2), (58, 14), (88, 46), (104, 84)], 15, (DK, MID, LT)),
                                   ([(-14, -2), (-20, 24), (-34, 56), (-32, 86)], 13, (MID, LT, TIP)), ([(6, -6), (52, -6), (86, 8), (110, 22)], 12, (DK, "#285E33", MID)), ([(0, -8), (36, -22), (68, -30), (90, -26)], 12, (DK, "#285E33", MID)), ([(-18, -6), (-34, 4), (-54, 14), (-64, 34)], 9, (MID, LT, TIP)))):
        L2 = spline([at(u, v, (i % 3 - 1) * 5) for u, v in P], n=11); u = np.linspace(0, 1, 11); w = W * Q * np.interp(u, [0, 0.3, 0.62, 0.85, 1], [0.35, 0.95, 1, 0.55, 0.02])
        (V, F), a, g, sd = vane(L2, w, w, N, 0.015, tilt=(i % 3 - 1) * 14); b.add(f"plume{i}", (V, F), None, "tail", tint=ramp(a, [(0, c[0]), (0.5, c[1]), (1, c[2])]) * np.where(g == 0, 0.78, 1.0)[:, None] * np.where(g > 0.5, 0.88, 1.0)[:, None], fuse=False, surface="leaf")
    for i, (u, v, d, l, r) in enumerate(((14, 62, (0.15, 1), 46, 13), (46, 40, (0.5, 1), 38, 11.5), (-22, 30, (-0.35, 1), 34, 10.5), (44, 108, (0.1, 1), 26, 7.5), (8, -16, (-0.6, -0.9), 32, 10))):       # buds, cream and rose
        d = unit(ex[0] * d[0], ex[1] * d[0], d[1]); p = at(u, v, 13)
        for j, (m, sc, tone_) in enumerate((((0, 0), 1.0, 1.0), ((0.5, 0.5), 0.8, 0.86), ((-0.5, 0.5), 0.8, 0.93))):
            q = p + (ex * m[0] + N * m[1]) * r * Q * 0.7; V, F = lick([q, q + d * l * Q * 0.35 * sc, q + d * l * Q * 0.7 * sc, q + d * l * Q * sc], np.array([r * 0.4, r * 0.95, r * 0.7, 0.3]) * Q * (1 if j == 0 else 0.8), N, 0.85)
            b.add(f"bud{i}{j}", (V, F), None, "tail", tint=ramp((V - q) @ d / (l * Q), [(0, "#6E7A3C"), (0.3, "#B5A56C"), (0.75, "#D2BE93"), (1, "#C98F78")]) * tone_, fuse=False, surface="leaf")


def virizenith(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.011); whole = k.parts[:]; k.parts = [p for p in whole if not p["name"].startswith("ruff")]; bare = b.skin(0.011); k.parts = whole
    add_plates(b, bare); add_mane(b, tree); add_horns(b); add_face(b, tree); add_legleaves(b); add_tail(b)
    parts = [p for p in k.parts if not p["fuse"]]; ob = b.build(voxel=0.011, smooth=4, band=0.007, wband=0.05); cling(b, ob, parts, ("mane",))
    a, h = 0.0345, 0.0255; E = [so.Face(tree, hd(873, 240, 18), (0.82, -0.55, 0.12), s) for s in (1, -1)]
    for f in E:                                                                             # a little over the pale mark they lie in
        f.at = (lambda u, v, l, at=f.at: at(u, v, np.asarray(l) + 0.0028))
    smooth = lambda O: [tuple(q) for q in spline([(u, v, 0) for u, v in O], per=4, closed=True)[:, :2]]
    almond = lambda g: smooth([(x * a * g, y * h * g) for x, y in [(-1.2, -0.6), (-0.7, 0.2), (-0.1, 0.6), (0.5, 0.75), (1.1, 0.5), (0.95, -0.15), (0.4, -0.75), (-0.2, -0.95), (-0.8, -0.85)]])
    def lay(state):
        for i, (f, sd) in enumerate(zip(E, "RL")):
            g = 1 - 2 * i
            so.eye(b, f, "eye" + sd, state, [(almond(1.2), INK, None, 0.0052), (almond(0.92), lambda u, v: ramp((v + h) / (2 * h), [(0, "#F0C65A"), (0.55, "#D79A34"), (1, "#8A5A20")]), None, 0.0068), (so.oval(a * 0.36, h * 0.52, (0, -0.02 * h), n=16), INK, None, 0.0084), (so.oval(a * 0.2, h * 0.24, (-0.26 * a * g, 0.28 * h), n=12), "#FFFFFF", None, 0.01)], (a, h), INK, brow=(0.12, 0.45), line=0.32, fine=0.014)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    virizenith(*args())
