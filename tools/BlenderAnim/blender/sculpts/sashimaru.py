# Sashimaru (No. 2976 of our own, grown from Veluza) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sashimaru.py -- <the export's Sashimaru.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2976-Sashimaru.jpg) and the side view of its three-view sheet, traced in
# that view's own pixels: Veluza healed and armed: a slate fish under a dark blue back, one broad pink stripe from gill to
# tail, a silver and blue samurai's helm over its brow with a slit magenta eye glaring out from under it, a ridge of steel
# blades with rose panes standing along its back, slashes of steel laid over its ribs, a blade for a chin and one for every
# fin, and a crescent for a tail.
# Like Veluza it is written straight and turned about the upright as it is added (Swimmer), so that both of the game's
# cameras see its flank and the row of blades.
# To be imported: Flat (pieces traced in the sheet's pixels on a plane told by a function, thinning outward), edge_of.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

ho = sibling("hoarsteed")
Limb, ramp, cutout, so, ex, tone = ho.Limb, ho.ramp, ho.cutout, ho.so, ho.ex, ho.tone
caster = sibling("cerberhound").caster
line = sibling("abyssaurus").line
sw = sibling("shoalwraith")
build_worn = sibling("scimitail").build_worn
ease = sibling("aurelias").ease

NAVY, NAVYLT, NAVYDK = "#24486A", "#356489", "#183149"
GREY, GREYDK, BACK = "#5C7280", "#43545F", "#2B4760"
PINK, PINKDK, ROSE = "#E568AE", "#A53C7A", "#D884C0"
STEEL, STEELLT, STEELDK, LILAC = "#8FA6B6", "#B6CBD6", "#5C7284", "#A78DB8"
INK = "#121A24"
Q = 0.00134
sw.YAW, sw.PV = math.radians(25), np.array([0, 0.03, 0.0])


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
        return np.array([x * Q, (X - 696) * Q, 0.306 + (400 - Y) * Q])


S = Side()
XY = lambda P: (P[:, 1] / Q + 696, 400 - (P[:, 2] - 0.306) / Q)
BODY = Limb(S, [(454, 466, 21, 0, 19), (480, 446, 44, 0, 37), (520, 424, 65, 0, 53), (570, 410, 79, 0, 65), (630, 399, 87, 0, 71), (700, 390, 81, 0, 67), (770, 382, 62, 0, 53), (835, 381, 38, 0, 33), (880, 381, 24, 0, 21)], ref=(0, 0, 1))
TAIL = Limb(S, [(850, 381, 32, 0, 28), (895, 382, 20, 0, 18), (935, 383, 13, 0, 12)], ref=(0, 0, 1))


def add_body(b):
    b.add("trunk", BODY.shape(28), GREY, "body"); b.add("stalk", TAIL.shape(20), GREY, "tail")
    b.add("jaw", tube([S(464, 478), S(498, 474), S(540, 468)], [0.022, 0.034, 0.04], seg=16), GREY, "body")
    f = lambda pts: (lambda X: np.interp(X, *zip(*pts)))
    top = f([(550, 380), (600, 372), (650, 361), (700, 355), (800, 363), (900, 378), (940, 382)]); mid = f([(550, 408), (600, 402), (650, 378), (720, 368), (800, 372), (900, 381), (940, 383.5)]); low = f([(550, 436), (590, 462), (606, 452), (640, 430), (690, 404), (750, 389), (850, 385), (940, 385.5)])
    def band(a, c):
        def m(P):
            X, Y = XY(P); return inside((a(X) - Y) * Q, 0.0018) * inside((Y - c(X)) * Q, 0.0018) * inside((556 - X) * Q, 0.0018)
        return m
    b.paint(lambda P: inside((XY(P)[1] - top(XY(P)[0]) + 14) * Q, 0.03), BACK)
    b.paint(lambda P: 0.7 * smoothstep(425, 480, XY(P)[1]), GREYDK)
    b.paint(band(top, low), PINKDK); b.paint(band(mid, low), PINK)
    # the war paint: from the eye down to the nostril, and behind it
    def warpaint(P):
        X, Y = XY(P); return inside((np.hypot((X - 494) / 25, (Y - 446) / 17) - 1), 0.14)
    b.paint(warpaint, PINKDK, on=["trunk", "jaw"])
    b.paint(lambda P: (lambda X, Y: inside((np.abs(Y - 458 + 0.62 * (X - 478)) - 4) * Q, 0.0018) * inside((X - 484) * Q, 0.002) * inside((452 - X) * Q, 0.002))(*XY(P)), PINK, on=["trunk", "jaw"])


# ==== flat pieces ============================================================================================================
def sheen(X, Y, f=0.055):
    """Steel: broad slanting bands of light, a blush of lilac between them."""
    w = np.sin(f * (X * 0.8 + Y * 1.1)) + 0.45 * np.sin(f * 2.3 * (X - 0.6 * Y) + 1); return ramp(w, [(-1.3, LILAC), (-0.55, STEEL), (0.25, STEEL), (0.8, STEELLT), (1.4, STEELLT)])


class Flat:
    """Pieces traced in the sheet's pixels on an upright plane that leans as x(X, Y) tells, thinner the further they are out."""

    def __init__(self, b, name, x, bone, mirror=False, base=(0, 0), thin=0.0035):
        self.b, self.name, self.x, self.bone, self.mirror, self.c, self.thin, self.n = b, name, x, bone, mirror, np.array(base, float), thin, 0

    def at(self, u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); P = np.stack([S(X, Y, self.x(X, Y)) for X, Y in zip(u.ravel(), v.ravel())]); d = np.hypot(u.ravel() - self.c[0], v.ravel() - self.c[1])
        P[:, 0] += l.ravel() * np.maximum(1 - self.thin * d, 0.35); return P

    def put(self, O, thick, colour, fine=26.0, **kw):
        V, F = cutout(self.at, O, thick / 2, thick, fine); X, Y = XY(V); C = colour(X, Y) if callable(colour) else None
        if C is None:
            C = np.tile(srgb(colour), (len(V), 1)); C = C * (1 + 0.16 * np.sin(0.05 * (X + 1.4 * Y)))[:, None]
        self.b.add(f"{self.name}{self.n}", (V, F), None, self.bone, tint=np.clip(C, 0, 1), fuse=False, mirror=self.mirror, surface="metal", **kw); self.n += 1


def edge_of(L, w, prof=(0.2, 1, 1, 0.1)):
    """A strip along a line, w wide on its right-hand side (left with w below nought), in the picture's pixels."""
    P = np.array(L, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); h = w * np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(prof)), prof)[:, None]
    return [tuple(p) for p in P - N * np.sign(w) * 1.2] + [tuple(p) for p in (P + N * h)[::-1]]


# each blade of the back: its leading edge from root to point, its trailing edge from the point back down, the line the rose pane begins at
BLADES = [([(462, 392), (474, 364), (490, 334)], [(494, 362), (486, 388)], None),
          ([(480, 398), (492, 356), (508, 322), (528, 290), (549, 262)], [(541, 288), (537, 304), (542, 318), (551, 315), (544, 330), (547, 348), (520, 360)], [(512, 356), (522, 320), (536, 294)]),
          ([(556, 344), (570, 322), (582, 292)], [(581, 316), (578, 340)], None),
          ([(583, 334), (592, 312), (594, 284), (602, 250), (616, 222), (635, 210)], [(626, 238), (620, 262), (621, 279), (630, 270), (631, 281), (622, 300), (614, 326)], [(598, 330), (606, 290), (613, 252), (625, 226)]),
          ([(613, 328), (629, 300), (635, 280), (628, 262), (640, 240), (665, 204), (700, 173), (750, 150)], [(726, 178), (701, 212), (687, 245), (685, 262), (675, 273), (684, 275), (686, 286), (670, 318)], [(636, 324), (648, 286), (658, 250), (682, 212), (716, 180)]),
          ([(664, 318), (680, 295), (687, 276), (684, 262), (702, 238), (735, 211), (787, 194)], [(756, 225), (741, 258), (738, 272), (726, 284), (736, 287), (724, 318)], [(688, 318), (702, 284), (716, 254), (748, 222)]),
          ([(718, 320), (735, 296), (736, 281), (750, 267), (770, 252), (793, 240)], [(773, 268), (763, 290), (752, 302), (749, 326)], [(734, 320), (746, 294), (764, 266)]),
          ([(750, 326), (766, 310), (776, 296), (791, 284), (815, 275)], [(797, 296), (792, 309), (796, 316), (788, 321), (787, 340)], [(766, 330), (780, 306), (797, 288)]),
          ([(787, 342), (808, 321), (826, 314), (853, 314)], [(837, 328), (831, 340), (816, 350)], [(804, 346), (820, 326), (838, 319)]),
          ([(814, 350), (836, 336), (874, 331)], [(861, 341), (853, 356), (840, 360)], [(832, 354), (846, 342), (862, 336)]),
          ([(850, 360), (873, 345), (897, 342)], [(885, 353), (884, 368), (870, 370)], None)]


def add_blades(b):
    for i, (F, R, I) in enumerate(BLADES):
        F, R = [tuple(q) for q in F], [tuple(q) for q in R]; c = ((F[0][0] + R[-1][0]) / 2, (F[0][1] + R[-1][1]) / 2)
        p = Flat(b, f"blade{i}_", lambda X, Y: 0.0, "body" if c[0] < 860 else "tail", base=c, thin=0.0036); w = 0.021 if i in (1, 3, 4, 5) else 0.017
        O = [tuple(q) for q in spline([(*q, 0) for q in F], n=4 * len(F))[:, :2]]; root = [(F[0][0] + 4, F[0][1] + 10), (R[-1][0] - 2, R[-1][1] + 10)]
        p.put(O + R + root[::-1], w, lambda X, Y: ramp((c[1] - Y) / 120, [(0, NAVY), (0.6, NAVYLT), (1.3, "#5B86A8")]))
        if I:
            p.put([tuple(q) for q in spline([(*q, 0) for q in I], n=9)[:, :2]] + [F[-1]] + R, w + 0.004, lambda X, Y: ramp((c[1] - Y) / 130, [(0, LILAC), (0.22, "#C877B2"), (0.6, ROSE), (1, "#DCA4D2")]))
        k = int(len(O) * 0.42); p.put(edge_of(O[k:], 7.5 if I else 5.5, (0.1, 1, 1.1, 0.2)), w + 0.0065, sheen, fine=14)


def add_fins(b):
    # the crescent tail
    p = Flat(b, "tailfin", lambda X, Y: 0.0, "tail", base=(925, 382), thin=0.0042)
    p.put([(895, 368), (925, 353), (938, 340), (934, 324), (946, 311), (966, 294), (992, 282), (1030, 281), (1005, 298), (985, 315), (978, 332), (962, 340), (957, 358), (969, 378), (958, 392), (955, 410), (970, 428), (972, 441), (985, 456), (1023, 472), (990, 475), (964, 463), (940, 441), (934, 425), (922, 408), (895, 396)], 0.019, lambda X, Y: ramp(np.abs(Y - 382) / 100, [(0, NAVY), (0.6, NAVYLT), (1, NAVY)]))
    p.put([(1029, 281.5), (1005, 298), (985, 315), (978, 332), (962, 340), (957, 358), (969, 378), (958, 392), (955, 410), (970, 428), (972, 441), (985, 456), (1022, 472), (986, 464), (961, 441), (946, 412), (944, 384), (948, 352), (960, 326), (982, 302)], 0.0235, sheen)
    # the great side fins, held out and back
    p = Flat(b, "sidefin", lambda X, Y: 50 + 0.62 * np.hypot(X - 612, Y - 455), "fin{s}", True, (612, 455), 0.0034)
    p.put([(596, 440), (625, 440), (650, 462), (672, 480), (690, 499), (702, 502), (698, 512), (714, 526), (744, 545), (722, 547), (736, 562), (772, 588), (726, 577), (690, 556), (660, 531), (652, 526), (667, 554), (645, 531), (628, 500), (606, 470)], 0.02, lambda X, Y: ramp(np.hypot(X - 612, Y - 455) / 190, [(0, NAVY), (0.5, NAVYLT), (1, NAVYLT)]))
    p.put([(655, 487), (690, 505), (712, 527), (720, 546), (734, 561), (770, 587), (726, 576), (692, 556), (668, 534), (690, 540), (672, 512)], 0.0245, sheen); p.put([(668, 505), (694, 517), (709, 531), (714, 545), (694, 533)], 0.028, ROSE)
    p = Flat(b, "hipfin", lambda X, Y: 22 + 0.5 * np.hypot(X - 768, Y - 420), "body", True, (768, 420), 0.005)
    p.put([(750, 414), (778, 408), (797, 428), (813, 431), (816, 445), (832, 460), (864, 477), (826, 472), (795, 457), (768, 438)], 0.017, NAVY); p.put([(790, 436), (813, 434), (816, 446), (832, 461), (862, 476.5), (826, 470), (802, 456)], 0.0215, sheen)
    p = Flat(b, "breastfin", lambda X, Y: 18 + 0.3 * np.hypot(X - 578, Y - 480), "body", True, (578, 480), 0.005)
    p.put([(558, 474), (598, 474), (608, 511), (599, 509), (620, 561), (590, 541), (576, 514), (571, 523)], 0.017, NAVY); p.put([(598, 510), (619, 560), (592, 541), (582, 516)], 0.0215, sheen)
    p = Flat(b, "ventfin", lambda X, Y: 0.0, "body", base=(850, 404), thin=0.006); p.put([(822, 396), (864, 396), (876, 416), (893, 431), (862, 424)], 0.017, NAVYLT); p.put([(870, 410), (876, 417), (892, 430.5), (864, 423)], 0.021, sheen)


# ==== the helm ===============================================================================================================
def add_helm(b, tree):
    """A silver frame let down over the brow, dark blue panes in it, a swept horn and a cheek guard on each side."""
    at = BODY.at(tree, 0.06); cy, ch = (lambda X: np.interp(X, [454, 480, 520, 570], [466, 446, 424, 410])), (lambda X: np.interp(X, [454, 480, 520, 570], [21, 44, 65, 79]))
    n8 = len(BODY.C) - 1; vv = lambda X: np.interp(X, [454, 480, 520, 570], np.array([0, 1, 2, 3]) / n8 * 100)
    def uv(X, Y):
        """A pixel of the side view as degrees round the head and share along it."""
        s = np.clip((cy(X) - Y) / ch(X), -1, 1); q = math.degrees(math.acos(np.sign(s) * abs(s) ** 1.0)); return (q, float(vv(X)))
    def plate(nm, half, lift, sunk, colour, close=True, fine=9.0):
        """half: one side's outline in pixels; closed over the crown to its twin, or laid on each side alone."""
        R = [uv(*p) for p in half]
        if close:
            V, F = cutout(at, R + [(-u, v) for u, v in R[::-1]], lift, sunk, fine); X, Y = XY(V); b.add(nm, (V, F), None, "body", tint=colour(X, Y, V, F), fuse=False, surface="metal")
        else:
            V, F = cutout(at, R, lift, sunk, fine); X, Y = XY(V); b.add(nm, (V, F), None, "body", tint=colour(X, Y, V, F), fuse=False, mirror=True, surface="metal")
    steel = lambda X, Y, V, F: ex.lit(V, F, (STEELDK, STEEL, STEELLT)); blue = lambda X, Y, V, F: ex.lit(V, F, (NAVYDK, NAVY, NAVYLT))
    plate("helm", [(456, 446), (462, 452), (474, 436), (494, 427), (512, 428), (524, 412), (536, 384), (548, 350)], 0.0085, 0.014, steel)
    plate("pane", [(459, 438), (464, 424), (475, 407), (487, 402), (490, 411), (484, 422), (472, 433)], 0.0118, 0.01, blue, False, 6.0)
    plate("paneb", [(490, 402), (500, 380), (515, 366), (536, 354), (537, 372), (526, 394), (508, 408), (496, 410)], 0.0118, 0.01, blue, False, 7.0)
    for s in (1, -1):                                                         # the brow: a heavy steel edge that slants down to the snout
        P = [np.array(at([s * uv(X, Y)[0]], [uv(X, Y)[1]], [0.009])[0]) for X, Y in ((455, 451), (464, 449), (476, 435), (492, 428), (510, 428), (524, 414))]
        V, F = tube(P, [0.004, 0.0085, 0.0095, 0.009, 0.008, 0.003], seg=9, per=5); b.add(f"brow{s}", outward((V, F)), None, "body", tint=ex.lit(V, F, (STEELDK, STEEL, STEELLT)), fuse=False, surface="metal")
    x0 = lambda X: np.interp(X, [480, 520, 570], [37, 53, 65])
    p = Flat(b, "hornplate", lambda X, Y: x0(500) * 0.9 + 0.32 * np.hypot(X - 512, Y - 412), "body", True, (512, 412), 0.004)
    p.put([(494, 418), (506, 398), (518, 376), (546, 350), (582, 318), (572, 344), (558, 372), (546, 384), (530, 408), (514, 424)], 0.02, NAVY); p.put([(494, 418), (506, 398), (518, 376), (546, 350), (581.5, 318.5), (556, 352), (532, 378), (518, 402), (506, 420)], 0.0245, sheen)
    p = Flat(b, "cheekguard", lambda X, Y: 45 + 0.5 * np.clip(X - 505, 0, 99), "body", True, (520, 430), 0.004)
    p.put([(504, 426), (518, 408), (536, 397), (565, 392), (554, 408), (550, 428), (562, 436), (554, 464), (536, 480), (516, 489), (533, 463), (534, 442), (520, 430)], 0.018, NAVY)
    p.put([(530, 401), (565, 392), (554, 408), (549, 420), (540, 408), (524, 414)], 0.0225, sheen); p.put([(561, 437), (554, 464), (536, 480), (517, 488.5), (537, 464), (546, 440)], 0.0225, sheen)


def add_marks(b, tree):
    ray = lambda X, Y: (S(X, Y, 180), np.array([-1.0, 0, 0])); side = caster(tree, ray)
    for i, (dx, dy, g) in enumerate(((0, 0, 1.0), (33, -4, 1.0), (66, -4, 0.98), (99, -1, 0.92), (129, 5, 0.72))):                 # slashes of steel over the ribs
        O = [(590, 334), (608, 330), (624, 334), (640, 347), (656, 360), (674, 370), (652, 366), (634, 357), (620, 345), (606, 339)]; O = [(590 + dx + (X - 590) * g, 334 + dy + (Y - 334) * g) for X, Y in O]
        V, F = cutout(side, O, 0.0085, 0.014, 11); X, Y = XY(V); b.add(f"rib{i}", (V, F), None, "body", tint=sheen(X, Y), fuse=False, mirror=True, surface="metal")
    for s in (1, -1):
        cast = lambda X, Y: np.array(tree.ray_cast(Vector(S(X, Y, 180 * s)), Vector((-s, 0, 0)))[0])
        for i, L in enumerate(([(560, 376), (576, 392), (580, 425), (572, 458), (562, 474)], [(572, 372), (592, 392), (597, 428), (590, 460), (580, 474)], [(584, 374), (606, 396), (612, 428), (604, 456), (598, 468)])):
            line(b, tree, f"gill{s}{i}", [cast(*p) for p in L], 0.0029, "#26323D", "body", n=16)
        line(b, tree, f"mouth{s}", [S(449, 478, 3 * s)] + [cast(*p) for p in ((456, 481), (466, 487), (482, 480), (494, 473))], 0.0036, INK, "body", n=14)
        line(b, tree, f"mouthb{s}", [cast(*p) for p in ((494, 473), (508, 467), (520, 460), (524, 448))], 0.0036, INK, "body", n=12)
        c = cast(500, 471); V, F = tube([c + (0.004 * s, 0, 0.004), c + (0.0055 * s, 0.001, -0.009), c + (0.004 * s, 0.002, -0.024)], [0.0065, 0.0055, 0.0006], seg=7, per=2); b.add(f"fang{s}", outward((V, F)), STEELLT, "body", fuse=False, surface="shell")
        b.add(f"nostril{s}", ell(cast(456, 470), (0.003, 0.0045, 0.0028), sub=2), INK, "body", fuse=False)
    p = Flat(b, "chinblade", lambda X, Y: 0.0, "body", base=(470, 488), thin=0.008); p.put([(456, 484), (490, 486), (474, 500), (450, 513), (417, 522), (438, 506)], 0.03, sheen, 14)


def sashimaru(src, out):
    k = Kit(src, coat="scales"); b = Swimmer(k)
    add_body(b); tree = b.skin(0.0062)
    add_helm(b, tree); add_marks(b, tree); add_blades(b); add_fins(b)
    build_worn(b, ["blade", "gill", "rib"], stiff=["blade"], voxel=0.0062, smooth=4, band=0.005, wband=0.05)
    ease(k.ob, {"tail": 0.75})
    n = unit(0.86, -0.5, 0.06); h = tree.ray_cast(Vector(S(486, 445, 30) + n * 0.3), Vector(-n)); p = np.array(h[0])
    almond = [(-1.0, -0.42), (-0.5, 0.04), (0.1, 0.42), (0.7, 0.7), (1.0, 0.5), (0.8, -0.2), (0.3, -0.72), (-0.35, -0.8)]
    disc = lambda r, c=(0, 0), e=1.3: [(c[0] + r * math.cos(t), c[1] + r * e * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    look = lambda u, v: ramp(np.hypot(u, v * 0.9), [(0, "#FF8CF0"), (0.45, "#E83CD0"), (1, "#A81E9C")])
    def head_eyes():
        ex.eyes_of(b, tree, p, n, (0.0255, 0.0195), almond, [(None, look, (0.75, 0.15, 0.6)), ([(-0.02, 0.62), (0.1, 0.1), (0.06, -0.5), (-0.06, -0.72), (-0.17, -0.2), (-0.13, 0.35)], INK, None), (disc(0.14, (-0.34, 0.16)), "#FFFFFF", None)], INK, brow=(-0.02, 0.5), line=0.3, rim=1.26, head="body", shut="#E9A6DC")
    head_eyes(); k.export(out)


if __name__ == "__main__":
    sashimaru(*args())
