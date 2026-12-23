# Barrowhound (No. 2972 of our own, grown from Houndstone) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/barrowhound.py -- <the export's Barrowhound.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2972-Barrowhound.jpg) and the side view of its three-view sheet, whose
# pixels every place here is written in: Houndstone grown into the gaunt wolfhound that keeps the graves. The dome of fur has
# become a deep chest, a high waist and long shaggy legs; the bare skull has a dog's face again, blind, its eyes two lights;
# the gravestone has become a cairn of three mossy stones on its back; its ears hang ragged to its elbows, and a candle burns
# white on its brow.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, Bird, cutout, so, ex, tone, tress, tier, stone_cut, build_worn = ho.Limb, ho.ramp, ho.Bird, ho.cutout, ho.so, ho.ex, ho.tone, ho.tress, ho.tier, ho.cut, ho.build_worn
Fur = sibling("dambarel").Fur
beast_paw = sibling("raitenko").beast_paw
lump = sibling("glacipincer").lump
cr = sibling("crinolith"); grass = cr.tuft; cr.LEAF_DARK, cr.LEAF = "#474D28", "#7A8044"
lo = sibling("locustorm")
ease = sibling("aurelias").ease

COAT, LIGHT, SHADE = "#ABB1A8", "#C4C9BF", "#828B86"
FUR = [(0, "#ADB3AA"), (0.5, "#B2B8AE"), (0.85, "#BBC1B6"), (1, "#C8CDC2")]
UNDER = [(0, "#8A918B"), (0.6, "#9CA39A"), (1, "#B2B8AE")]
EAR = ("#817D71", "#8F8B7D", "#9C9889")
STONE = ("#8A8373", "#ABA38F", "#5B574B")
MOSS, MOSSD = "#6E7340", "#545A30"
PAW, CLAW, NOSE, INK = "#9FA49B", "#807D70", "#5B5650", "#2F3534"
WAX = [(0, "#B9C2B4"), (0.4, "#D8DDD0"), (1, "#ECEFE2")]
EYE, FLAME = (0.9, 1.0, 0.95), (1.0, 0.97, 0.8)
Q, LONG = 0.0012, 1.17


class Side:
    """The sheet's side view as places, drawn a little longer than it is; q its measure for thicknesses."""
    q = Q

    def __call__(self, X, Y, x=0.0):
        return np.array([x * Q, 0.034 + (655 - X) * Q * LONG, (653 - Y) * Q])


class Head:
    """The same for the head, made larger about the nape."""
    q = Q * 1.36
    NX, NY = 858, 262

    def __call__(self, X, Y, x=0.0):
        return S(self.NX, self.NY) + np.array([x, self.NX - X, self.NY - Y]) * self.q


S, H = Side(), Head()
TRUNK = Limb(S, [(500, 322, 38, 0, 40), (540, 300, 66, 0, 60), (600, 297, 67, 0, 62), (660, 305, 84, 0, 68), (720, 306, 108, 0, 76), (775, 300, 114, 0, 76), (818, 296, 92, 0, 62)], ref=(0, 0, 1))
NECK = Limb(S, [(790, 292, 90, 0, 58), (828, 286, 70, 0, 52), (862, 282, 54, 0, 46)], ref=(0, 0, 1))
FORE = Limb(S, [(778, 318, 66, 50, 40), (775, 400, 50, 64, 38), (768, 470, 33, 74, 28), (773, 535, 26, 80, 24), (782, 590, 23, 83, 22), (786, 618, 21, 84, 21)])
HIND = Limb(S, [(548, 306, 70, 44, 44), (558, 385, 52, 60, 41), (560, 438, 37, 73, 32), (530, 488, 26, 80, 24), (505, 530, 22, 83, 21), (512, 588, 19, 84, 20), (518, 618, 19, 85, 20)])
SKULL = Limb(H, [(856, 268, 30, 0, 32), (884, 274, 40, 0, 41), (908, 286, 36, 0, 37), (926, 306, 25, 0, 26), (948, 319, 20, 0, 21), (962, 326, 16, 0, 18)], ref=(0, 0, 1))


def add_body(b):
    b.add("trunk", TRUNK.shape(28), COAT, "body"); b.add("neck", NECK.shape(24), COAT, "head")
    b.add("fore", FORE.shape(20), COAT, "leg{s}", mirror=True); b.add("hind", HIND.shape(20), COAT, "hind{s}", mirror=True)
    b.add("withers", ell(S(778, 222), (0.056, 0.075, 0.036)), COAT, "body")
    b.paint(lambda P: 0.75 * inside(P[:, 2] - 0.345 - 0.05 * np.sin(9 * P[:, 1] + 1), 0.03), SHADE, on=["trunk"])
    b.paint(lambda P: 0.6 * smoothstep(0.075, 0.05, np.abs(P[:, 0])) * (P[:, 2] < 0.3), SHADE, on=["fore", "hind"])
    b.paint(lambda P: 0.55 * smoothstep(0.42, 0.5, P[:, 2]), LIGHT, on=["trunk", "withers", "neck"])
    b.paint(lambda P: 0.8 * inside(P[:, 2] - 0.065, 0.02), PAW, on=["fore", "hind"])
    beast_paw(b, "fpaw", "leg{s}", PAW, CLAW, S(806, 653, 85) * (1, 1, 0), (0.037, 0.05, 0.026), claws=0.72)
    beast_paw(b, "hpaw", "hind{s}", PAW, CLAW, S(541, 653, 86) * (1, 1, 0), (0.036, 0.049, 0.025), claws=0.72)


def add_skull(b):
    b.add("skull", SKULL.shape(24), COAT, "head"); b.add("chin", ell(H(931, 336), (0.022, 0.033, 0.014), rot=(20, 0, 0)), COAT, "head")
    b.add("cheekbone", ell(H(908, 300, 24), (0.02, 0.026, 0.018)), COAT, "head", mirror=True)
    # the bare face: greyer than the fur, darker round the eyes
    b.paint(lambda P: 0.75 * inside(P[:, 1] - H(905, 0)[1], 0.012) * (P[:, 2] < H(0, 262)[2]), "#9DA09A", on=["skull", "chin", "cheekbone"])


# ==== the face ===============================================================================================================
EYE_AT, EYE_N = (30, 910, 283), unit(0.74, -0.66, 0.06)


def add_face(b, tree):
    V, F = ell(H(974, 319), (0.0215, 0.019, 0.0175), rot=(18, 0, 0), sub=3, deform=lambda V: V * np.stack([1 + 0.25 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))
    b.add("nose", outward((V, F)), None, "head", tint=tone(V, F, (NOSE, "#8C867D", "#34312D")), fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"nostril{s}", ell(H(984.5, 319, 6 * s), (0.0048, 0.0035, 0.0045), sub=2), INK, "head", fuse=False)
        L = [np.array(tree.find_nearest(Vector(H(X, Y, x * s)))[0]) for X, Y, x in ((976, 338, 2), (960, 343, 14), (938, 340, 22), (918, 326, 32), (906, 324, 36))]
        b.add(f"mouth{s}", outward(tube(spline(L, n=14), np.interp(np.linspace(0, 1, 14), [0, 0.6, 0.9, 1], [0.0034, 0.004, 0.0062, 0.0015]), seg=6, per=1)), "#454A49", "head", fuse=False)


def add_ears(b):
    """Long torn flaps hung from the temples, their faces turned half out and half ahead."""
    for s in (1, -1):
        root, x, n = H(877, 262, 40 * s), unit(0.6 * s, 0.8, 0), unit(0.8 * s, -0.6, 0.1)
        def at(u, v, s=s):
            w = np.interp(v, [0, 0.12, 0.35, 0.7, 1], [0.028, 0.038, 0.043, 0.045, 0.036]); q = (u - 0.5) * 2
            return root + x * (q * w + 0.008 * np.sin(4 * v + 1))[..., None] + np.array([0, 0, -1.0]) * (0.33 * v + 0.006 * np.cos(3 * q))[..., None] + n * (0.012 * np.sin(v * 5.0) - 0.013 * q * q + 0.03 * np.sin(np.clip(v * 2.2, 0, 1) * math.pi / 2) - 0.018 * v)[..., None]
        hem = lambda u: np.interp(u, [0, 0.08, 0.16, 0.26, 0.34, 0.43, 0.5, 0.57, 0.64, 0.76, 0.88, 1], [0.6, 0.78, 0.67, 0.86, 0.75, 0.84, 1.0, 0.88, 0.74, 0.88, 0.68, 0.76])
        lo.cloth(b, f"ear{s}", at, hem, [(0.36, 0.6, 0.075, 0.05), (0.68, 0.55, 0.06, 0.042)], EAR, nu=45, nv=22, thick=0.012, bone="ear" + "RL"[s < 0])


def add_candle(b):
    """Wax run down on to the brow, and over it a flame that is white at its heart."""
    c = H(901, 247); d = unit(0, -0.06, 1); R = 0.0195
    V, F = lathe(c, d, [(0, -0.02), (R * 1.75, -0.012), (R * 1.35, 0.004), (R, 0.018), (R * 0.97, 0.056), (R * 1.04, 0.062), (R * 0.7, 0.064), (R * 0.45, 0.058), (0, 0.057)], seg=18)
    b.add("wax", (V, F), None, "head", tint=ramp((V[:, 2] - c[2]) / 0.06, WAX), fuse=False, surface="skin")
    for i, (a, l) in enumerate(((-60, 0.035), (20, 0.024), (-120, 0.044), (110, 0.03), (190, 0.036))):
        o = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); T = c + d * 0.059 + o * R * 0.86
        b.add(f"drip{i}", outward(tube([T, T + o * 0.004 - d * l * 0.5, T + o * 0.0045 - d * l], [0.0052, 0.005, 0.0062], seg=8, per=3)), "#DDE2D5", "head", fuse=False)
    b.add("wick", tube([c + d * 0.055, c + d * 0.076], [0.0025, 0.002], seg=6, per=1), INK, "flame", fuse=False)
    f = c + d * 0.07; L = [f + (0, 0, 0), f + (0.001, 0, 0.022), f + (0.003, 0, 0.05), f + (0.0, 0, 0.074), f + (0.005, 0, 0.1)]
    V, F = tube(L, [0.009, 0.0205, 0.0165, 0.0075, 0.0008], seg=14, per=5)
    b.add("fire", outward((V, F)), None, "flame", tint=ramp((V[:, 2] - f[2]) / 0.1, [(-0.1, "#F6E9B0"), (0.18, "#FFFBE0"), (0.6, "#FFFDF0"), (1, "#F7EDB4")]), fuse=False, glow=FLAME, surface="skin")


# ==== the cairn ==============================================================================================================
def add_cairn(b, skin):
    trees = []
    for i, (X, Y, rx, ry, w, sd, rot) in enumerate(((672, 196, 62, 31, 60, 5, 9), (668, 151, 44, 25, 45, 11, -7), (664, 113, 26, 22, 29, 17, 4))):
        q = math.radians(rot); A = np.array([[1, 0, 0], [0, math.cos(q), -math.sin(q)], [0, math.sin(q), math.cos(q)]])
        P = lump(S(X, Y), (w * Q * 1.12, rx * Q * 1.2, ry * Q * 1.06), 30, sd, axes=A, rough=0.05); shp = hull(P, merge=11)
        stone_cut(b, f"stone{i}", shp, STONE, "body", seed=sd, vary=0.09); trees.append(BVHTree.FromPolygons(*[x if j else x.tolist() for j, x in enumerate(shp)]))
    def moss(name, tree, c, O, lift=0.006, fine=0.02, col=MOSS):
        """A growth of moss let down onto a stone or the back from above: O its outline in shares."""
        at = lambda u, v, l: np.array([(lambda h: (np.array(h[0]) if h[0] is not None else np.array([x, y, c[2] - 0.05])) + np.array([0, 0, 1.0]) * q * 0.6 + (np.array(h[1]) * q if h[0] is not None else 0))(tree.ray_cast(Vector((x, y, c[2] + 0.4)), Vector((0, 0, -1)))) for x, y, q in zip(np.ravel(u), np.ravel(v), np.ravel(l))])
        V, F = cutout(at, [(c[0] + a, c[1] + e) for a, e in O], lift, lift + 0.004, fine); n = np.sin(170 * V[:, 0] + 120 * V[:, 1]) * np.sin(150 * V[:, 1] - 90 * V[:, 0])
        b.add(name, (V, F), None, "body", tint=ramp(0.5 + 0.5 * n, [(0, MOSSD), (0.6, col), (1, "#878C50")]), fuse=False, surface="leaf")
    def ragged(r, n, sd, deep=0.35, k=1.0):
        rs = np.random.RandomState(sd); return [(r * math.cos(t) * g, r * k * math.sin(t) * g) for t, g in ((2 * math.pi * (i + rs.uniform(-0.2, 0.2)) / n, 1.0 if i % 2 else 1 - deep * rs.uniform(0.6, 1)) for i in range(n))]
    c = S(672, 0); moss("mossbed", skin, np.array([0, c[1], 0.52]), ragged(0.108, 30, 3, 0.3, 1.12), 0.007)
    for i, (x, y) in enumerate(((0.072, -0.085), (-0.07, -0.08), (0.078, 0.075), (-0.075, 0.08), (0.06, 0.125), (-0.055, -0.125))):
        moss(f"mossspot{i}", skin, np.array([x, c[1] + y, 0.52]), ragged(0.015 + 0.004 * (i % 3), 9, i, 0.35), 0.005, 0.014)
    moss("mossa", trees[0], S(690, 170) + (0.028, 0.03, 0), ragged(0.044, 15, 7, 0.25), 0.004)
    moss("mossb", trees[1], S(690, 130) + (0.012, 0, 0), ragged(0.03, 13, 8, 0.25), 0.004, 0.015); moss("mossc", trees[2], S(660, 98) + (0.006, 0.006, 0), ragged(0.022, 11, 9, 0.35), 0.004, 0.012)
    for i, (x, y, l) in enumerate(((0.075, -0.04, 0.032), (0.07, 0.05, 0.03), (-0.072, -0.05, 0.032), (-0.07, 0.04, 0.028), (0.02, 0.098, 0.036), (-0.03, 0.095, 0.03), (0.03, -0.092, 0.034), (-0.025, -0.095, 0.03))):
        h = skin.ray_cast(Vector((x, c[1] + y, 0.9)), Vector((0, 0, -1))); grass(b, f"grass{i}", np.array(h[0]), unit(x * 5, y * 4, 1), l, "body", i)


# ==== the fur ================================================================================================================
def add_fur(b, skin):
    f = Fur(b, skin); rs = np.random.RandomState(2972)
    def side(X, Y, s):
        p = S(X, Y); h = skin.ray_cast(Vector((0.4 * s, p[1], p[2])), Vector((-s, 0, 0))); return np.array(h[0]) if h[0] is not None else p
    count = [0]
    def fall(nm, p, d, L, w, stops, bone, flick):
        """One combed lock a fifth as thick as it is wide, that lies on the hide and lifts at its end alone."""
        P, N = [], None
        for i in range(6):
            t = i / 5; h = skin.find_nearest(Vector(p)); m = np.array(h[1]) if N is None else unit(*(np.array(h[1]) * 0.45 + N * 0.55)); N = m; d = unit(*(d - m * (d @ m)))
            P.append(np.array(h[0]) + m * (w * 0.05 * min(t * 4, 1) - 0.012 * (1 - t) ** 3 + flick * 1.25 * max(t - 0.45, 0) ** 1.6 / 0.38)); p = np.array(h[0]) + d * L / 5
        face = np.array(skin.find_nearest(Vector(P[2]))[1]); k = count[0]; count[0] += 1
        tress(b, f"{nm}{k}", P, [w * 0.36, w * 0.5, w * 0.48, w * 0.36, w * 0.18, 0], [w * 0.09, w * 0.1, w * 0.1, w * 0.085, w * 0.05, 0], bone, stops=stops, ridges=3, face=face, n=11, m=14, seed=1.7 * k, deep=0.1)
    def lay(nm, X, Y, dx, dy, L, w, bone, flick=0.02, stops=FUR):
        """Broad combed locks on both flanks: dx, dy the way they lie in the sheet's pixels."""
        for s in (1, -1):
            fall(nm, side(X + rs.uniform(-5, 5), Y + rs.uniform(-5, 5), s), np.array([0.1 * s, -dx * LONG, -dy]), L * rs.uniform(0.92, 1.12), w, stops, bone.format(s="R" if s > 0 else "L"), flick)
    # the coat in falls, the last laid first: haunch and thigh, the flank, the shoulder, then the mane down the neck
    for X, Y, dx, dy, L, w in ((530, 345, -0.45, 0.9, 0.17, 0.062), (575, 330, -0.35, 0.95, 0.17, 0.064)):
        lay("thigh", X, Y, dx, dy, L, w, "hind{s}")
    for X, Y, dx, dy, L, w in ((655, 315, -0.45, 0.9, 0.16, 0.064), (615, 262, -0.6, 0.8, 0.17, 0.066), (560, 258, -0.65, 0.75, 0.17, 0.066), (690, 275, -0.5, 0.85, 0.18, 0.07)):
        lay("flank", X, Y, dx, dy, L, w, "body")
    for X, Y, dx, dy, L, w in ((748, 345, -0.4, 0.9, 0.19, 0.068), (788, 350, -0.2, 0.97, 0.19, 0.066)):
        lay("elbow", X, Y, dx, dy, L, w, "leg{s}")
    for X, Y, L, w in ((826, 330, 0.14, 0.056), (738, 262, 0.17, 0.068), (780, 268, 0.17, 0.07), (820, 278, 0.16, 0.062), (730, 208, 0.15, 0.06), (766, 206, 0.17, 0.066), (802, 214, 0.17, 0.064), (836, 232, 0.15, 0.056)):
        lay("mane", X, Y, -0.5, 0.87, L, w, "head" if X > 815 else "body", flick=0.026)
    for i, (X, x) in enumerate(((845, 10), (845, -10), (815, 12), (815, -12), (785, 14), (785, -14), (560, 12), (560, -12), (530, 14), (530, -14))):       # the ridge of the back
        p = S(X, 0, x); h = skin.ray_cast(Vector((p[0], p[1], 0.9)), Vector((0, 0, -1))); f.tuft("ridge", np.array(h[0]), (x * 0.03, 1, 0), 0.1, 0.044, FUR, "body" if X < 815 else "head", flick=0.024, thick=0.16, stem=0.55)
    # the fringe of chest and belly, hanging
    for i, (X, x, L, w) in enumerate(((845, 0, 0.12, 0.05), (828, 20, 0.14, 0.05), (828, -20, 0.14, 0.05), (808, 0, 0.15, 0.052), (790, 24, 0.14, 0.05), (790, -24, 0.14, 0.05), (755, 14, 0.12, 0.05), (755, -14, 0.12, 0.05), (725, 26, 0.12, 0.05), (725, -26, 0.12, 0.05), (705, 0, 0.12, 0.048), (685, 22, 0.1, 0.046), (685, -22, 0.1, 0.046), (655, 10, 0.08, 0.042), (655, -14, 0.08, 0.042))):
        p = S(X, 0, x); h = skin.ray_cast(Vector((p[0], p[1], 0.05)), Vector((0, 0, 1))); q = np.array(h[0]); t = np.linspace(0, 1, 5)[:, None]; e = rs.uniform(-0.12, 0.12)
        P = q + (0, 0, 0.022) + t * np.array([x * Q * 0.3, L * (0.22 + e), -L]) + np.sin(t * 3) * (0, -0.008, 0)
        tress(b, f"fringe{i}", P, [w * 0.42, w * 0.48, w * 0.36, w * 0.2, 0], [w * 0.2, w * 0.22, w * 0.17, w * 0.1, 0], "body" if X < 815 else "head", stops=UNDER if X < 800 else FUR, ridges=2, face=(0.6 * (1 if x >= 0 else -1), -0.8, 0), n=9, m=10, seed=i, deep=0.14)


def add_hair(b, tree):
    """The hair that falls from the crown past the eyes, and the beard."""
    for i, (P, w) in enumerate((([(890, 240, 9), (912, 250, 17), (926, 276, 12), (929, 300, 13)], 13), ([(888, 240, -9), (912, 250, -16), (926, 274, -11), (930, 296, -12)], 13), ([(884, 240, 20), (894, 254, 42), (893, 290, 48), (897, 330, 47)], 15), ([(884, 240, -20), (894, 254, -42), (893, 290, -48), (897, 330, -47)], 15),
                               ([(872, 240, 24), (878, 262, 45), (878, 300, 50), (884, 350, 46)], 16), ([(872, 240, -24), (878, 262, -45), (878, 300, -50), (884, 350, -46)], 16), ([(880, 238, 2), (904, 241, 3), (924, 258, 1), (934, 280, 2)], 11))):
        L = [H(*p) for p in P]; r = w * H.q
        for j, q in enumerate(L):                                         # brought out on to the skin, its root sunk in it
            h = tree.find_nearest(Vector(q)); m = np.array(h[1]); d = (q - np.array(h[0])) @ m; L[j] = q + m * max((-0.004 if j == 0 else 0.006) - d, 0)
        tress(b, f"hair{i}", L, [r * 0.8, r, r * 0.8, 0], [r * 0.32, r * 0.36, r * 0.28, 0], "head", stops=[(0, "#B2B8AE"), (0.5, "#BEC4B9"), (1, "#CDD2C6")], ridges=2, face=(0.9 * np.sign(P[1][2]) if abs(P[1][2]) > 20 else 0.1, -0.5, 0.35), n=11, m=10, seed=i, deep=0.14)
    for i, (P, w) in enumerate((([(942, 334, 0), (944, 352, 0), (942, 376, 1)], 12), ([(930, 338, 11), (930, 354, 13), (925, 374, 12)], 10), ([(930, 338, -11), (930, 354, -13), (925, 374, -12)], 10), ([(950, 326, 12), (945, 340, 19), (936, 356, 20)], 8), ([(950, 326, -12), (945, 340, -19), (936, 356, -20)], 8))):
        L = [H(*p) for p in P]; r = w * H.q; tress(b, f"beard{i}", L, [r * 0.8, r * 0.8, 0], [r * 0.45, r * 0.4, 0], "head", stops=[(0, "#A6ADA7"), (1, "#CDD2CC")], ridges=2, face=(0, -1, 0), n=8, m=10, seed=i, deep=0.14)


def add_tail(b):
    """Hair from the rump to the ground, its last wisps curling."""
    for i, (P, W) in enumerate((([(512, 280, 2), (487, 345, 10), (478, 430, 22), (455, 505, 38), (430, 555, 52), (432, 615, 62)], (22, 30, 34, 26, 15, 0)), ([(508, 300, -8), (492, 380, -8), (486, 450, -4), (468, 520, 6), (455, 580, 14)], (18, 24, 25, 15, 0)),
                               ([(505, 300, 14), (484, 390, 26), (466, 470, 42), (428, 510, 60), (408, 530, 72)], (16, 22, 20, 10, 0)), ([(490, 400, 4), (474, 480, 20), (440, 545, 42), (420, 590, 60), (436, 640, 74)], (14, 20, 15, 8, 0)))):
        L = [S(*p) for p in P]; tress(b, f"tail{i}", L, [w * Q for w in W], [w * Q * 0.55 for w in W], "tail", stops=[(0, "#ABB1A8"), (0.4, "#B3B9AF"), (1, "#CACFC3")], ridges=4, face=(0.8, 0.4, 0.2), n=20, m=18, seed=i * 1.7, deep=0.2)


def barrowhound(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); skin = b.skin(0.008); add_skull(b); tree = b.skin(0.0075)
    add_face(b, tree); add_ears(b); add_candle(b); add_cairn(b, skin); add_fur(b, skin); add_hair(b, tree); add_tail(b)
    build_worn(b, ["mane", "ridge", "flank", "thigh", "elbow", "fringe"], voxel=0.0075, smooth=4, band=0.006, wband=0.05)
    ease(k.ob, {"tail": 0.7})
    head = k.ob.vertex_groups["head"]                                    # the ears swing a little of their own on the head's nod
    for v in k.ob.data.vertices:
        for g in list(v.groups):
            G = k.ob.vertex_groups[g.group]
            if G.name.startswith("ear"):
                w = g.weight; G.add([v.index], w * 0.4, "REPLACE"); head.add([v.index], w * 0.6, "REPLACE")
    look = lambda u, v: ramp(np.hypot(u, v), [(0, "#FFFFFF"), (0.7, "#F2FBF6"), (1, "#CFE6DC")])
    x, X, Y = EYE_AT; almond = [(-1.0, -0.12), (-0.55, 0.5), (0.05, 0.78), (0.65, 0.6), (1.0, 0.0), (0.6, -0.6), (0.0, -0.82), (-0.6, -0.66)]
    ex.eyes_of(b, tree, H(X, Y, x), EYE_N, (0.0235, 0.0165), almond, [(None, look, EYE)], "#4A504E", brow=(0.1, 0.45), line=0.3, rim=1.32, shut=INK)
    k.export(out)


if __name__ == "__main__":
    barrowhound(*args())
