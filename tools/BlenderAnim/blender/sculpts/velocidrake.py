# Velocidrake (No. 2967 of our own, grown from Cyclizar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/velocidrake.py -- <the export's Velocidrake.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2967-Velocidrake.jpg) and the side view of its three-view sheet, in
# the sheet's own pixels: Cyclizar grown into a courser: the wheel is gone from its breast and the frills of its back have
# hardened into a saddle, a seat between a high cantle and a pommel with leaves of orange and brown plate laid back from it
# over the loins; a long bent neck, a narrow head with a hard slit eye and two horns swept back, running legs, a pale
# throat and belly, and a whip of a tail that curls under and ends in a blade of orange. The tail swings out toward +X.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Bird, Limb, ramp, cutout, so, ex, tone, build_worn = ho.Bird, ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone, ho.build_worn
loft = sibling("gulpereel").loft
vc = sibling("voltcourser")
lick = sibling("kirinine").lick

GREEN, GREENL, GREEND = "#5F8F5B", "#86B47D", "#42704A"
CREAM, CREAMD, INK = "#D8D3B3", "#A9A083", "#1B211C"
ORANGE, BROWN, SEAT = ("#BC5F28", "#E29452", "#84401B"), ("#886347", "#B08C6E", "#5A3F2D"), ("#6A4230", "#8C6048", "#452A1E")
TIP, CLAW = ("#E0641E", "#F79A4C", "#A8430F"), ("#8A8C78", "#C0C2AC", "#5C5E4E")
Q = 0.001456


def S(X, Y, x=0.0):
    """A place of the sheet's side view: (X, Y) its pixels, x how far out in pixels too."""
    return np.array([x * Q, (760 - X) * Q, (702 - Y) * Q])


S.q = Q
NAPE, BIG = np.array([848.0, 172.0]), 1.3                                         # the head is made larger about the nape


def H(X, Y, x=0.0):
    X, Y = NAPE + (np.array([X, Y], float) - NAPE) * BIG; return S(X, Y, x * BIG)


swing = lambda X: 22 * smoothstep(660, 560, X) + 0.5 * max(640 - X, 0)               # how far out toward +X the tail lies
TAIL = [(660, 402, 42), (605, 405, 33), (545, 422, 28.5), (490, 452, 28), (447, 492, 27), (424, 540, 24.5), (433, 581, 20), (464, 598, 14.5), (500, 592, 9.5), (524, 585, 6)]
TRUNK = Limb(S, [(862, 352, 47, 0, 40), (836, 374, 60, 0, 47), (795, 390, 63, 0, 50), (745, 398, 59, 0, 49), (695, 400, 53, 0, 48), (650, 402, 41, 0, 39), (605, 405, 32, 0, 31)], ref=(0, 0, 1), n=2.05)
SADDLE = Limb(S, [(574, 384, 13, 0, 20), (600, 377, 24, 0, 32), (640, 365, 38, 0, 46), (680, 361, 42, 0, 54), (720, 362, 40, 0, 58), (760, 362, 40, 0, 59), (800, 360, 40, 0, 56), (842, 362, 32, 0, 50)], ref=(0, 0, 1), n=2.05)


def add_body(b):
    b.add("trunk", TRUNK.shape(28), GREEN, "body")
    b.add("tail", outward(tube([S(X, Y, swing(X)) for X, Y, r in TAIL], np.array([r for _, _, r in TAIL]) * Q, seg=22)), GREEN, "tail")
    b.add("neck", loft([(S(X, Y), (1, 0, 0), unit(0, -1, z), w * Q, h * Q) for X, Y, h, w, z in ((862, 352, 47, 40, 0.7), (864, 318, 38, 33, 0.3), (856, 280, 34, 28, 0.25), (845, 240, 32, 26, 0.2), (838, 205, 32, 26, 0.05), (843, 172, 34, 28, -0.4))], seg=24), GREEN, "head")
    b.add("skull", loft([(H(X, Y), (1, 0, 0), unit(0, -0.12, 1), w * BIG * Q, h * BIG * Q) for X, Y, h, w in ((838, 156, 25, 21), (858, 150, 31, 27), (880, 150, 28, 27), (902, 157, 21, 22), (930, 166, 14, 16), (953, 171, 12, 13), (965, 173, 9, 11))], seg=26), GREEN, "head")
    b.add("jaw", loft([(H(X, Y), (1, 0, 0), unit(0, 0.05, 1), w * BIG * Q, h * BIG * Q) for X, Y, h, w in ((866, 181, 14, 22), (892, 183, 10, 18), (930, 186, 7.5, 14), (957, 187, 6, 10.5))], seg=22), CREAM, "head")
    b.add("brow", loft([(H(X, Y, x), (1, 0, 0), (0, 0, 1), 5.5 * BIG * Q * r, 4.2 * BIG * Q * r) for X, Y, x, r in ((872, 134, 20, 0.7), (888, 133, 23, 1.1), (904, 139, 20.5, 1.1), (920, 149, 15, 0.8))], seg=12), GREEN, "head", mirror=True)
    # the arms, hanging and bent, and the running legs
    b.add("arm", loft([(S(X, Y, x), (1, 0, 0), unit(0, y, z), w * Q, h * Q) for X, Y, x, w, h, y, z in ((838, 352, 42, 20, 27, -1, 0.2), (832, 382, 52, 23, 31, -1, 0.2), (818, 414, 60, 18, 22, -1, 0.5), (812, 440, 62, 16.5, 18, -0.8, 0.8), (836, 466, 60, 15, 16.5, -0.5, 1), (856, 490, 56, 12, 13, -0.8, 0.6), (862, 512, 55, 13, 15, -1, 0.1), (862, 526, 55, 12, 13, -1, 0.1))], seg=18), GREEN, "armR", mirror=True)
    b.k.parts[-1]["bone"] = "armL"
    b.add("leg", loft([(S(X, Y, x), (1, 0, 0), unit(0, y, z), w * Q, h * Q) for X, Y, x, w, h, y, z in ((716, 395, 36, 30, 41, -1, 0), (714, 432, 44, 36, 50, -1, 0), (720, 474, 50, 35, 47, -1, 0.1), (726, 510, 53, 30, 37, -1, 0.4), (708, 546, 55, 26, 30, -1, 0.6), (684, 578, 55, 20, 23, -1, 0.5), (675, 606, 56, 18, 20, -1, -0.1), (688, 640, 57, 19, 19, -1, -0.4), (703, 668, 58, 22, 20, -0.8, -0.6), (722, 681, 58, 25, 16, -0.2, -1))], seg=20), GREEN, "legR", mirror=True)
    b.k.parts[-1]["bone"] = "legL"
    for i, dx in enumerate((-22, 0, 22)):
        b.add(f"toe{i}", outward(tube([S(712, 678, 58 + dx * 0.55), S(742, 683, 58 + dx), S(760 - abs(dx) * 0.25, 689, 58 + dx * 1.12)], np.array([14, 13, 10]) * Q, seg=14)), GREEN, "legR", mirror=True); b.k.parts[-1]["bone"] = "legL"
    for i, (dx, X, Y) in enumerate(((-9, 866, 548), (0, 858, 551), (9, 850, 546))):
        b.add(f"finger{i}", outward(tube([S(862, 524, 55 + dx * 0.7), S(X + 3, Y - 10, 56 + dx), S(X, Y, 54 + dx)], np.array([7, 6.4, 5]) * Q, seg=10)), GREEN, "armR", mirror=True); b.k.parts[-1]["bone"] = "armL"
    b.add("thumb", outward(tube([S(864, 514, 47), S(874, 526, 42), S(872, 538, 40)], np.array([7, 6, 4.6]) * Q, seg=10)), GREEN, "armR", mirror=True); b.k.parts[-1]["bone"] = "armL"
    # the pale throat, breast and belly, and the underside of the tail
    front = [(866, 196), (853, 208), (853, 228), (866, 262), (879, 300), (879, 336), (868, 372), (848, 398), (800, 406), (768, 414), (750, 432), (744, 470), (930, 470), (930, 196)]
    b.paint(vc.poly(front, lambda X, Y: S(X, Y)[1:], 0.003), CREAM, on=["trunk", "neck"])
    rear = [(744, 430), (690, 440), (650, 424), (604, 421), (545, 437), (500, 465), (476, 488), (463, 512), (500, 520), (560, 480), (650, 460), (744, 470)]
    b.paint(vc.poly(rear, lambda X, Y: S(X, Y)[1:], 0.003), CREAM, on=["trunk", "tail"])
    b.paint(lambda P: 0.7 * vc.poly([(866, 200), (853, 210), (853, 226), (875, 224), (930, 190)], lambda X, Y: S(X, Y)[1:], 0.012)(P), CREAMD, on=["neck"])
    lip = [(845, 200), (856, 186), (866, 170), (876, 163), (887, 165), (900, 173), (916, 177), (936, 178), (952, 182), (966, 181), (990, 181), (990, 240), (845, 240)]
    b.paint(vc.poly(lip, lambda X, Y: H(X, Y)[1:], 0.0026), CREAM, on=["skull", "jaw"])
    b.paint(lambda P: 0.5 * smoothstep(-0.02, 0.05, P[:, 1] - S(823, 0)[1]) * (P[:, 2] > S(0, 330)[2]), GREEND, on=["neck"])
    b.paint(lambda P: 0.45 * smoothstep(0.02, -0.02, np.abs(P[:, 0]) - 0.052) * (P[:, 2] < S(0, 470)[2]), GREEND, on=["leg"])
    b.paint(lambda P: 0.5 * smoothstep(H(0, 146)[2], H(0, 128)[2], P[:, 2]), GREENL, on=["skull", "brow"])


def add_claws(b):
    def claw(nm, L, r, bone):
        V, F = lick(L, np.array([r, r * 0.95, r * 0.6, r * 0.08]) * Q, (1, 0, 0), 0.8); b.add(nm, (V, F), None, bone + "R", tint=tone(V, F, CLAW), fuse=False, mirror=True, surface="shell"); b.k.parts[-1]["bone"] = bone + "L"
    for i, dx in enumerate((-22, 0, 22)):
        X, x = 762 - abs(dx) * 0.25, 58 + dx * 1.12; claw(f"nail{i}", [S(X - 5, 686, x), S(X + 8, 683, x + dx * 0.05), S(X + 19, 690, x + dx * 0.1), S(X + 25, 700, x + dx * 0.12)], 8.5, "leg")
    claw("spur", [S(668, 640, 57), S(660, 646, 57), S(655, 656, 57), S(655, 666, 57)], 7, "leg")
    for i, (dx, X, Y) in enumerate(((-9, 866, 548), (0, 858, 551), (9, 850, 546))):
        claw(f"talon{i}", [S(X, Y - 2, 54 + dx), S(X - 1, Y + 5, 54 + dx), S(X - 5, Y + 11, 53 + dx), S(X - 10, Y + 15, 52 + dx)], 5, "arm")
    claw("talon3", [S(872, 536, 40), S(870, 543, 39), S(866, 548, 38), S(860, 551, 38)], 4.6, "arm")


def add_head(b, tree):
    side = vc.side(tree)
    for s in (1,):
        V, F = lick([H(852, 134, 13), H(832, 119, 21), H(806, 107, 29), H(786, 94, 36), H(770, 76, 44)], np.array([12, 11.5, 9, 5.5, 0.5]) * Q * BIG, (0, 0, 1), 0.95); t = smoothstep(H(845, 0)[1], H(775, 0)[1], V[:, 1])[:, None]
        b.add("horn", (V, F), None, "head", tint=tone(V, F, ("#567F53", "#86B47D", "#35593B")) * (1 - 0.35 * t), fuse=False, mirror=True, surface="shell")
        P = [(858, 184), (866, 170), (876, 163), (887, 165), (900, 173), (916, 177), (936, 178), (952, 182), (964, 181)]
        M = [side([H(X, Y)[1]], [H(X, Y)[2]], [0.0005])[0] for X, Y in P]; b.add("lip", outward(tube(M, np.array([0.6, 1.3, 1.5, 1.5, 1.5, 1.5, 1.5, 1.4, 1.2]) * Q * BIG, seg=7, per=4)), INK, "head", fuse=False, mirror=True, surface="skin")
        f = so.Face(tree, H(957, 167, 9), (0.8, -0.5, 0.35), 1); b.add("nostril", cutout(f.at, so.oval(4.2 * Q, 2.4 * Q), 0.0016, 0.006, 0.01), INK, "head", fuse=False, mirror=True, surface="skin")


def add_saddle(b):
    pad = SADDLE.shape(28); V, F = pad; b.add("pad", (V, F), None, "body", tint=tone(V, F, SEAT), fuse=False, surface="leather")
    def plate(nm, up, lo, tones, thick=8.0, bulge=7.0, m=15, w=9, mirror=True):
        """A leaf of hard plate between its upper and its lower edge (both from its root to its tip, places (X, Y, x)), bowed
        outward, its rim bevelled and darker: an even net, so that its face is smooth."""
        A, B = [spline([S(*p) for p in e], n=m) for e in (up, lo)]; g = [-1, -0.99, -0.84] + list(np.linspace(-0.56, 0.56, w - 6)) + [0.84, 0.99, 1]; k = len(g); s = np.linspace(0, 1, m); V = []
        T = np.gradient((A + B) / 2, axis=0); N = np.cross(T, B - A); N[-1] = N[-2]; N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(N @ np.array([1.0, 0, 0.5]))[:, None]
        for i in range(m):
            fat = (1 - s[i] ** 3) * 0.94 + 0.06
            for j, q in enumerate(g):
                h = -thick * fat if j in (0, k - 1) else bulge * (1 - q * q) * fat; V.append(A[i] + (B[i] - A[i]) * (q + 1) / 2 + N[i] * h * Q)
        F = [[i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j] for i in range(m - 1) for j in range(k)]
        V, F = outward((np.array(V), F + [list(range(k))[::-1], [(m - 1) * k + j for j in range(k)]])); C = tone(V, F, tones); e = np.tile(np.array([1.0, 0.9, 0.25] + [0.0] * (w - 6) + [0.25, 0.9, 1.0]), m)[:, None] * 0.7
        b.add(nm, (V, F), None, "body", tint=C * (1 - e) + srgb(tones[2]) * e, fuse=False, mirror=mirror, surface="shell")
    plate("low", [(690, 350, 40), (650, 343, 12), (606, 345, 3), (576, 354, 3), (544, 368, 12)], [(690, 377, 62), (660, 389, 60), (620, 394, 52), (584, 388, 38), (543, 371, 14)], ORANGE)
    plate("mid", [(706, 328, 50), (670, 313, 20), (636, 315, 3), (606, 325, 3), (574, 339, 16)], [(710, 355, 68), (684, 367, 66), (648, 370, 58), (612, 362, 44), (573, 342, 18)], BROWN)
    plate("high", [(756, 344, 68), (724, 314, 50), (692, 297, 22), (652, 294, 3), (604, 303, 18)], [(757, 353, 70), (724, 358, 70), (686, 355, 66), (648, 337, 52), (603, 306, 20)], ORANGE)
    plate("hang", [(744, 348, 70), (700, 350, 72), (668, 364, 73), (646, 382, 72), (624, 403, 68)], [(746, 357, 72), (724, 379, 75), (700, 397, 75), (668, 407, 73), (625, 406, 68)], BROWN)
    plate("petal", [(755, 345, 70), (734, 353, 71), (718, 364, 72), (710, 374, 72), (714, 382, 72)], [(758, 350, 70), (758, 370, 73), (757, 386, 72), (755, 398, 70), (746, 397, 71)], ORANGE)
    plate("petal2", [(757, 345, 70), (774, 353, 70), (788, 362, 68), (799, 373, 66), (795, 383, 66)], [(759, 351, 70), (760, 370, 73), (761, 386, 72), (763, 398, 69), (772, 396, 68)], ORANGE)
    plate("side", [(754, 344, 68), (770, 327, 58), (784, 315, 50), (798, 314, 46), (808, 324, 48)], [(758, 354, 70), (773, 363, 70), (788, 371, 68), (802, 368, 66), (810, 352, 64)], BROWN, bulge=5)
    plate("shoulder", [(780, 316, 48), (802, 302, 38), (828, 310, 44), (850, 336, 60), (870, 374, 68)], [(784, 332, 62), (806, 348, 70), (830, 351, 75), (852, 360, 76), (869, 376, 68)], ORANGE)
    plate("collar", [(790, 284, 0), (804, 283, 0), (820, 286, 0), (832, 294, 0)], [(792, 322, 50), (806, 327, 50), (820, 330, 48), (832, 328, 44)], BROWN, bulge=14)
    # the seat: a hollow hung between the cantle's rim and the pommel's
    rim = lambda L: (lambda v: np.stack([np.interp(np.abs(v), [0, 0.35, 0.7, 1], [p[i] for p in L]) * (np.sign(v) if i == 2 else 1) for i in range(3)], -1))
    R, G = rim([(681, 276, 0), (686, 290, 34), (712, 322, 54), (754, 350, 68)]), rim([(792, 262, 0), (791, 276, 22), (784, 304, 36), (766, 338, 62)])
    def seat(u, v):
        w = v * 2 - 1; A, B = R(w), G(w); P = A + (B - A) * u[..., None]; P[..., 1] += 40 * np.sin(math.pi * u) * (1 - np.abs(w) ** 1.6); return np.stack([P[..., 2] * Q, (760 - P[..., 0]) * Q, (702 - P[..., 1]) * Q], -1)
    V, F = outward(sheet(seat, 13, 17, 0.012)); b.add("seat", (V, F), None, "body", tint=tone(V, F, SEAT), fuse=False, surface="leather")
    for nm, E, r in (("cantle", R, 8.5), ("pommel", G, 7.5)):
        w = np.linspace(-1, 1, 15); L = [S(*p) for p in E(w)]; V, F = outward(tube(L, r * Q * np.interp(np.abs(w), [0, 0.6, 1], [1.15, 1, 0.45]), seg=12, per=3)); b.add(nm, (V, F), None, "body", tint=tone(V, F, BROWN), fuse=False, surface="leather")


def add_tip(b):
    L = [(504, 592, 7), (536, 578, 13), (572, 573, 15), (604, 583, 12), (624, 604, 7), (632, 628, 0.6)]
    V, F = lick([S(X, Y, swing(X)) for X, Y, r in L], np.array([r for _, _, r in L]) * Q, (0.9, 0.44, 0), 0.6); b.add("tip", (V, F), None, "tail", tint=tone(V, F, TIP), fuse=False, surface="scales")


def add_eyes(b, tree):
    out = [(-1.0, -0.5), (-0.5, 0.0), (0.1, 0.5), (0.62, 0.86), (0.98, 0.5), (0.86, -0.3), (0.4, -0.82), (-0.2, -0.88), (-0.7, -0.7)]
    ex.eyes_of(b, tree, H(897, 149, 23), (0.8, -0.6, 0.06), (18 * BIG * Q, 12.8 * BIG * Q), out, [(None, "#F1F2EC", None), (so.oval(0.2, 0.62, (-0.2, -0.2)), "#10140F", None)], INK, brow=(0.2, 0.5), rim=1.18, fine=0.009, line=0.28)


def weigh(P, W, bi):
    """The neck goes over to the head's bone along its own length, and each arm from the trunk to its bone as it hangs."""
    W = W.copy(); t = W[:, bi["body"]] + W[:, bi["head"]]; h = smoothstep(S(0, 316)[2], S(0, 205)[2], P[:, 2]) * (P[:, 1] < S(790, 0)[1]); W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h)
    for s in "RL":
        a = W[:, bi["arm" + s]]; g = 0.4 * smoothstep(S(0, 340)[2], S(0, 400)[2], P[:, 2]); W[:, bi["body"]] += a * (1 - g); W[:, bi["arm" + s]] = a * g
    return W


def velocidrake(src, dst):
    k = Kit(src, coat="scales"); b = Bird(k); V = 0.0068
    add_body(b); tree = b.skin(V, 4); add_claws(b); add_head(b, tree); add_saddle(b); add_tip(b)
    k.weigh = weigh; build_worn(b, ("talon",), voxel=V, smooth=4, band=0.006, wband=0.04); add_eyes(b, tree); k.export(dst)


if __name__ == "__main__":
    velocidrake(*args())
