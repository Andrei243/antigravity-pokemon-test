# Shoalwraith (No. 2902 of our own, grown from Basculegion) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/shoalwraith.py -- <the export's Shoalwraith.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2902-Shoalwraith.jpg), traced in its own pixels: Basculegion grown
# long as an eel and arched right over, its tail hanging under it: a dark green river lord with a plated brow, red lights
# for eyes, a jaw of odd fangs, a torn red stripe from gill to tail and ragged fins the colour of drowned cloth; and round
# it, where the souls of its school were a flame, the school itself: seven small ghosts of fish that swim with it.
# Everything is written on a fish that stands in the plane of its own length, head to -Y, and is turned as it is added
# some 37 degrees, so that its flank and the whole of its arch lie broad to both of the game's cameras.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
gl, Limb, ramp, cutout, so, ex, tone, cut = ho.gl, ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut
loft = sibling("gulpereel").loft
web = sibling("prismaria").web
smoke = sibling("hexmagistra").smoke
fang = sibling("devourmaw").fang
build_worn = sibling("scimitail").build_worn

GREEN, LIGHT, DARK, DEEP = "#37694A", "#5B9670", "#234A36", "#16301F"
RED, REDL = "#9A2F43", "#C04A5C"
FIN = [(0, "#2C5A40"), (0.28, "#4C8068"), (0.6, "#86B8A8"), (1, "#B9DCD4")]
WISP = [(0, "#8CBFB4"), (0.4, "#A9D3CB"), (1, "#CDE8E2")]
TOOTH = ("#8E8A6C", "#CFCBAA", "#E8E4C8")
GHOST = [(-1, "#5FAEE0"), (-0.2, "#8CCBF0"), (0.5, "#B9E4FA"), (1, "#E2F6FF")]
GLOW = (0.15, 0.42, 0.7)
YAW, Q, PV = math.radians(37), 0.00055, np.array([0, 0.04, 0.0])                # Q: a pixel of the drawing enlarged twice


def S(X, Y, x=0.0):
    return np.array([x * Q, 0.04 + (X - 900) * Q, 0.09 + (1655 - Y) * Q])


S.q = Q
HC, BIG = np.array([560.0, 700.0]), 1.13                                          # the head is made larger about the nape
hd = lambda X, Y, x=0.0: S(*(HC + (np.array([X, Y], float) - HC) * BIG), x * BIG)
h4 = lambda X, Y, x=0.0: hd((X / 4 + 10) * 2, (Y / 4 + 250) * 2, x)              # the head's own enlargement (four times, from 50, 360)


class Swimmer(gl.Bird):
    """The kit with the whole fish turned about the upright; a mirrored pair is mirrored on the straight fish first."""

    def out(self, V):
        V = np.asarray(V, float); c, s = math.cos(YAW), math.sin(YAW); P = V - PV; return np.stack([c * P[..., 0] + s * P[..., 1], c * P[..., 1] - s * P[..., 0], P[..., 2]], -1) + PV

    def back(self, V):
        V = np.asarray(V, float); c, s = math.cos(YAW), math.sin(YAW); P = V - PV; return np.stack([c * P[..., 0] - s * P[..., 1], c * P[..., 1] + s * P[..., 0], P[..., 2]], -1) + PV

    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        if not mirror:
            return super().add(name, shape, colour, bone, tint=tint, **kw)
        V, F = shape; super().add(name + "R", (V, F), colour, bone, tint=tint, **kw)
        super().add(name + "L", (np.asarray(V) * np.array([-1, 1, 1]), [f[::-1] for f in F]), colour, bone, tint=tint, **kw)


class Eel(Limb):
    """A limb that bends through more than a right angle in its own upright plane: up is the outer side of the bend."""

    def __init__(self, rows, flat=0.82):
        super().__init__(S, [(X, Y, r, 0, r * flat) for X, Y, r in rows], ref=(0, 0, 1)); n = np.array([1.0, 0, 0]); self.D = np.cross(self.T, n); self.D *= np.sign(self.D[0][2]); self.S = np.tile(n, (len(self.C), 1))
        t = np.linspace(0, len(self.C) - 1, 200); f = lambda A: np.stack([np.interp(t, np.arange(len(A)), A[:, i]) for i in range(A.shape[1])], 1); self.dc, self.dd, self.dh = f(self.C), f(self.D), f(self.h[:, None])[:, 0]

    def along(self, P):
        """How far along each place lies (0 to 1) and how near the back (1) or the belly (-1)."""
        j = np.concatenate([((P[i:i + 4000, None] - self.dc[None]) ** 2).sum(2).argmin(1) for i in range(0, len(P), 4000)]); return j / 199, ((P - self.dc[j]) * self.dd[j]).sum(1) / self.dh[j]


BODY = Eel([(500, 690, 150), (610, 632, 178), (770, 585, 186), (930, 532, 168), (1100, 488, 142), (1260, 497, 130), (1400, 555, 124), (1515, 650, 116), (1600, 762, 106), (1642, 880, 94), (1624, 1000, 82), (1550, 1098, 68), (1440, 1165, 52), (1330, 1222, 34), (1240, 1280, 22)])
BONE = lambda X: "head" if X < 560 else "body" if X < 1430 else "tail"


def add_body(b):
    b.add("eel", BODY.shape(28), GREEN, "body")
    b.add("skull", loft([(h4(X, Y), (1, 0, 0), unit(0, -0.5, 0.87), w * BIG * Q * 2, h * BIG * Q * 2) for X, Y, h, w in ((1050, 340, 84, 74), (820, 400, 80, 76), (620, 460, 68, 72), (430, 540, 56, 62), (270, 640, 42, 48), (150, 735, 30, 37), (110, 770, 20, 27))], seg=26), GREEN, "head")
    b.add("jaw", loft([(h4(X, Y), (1, 0, 0), unit(0, -0.1, 1), w * BIG * Q * 2, h * BIG * Q * 2) for X, Y, h, w in ((1000, 640, 44, 66), (780, 720, 36, 62), (560, 790, 25, 54), (350, 860, 20, 46), (190, 890, 17, 39), (130, 893, 11, 31))], seg=24), "#4C7A60", "head")
    b.add("cheek", ell(h4(800, 560, 52), np.array((26, 44, 32)) * Q * 2), GREEN, "head", mirror=True); b.add("lip", ell(h4(420, 690, 40), np.array((22, 44, 15)) * Q * 2, rot=(-10, 0, 0)), GREEN, "head", mirror=True)
    b.add("snub", ell(h4(140, 690, 14), np.array((18, 22, 22)) * Q * 2), GREEN, "head", mirror=True)
    def belly(P):
        t, c = BODY.along(P); return c
    b.paint(lambda P: 0.85 * smoothstep(-0.15, -0.7, belly(P)), DARK, on=["eel"]); b.paint(lambda P: (lambda t, c: 0.6 * np.exp(-((c - 0.62) / 0.16) ** 2) * smoothstep(0.08, 0.16, t) * (0.6 + 0.4 * np.sin(t * 38)))(*BODY.along(P)), LIGHT, on=["eel"])
    b.paint(lambda P: 0.5 * smoothstep(0.0, 0.05, P[:, 2] - h4(300, 560)[2] - 0.75 * (P[:, 1] - h4(300, 560)[1])), LIGHT, on=["skull"])


def add_stripe(b, tree):
    at = BODY.at(tree, 0.06); rs = np.random.RandomState(2902)
    mid = lambda v: np.interp(v, [6, 14, 24, 34, 48, 60, 72, 84, 92], [88, 84, 76, 70, 70, 74, 80, 88, 94]); half = lambda v: np.interp(v, [5, 8, 14, 26, 38, 50, 58, 66, 74, 84, 92], [1, 8, 16, 15, 12, 13, 12, 10, 9, 7, 0.5])
    V = np.linspace(5, 92, 34); up, lo = [], []
    for i, v in enumerate(V):
        k = 1.0 + (0.55 if i % 3 == 0 else -0.25) * rs.uniform(0.6, 1.1); j = 1.0 + (0.55 if i % 3 == 1 else -0.25) * rs.uniform(0.6, 1.1); lean = 1.6 * (i % 3 == 0); up.append((mid(v) - half(v) * k, v + lean)); lo.append((mid(v) + half(v) * j, v - 1.4 * (i % 3 == 1)))
    for s in (1, -1):
        for c in range(3):                                                         # in three lengths that share their ends, so that each lies close
            a, z = (0, 12, 23)[c], (12, 23, 33)[c]; O = up[a:z + 1] + lo[a:z + 1][::-1]
            P, F = cutout(lambda u, v, l, s=s: at(np.asarray(u) * s, v, l), O, 0.0045, 0.012, 7.0); t, g = BODY.along(P); b.add(f"stripe{c}{s}", (P, F), None, "body", tint=ramp(g, [(-0.4, "#7E2436"), (0.1, RED), (0.6, REDL)]), fuse=False, surface="skin")


def add_head(b, tree):
    for s in (1, -1):
        m = np.array([s, 1, 1.0]); near = lambda X, Y, r=0.0, x=90: (lambda q: np.array(q[0]) + np.array(q[1]) * r if q[0] is not None else np.array(tree.find_nearest(Vector(h4(X, Y, 45) * m))[0]))(tree.ray_cast(Vector(h4(X, Y, 160) * m), Vector((-s, 0, 0))))
        def roll(nm, L, R, tones, lift=0.3, seg=9):
            R = np.array(R) * 2 * Q * BIG; P = [near(X, Y, r * lift) for (X, Y), r in zip(L, R)]; V, F = outward(tube(P, R, seg=seg, per=4)); b.add(f"{nm}{s}", (V, F), None, "head", tint=tone(V, F, tones), fuse=False, surface="scales")
        G = ("#3E7353", "#6CA682", "#1E3F2D")
        roll("brow", [(260, 600), (340, 555), (440, 480), (550, 415), (650, 350)], (11, 15, 15, 12, 5), G); roll("under", [(300, 715), (400, 712), (510, 685), (610, 585), (710, 490), (800, 480)], (7, 10, 10, 9, 9, 4), G)
        f = so.Face(tree, h4(470, 575, 62), (0.86, -0.5, 0.1), s); b.add(f"socket{s}", cutout(f.at, [(-0.05, -0.022), (-0.02, 0.004), (0.02, 0.032), (0.062, 0.058), (0.058, 0.02), (0.03, -0.024), (-0.01, -0.034)], 0.0026, 0.008, 0.014), "#451620", "head", fuse=False, surface="skin")
        roll("jowl", [(560, 640), (650, 590), (740, 610), (860, 640), (900, 560), (880, 480)], (6, 9, 10, 9, 8, 3), G); roll("noser", [(120, 700), (170, 660), (240, 640), (270, 590)], (8, 9, 8, 3), G)
        # the line of the mouth, the nostril, the gills' three folds
        L = [near(X, Y, 0.001) for X, Y in ((95, 845), (190, 850), (290, 815), (390, 775), (500, 750), (560, 690), (640, 650), (780, 655))]; b.add(f"mouth{s}", outward(tube(L, np.array([5, 6, 6, 6, 6, 5, 4.5, 2]) * 2 * Q * BIG * 0.62, seg=7, per=4)), DEEP, "head", fuse=False)
        L = [near(X, Y, 0.0) for X, Y in ((160, 760), (185, 740), (210, 738))]; b.add(f"nostril{s}", outward(tube(L, np.array([4, 6, 2]) * 2 * Q * BIG, seg=7, per=3)), DEEP, "head", fuse=False)
        for i, dx in enumerate((0, 70, 135)):
            L = [near(X + dx, Y, 0.0) for X, Y in ((850, 330), (930, 400), (965, 480), (940, 580), (880, 690))]; b.add(f"gill{i}{s}", outward(tube(L, np.array([1.5, 3.6, 4, 3.6, 1.5]) * 2 * Q * BIG, seg=7, per=4)), DEEP, "head", fuse=False)
        # the fangs, no two alike: up from the lower jaw, down from the upper
        for i, (X, Y, x, L, r, up) in enumerate(((128, 868, 17, 30, 6.5, 1), (188, 885, 32, 40, 8, 1), (258, 880, 42, 58, 10, 1), (395, 830, 48, 34, 7.5, 1), (160, 822, 24, 26, 6, -1), (330, 790, 44, 32, 7, -1), (470, 755, 50, 36, 8, -1), (596, 672, 52, 26, 6, -1))):
            p = near(X, Y); p = p + np.array([0.2 * r * Q * 2 * s, 0, 0]); fang(b, f"fang{i}{s}", p, (0.12 * s, -0.12, up), L * 2 * Q * BIG, r * 2 * Q * BIG, "head", bend=(-0.1 * s, 0.05, 0), tones=TOOTH)
    # the points along its nape, each plate over the next
    for i, (X, Y, L) in enumerate(((560, 200, 34), (670, 130, 40), (800, 65, 44), (940, 0, 44))):
        p = h4(X, Y + 22); d = unit(0, 0.62, 0.8); w = 15 * 2 * Q * BIG; L = L * 2 * Q * BIG; cut(b, f"nape{i}", hull([p + (w, -L * 0.9, -0.01), p + (-w, -L * 0.9, -0.01), p + (w * 0.9, 0.01, -0.012), p + (-w * 0.9, 0.01, -0.012), p + (0, -L * 1.1, 0.004), p + (0, -L * 0.2, 0.012), p + d * L * 0.62]), (GREEN, LIGHT, DARK), "head", seed=i, vary=0.05, surface="scales")


def fin(b, nm, rays, bone, cut_=0.32, r=5.0, mirror=False, thick=0.0085, nu=11, n=4, ribs=None, stops=FIN):
    """A torn fin of rays (X, Y, x) in the drawing's pixels: its web, bitten back from ray to ray, and the dark spines it hangs from."""
    R = [spline([S(*p) if len(p) == 3 else S(*p, 0) for p in L], n=12) for L in rays]; web(b, nm, R, bone, stops, cut=cut_, n=n, nu=nu, thick=thick, mirror=mirror, ribs=False)
    for i, L in enumerate(R):
        k = r if ribs is None else ribs[i]
        if k:
            b.add(f"{nm}spine{i}", outward(tube(L, k * Q * np.interp(np.linspace(0, 1, 12), [0, 0.3, 0.8, 1], [1.5, 1.2, 0.7, 0.1]), seg=7, per=1)), "#2A573E", bone, fuse=False, mirror=mirror, surface="scales")


def add_fins(b):
    fin(b, "findorsal", [[(640, 455), (715, 310), (810, 195), (955, 100)], [(690, 440), (790, 315), (890, 220), (1000, 150)], [(740, 420), (860, 310), (1000, 205)], [(810, 405), (950, 320), (1090, 260)], [(880, 390), (1040, 310), (1180, 268)], [(960, 380), (1090, 335), (1215, 345)]], "body", 0.36, ribs=(9, 0, 7, 0, 6, 4))
    fin(b, "finfore", [[(535, 520), (590, 410), (645, 325)], [(590, 490), (630, 430), (660, 375)]], "body", 0.3, ribs=(8, 4))
    fin(b, "finback", [[(1290, 400), (1420, 350), (1545, 378)], [(1370, 440), (1430, 412), (1465, 425)]], "body", 0.3, ribs=(8, 3))
    fin(b, "finhip", [[(1405, 465), (1560, 437), (1730, 505)], [(1470, 520), (1600, 500), (1720, 560)], [(1530, 580), (1640, 575), (1735, 610)], [(1580, 640), (1660, 660), (1715, 720)], [(1615, 700), (1660, 740), (1680, 800)]], "tail", 0.36, ribs=(9, 0, 6, 0, 5))
    fin(b, "finside", [[(1680, 810), (1755, 880), (1762, 1010), (1722, 1170)], [(1690, 900), (1735, 980), (1722, 1090)], [(1680, 960), (1705, 1020), (1685, 1090)]], "tail", 0.3, ribs=(8, 0, 4))
    fin(b, "finbelly", [[(1270, 590), (1340, 700), (1450, 832)], [(1310, 600), (1400, 700), (1475, 770)], [(1370, 620), (1440, 680), (1495, 745)]], "body", 0.34, ribs=(8, 0, 5))
    fin(b, "finanal", [[(1560, 940), (1440, 995), (1318, 1045)], [(1560, 1000), (1450, 1045), (1370, 1055)]], "tail", 0.28, ribs=(7, 4))
    # the tail's great ragged fan: its outer rays bowed, its middle one the end of the spine
    fin(b, "fintail", [[(1470, 1120), (1260, 1092), (1110, 1125), (1015, 1182)], [(1430, 1150), (1210, 1165), (970, 1252)], [(1400, 1180), (1190, 1270), (1040, 1318)], [(1370, 1200), (1190, 1330), (1050, 1457)], [(1390, 1215), (1170, 1440), (985, 1530), (900, 1652)], [(1410, 1215), (1270, 1390), (1140, 1500)], [(1440, 1205), (1330, 1390), (1250, 1500)], [(1500, 1170), (1430, 1370), (1360, 1475)], [(1560, 1110), (1545, 1290), (1470, 1430), (1325, 1597)]], "tail", 0.3, r=6, thick=0.0095, ribs=(11, 0, 0, 13, 6, 0, 5, 0, 12))
    # the breast fins, thrown out and back
    fin(b, "finbreast", [[(620, 770, 128), (715, 915, 185), (850, 990, 235), (1025, 1022, 275)], [(640, 780, 130), (760, 880, 190), (985, 985, 262)], [(665, 785, 130), (800, 860, 190), (960, 935, 245)], [(690, 780, 130), (810, 805, 180), (948, 870, 225)]], "body", 0.34, mirror=True, ribs=(12, 0, 6, 7), thick=0.0095)


def add_wisps(b):
    """The breath of the drowned: pale strands from its brow, its chin and the ends of its fins."""
    f = (0.9, -0.2, 0.2); W = lambda i, P, r, bone: smoke(b, f"wisp{i}", P, (r * 0.7, r, r * 0.75, r * 0.4, 0.001), WISP, bone, f=0.6, n=18, seg=7, face=f)
    for s in (1, -1):
        W(f"a{s}", [h4(480, 440, 66 * s), h4(640, 385, 104 * s), h4(820, 270, 142 * s), h4(1050, 240, 170 * s), h4(1240, 90, 182 * s)], 0.0135, "head"); W(f"b{s}", [h4(560, 800, 54 * s), h4(690, 850, 66 * s), h4(830, 890, 74 * s), h4(1010, 830, 80 * s)], 0.0115, "head")
        W(f"c{s}", [h4(300, 910, 40 * s), h4(400, 985, 48 * s), h4(540, 990, 56 * s), h4(690, 1060, 60 * s)], 0.011, "head"); W(f"d{s}", [h4(330, 320, 34 * s), h4(420, 180, 44 * s), h4(500, 20, 52 * s), h4(690, -20, 58 * s)], 0.0115, "head")
    for i, (P, r, bn) in enumerate((([(940, 110, 6), (1030, 78, 10), (1090, 50, 14), (1150, 66, 18)], 0.0115, "body"), ([(1000, 160, -4), (1070, 185, -8), (1130, 160, -12)], 0.0095, "body"), ([(1530, 380, 4), (1620, 385, 10), (1710, 402, 14)], 0.01, "body"), ([(1720, 560, 6), (1775, 620, 12), (1840, 690, 16), (1848, 790, 18)], 0.0115, "tail"),
                                     ([(1700, 700, -6), (1765, 740, -12), (1780, 820, -16)], 0.01, "tail"), ([(1690, 1090, 4), (1655, 1170, 10), (1640, 1240, 14)], 0.0105, "tail"), ([(1480, 760, -4), (1510, 830, -10), (1492, 915, -14)], 0.0095, "body"))):
        W(f"e{i}", [S(*p) for p in P], r, bn)


def add_ghosts(b):
    """The seven of its school: a round-headed fish of light, a fin on its back, two under it, and a tail that streams away."""
    for i, (X, Y, x, hx, hy, tail, big, bn) in enumerate((
            (440, 325, 60, -0.55, 0.83, [(520, 270), (600, 235), (690, 235), (770, 165)], 1.0, "body"), (1235, 205, -40, -1, -0.02, [(1330, 235), (1410, 292), (1500, 285), (1610, 335)], 1.0, "body"), (835, 655, 215, -0.96, 0.28, [(940, 625), (1030, 548), (1130, 560), (1230, 480)], 1.05, "body"),
            (1010, 790, 40, -0.97, 0.2, [(1090, 740), (1150, 680), (1240, 690), (1330, 765)], 1.0, "body"), (470, 1090, -30, -0.98, -0.2, [(570, 1108), (650, 1085), (730, 1032), (820, 1012)], 1.05, "head"), (1822, 930, 40, -0.3, -0.95, [(1840, 1050), (1808, 1140), (1815, 1230), (1745, 1310)], 1.0, "tail"),
            (1190, 560, -205, -0.97, 0.12, [(1290, 560), (1370, 625), (1450, 640), (1530, 740)], 1.05, "body"))):
        g = big * 1.36; o = S(X, Y, x); a = unit(0, hx, -hy); s = np.array([1.0, 0, 0]); u = np.cross(a, s); u = u if u[2] > 0 or abs(u[2]) < 0.4 else -u; m = lambda p, q, r=0.0: o + (a * p + u * q + s * r) * Q * g
        L = [m(66, 0), m(40, 0), m(0, 1), m(-46, 0)] + [S(px, py, x) for px, py in tail]; R = np.array([13, 29, 34, 25, 17, 12, 7, 0.5]) * Q * g; l = spline(L, n=30); V, F = tube(l, np.interp(np.linspace(0, 1, 30), np.linspace(0, 1, 8), R), seg=12, per=1)
        j = ((V[:, None] - l[None]) ** 2).sum(2).argmin(1); V = V - np.outer((V - l[j]) @ s * 0.22, s); w = ((V - l[j]) @ u) / np.maximum(R.max(), 1e-6) + 0.25 - 0.9 * smoothstep(12, 30, j)
        b.add(f"ghost{i}", outward((V, F)), None, bn, tint=ramp(w, GHOST), fuse=False, glow=GLOW, surface="skin")
        for q, (O, r) in enumerate((([(18, 26), (-6, 62), (-40, 74), (-28, 40), (-34, 22)], 0), ([(4, -26), (-18, -54), (-52, -62), (-34, -36), (-30, -20)], 12), ([(4, -26), (-18, -54), (-52, -62), (-34, -36), (-30, -20)], -12))):
            t = 5; shp = hull([m(p, c, r + t * k) for p, c in O[:2] + O[3:] for k in (1, -1)]); b.add(f"ghostfin{i}{q}", shp, "#8CCBF0", bn, fuse=False, glow=GLOW, surface="skin"); 
        for k in (1, -1):
            b.add(f"ghosteye{i}{k}", ell(m(40, 6, 22 * k), (0.0068 * g, 0.0068 * g, 0.0068 * g), sub=2), "#2F6E9E", bn, fuse=False, surface="skin")


def shoalwraith(src, out, stripe=True):
    """stripe: the torn red stripe, which the drawing shows and the written brief gives to the female alone."""
    k = Kit(src, coat="scales"); b = Swimmer(k)
    add_body(b); tree = b.skin(0.0085)
    if stripe:
        add_stripe(b, tree)
    add_head(b, tree); add_fins(b); add_wisps(b); add_ghosts(b)
    def weigh(P, W, bi):                                                      # head, body and tail by the distance along it
        q = b.back(P); t, _ = BODY.along(q); h = smoothstep(740, 450, (q[:, 1] - 0.04) / Q + 900) * (t < 0.3); f = smoothstep(0.52, 0.72, t) * 0.75; W[:] = 0; W[:, bi["head"]] = h; W[:, bi["tail"]] = f; W[:, bi["body"]] = 1 - h - f; return W
    k.weigh = weigh
    build_worn(b, ["stripe", "fin", "gill", "nape", "wispa", "wispe"], voxel=0.0085, smooth=4, band=0.006)
    almond = [(-1.0, -0.62), (-0.5, -0.12), (0.05, 0.3), (0.55, 0.62), (0.95, 0.85), (1.0, 0.2), (0.62, -0.45), (0.05, -0.82), (-0.55, -0.88)]
    look = lambda u, v: ramp(np.hypot(u + 0.05, (v + 0.1) * 1.1), [(0, "#FFD0D4"), (0.3, "#FF7C88"), (0.65, "#F2384A"), (1, "#A81226")])
    p = h4(440, 592, 62)
    ex.eyes_of(b, tree, p, (0.86, -0.5, 0.1), (0.0385, 0.031), almond, [(None, look, (0.75, 0.1, 0.12))], "#2A0C12", brow=(0.0, 0.6), line=0.34, rim=1.25, base=0.0035, shut="#9AD0A8")
    k.export(out)


if __name__ == "__main__":
    shoalwraith(*args(), stripe=False)                                       # the red stripe is the female's: shoalwraithf.py
