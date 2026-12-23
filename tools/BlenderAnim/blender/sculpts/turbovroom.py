# Turbovroom (No. 2966 of our own, grown from Revavroom) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/turbovroom.py -- <the export's Turbovroom.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2966-Turbovroom.jpg) and the side view of its three-view sheet, in the
# sheet's own pixels: the engine has got up off its rocks and become a hunting beast of a car: a long low hound of dark
# iron, plates of purple lacquer and of rusted steel bolted on its neck, shoulders and hips, four exhaust pipes burnt
# purple at their ends out of its back, a racing spoiler of steel over its tail, a worn tyre behind each clawed foot, two
# yellow lamps for eyes over a jaw of fangs.
# Shared through sibling("turbovroom"): `prism` (an outline seen from the side made a flat-faced plate between two depths),
# `sector` (a stretch of a ring about the X axis: a mudguard), `disc` (a turned hub), `wheel` (a tyre with lugs).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, earclip, srgb, unit, spline, smoothstep, outward, sibling, args

ho = sibling("hoarsteed")
Bird, Limb, ramp, cutout, so, ex, tone, cut = ho.Bird, ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone, ho.cut
loft = sibling("gulpereel").loft
band = sibling("cobaltarch").band
lick = sibling("kirinine").lick

IRON, IRON2 = ("#27252B", "#3E3C44", "#17151A"), ("#302E35", "#4A4850", "#1E1C22")
PURPLE = ("#40294E", "#5E4470", "#281833")
RUST = ("#41372F", "#61554B", "#29211D")
STEEL = ("#46444C", "#6B6972", "#2C2A31")
WING = ("#50515A", "#74757F", "#35353D")
TOOTH = ("#CFC4A4", "#EEE6CC", "#8C8064")
INK, YELLOW, HOT = "#141217", "#FFD21E", "#FFF08A"
Q = 0.00135


def S(X, Y, x=0.0):
    """A place of the sheet's side view: (X, Y) its pixels, x how far out in pixels too."""
    return np.array([x * Q, (X - 727) * Q, (586 - Y) * Q])


S.q = Q
HEAD, BIG = np.array([532.0, 396.0]), 1.22                                       # the head is made larger about the nape


def H(X, Y, x=0.0):
    X, Y = HEAD + (np.array([X, Y], float) - HEAD) * BIG; return S(X, Y, x * BIG)


# --- shared ---------------------------------------------------------------------------------------------------------------
def prism(O, x0, x1, at=None, bevel=0.0, lean=0.0):
    """An outline of the side view (pixels, any simple polygon) made solid from x0 to x1 pixels out; bevel draws the outer
    face in by so many pixels, lean moves it up by so many."""
    at = at or S; O = [np.array(p, float) for p in O]; m = np.mean(O, 0); I = [p + (m - p) / max(np.linalg.norm(m - p), 1e-6) * bevel - (0, lean) for p in O]
    A, B = np.array([at(*p, x0) for p in O]), np.array([at(*p, x1) for p in I]); n = len(O); q = np.array(O)
    if (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0:
        A, B, q = A[::-1], B[::-1], q[::-1]
    T = earclip(q); F = [list(t) for t in T] + [[n + i for i in t[::-1]] for t in T] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    return outward((np.vstack([A, B]), F))


def sector(c, r0, r1, a0, a1, x0, x1, n=8, bevel=0.0):
    """A stretch of a ring about the X axis through c (pixels), from angle a0 to a1 in degrees (0 forward, 90 up)."""
    V, F = [], []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n); d = np.array([-math.cos(a), -math.sin(a)])
        for r, x in ((r0, x0), (r1, x0), (r1, x1 - bevel), (r1 - bevel, x1), (r0, x1)):
            V.append(S(*(np.array(c) + d * r), x))
    for i in range(n):
        F += [[i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j] for j in range(5)]
    return outward((np.array(V), F + [[4, 3, 2, 1, 0], [n * 5 + j for j in range(5)]]))


def disc(c, x0, rings, seg=24):
    """A hub turned about the X axis: c its middle and x0 its root in pixels; rings (radius, how far out) in pixels."""
    return lathe(S(*c, x0), (1, 0, 0), [(0, 0)] + [(r * Q, h * Q) for r, h in rings] + [(0, rings[-1][1] * Q)], seg=seg)


def wheel(b, name, c, r, x, w, bone):
    """A worn tyre about the X axis with two staggered rows of lugs, mirrored."""
    prof = [(0, -w * 0.7), (r * 0.62, -w * 0.7), (r * 0.7, -w), (r * 0.9, -w), (r, -w * 0.6), (r, w * 0.6), (r * 0.9, w), (r * 0.7, w), (r * 0.62, w * 0.7), (0, w * 0.7)]
    V, F = lathe(S(*c, x), (1, 0, 0), [(p * Q, h * Q) for p, h in prof], seg=30)
    b.add(name, (V, F), None, bone, tint=tone(V, F, ("#29282B", "#454348", "#161517")), fuse=False, mirror=True, surface="leather")
    for i in range(26):
        a = 2 * math.pi * (i + 0.5 * (i % 2)) / 26; s = 1 if i % 2 else -1; P = []
        for da, rr in ((-0.075, 0.95), (0.075, 0.95), (-0.06, 1.075), (0.06, 1.075)):
            for u in (0.04, 0.92):
                t = a + da + 0.09 * u; P.append(S(c[0] - math.cos(t) * r * rr, c[1] - math.sin(t) * r * rr, x + s * w * u))
        cut(b, f"{name}lug{i}", hull(P), ("#353437", "#56545A", "#1E1D20"), bone, seed=i, vary=0.05, mirror=True, surface="leather")


def rivets(b, name, P, bone, r=0.0034, mirror=True):
    V, F = [], []
    for p in P:
        v, f = ell(p, (r,) * 3, sub=1); F += [[i + len(V) for i in q] for q in f]; V += v.tolist()
    b.add(name, outward((np.array(V), F)), "#8E8B96", bone, fuse=False, mirror=mirror, surface="metal")


# --- the frame ------------------------------------------------------------------------------------------------------------
TRUNK = Limb(S, [(560, 366, 52, 0, 46), (600, 362, 72, 0, 62), (640, 360, 80, 0, 66), (680, 362, 72, 0, 60), (720, 362, 54, 0, 48), (755, 362, 48, 0, 42), (795, 362, 60, 0, 52), (832, 366, 62, 0, 54), (846, 366, 34, 0, 32)], ref=(0, 0, 1), n=2.6)


def add_frame(b):
    b.add("trunk", TRUNK.shape(28), IRON[0], "body")
    b.add("neck", loft([(S(X, Y), (1, 0, 0), unit(0, -0.45, 0.9), w * Q, h * Q) for X, Y, w, h in ((590, 362, 50, 56), (555, 368, 44, 48), (520, 380, 40, 40))], seg=22), IRON[0], "head")
    b.add("skull", loft([(H(X, Y), (1, 0, 0), unit(0, -0.18, 1), w * BIG * Q, h * BIG * Q) for X, Y, h, w in ((528, 378, 32, 38), (508, 377, 30, 42), (488, 382, 22, 40), (470, 388, 16, 31), (454, 393, 13, 23), (443, 397, 11, 19))], seg=26, n=2.9), "#3A3640", "head")
    b.add("jaw", loft([(H(X, Y), (1, 0, 0), unit(0, 0.15, 1), w * BIG * Q, h * BIG * Q) for X, Y, h, w in ((524, 416, 22, 40), (508, 438, 13, 41), (488, 451, 10, 38), (470, 458, 9, 32), (459, 459, 8, 27))], seg=24, n=2.9), "#3D3345", "head")
    b.add("throat", ell(H(512, 412), np.array((34, 16, 26)) * Q * BIG), "#2B1433", "head")
    b.paint(lambda P: smoothstep(H(503, 0)[1], H(508, 0)[1], P[:, 1]) * 0 + (P[:, 1] < H(478, 0)[1]) * smoothstep(0.0, 0.02, P[:, 2] - H(0, 392)[2]) * 0.35, "#7C6F6C", on=["skull"])
    for s in (1,):
        b.add("arm", loft([(S(X, Y, x), (1, 0, 0), unit(0, -1, 0.3), w * Q, h * Q) for X, Y, x, w, h in ((628, 380, 60, 22, 34), (634, 420, 74, 18, 24), (650, 458, 74, 15, 17))], seg=16), IRON[0], "body", mirror=True)
        b.add("fore", loft([(S(X, Y, x), (1, 0, 0), unit(0, -0.8, 0.6), w * Q, h * Q) for X, Y, x, w, h in ((652, 460, 74, 14, 16), (634, 492, 74, 15, 17), (608, 528, 74, 17, 18), (592, 560, 74, 21, 17))], seg=16), "#2B2A2D", "legR", mirror=True)
        b.k.parts[-1]["bone"] = "legL"
        b.add("thigh", loft([(S(X, Y, x), (1, 0, 0), unit(0, -1, 0.1), w * Q, h * Q) for X, Y, x, w, h in ((830, 368, 48, 24, 42), (832, 412, 62, 21, 32), (838, 450, 68, 16, 20))], seg=16), IRON[0], "body", mirror=True)
        b.add("hock", loft([(S(X, Y, x), (1, 0, 0), unit(0, -0.4, 0.9), w * Q, h * Q) for X, Y, x, w, h in ((838, 450, 68, 14, 16), (866, 460, 68, 14, 16), (888, 470, 68, 14, 18), (884, 510, 68, 15, 19), (866, 548, 68, 18, 18), (850, 562, 68, 21, 15))], seg=16), "#2B2A2D", "hindR", mirror=True)
        b.k.parts[-1]["bone"] = "hindL"


def weigh(P, W, bi):
    """The neck goes over to the head along its own length; each leg to its bone below its elbow or knee."""
    n, W = len(P), W.copy(); h = smoothstep(S(592, 0)[1], S(535, 0)[1], P[:, 1] + 0.35 * (P[:, 2] - 0.3)) * (np.abs(P[:, 0]) < 0.075); t = W[:, bi["body"]] + W[:, bi["head"]]; W[:, bi["head"]], W[:, bi["body"]] = t * h, t * (1 - h); return W


# --- what is bolted on it ----------------------------------------------------------------------------------------------------
def add_plates(b):
    def p(nm, O, x0, x1, tones, bone="body", at=None, bevel=3.0, mirror=True, seed=0, lean=0.0, surface="metal"):
        cut(b, nm, prism(O, x0, x1, at, bevel, lean), tones, bone, seed=seed, vary=0.05, mirror=mirror, surface=surface)
        if mirror and "{" in bone:
            b.k.parts[-2]["bone"], b.k.parts[-1]["bone"] = bone.format(s="R"), bone.format(s="L")
    def d(nm, shape, tones, bone="body"):
        V, F = shape; b.add(nm, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=True, surface="metal")
        if "{" in bone:
            b.k.parts[-2]["bone"], b.k.parts[-1]["bone"] = bone.format(s="R"), bone.format(s="L")
    def arch(nm, a, c, up, w, h, tones, bone, top=0.55, drop=0.7, flare=1.1, seed=0):
        """A saddle of plate over the neck or the back: from the middle a to the middle c, up its height's way."""
        P = []
        for q, g in ((np.array(a, float), 1.0), (np.array(c, float), flare)):
            for x, y in ((-1, -drop), (-1, 0.25), (-top, 1), (top, 1), (1, 0.25), (1, -drop)):
                P.append(S(*(q + np.array(up) * h * g * y), x * w * g))
        cut(b, nm, hull(P), tones, bone, seed=seed, vary=0.05, surface="metal"); return P
    U = np.array((-0.52, -0.85))
    # over the nape and the withers: purple lacquer, then rusted steel
    A = arch("nape", (516, 352), (546, 333), U, 54, 30, PURPLE, "head", seed=1); B = arch("withers", (548, 330), (594, 302), U, 70, 40, RUST, "body", seed=2, flare=1.06)
    for nm, L, bone in (("nape", A, "head"), ("withers", B, "body")):
        m = [L[2] * 0.12 + L[8] * 0.88, L[3] * 0.12 + L[9] * 0.88]; rivets(b, nm + "rv", [m[0] + (m[1] - m[0]) * t + np.array([0, -0.0, 0.002]) for t in (0.08, 0.36, 0.64, 0.92)], bone, mirror=False)
        rivets(b, nm + "rs", [L[4] * f + L[10] * (1 - f) + (L[5] - L[4]) * g + np.array([0.001, 0, 0]) for f, g in ((0.8, 0.25), (0.2, 0.25), (0.8, 0.8), (0.2, 0.8))], bone)
    # the engine block between the pipes, and the plates they rise from
    cut(b, "block", hull([S(X, Y, x) for X, Y, w in ((604, 300, 44), (606, 268, 30), (694, 276, 30), (712, 304, 42)) for x in (-w, w)]), IRON2, "body", seed=3, vary=0.06, surface="metal")
    cut(b, "vent", hull([S(X, Y, x) for X, Y, w in ((622, 272, 18), (626, 262, 15), (676, 266, 15), (684, 274, 18)) for x in (-w, w)]), IRON, "body", seed=4, vary=0.06, surface="metal")
    cut(b, "bed", hull([S(X, Y, x) for X, Y, x in ((606, 296, 34), (692, 298, 34), (604, 316, 68), (696, 318, 66), (606, 290, 44), (692, 293, 44), (604, 322, 60), (696, 324, 58))]), RUST, "body", seed=5, vary=0.05, mirror=True, surface="metal")
    # the barrel's iron plates, the ribs of the waist
    at = TRUNK.at(None); g = lambda nm, U0, v0, v1, lift, tones, skew=0.0, mirror=True: band(b, nm, lambda u, v, l: at(u, v, l), (U0[0], (U0[0] + U0[1]) / 2, U0[1]), (v0, v0 + skew, v0 + skew), (v1, v1 + skew, v1), lift * Q, 0.012, tones, "body", mirror=mirror, nu=9, nv=4)
    g("flank", (28, 98), 27, 47.5, 5, IRON2); g("flanklow", (102, 140), 36, 41, 5, RUST); g("flankback", (102, 142), 42, 48, 6, RUST); g("keel", (112, 180), 4, 32, 6, IRON2); g("keel2", (150, 180), 2, 22, 12, STEEL)
    for i, (v0, v1, l) in enumerate(((48.5, 54, 8), (54.8, 60, 6.5), (60.8, 66, 5))):
        g(f"rib{i}", (-78, 78), v0, v1, l, IRON2, mirror=False)
    rivets(b, "flankrv", [at([u], [v], [6 * Q])[0] for u, v in ((36, 45.6), (52, 45.8), (68, 46), (84, 46), (92, 40), (92, 34))], "body")
    for i, X in enumerate((716, 737)):
        V, F = outward(tube([S(X, 344, 40), S(X - 1, 352, 53), S(X, 372, 57), S(X + 2, 396, 55), S(X + 3, 414, 42)], np.full(5, 7.0 * Q), seg=10, per=4)); b.add(f"hose{i}", (V, F), None, "body", tint=tone(V, F, ("#6C6A73", "#97959F", "#444249")), fuse=False, mirror=True, surface="metal")
    # the shoulder: a great hub under a purple mudguard, a band of rusted steel before it
    d("hub", disc((627, 380), 58, [(36, 0), (36, 34), (31, 38), (28, 36)]), IRON2); d("hubring", disc((627, 380), 90, [(27, 0), (27, 8), (24, 11), (16, 11), (15, 6)]), RUST); d("hubcap", disc((627, 380), 90, [(14, 0), (14, 9), (11, 11)], 16), IRON2)
    cut(b, "slot", prism([(618, 393), (622, 396), (637, 368), (633, 365)], 100, 103), IRON, "body", mirror=True, surface="metal")
    cut(b, "guard", sector((627, 382), 38, 56, -38, 142, 44, 100, 11, 8), PURPLE, "body", seed=6, vary=0.04, mirror=True, surface="metal"); p("guardend", [(566, 402), (592, 402), (594, 424), (572, 424)], 60, 98, PURPLE)
    cut(b, "brace", sector((629, 384), 58, 70, -30, 112, 36, 74, 9, 5), RUST, "body", seed=7, vary=0.05, mirror=True, surface="metal")
    # the foreleg: rusted plates on dark iron, a steel elbow, the tyre behind the foot, three claws
    p("upperarm", [(596, 406), (632, 404), (642, 446), (622, 454), (604, 432)], 62, 98, RUST, seed=8); d("elbow", disc((654, 458), 54, [(20, 0), (20, 40), (17, 44), (12, 44), (11, 40)], 20), STEEL); d("elbowcap", disc((654, 458), 90, [(9, 0), (9, 8)], 14), IRON2)
    p("fairing", [(642, 478), (668, 446), (690, 462), (686, 486), (668, 508), (636, 510)], 56, 90, STEEL, "leg{s}", seed=9); p("cuff", [(606, 486), (622, 462), (654, 482), (640, 506)], 48, 101, RUST, "leg{s}", seed=10, bevel=5)
    wheel(b, "tyre", (612, 535), 47, 74, 19, "leg{s}"); d("rod", disc((606, 540), 60, [(13, 0), (13, 36), (10, 39), (7, 39)], 16), STEEL, "leg{s}")
    p("instep", [(568, 532), (594, 506), (622, 530), (614, 556), (588, 558)], 48, 100, RUST, "leg{s}", seed=11, bevel=5)
    b.k.parts[-1]["bone"] = "legL"
    # the hind leg
    d("hip", disc((834, 370), 40, [(40, 0), (40, 34), (35, 38), (30, 36)]), IRON2); d("hipring", disc((834, 370), 74, [(28, 0), (28, 7), (25, 10), (15, 10), (14, 5)]), RUST); d("hipcap", disc((834, 370), 74, [(13, 0), (13, 7)], 16), IRON2)
    cut(b, "hipband", sector((836, 372), 43, 54, 8, 100, 34, 72, 8, 5), RUST, "body", seed=12, vary=0.05, mirror=True, surface="metal")
    p("thighplate", [(786, 364), (812, 362), (832, 400), (830, 430), (816, 450), (796, 418)], 66, 92, PURPLE, seed=13, bevel=5); p("underplate", [(806, 452), (818, 452), (842, 474), (838, 488), (818, 476)], 56, 90, RUST, seed=14)
    d("knee", disc((838, 450), 50, [(19, 0), (19, 38), (16, 42), (11, 42), (10, 38)], 20), STEEL); p("link", [(848, 438), (880, 448), (894, 462), (884, 474), (848, 460)], 58, 86, RUST, "hind{s}", seed=15); p("heel", [(882, 442), (900, 440), (914, 462), (912, 490), (890, 494), (878, 476)], 48, 90, STEEL, "hind{s}", seed=16)
    d("heelcap", disc((888, 463), 84, [(12, 0), (12, 8), (9, 11)], 16), RUST, "hind{s}"); wheel(b, "tyreback", (877, 532), 46, 68, 19, "hind{s}"); p("instepback", [(836, 540), (858, 520), (884, 538), (878, 558), (854, 560)], 44, 93, RUST, "hind{s}", seed=17, bevel=5)
    d("rodback", disc((876, 545), 56, [(12, 0), (12, 34), (9, 37)], 16), STEEL, "hind{s}")
    rivets(b, "legrv", [S(X, Y, x) for X, Y, x in ((622, 420, 98), (630, 440, 98), (794, 376, 92), (820, 412, 92), (818, 428, 92))], "body", 0.004)
    # three claws a foot
    for tag, bone, X, Y, x, g in (("claw", "leg{s}", 576, 552, 74, 1.0), ("clawback", "hind{s}", 842, 556, 68, 0.88)):
        for i, dx in enumerate((-17, 0, 17)):
            c = np.array([X - (0 if i == 1 else -3), Y]); V, F = lick([S(c[0] + 8, c[1], x + dx), S(c[0] - 12 * g, c[1] - 7, x + dx * 1.15), S(c[0] - 28 * g, c[1] + 4, x + dx * 1.3), S(c[0] - 36 * g, 583, x + dx * 1.35)], np.array([10, 10.5, 8, 0.6]) * g * Q, (1, 0, 0), 0.75)
            d(f"{tag}{i}", (V, F), ("#625F66", "#96939A", "#3A383F"), bone)


def add_rear(b):
    # purple over the rump, two plates of it behind
    P = [S(X, Y, x) for X, Y, w in ((778, 318, 40), (786, 302, 26), (846, 296, 26), (868, 312, 34), (872, 330, 40), (790, 330, 48)) for x in (-w, w)]
    cut(b, "rump", hull(P), PURPLE, "body", seed=20, vary=0.04, surface="metal")
    cut(b, "stern", hull([S(X, Y, x) for X, Y, w in ((874, 324, 36), (888, 344, 32), (890, 362, 32), (868, 364, 40), (860, 324, 40)) for x in (-w, w)]), PURPLE, "body", seed=21, vary=0.04, surface="metal")
    cut(b, "sternlow", hull([S(X, Y, x) for X, Y, w in ((870, 368, 40), (890, 370, 32), (884, 400, 30), (862, 424, 28), (850, 400, 40)) for x in (-w, w)]), PURPLE, "body", seed=22, vary=0.04, surface="metal")
    # the spoiler: two struts, a raked blade across them, three swept feathers of steel at each end
    cut(b, "strut", prism([(836, 322), (858, 312), (872, 288), (872, 262), (892, 256), (890, 300), (896, 330), (890, 350), (880, 372), (858, 366)], 40, 47), WING, "body", seed=23, vary=0.05, mirror=True, surface="metal")
    cut(b, "blade", hull([S(X, Y, x) for X, Y in ((850, 270), (854, 279), (908, 250), (906, 240)) for x in (-115, 115)]), WING, "body", seed=24, vary=0.06, surface="metal")
    cut(b, "lip", hull([S(X, Y, x) for X, Y in ((902, 252), (900, 238), (914, 232), (914, 248)) for x in (-115, 115)]), STEEL, "body", seed=25, vary=0.05, surface="metal")
    for i, O in enumerate(([(862, 264), (886, 244), (972, 208), (946, 250), (868, 284)], [(860, 288), (880, 274), (964, 246), (936, 280), (864, 304)], [(858, 308), (876, 298), (944, 284), (920, 306), (860, 324)])):
        out = lambda X, Y, x=0.0: S(X, Y, x + (320 - Y) * 0.2 + (X - 858) * 0.12)
        cut(b, f"feather{i}", prism(O, 108, 118, out, 3), WING, "body", seed=26 + i, vary=0.06, mirror=True, surface="metal")
    # the pipes, burnt purple at their open ends
    for i, (A, Z, x0, x1) in enumerate((((628, 300), (690, 206), 52, 84), ((672, 302), (734, 212), 50, 80))):
        a, z = S(*A, x0), S(*Z, x1); e = unit(*(z - a)); L = np.linalg.norm(z - a); r = 14.5 * Q
        prof = [(0, 0), (r * 1.15, 0), (r * 1.1, L * 0.04), (r * 0.62, L * 0.07), (r * 0.62, L * 0.27), (r * 0.98, L * 0.29), (r * 1.06, L * 0.31), (r * 1.06, L * 0.35), (r, L * 0.37), (r, L * 0.62), (r, L * 0.8), (r, L * 0.99), (r * 0.94, L), (r * 0.76, L), (r * 0.72, L * 0.93), (0, L * 0.93)]
        V, F = lathe(a, e, prof, seg=18); t = (V - a) @ e / L; C = tone(V, F, ("#5F5C65", "#8E8B96", "#3C3A42")); m = smoothstep(0.6, 0.93, t)[:, None]; C = C * (1 - m) + tone(V, F, ("#5C3572", "#9468B0", "#3A1F4C")) * m
        w = (0.75 * smoothstep(0.42, 0.3, t))[:, None]; C = C * (1 - w) + tone(V, F, RUST) * w; bore = (np.linalg.norm((V - a) - ((V - a) @ e)[:, None] * e, axis=1) < r * 0.75) & (t > 0.9); C[bore] = srgb("#150C1A")
        k = V.copy(); far = t > 0.55; k[far] += e * ((V[far] - a) @ np.array([0, 0, 1.0]) * 0)[:, None]; b.add(f"pipe{i}", (k, F), None, "body", tint=C, fuse=False, mirror=True, surface="metal")


def add_head(b, tree):
    at = lambda X, Y, x: H(X, Y, x); p = lambda nm, O, x0, x1, tones, seed=0, bevel=2.0, mirror=True: cut(b, nm, prism(O, x0, x1, at, bevel), tones, "head", seed=seed, vary=0.05, mirror=mirror, surface="metal")
    FACE = ("#35313A", "#524D5A", "#211E26")
    cut(b, "crown", hull([H(X, Y, x) for X, Y, w in ((526, 344, 26), (500, 341, 26), (480, 354, 21), (524, 356, 38), (492, 360, 36)) for x in (-w, w)]), IRON2, "head", seed=30, vary=0.06, surface="metal")
    rivets(b, "crownrv", [H(X, Y, x) for X, Y, x in ((518, 341.5, 17), (502, 340.5, 17), (488, 348, 14))], "head", 0.0034)
    # the dark of the open mouth
    cut(b, "maw", hull([H(X, Y, x) for X, Y, w in ((452, 404, 14), (468, 402, 26), (506, 400, 34), (508, 442, 34), (474, 452, 25), (456, 452, 15)) for x in (-w, w)]), ("#231029", "#2F173A", "#14081A"), "head", seed=40, vary=0.03, surface="skin")
    # a heavy brow bent down to the nose, the bridge and the blunt nose
    cut(b, "brow", hull([H(X, Y, x) for X, Y, x in ((506, 352, 40), (506, 362, 50), (492, 365, 51), (492, 348, 32), (464, 373, 12), (463, 382, 15), (472, 378, 37), (478, 362, 13), (480, 368, 46))]), FACE, "head", seed=31, vary=0.05, mirror=True, surface="metal")
    cut(b, "bridge", hull([H(X, Y, x) for X, Y, w in ((480, 362, 14), (439, 380, 12), (440, 393, 21), (472, 390, 24)) for x in (-w, w)]), FACE, "head", seed=32, vary=0.05, surface="metal")
    b.add("nose", outward(ell(H(436.5, 386), np.array((14, 7, 8.5)) * Q * BIG, sub=2)), INK, "head", fuse=False, surface="skin")
    cut(b, "lip", hull([H(X, Y, x) for X, Y, x in ((440, 391, 2), (436, 398, 4), (438, 410, 5), (445, 391, 25), (441, 409, 24), (474, 392, 39), (478, 402, 41), (460, 409, 33))]), FACE, "head", seed=33, vary=0.05, mirror=True, surface="metal")
    # the cheek, the jaw's hinge and its iron, two prongs at the chin
    p("cheek", [(500, 384), (526, 370), (532, 408), (524, 436), (500, 456), (478, 464), (478, 450), (498, 436)], 38, 46, ("#46394B", "#6C5A73", "#2D2431"), 34); disc_ = lathe(H(513, 400, 42), (1, 0, 0), [(0, 0), (13 * Q * BIG, 0), (13 * Q * BIG, 7 * Q), (10 * Q * BIG, 9 * Q), (7 * Q * BIG, 9 * Q), (6 * Q * BIG, 6 * Q), (0, 6 * Q)], seg=18)
    b.add("hinge", disc_, None, "head", tint=tone(*disc_, STEEL), fuse=False, mirror=True, surface="metal")
    cut(b, "chin", hull([H(X, Y, x) for X, Y, x in ((455, 450, 10), (455, 450, 30), (452, 484, 26), (472, 455, 35), (474, 468, 29), (458, 470, 12))]), ("#4A3B56", "#705C86", "#2F2439"), "head", seed=35, vary=0.05, mirror=True, surface="metal")
    cut(b, "chinmid", hull([H(X, Y, x) for X, Y, w in ((454, 450, 16), (452, 468, 14), (470, 470, 20), (470, 454, 22)) for x in (-w, w)]), ("#4A3B56", "#705C86", "#2F2439"), "head", seed=36, vary=0.05, surface="metal")
    # the fangs
    def fang(nm, X, Y, x, L, r, up, lean=0.0):
        V, F = lick([H(X, Y - up * -2, x), H(X - 1 + lean * 0.5, Y - up * L * 0.55, x * 1.02), H(X + lean, Y - up * L, x * 0.98)], np.array([r, r * 0.8, r * 0.08]) * Q * BIG, (0, 1, 0), 0.95); b.add(nm, (V, F), None, "head", tint=tone(V, F, TOOTH), fuse=False, mirror=True, surface="shell")
    for i, (X, x, L, r) in enumerate(((444, 18, 19, 5.0), (442, 7, 9, 3.2), (458, 28, 10, 3.6), (470, 35, 12, 4.2), (483, 38, 11, 4.0))):
        fang(f"up{i}", X, 404 if i else 406, x, L, r, -1)
    for i, (X, Y, x, L, r) in enumerate(((453, 450, 25, 30, 5.4), (454, 450, 12, 10, 3.2), (467, 451, 32, 13, 4.0), (480, 448, 36, 13, 4.0), (491, 442, 38, 11, 3.6))):
        fang(f"low{i}", X, Y, x, L, r, 1, -3 if i == 0 else 0)


def add_eyes(b, tree):
    out = [(-1.0, -0.62), (-0.2, 0.12), (0.62, 0.86), (1.0, 0.72), (0.86, -0.1), (0.36, -0.72), (-0.4, -0.95)]
    look = lambda u, v: ramp(np.hypot(u * 0.7 - 0.1, v + 0.1), [(0, "#FFF6B0"), (0.5, "#FFE24A"), (1.0, "#F5B81A")])
    ex.eyes_of(b, tree, H(478, 379.5, 41), (0.62, -0.78, 0.08), (19.5 * Q, 13.5 * Q), out, [(None, look, (1.0, 0.72, 0.06))], INK, brow=(0.25, 0.65), shut="#D9A51E", rim=1.3, fine=0.009, line=0.3)


def turbovroom(src, dst):
    k = Kit(src, coat="metal"); b = Bird(k); V = 0.0062
    add_frame(b); tree = b.skin(V, 3); add_plates(b); add_rear(b); add_head(b, tree)
    k.weigh = weigh; b.build(voxel=V, smooth=3, band=0.006, wband=0.02); add_eyes(b, tree); k.export(dst)


if __name__ == "__main__":
    turbovroom(*args())
