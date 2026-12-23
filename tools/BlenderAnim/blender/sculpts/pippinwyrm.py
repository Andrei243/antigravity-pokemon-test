# Pippinwyrm (No. 2841 of our own, grown from Flapple) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/pippinwyrm.py -- <the export's Pippinwyrm.glb> <out.glb>
#
# From its drawing: Flapple grown out of its half of an apple into a wyrm twice as long: a green snake with a pale banded belly that
# hangs in the air in one great loop, two turns of its tail wound round a whole red apple which it holds before its breast like a shield
# (the new feature); wings of apple skin cut into feathers, the flesh showing cream between and along them; a gentle head with
# large dark eyes, a pale lip that curls up its cheek, a stalk and one leaf on its crown.
# The skeleton is a serpent's coil that climbs (body, seg1 to seg11, head) with wings on body: the loop, the apple and the turns
# round it go with body, so that nothing slides on the apple, and only the neck passes through seg11 to the head.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, srgb, inside, unit, spline, smoothstep, on_ell, outward, sibling, args
Bird, ramp = sibling("glacirune").Bird, sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
le = sibling("lelenui")
brush, smooth, lit_eyes = le.brush, le.smooth, le.lit_eyes
side = sibling("voltcourser").side
build_worn, ease = sibling("scimitail").build_worn, sibling("aurelias").ease

GREEN, GREENDK, BELLY, BELLYDK = "#669846", "#4B7536", "#D3DA92", "#8F9A5C"
RED, REDLT, REDDK, CREAM, CREAMDK = "#BA3E39", "#CF5F56", "#8A2829", "#E6D6B4", "#C9A78A"
STALK, STALKLT, LEAF, LEAFDK, INK = "#765C42", "#9A7C5C", "#64A648", "#3C6E30", "#241C1A"

BODY = [((0, 0.02, 0.65), 0.036), ((0, 0.058, 0.625), 0.041), ((0, 0.081, 0.56), 0.042), ((0, 0.085, 0.485), 0.044), ((0.006, 0.102, 0.41), 0.048), ((0.034, 0.165, 0.335), 0.052), ((0.062, 0.225, 0.255), 0.052), ((0.062, 0.228, 0.178), 0.05),
        ((0.045, 0.17, 0.132), 0.047), ((0.026, 0.095, 0.119), 0.044), ((0.006, 0.018, 0.139), 0.042), ((0, -0.03, 0.2), 0.038)]
# which way the belly looks at each: ahead down the neck, into the loop behind, out and under where it comes round below the apple
FACE = [(0, -1, 0), (0, -1, -0.4), (0, -1, -0.1), (0, -1, 0.1), (0, -1, -0.3), (0, -0.8, -0.7), (0.1, -1, 0), (0.5, -0.8, 0.5), (0.9, -0.3, -0.1), (0.5, -0.2, -0.8), (0.1, -0.6, -0.8), (0, -0.9, -0.4)]
AC, AR = np.array([0.0, -0.068, 0.338]), 0.13                          # the apple's middle and its radius


def add_snake(b):
    P, R = np.array([p for p, _ in BODY]), np.array([r for _, r in BODY]); C = spline(P, per=12); q = np.linspace(0, len(P) - 1, len(C)); rad = np.interp(q, np.arange(len(P)), R)
    for nm, i0, i1, bone in (("headneck", 0, 14, "head"), ("neck", 12, 36, "seg11"), ("body", 34, len(C) - 1, "body")):
        b.add(nm, tube(C[i0:i1 + 1:2], rad[i0:i1 + 1:2], seg=22, per=3), GREEN, bone)
    # The belly: a strip of its own that follows the body, a darker seam at every scute
    L = spline(P, n=400); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = np.array([np.argmin(((C - p) ** 2).sum(1)) for p in L]) / 12.0
    st = [0.055]; every, w = 0.034, 0.0021; n = 0
    while st[-1] < s[-1] - 0.03:
        a = 0.055 + every * n; st += [a + w, a + every * 0.5, a + every - w, a + every]; n += 1
    st = np.array(st); dark = np.arange(len(st)) % 4 == 0; f = lambda A: np.stack([np.interp(st, s, A[:, i]) for i in range(3)], 1)
    T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.stack([np.interp(t, np.arange(len(FACE)), np.array(FACE, float)[:, i]) for i in range(3)], 1)
    c, T, D = f(L), f(T), f(D); T /= np.linalg.norm(T, axis=1, keepdims=True); D -= T * (D * T).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True); X = np.cross(T, D); r = np.interp(st, s, np.interp(t, np.arange(len(R)), R))
    A = np.radians(np.linspace(-60, 60, 11)); wide = np.interp(st, [st[0], st[0] + 0.05], [0.75, 1.0])
    G = np.array([[c[i] + (D[i] * math.cos(a * wide[i]) + X[i] * math.sin(a * wide[i])) * (r[i] + 0.0034 - 0.0016 * dark[i] - 0.004 * (abs(a) > 1.0)) for a in A] for i in range(len(st))])
    V, F = sheet(lambda u, v: G, len(st), 11, 0.007); col = np.where(np.repeat(dark, 11)[:, None], srgb(BELLYDK), srgb(BELLY)); b.add("belly", outward((V, F)), None, "body", tint=np.vstack([col, col]), fuse=False)


def apple(ph, th, lift=0.0):
    """The apple's skin: ph from its top, th round it from the front toward +X."""
    ph, th = np.asarray(ph, float), np.asarray(th, float)
    r = AR * (1 + 0.05 * np.cos(ph) - 0.3 * np.exp(-(ph / 0.36) ** 2) - 0.12 * np.exp(-((math.pi - ph) / 0.4) ** 2) + 0.028 * np.cos(5 * th + 0.6) * smoothstep(1.4, 2.8, ph)) + lift
    return AC + np.stack([r * 1.0 * np.sin(ph) * np.sin(th), -r * np.sin(ph) * np.cos(th), r * 1.12 * np.cos(ph)], -1)


def add_apple(b):
    n, m = 34, 56; V = [apple(0, 0)] + [apple(math.pi * i / n, 2 * math.pi * j / m) for i in range(1, n) for j in range(m)] + [apple(math.pi, 0)]; V = np.array(V); at = lambda i, j: 1 + (i - 1) * m + j % m
    F = [[0, at(1, j), at(1, j + 1)] for j in range(m)] + [[at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)] for i in range(1, n - 1) for j in range(m)] + [[len(V) - 1, at(n - 1, j + 1), at(n - 1, j)] for j in range(m)]
    d = V - AC; d /= np.linalg.norm(d, axis=1, keepdims=True); c = ramp((V[:, 2] - AC[2]) / AR, [(-1, "#86282A"), (-0.35, "#A93532"), (0.3, RED), (0.8, "#C4483F"), (0.95, "#A8503A")])
    h = np.exp(-((np.degrees(np.arccos(np.clip(d @ unit(-0.16, -0.8, 0.62), -1, 1))) / 15) ** 4))[:, None]; c = c * (1 - 0.5 * h) + srgb("#E2A79C") * 0.5 * h
    b.add("apple", outward((V, F)), None, "body", tint=c, fuse=False, surface="shell")
    p = AC + (0, 0, AR * 0.76); L = [p, p + (0.0, 0.0, 0.035), p + (-0.008, -0.006, 0.066), p + (-0.022, -0.012, 0.094)]; b.add("stalkA", outward(tube(L, [0.0085, 0.0085, 0.0095, 0.0125], seg=12, per=4)), STALK, "body", fuse=False)
    d = unit(*(L[3] - L[2])); b.add("stalkAt", outward(tube([L[3] + d * 0.01, L[3] + d * 0.0142], [0.0095, 0.009], seg=12, per=1)), STALKLT, "body", fuse=False)


def add_coils(b):
    """The tail's two turns round the apple, low in front and high behind, and its end hanging free beside the loop."""
    P, R = [], []
    for a in np.linspace(0, 4 * math.pi, 45):
        z = 0.452 - 0.09 * a / (2 * math.pi) - 0.0425 * (1 - math.cos(a)); ph = math.acos(np.clip((z - AC[2]) / AR / 1.12, -0.86, 0.9)); w = np.linalg.norm((apple(ph, 0) - AC)[:2])
        P.append(AC + np.array([(w + 0.017) * math.sin(a), (w + 0.017) * math.cos(a), 0])); P[-1][2] = z; R.append(np.interp(a, [0, 6, 12.6], [0.029, 0.026, 0.0235]))
    P += [np.array(p) for p in ((0.045, 0.078, 0.262), (0.083, 0.062, 0.24), (0.1, 0.045, 0.2), (0.086, 0.032, 0.158))]; R += [0.0235, 0.021, 0.016, 0.004]
    V, F = outward(tube(P, R, seg=18, per=3)); b.add("coil", (V, F), None, "body", tint=ramp(np.zeros(len(V)), [(0, GREEN), (1, GREEN)]), fuse=False)


WO, WK = np.array([0.018, 0.1, 0.474]), 0.000196
WX, WZ = unit(0.88, 0.46, 0.0), np.array([0, 0, 1.0]); WN = np.cross(WX, WZ)            # WN looks ahead and out


def wing_at(u, v, l):
    """The wing's sheet in the drawing's own pixels (four times enlarged), a hundredth each; it cups a little forward at its tips."""
    u, v, l = (np.asarray(q, float) for q in (u, v, l)); a, c = (u * 100 - 60) * WK, (1300 - v * 100) * WK
    return WO + np.multiply.outer(a, WX) + np.multiply.outer(c, WZ) + np.multiply.outer(np.broadcast_to(l, np.shape(a)) + 0.7 * a * a - 0.05 * a, WN)


def add_wings(b):
    Q = lambda P: [(x / 100, y / 100) for x, y in P]; n = [0]
    def lay(P, l, s, col=None, tint=None, fine=1.1):
        V, F = cutout(wing_at, Q(P), l, s, fine); t = None
        if tint:
            d = V - WO; t = tint(60 + (d @ WX) / WK, 1300 - d[:, 2] / WK)
        b.add(f"wing{n[0]}", (V, F), col, "wing{s}", tint=t, fuse=False, mirror=True, surface="shell"); n[0] += 1
    BASE = [(60, 1300), (150, 1235), (330, 1140), (430, 1030), (520, 870), (600, 720), (700, 635), (900, 570), (1000, 535), (1100, 510), (1300, 425), (1520, 315), (1735, 200), (1748, 250), (1700, 360), (1600, 480), (1475, 595), (1560, 565), (1690, 520), (1692, 590), (1600, 710), (1470, 810), (1320, 875),
            (1585, 830), (1560, 890), (1460, 980), (1360, 1023), (1428, 1030), (1350, 1110), (1200, 1180), (980, 1195), (1100, 1240), (1225, 1272), (1160, 1330), (1050, 1360), (940, 1355), (1045, 1408), (960, 1455), (850, 1465), (720, 1438), (858, 1528), (760, 1565), (650, 1560), (530, 1510), (592, 1612), (480, 1605), (350, 1545), (350, 1582), (250, 1550), (165, 1500), (100, 1400)]
    def skin(x, y):
        """Apple skin: deeper under the arm's feathers, lighter toward the tips."""
        r = np.hypot((x - 300) / 1.25, y - 1150); return ramp(r, [(0, REDDK), (420, REDDK), (640, RED), (1000, RED), (1250, REDLT)])
    lay(BASE, 0.008, 0.016, tint=skin)
    for L in ([(1480, 590), (1340, 655), (1200, 712)], [(1325, 873), (1220, 900), (1115, 922)], [(1365, 1022), (1230, 1045), (1090, 1056)], [(985, 1193), (900, 1165)], [(945, 1354), (840, 1328)], [(725, 1438), (680, 1415)], [(535, 1510), (500, 1490)]):
        lay(brush(L, 26, 8), 0.0096, 0.005, REDDK)
        lay(brush(L, 26, 8), -0.0046, 0.005, REDDK)
    for P in ([(1712, 320), (1748, 250), (1700, 360), (1600, 480), (1475, 597), (1200, 714), (1440, 562), (1490, 485), (1580, 455), (1635, 380)], [(1672, 610), (1692, 590), (1600, 712), (1470, 812), (1320, 877), (1112, 924), (1335, 815), (1375, 778), (1465, 755), (1525, 705), (1545, 675)], [(1395, 1078), (1350, 1112), (1200, 1183), (1040, 1192), (885, 1166), (1130, 1142), (1155, 1118), (1250, 1125)]):
        lay(P, 0.0108, 0.0215, CREAM)
    lay([(960, 660), (1100, 606), (1222, 606), (1222, 685), (1175, 755), (1110, 788), (1215, 768), (1195, 845), (1120, 912), (1050, 948), (1092, 965), (1062, 1035), (980, 1095), (880, 1122), (892, 1165), (835, 1245), (750, 1284), (660, 1288), (757, 1340), (680, 1389), (590, 1394), (490, 1374), (533, 1444), (430, 1449), (325, 1417), (346, 1472), (240, 1452), (130, 1405), (170, 1330), (400, 1250), (600, 1180), (720, 1080), (800, 950), (840, 820), (880, 700)], 0.0145, 0.012, CREAM)
    lay([(55, 1300), (80, 1265), (150, 1230), (330, 1134), (425, 1026), (514, 868), (594, 716), (698, 628), (900, 562), (1000, 526), (1096, 474), (1062, 572), (970, 667), (930, 695), (1092, 674), (1070, 742), (1000, 802), (910, 850), (1067, 844), (1040, 902), (960, 962), (840, 1000), (987, 1020), (960, 1072), (900, 1112), (820, 1141), (655, 1152), (762, 1190), (690, 1227), (600, 1242), (490, 1243), (567, 1310), (500, 1337), (420, 1337), (315, 1312), (387, 1365), (320, 1387), (250, 1382), (175, 1355), (202, 1396), (140, 1407), (76, 1380)], 0.0185, 0.024, tint=lambda x, y: ramp(np.hypot(x - 60, y - 1300), [(0, REDDK), (110, "#A03431"), (260, RED), (900, "#C04740"), (1200, REDLT)]))


HC, HS = np.array([0.0, -0.004, 0.65]), 0.0625


def add_head(b):
    h = lambda x, y, z: HC + np.array([x, y, z]) * HS; r = lambda *a: tuple(np.array(a) * HS)
    b.add("skull", ell(h(0, 0, 0.05), r(0.96, 1.08, 0.9)), GREEN, "head"); b.add("poll", ell(h(0, 0.5, 0.0), r(0.76, 0.7, 0.8)), GREEN, "head")
    V, F = tube([h(0, -0.5, -0.1), h(0, -1.05, -0.26), h(0, -1.42, -0.34)], np.array([0.7, 0.5, 0.36]) * HS, seg=22); b.add("snout", (V * (1.12, 1, 1), F), GREEN, "head")
    b.add("jaw", tube([h(0, -0.1, -0.5), h(0, -0.8, -0.56), h(0, -1.38, -0.56)], np.array([0.56, 0.4, 0.27]) * HS, seg=20), BELLY, "head"); b.add("browf", ell(h(0.52, -0.5, 0.62), r(0.26, 0.3, 0.13), rot=(20, 0, 0)), GREEN, "head", mirror=True)
    b.paint(lambda P: inside(((P - HC) / HS) @ np.array([0, 0.02, 1.0]) + 0.6, 0.03) * inside(((P - HC) / HS)[:, 1] - 0.1, 0.05), BELLY, on=["snout", "skull", "jaw"])
    # The stalk and the leaf, turned to the camera's side
    X, Z = unit(0.88, 0.47, 0), np.array([0, 0, 1.0]); N = np.cross(X, Z); o = HC + (0.0, 0.004, 0.94 * HS); k = 0.000262
    q = lambda x, y, l=0.0: o + X * (x - 400) * k + Z * (505 - y) * k + N * l
    L = [q(402, 530), q(390, 410), q(362, 325), q(328, 262)]; b.add("stalk", outward(tube(L, [0.0082, 0.0078, 0.0088, 0.012], seg=12, per=4)), STALK, "head", fuse=False)
    d = unit(*(L[3] - L[2])); b.add("stalkt", outward(tube([L[3] + d * 0.0095, L[3] + d * 0.0138], [0.009, 0.0085], seg=12, per=1)), STALKLT, "head", fuse=False)
    b.add("petiole", outward(tube([q(405, 515), q(430, 445), q(480, 400)], [0.0045, 0.0045, 0.004], seg=8, per=3)), LEAFDK, "head", fuse=False)
    def leaf(u, v, l):
        u, v, l = (np.asarray(a, float) for a in (u, v, l)); x, y = u * 100, v * 100; m = 400 - 0.72 * (x - 480); s = (y - m) / 120
        return o + np.multiply.outer((x - 400) * k, X) + np.multiply.outer((505 - y) * k, Z) + np.multiply.outer(np.broadcast_to(l, np.shape(x)) + 0.006 * s * s - 0.09 * ((x - 480) * k), N)
    U = lambda P: [(x / 100, y / 100) for x, y in P]
    V, F = cutout(leaf, U([(462, 402), (468, 320), (500, 240), (560, 180), (650, 142), (780, 122), (860, 95), (925, 56), (922, 140), (890, 240), (820, 330), (740, 385), (660, 420), (560, 427), (490, 418)]), 0.0045, 0.009, 0.5)
    g = (V - o) @ X / k; z = 505 - (V - o)[:, 2] / k; b.add("leaf", (V, F), None, "head", tint=ramp((z - (400 - 0.72 * (g + 400 - 480))) / 130, [(-1, "#74B456"), (0, LEAF), (1, "#4E8C3A")]), fuse=False, surface="leaf")
    for i, (P, w) in enumerate((([(470, 410), (570, 302), (690, 235), (790, 190), (870, 130)], 15), ([(556, 308), (566, 262), (584, 208)], 10), ([(556, 314), (640, 312), (740, 326)], 10), ([(690, 235), (715, 200), (734, 150)], 10), ([(710, 228), (770, 222), (832, 226)], 10))):
        for g_ in (0.0062, -0.0032):
            b.add(f"vein{i}{g_ > 0}", cutout(leaf, U(brush(P, w, 8)), g_, 0.003, 0.5), LEAFDK, "head", fuse=False)


def add_face(b, tree):
    at = side(tree); Q = lambda P: [(HC[1] + y * HS, HC[2] + z * HS) for y, z in P]
    LIP = [(-1.42, -0.58), (-1.36, -0.6), (-1.28, -0.6), (-1.05, -0.5), (-0.7, -0.44), (-0.5, -0.34), (-0.36, -0.12), (-0.16, 0.0), (0.08, -0.02), (0.18, -0.18), (0.08, -0.4), (-0.2, -0.62), (-0.6, -0.74), (-1.1, -0.84), (-1.38, -0.86), (-1.43, -0.76)]
    b.add("lip", cutout(at, Q(LIP), 0.0036, 0.01, 0.012), BELLY, "head", fuse=False, mirror=True)
    b.add("mouth", cutout(at, Q(brush([(-1.6, -0.52), (-1.46, -0.57), (-1.28, -0.57), (-1.05, -0.47), (-0.7, -0.41), (-0.5, -0.31), (-0.36, -0.09), (-0.16, 0.03), (0.08, 0.0), (0.2, -0.2), (0.1, -0.42)], 0.075, 22)), 0.0044, 0.008, 0.012), "#3E4A26", "head", fuse=False, mirror=True)
    atf = side(tree, (0, 1.0, 0), swap=True); b.add("mouthf", cutout(atf, [(x * HS, HC[2] + z * HS) for x, z in brush([(-0.44, -0.555), (-0.22, -0.52), (0, -0.55), (0.22, -0.52), (0.44, -0.555)], [0.075, 0.075, 0.075], 11)], 0.003, 0.007, 0.01), "#3E4A26", "head", fuse=False)
    atf = side(tree, unit(-0.45, 1, 0.1), swap=True)
    b.add("nostril", cutout(atf, [(0.0 + x * HS + 0.0, HC[2] + z * HS) for x, z in brush([(-0.36, -0.29), (-0.27, -0.17), (-0.16, -0.2)], 0.075, 7)], 0.0016, 0.005, 0.01), "#2F4A20", "head", fuse=False, mirror=True)


EYE = [(-0.86, -0.72), (-1.0, -0.1), (-0.88, 0.52), (-0.42, 0.95), (0.16, 1.04), (0.72, 0.82), (1.0, 0.3), (0.96, -0.3), (0.66, -0.8), (0.14, -1.02), (-0.44, -0.98)]


def look(u, v):
    """A large gentle eye: a dark iris, lighter below, white showing behind it, a round light."""
    u, v = np.asarray(u, float), np.asarray(v, float); c = np.tile(srgb("#F4F1EC"), (len(u), 1)); q = ((u + 0.22) / 0.82) ** 2 + (v / 1.1) ** 2
    for m, d in ((q, ramp(v, [(-1, "#6E5148"), (-0.2, "#4C3832"), (0.3, "#2A2020")])), (((u + 0.2) / 0.36) ** 2 + ((v + 0.02) / 0.62) ** 2, srgb("#171212")[None]), (((u + 0.4) / 0.3) ** 2 + ((v - 0.36) / 0.3) ** 2, np.ones((1, 3)))):
        w = smoothstep(1.16, 0.86, m)[:, None]; c = c * (1 - w) + d * w
    return c


def pippinwyrm(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_snake(b); add_head(b); tree = b.skin(0.0058, 4); add_face(b, tree)
    add_apple(b); add_coils(b); add_wings(b)
    def weigh(P, W, bone):
        """The neck bends along its whole length, from the body through seg11 to the head."""
        t = np.clip((P[:, 2] - 0.43) / 0.17, 0, 1); W[:] = 0; W[:, bone["body"]] = (1 - t) ** 2; W[:, bone["seg11"]] = 2 * t * (1 - t); W[:, bone["head"]] = t * t
        return W
    k.weigh = weigh; ob = build_worn(b, ("belly",), voxel=0.0058, smooth=4, band=0.005, wband=0.05); ease(ob, {"wing": 0.72})
    d = unit(0.8, -0.62, 0.16); p, _ = on_ell(HC + (0, 0, 0.05 * HS), np.array([0.96, 1.08, 0.9]) * HS, d)
    lit_eyes(b, p, unit(0.8, -0.62, 0.06), (0.0225, 0.0275), EYE, look, INK, rim=INK, rimwide=1.13, cut=(0.35, 0.4), thick=0.15)
    k.export(out)


if __name__ == "__main__":
    pippinwyrm(*args())
