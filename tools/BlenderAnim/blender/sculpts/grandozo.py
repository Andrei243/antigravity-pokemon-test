# Grandozo (No. 2977 of our own, grown from Dondozo) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/grandozo.py -- <the export's Grandozo.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2977-Grandozo.jpg) and the side view of its three-view sheet, traced in
# that view's own pixels: Dondozo uncurled and grown old and huge: a mountain of a catfish, blue above and navy down its
# flanks over a rose belly, a pale crust of barnacled skin along its whole back, a gaping mouth in two great deep pink lips,
# a small mild eye, fins of navy rays in magenta webs, and its whiskers, long as itself, trailing under it in twists of blue
# and pink.
# It is written straight and turned a little about the upright as it is added, as Shoalwraith is.
# To be imported: twisted (a whisker or feeler wound with two colours).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, frames, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, cutout, so, ex, tone = ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone
caster = sibling("cerberhound").caster
line = sibling("abyssaurus").line
pr = sibling("prismaria"); web = pr.web; pr.RIB = "#1C2442"
sw = sibling("shoalwraith")
build_worn = sibling("scimitail").build_worn
ease = sibling("aurelias").ease

BLUE, BLUELT, NAVY, NAVYDK = "#3F6690", "#5581AB", "#343F6C", "#262C4C"
BELLY, BELLYDK = "#D3A5B0", "#B27F90"
CRUST, CRUSTLT, CRUSTDK = "#C3B2AF", "#D3C5C1", "#A48F92"
LIP, LIPLT, LIPDK, MAW, TONGUE = "#9E3A60", "#B8557C", "#732545", "#3E1C2A", "#A85A6C"
MAGENTA = "#A2406A"
INK = "#151A2A"
FIN = [(0, NAVYDK), (0.42, NAVY), (0.6, "#7A3A66"), (0.72, MAGENTA), (1, "#AE4872")]
Q = 0.00158
sw.YAW, sw.PV = math.radians(16), np.array([0, 0.03, 0.0])


class Swimmer(sw.Swimmer):
    """The turned fish, whose mirrored pairs may hang on a pair of bones."""

    def add(self, name, shape, colour, bone, tint=None, mirror=False, **kw):
        if not mirror:
            return super().add(name, shape, colour, bone, tint=tint, **kw)
        V, F = shape; super().add(name + "R", (V, F), colour, bone.format(s="R"), tint=tint, **kw)
        super().add(name + "L", (np.asarray(V) * np.array([-1, 1, 1]), [f[::-1] for f in F]), colour, bone.format(s="L"), tint=tint, **kw)


class Side:
    q = Q

    def __call__(self, X, Y, x=0.0):
        return np.array([x * Q, (X - 692) * Q, 0.415 + (348 - Y) * Q])


S = Side()
XY = lambda P: (P[:, 1] / Q + 692, 348 - (P[:, 2] - 0.415) / Q)
f_ = lambda pts: (lambda X: np.interp(X, *zip(*pts)))
BODY = Limb(S, [(503, 343, 52, 0, 76), (524, 342, 66, 0, 90), (560, 345, 84, 0, 98), (620, 348, 100, 0, 101), (690, 350, 105, 0, 98), (755, 353, 91, 0, 82), (815, 360, 62, 0, 56), (850, 364, 46, 0, 40)], ref=(0, 0, 1))
STALK = Limb(S, [(825, 361, 56, 0, 50), (868, 365, 38, 0, 33), (905, 364, 30, 0, 23), (925, 364, 24, 0, 15)], ref=(0, 0, 1))
CRUSTLINE = f_([(505, 268), (530, 281), (560, 277), (600, 274), (640, 268), (680, 264), (740, 280), (790, 302), (830, 326), (880, 339), (912, 336), (930, 330)])
BELLYLINE = f_([(462, 380), (505, 393), (560, 402), (600, 404), (680, 403), (760, 401), (830, 392), (880, 386), (935, 388)])


def add_body(b):
    b.add("trunk", BODY.shape(32), BLUE, "body"); b.add("stalk", STALK.shape(24), BLUE, "tail")
    b.add("chin", ell(S(498, 384), (0.107, 0.048, 0.03)), BELLY, "body")
    b.add("finroot", ell(S(610, 394, 90), (0.03, 0.044, 0.04), rot=(-25, 0, 0)), BLUE, "fin{s}", mirror=True)
    b.add("gape", ell(S(474, 352), (0.107, 0.062, 0.0315), rot=(-4, 0, 0)), MAW, "body", carve=True)
    b.paint(lambda P: 0.9 * smoothstep(312, 392, XY(P)[1] + 9 * np.sin(XY(P)[0] / 37)), NAVY, on=["trunk", "stalk", "finroot"])
    b.paint(lambda P: (lambda X, Y: 0.6 * inside(np.abs((Y - 312 - 0.16 * (X - 660)) / 20) - 1, 0.5) * smoothstep(560, 610, X) * smoothstep(880, 800, X))(*XY(P)), BLUELT, on=["trunk", "stalk"])
    def belly(P):
        X, Y = XY(P); e = BELLYLINE(X) + 4.5 * np.sin(X / 6.3) * np.sin(X / 17 + 1) + 3 * np.sin(X / 3.1); return inside((e - Y) * Q, 0.0022)
    b.paint(belly, BELLY, on=["trunk", "stalk", "chin"]); b.paint(lambda P: 0.55 * smoothstep(425, 462, XY(P)[1]), BELLYDK, on=["trunk", "stalk"])
    def crust(P):
        X, Y = XY(P); e = CRUSTLINE(X) + 4 * np.sin(X / 9.0) + 3 * np.sin(X / 4.1 + np.sign(P[:, 0])); return inside((Y - e) * Q, 0.0022) * inside((512 - X) * Q, 0.004)
    b.paint(crust, CRUST, on=["trunk", "stalk"])


# ==== the mouth ==============================================================================================================
def add_mouth(b):
    up = [S(524, 383, 84), S(505, 364, 83), S(480, 338, 72), S(462, 323, 42), S(456, 319, 0), S(462, 323, -42), S(480, 338, -72), S(505, 364, -83), S(524, 383, -84)]
    lo = [S(524, 384, 84), S(504, 388, 78), S(479, 383, 60), S(463, 376, 32), S(458, 374, 0), S(463, 376, -32), S(479, 383, -60), S(504, 388, -78), S(524, 384, -84)]
    for nm, L, r in (("lipup", up, 0.0245), ("liplow", lo, 0.0225)):
        V, F = tube(L, r * np.array([0.42, 0.82, 0.98, 1, 1, 1, 0.98, 0.82, 0.42]), seg=16, per=6); b.add(nm, outward((V, F)), None, "body", tint=ex.lit(V, F, (LIPDK, LIP, LIPLT)), fuse=False, surface="skin")
    # rows of bristling teeth behind the lips, and the tongue
    for nm, L, dz in (("gumup", up, -0.018), ("gumlow", lo, 0.0165)):
        P = [p * (0.93, 1, 1) + (0, 0.017, dz) for p in L[1:-1]]; b.add(nm, outward(tube(P, [0.004, 0.0085, 0.0095, 0.0095, 0.0095, 0.0085, 0.004], seg=8, per=6)), "#C9AE98", "body", fuse=False, surface="shell")
    V, F = ell(S(494, 367), (0.075, 0.045, 0.0135), rot=(-10, 0, 0), sub=3); b.add("tongue", outward((V, F)), None, "body", tint=ex.lit(V, F, ("#6E3644", TONGUE, "#BC7584")), fuse=False, surface="skin")


# ==== the crust ==============================================================================================================
def add_crust(b, tree):
    rs = np.random.RandomState(2977); n = 0
    for X in np.arange(524, 912, 16.0):
        m = 4 if 560 < X < 800 else 2
        for j in range(m):
            q = (j + 0.5) / m * 2 - 1 + 0.22 * (-1) ** int(X / 16); c = BODY if X < 838 else STALK; w = np.interp(X, [512, 600, 690, 800, 910], [30, 66, 68, 44, 13]); x = (q * w * 0.92 + rs.uniform(-5, 5)) * Q; y = S(X + rs.uniform(-4, 4), 0)[1]
            h = tree.ray_cast(Vector((x, y, 0.9)), Vector((0, 0, -1)))
            if h[0] is None: continue
            p, m_ = np.array(h[0]), np.array(h[1]); X1, Y1 = XY(p[None])
            if Y1[0] > CRUSTLINE(X1[0]) - 3: continue
            r = rs.uniform(0.0085, 0.018) * (1.15 if abs(q) < 0.5 else 0.85)
            V, F = ell((0, 0, 0), (r, r * rs.uniform(0.8, 1.25), r * 0.5), sub=2); z = m_; a = unit(*np.cross(z, (0, 1.0, 0))); e = np.cross(z, a); V = p + V @ np.stack([a, e, z]); g = np.clip((V - p) @ z / (r * 0.5), -1, 1)
            b.add(f"barnacle{n}", outward((V, F)), None, "body", tint=ramp(g, [(-0.2, CRUSTDK), (0.2, CRUST), (1, CRUSTLT)]), fuse=False, surface="shell"); n += 1
    ray = lambda X, Y: (S(X, Y, 190), np.array([-1.0, 0, 0])); side = caster(tree, ray)
    for i, (X, Y, a, c) in enumerate(((574, 288, 8, 4), (606, 291, 5, 3), (643, 288, 8.5, 4.5), (682, 284, 7, 4), (664, 304, 4, 3), (714, 301, 5, 3), (735, 296, 7, 4), (770, 318, 5, 3), (541, 296, 5, 3), (690, 315, 3, 2.2))):
        b.add(f"spot{i}", cutout(side, so.oval(a, c, (X, Y), n=14), 0.004, 0.008, 9), CRUSTLT, "body", fuse=False, mirror=True)


# ==== the fins ===============================================================================================================
def add_fins(b):
    def fin(nm, rays, bone, stops=FIN, x=lambda X, Y: 0.0, mirror=False, cut=0.075, thick=0.013):
        web(b, nm, [spline([S(X, Y, x(X, Y)) for X, Y in r], n=10) for r in rays], bone, stops, cut=cut, n=3, nu=12, thick=thick, mirror=mirror)
    fin("dorsal", [[(640, 256), (668, 219), (710, 196)], [(656, 258), (688, 222), (725, 199)], [(672, 259), (704, 229), (738, 209)], [(688, 260), (716, 237), (747, 223)], [(704, 262), (727, 247), (752, 238)], [(720, 264), (737, 256), (753, 252)], [(734, 268), (743, 266), (750, 266)]], "body", x=lambda X, Y: 0.28 * max(258 - Y, 0))
    fin("adipose", [[(815, 312), (842, 300), (870, 299)], [(828, 322), (854, 312), (882, 308)], [(842, 334), (864, 326), (884, 320)], [(856, 344), (870, 338), (878, 331)]], "tail", x=lambda X, Y: 0.4 * max(X - 830, 0) * 0.5)
    fin("anal", [[(800, 414), (836, 430), (868, 437)], [(818, 412), (850, 422), (881, 428)], [(836, 408), (862, 412), (887, 413)], [(852, 402), (870, 403), (883, 401)]], "tail")
    fin("pelvic", [[(738, 434), (755, 462), (784, 482)], [(750, 434), (772, 456), (799, 470)], [(762, 434), (784, 446), (806, 453)], [(774, 432), (790, 436), (803, 436)]], "body", x=lambda X, Y: 34 + 0.5 * math.hypot(X - 756, Y - 434), mirror=True)
    fin("pectoral", [[(594, 404), (614, 448), (663, 492)], [(601, 402), (634, 446), (680, 489)], [(608, 399), (647, 436), (690, 470)], [(614, 396), (655, 424), (694, 445)], [(620, 393), (656, 409), (692, 421)], [(625, 389), (654, 395), (684, 400)], [(629, 384), (650, 383), (668, 384)]], "fin{s}", x=lambda X, Y: 92 + 0.62 * math.hypot(X - 612, Y - 396), mirror=True, thick=0.015)
    tail = [(0, NAVY), (0.35, NAVYDK), (1, "#2B3156")]
    fin("tailfin", [[(888, 338), (924, 312), (978, 282)], [(900, 344), (935, 324), (974, 306)], [(908, 351), (940, 339), (966, 332)], [(912, 360), (940, 357), (961, 356)], [(912, 369), (940, 375), (961, 380)], [(908, 378), (940, 393), (965, 406)], [(900, 385), (934, 411), (969, 429)], [(890, 392), (922, 422), (966, 446)]], "tail", stops=tail, cut=0.07, thick=0.016)


# ==== the whiskers ===========================================================================================================
def twisted(b, name, pts, r, bone, a=BLUE, c=MAGENTA, pale="#D9A9BC", turns=3.2, end=0.0014, seg=10, n=46, fade=0.72, mirror=False, seed=0.0):
    """A long feeler, round and tapering, two colours wound about it with a thin pale line where they meet; past fade the second alone."""
    L = spline(pts, n=n); t = np.linspace(0, 1, n); R = r * np.interp(t, [0, 0.1, 0.55, 0.85, 1], [1.15, 1.0, 0.88, 0.5, end / r]); T, A, B = frames(L); q = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V, F = ex.solid(L[:, None] + (np.cos(q)[None, :, None] * A[:, None] + np.sin(q)[None, :, None] * B[:, None]) * R[:, None, None])
    w = np.sin(q[None] + 2 * math.pi * turns * t[:, None] + seed) - 1.6 * smoothstep(fade - 0.14, fade + 0.05, t)[:, None]; C = ramp(w.ravel(), [(-0.35, c), (-0.12, c), (0.0, pale), (0.12, a), (0.5, a)]); C = np.vstack([C, C[:1], C[-1:]])
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface="skin")


def add_whiskers(b):
    for s in (1, -1):
        g = lambda L: [S(X, Y, x * s) for X, Y, x in L]
        twisted(b, f"longa{s}", g([(488, 330, 70), (507, 342, 94), (524, 392, 116), (552, 455, 124), (604, 508, 122), (664, 525, 116), (724, 508, 112), (782, 482, 112), (836, 488, 110), (896, 516, 104)] if s > 0 else [(488, 330, 70), (504, 342, 94), (515, 390, 114), (534, 450, 122), (580, 500, 120), (640, 518, 112), (704, 506, 104), (760, 482, 100), (812, 486, 96), (862, 506, 90)]), 0.0142, "body", seed=0.4 * s)
        twisted(b, f"longb{s}", g([(500, 352, 82), (510, 372, 96), (520, 430, 106), (546, 495, 106), (596, 540, 100), (658, 553, 92), (722, 534, 86), (784, 514, 84), (846, 530, 80), (908, 542, 72)] if s > 0 else [(500, 352, 82), (508, 372, 95), (514, 425, 102), (530, 480, 100), (568, 526, 92), (626, 542, 84), (690, 528, 76), (748, 508, 72), (800, 516, 66), (850, 528, 60)]), 0.0134, "body", seed=1.5 + s)
        twisted(b, f"china{s}", g([(482, 396, 20), (481, 420, 23), (485, 462, 26), (499, 497, 28), (528, 509, 34)]), 0.0088, "body", a="#6A83A8", c="#BE7690", turns=1.2, n=26, fade=0.8, seg=8)
        twisted(b, f"chinb{s}", g([(497, 400, 50), (503, 426, 56), (516, 466, 62), (540, 498, 66), (572, 506, 72)]), 0.0088, "body", a="#5577A0", c="#B4607F", turns=1.4, n=26, fade=0.7, seg=8, seed=1)
        twisted(b, f"nose{s}", g([(480, 312, 26), (470, 298, 30), (470, 278, 34), (486, 262, 38), (512, 258, 40)]), 0.0078, "body", a=NAVY, c="#A64C72", turns=0.6, n=22, fade=0.55, seg=8)


def add_face(b, tree):
    for s in (1, -1):
        cast = lambda X, Y: np.array(tree.ray_cast(Vector(S(X, Y, 190 * s)), Vector((-s, 0, 0)))[0])
        line(b, tree, f"fold{s}a", [cast(*p) for p in ((607, 292), (621, 322), (617, 356), (600, 384))], 0.0048, NAVYDK, "body", n=20); line(b, tree, f"fold{s}b", [cast(*p) for p in ((566, 316), (578, 342), (573, 370), (554, 390), (530, 395))], 0.0042, NAVYDK, "body", n=20)
        for i, L in enumerate(([(524, 396), (565, 410), (608, 422)], [(544, 408), (572, 421), (604, 434)])):
            line(b, tree, f"fold{s}c{i}", [cast(*p) for p in L], 0.0038, BELLYDK, "body", n=16)
        b.add(f"nostril{s}", ell(cast(490, 316) * (1, 1, 1), (0.0045, 0.006, 0.0042), sub=2), INK, "body", fuse=False)
    side = caster(tree, lambda X, Y: (S(X, Y, 190), np.array([-1.0, 0, 0]))); b.add("gillslit", cutout(side, [(597, 356), (597, 372), (584, 390), (558, 399), (572, 388), (586, 374)], 0.0025, 0.007, 10), BELLY, "body", fuse=False, mirror=True)


def grandozo(src, out):
    k = Kit(src, coat="skin"); b = Swimmer(k)
    add_body(b); tree = b.skin(0.0088)
    add_mouth(b); add_crust(b, tree); add_fins(b); add_whiskers(b); add_face(b, tree)
    build_worn(b, ["barnacle", "spot", "fold"], voxel=0.0088, smooth=4, band=0.006, wband=0.06)
    ease(k.ob, {"tail": 0.7})
    n = unit(0.83, -0.53, 0.18); h = tree.ray_cast(Vector(S(519, 312, 60) + n * 0.3), Vector(-n)); p = np.array(h[0])
    disc = lambda r, c=(0, 0), e=1.0: [(c[0] + r * math.cos(t), c[1] + r * e * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
    ex.eyes_of(b, tree, p, n, (0.0185, 0.0175), so.clip(disc(1.0), 0.8, -0.1), [(None, "#DADDE2", None), (disc(0.55, (-0.08, -0.04)), INK, None), (disc(0.17, (-0.26, 0.2)), "#FFFFFF", None)], NAVYDK, brow=(0.1, 0.45), line=0.37, rim=1.3, head="body", shut="#121830",
               lashes=([(-1.15, 1.0), (-0.5, 1.32), (0.2, 1.34), (0.95, 1.02), (1.5, 0.45)], 0.0055))
    k.export(out)


if __name__ == "__main__":
    grandozo(*args())
