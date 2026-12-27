# Cobaltarch (No. 2638 of our own, grown from Cobalion) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/cobaltarch.py -- <the export's Cobaltarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2638-Cobaltarch.jpg) and the side view of its three-view sheet, whose
# own pixels most places here are written in: Cobalion grown into a lion in plate. Its horn has become one great blade of
# steel that rises from the brow and sweeps back over it; a cape of blue fur falls from its head to its breast and
# shoulders; pauldrons of blue, gold and iron, a plated chest, hips and shins, and a tail that ends in a scythe.
# The frame of the three Swords is here: terrakhan.py and virizenith.py take it through sibling("cobaltarch"): Sheet (the
# sheet's pixels as places), Limb (a lofted part with places round and along it, brought down to the fused skin),
# metal, rim, sheetblade (a blade thick within and sharp at its outline).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, boxy, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
states = sibling("raitenko").states
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
loft = sibling("gulpereel").loft
lick = sibling("kirinine").lick
tone = sibling("guillotyne").tone
Fur = sibling("dambarel").Fur
panel = sibling("excavarch").panel
so = sibling("somnarna")


# ==== the frame of the three Swords ==================================================================================
class Sheet:
    """The side view of a species' sheet as places: (X, Y) in its pixels and x, how far out, in pixels too."""

    def __init__(self, x0, y0, q, sign=1):
        self.x0, self.y0, self.q, self.sign = x0, y0, q, sign

    def __call__(self, X, Y, x=0.0):
        return np.array([x * self.q, (self.x0 - X) * self.q * self.sign, (self.y0 - Y) * self.q])


class Limb:
    """A lofted part given by sections (X, Y, half depth, x, half width) in the sheet's pixels. at(tree) gives a surface for
    cutouts: u in degrees round it (0 the front of a leg or the top of a trunk, 90 its outer side), v from 0 to 100 along
    it, brought down to the fused skin from just outside."""

    def __init__(self, sh, rows, ref=(0, -1, 0), n=2.2):
        R = np.array(rows, float); self.C = np.array([sh(X, Y, x) for X, Y, _, x, _ in R]); self.h, self.w, self.n = R[:, 2] * sh.q, R[:, 4] * sh.q, n
        T = np.gradient(self.C, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        D = np.array(ref, float) - self.T * (self.T @ np.array(ref, float))[:, None]; self.D = D / np.linalg.norm(D, axis=1, keepdims=True)
        S = np.cross(self.T, self.D); self.S = S * np.sign(S[:, :1] + 1e-9)

    def shape(self, seg=26, per=4):
        return loft([(c, s, d, w, h) for c, s, d, w, h in zip(self.C, self.S, self.D, self.w, self.h)], seg=seg, per=per, n=self.n)

    def ring(self, a, t):
        """A place on the ideal limb (a in radians, t in 0..1) and the way out of it there."""
        k = t * (len(self.C) - 1); f = lambda M: np.array([np.interp(k, np.arange(len(M)), M[:, i]) for i in range(M.shape[1])])
        c, s, d = f(self.C), unit(*f(self.S)), unit(*f(self.D)); w, h = f(self.w[:, None])[0], f(self.h[:, None])[0]
        x, y = math.sin(a), math.cos(a); e = (abs(x) ** self.n + abs(y) ** self.n) ** (1 / self.n)
        r = s * w * x / e + d * h * y / e; return c, r

    def at(self, tree, reach=0.05, m=1):
        def f(u, v, l):
            P = []
            for a, t, q in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                c, r = self.ring(math.radians(a), min(max(t / 100, 0), 1)); L = np.linalg.norm(r); o = r / L
                hit = tree.ray_cast(Vector(c + o * (L + reach)), Vector(-o), reach + L * 0.6) if tree is not None else (None,)
                P.append(((np.array(hit[0]) if hit[0] is not None else c + r) + o * q) * (m, 1, 1))
            return np.array(P)
        return f


def metal(b, name, shape, tones, bone, mirror=False, surface="metal"):
    V, F = outward(shape); b.add(name, (V, F), None, bone, tint=tone(V, F, tones), fuse=False, mirror=mirror, surface=surface)


def band(b, name, at, U, lo, hi, lift, sunk, tones, bone, mirror=False, nu=11, nv=4, surface="metal"):
    """A plate on a surface between two curves given at the places U: an even net, some hundred points."""
    metal(b, name, panel(at, U[0], U[-1], lambda u: np.interp(u, U, lo), lambda u: np.interp(u, U, hi), lift, sunk, nu, nv), tones, bone, mirror, surface)


def rim(b, name, at, line, r, lift, tones, bone, mirror=False, closed=False, per=6, seg=7, taper=None, straight=False):
    """A round bead laid along a line of (u, v) on a surface: the trim of a plate."""
    if straight:
        L = [np.array(p, float) for p in line] + ([np.array(line[0], float)] if closed else []); P = np.array([a + (c - a) * t for a, c in zip(L, L[1:]) for t in (0.04, 0.5, 0.96)])
    else:
        P = spline([(*p, 0) for p in line], per=per, closed=closed)[:, :2]
    Q = at(P[:, 0], P[:, 1], np.full(len(P), lift))
    if closed:
        Q = np.vstack([Q, Q[:1]])
    R = np.full(len(Q), r) if taper is None else r * np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(taper)), taper)
    metal(b, name, tube(Q, R, seg=seg, per=1), tones, bone, mirror)


def distance(P, O):
    """How far each of P (N x 2) lies from the outline O."""
    O = np.array(O, float); A, B = O, np.roll(O, -1, axis=0); D = B - A; best = np.full(len(P), 1e9)
    for a, d in zip(A, D):
        t = np.clip(((P - a) @ d) / max(d @ d, 1e-9), 0, 1); best = np.minimum(best, np.linalg.norm(P - a - t[:, None] * d, axis=1))
    return best


def sheetblade(place, normal, outline, thick, edge, px):
    """A surface for cutouts through a blade's middle: place(X, Y) its middle plane, normal its side; lift 1 is its own
    face, thick within and thin at its outline (edge its half thickness there, over the first px pixels)."""
    N = np.array(normal, float)
    def at(u, v, l):
        u, v = np.ravel(np.asarray(u, float)), np.ravel(np.asarray(v, float)); h = edge + (thick - edge) * smoothstep(0, px, distance(np.stack([u, v], 1), outline))
        return np.array([place(a, c) for a, c in zip(u, v)]) + N * (np.ravel(np.broadcast_to(l, u.shape)) * h)[:, None]
    return at


def paws(b, tag, bone, colour, claw, at, r, toes=4, size=1.0):
    """A broad paw: round toes in an arc, each under a blunt pale claw that caps it."""
    at = np.array(at, float); rx, ry, rz = r
    b.add(tag, ell(at + (0, 0.008, rz * 0.98), (rx * 0.94, ry * 0.86, rz)), colour, bone, mirror=True)
    for i in range(toes):
        q = (i - (toes - 1) / 2) / (toes / 2); t = at + np.array([q * rx * 0.98, -ry * (0.76 - 0.34 * q * q), rz * 0.72]); w = rx * 1.12 / toes
        b.add(f"{tag}toe{i}", ell(t, (w * 1.1, ry * 0.4, rz * 0.74)), colour, bone, mirror=True)
        d = unit(q * 0.4, -1, 0); c = t + d * ry * 0.18 + (0, 0, rz * 0.1)
        metal(b, f"{tag}claw{i}", lick([c - d * 0.012, c + d * ry * 0.16 * size, c + d * ry * 0.38 * size - (0, 0, rz * 0.25), c + d * ry * 0.5 * size - (0, 0, rz * 0.72)], np.array([w * 1.02, w * 1.02, w * 0.72, 0.002]), (0.0, 0.2, 1), 0.8), claw, bone, True, "shell")


# ==== Cobaltarch =====================================================================================================
HIDE, HIDED = "#4F535D", "#363A43"
MANE, MANED, MANEL = "#395B9B", "#223A70", "#6186C8"
# the shiny goes by colour alone: the armour's steel lies on a blue line, the crest's silver on a neutral one, the pauldrons' rims on a brown one, what stays grey (face, claws) on a violet one
STEEL, IRON, BLUE, GOLD, CLAW = ("#7088A4", "#C6D6E4", "#3E5268"), ("#6A625C", "#9A918A", "#3E3833"), ("#35457F", "#5D70AE", "#202A52"), ("#AD9047", "#DCC47C", "#6E5526"), ("#707280", "#A9ACBA", "#41434E")
BLADE, INNER, FACE, VISOR, NOSE, INK = ("#8C959F", "#DEE4EA", "#575D66"), ("#666B73", "#949AA2", "#444850"), "#747F95", ("#747F95", "#ACB6CA", "#464D5F"), "#23262E", "#14161C"
Q = 1.147 / 507
S = Sheet(670, 621, Q)
HC, BIG = np.array([832.0, 272.0]), 1.3                       # the head is made larger about its nape
big = lambda P: [tuple(HC + (np.array(p, float)[:2] - HC) * BIG) for p in P]
hd = lambda X, Y, x=0.0: S(*big([(X, Y)])[0], x * BIG)

TRUNK = Limb(S, [(548, 402, 34, 0, 32), (574, 406, 60, 0, 58), (620, 412, 60, 0, 62), (670, 418, 66, 0, 68), (720, 418, 80, 0, 78), (770, 410, 88, 0, 80), (815, 402, 68, 0, 62), (838, 398, 35, 0, 36)], ref=(0, 0, 1))
FORE = Limb(S, [(752, 430, 56, 68, 44), (755, 470, 45, 79, 38), (756, 505, 38, 85, 34), (752, 545, 32, 88, 30), (751, 578, 30, 90, 29), (758, 596, 30, 90, 30)])
HIND = Limb(S, [(584, 446, 48, 48, 38), (574, 474, 47, 66, 40), (561, 505, 38, 75, 33), (535, 540, 27, 79, 28), (525, 574, 25, 80, 27), (533, 596, 28, 80, 29)])


def add_body(b):
    b.add("trunk", TRUNK.shape(), HIDE, "body")
    b.add("fore", FORE.shape(22), HIDE, "leg{s}", mirror=True); b.add("hind", HIND.shape(22), HIDE, "hind{s}", mirror=True)
    paws(b, "paw", "leg{s}", HIDED, CLAW, S(772, 621, 92), (0.081, 0.098, 0.05), size=1.15); paws(b, "hpaw", "hind{s}", HIDED, CLAW, S(546, 621, 82), (0.07, 0.088, 0.044), size=1.1)
    # the cape's mass: over the withers, round the head, down the breast
    for i, (X, Y, r, bn) in enumerate(((770, 335, (74, 88, 82), "body"), (718, 352, (52, 62, 58), "body"), (800, 290, (64, 62, 66), "head"), (836, 372, (58, 48, 92), "body"), (842, 318, (52, 46, 56), "head"))):
        b.add(f"cape{i}", ell(S(X, Y), np.array(r) * Q), MANE, bn)
    b.add("skull", ell(hd(850, 262), np.array((33, 36, 33)) * Q * BIG), FACE, "head")
    b.add("muzzle", ell(hd(884, 284), np.array((20, 28, 15)) * Q * BIG, rot=(20, 0, 0), deform=boxy(4)), FACE, "head")
    b.add("chin", ell(hd(880, 303), np.array((16, 24, 14)) * Q * BIG, rot=(14, 0, 0), deform=boxy(3.4)), FACE, "head")


def add_cape(b, tree):
    f = Fur(b, tree); C = S(775, 338); n = 0; rs = np.random.RandomState(2638)
    far = [(0.0, MANED), (0.4, MANE), (0.8, MANE), (1, MANEL)]; near = [(0.0, MANED), (0.35, "#3A5EA2"), (0.7, "#4C72B8"), (1, MANEL)]
    # rows from the hem up, so that each lies over the one below: (X, Y) along the cape's side line, the reach out, the way
    for r, (row, L, w) in enumerate((
            ([(684, 386, 46), (676, 368, 30), (669, 352, 10)], 0.12, 0.08), ([(712, 372, 74), (700, 340, 50), (692, 318, 16)], 0.15, 0.066), ([(738, 340, 80), (724, 308, 54), (716, 288, 18)], 0.15, 0.066),
            ([(766, 316, 80), (752, 280, 54), (744, 262, 18)], 0.15, 0.064), ([(790, 290, 70), (780, 254, 46), (772, 238, 16)], 0.14, 0.06), ([(815, 262, 58), (808, 240, 40), (802, 226, 14)], 0.11, 0.052))):
        for i, (X, Y, x) in enumerate(row):
            for s in (1, -1):
                p = S(X, Y, x * s); d = unit(0.35 * s * (x / 80), 1.0, -0.62 + 0.22 * i)
                f.tuft("cape", p, d, L * rs.uniform(0.9, 1.15), w, far, "head" if r > 3 else "body", flick=0.03 + 0.012 * i, thick=0.4, n=8)
    # the breast: long locks that fall to a point over the plate
    for r, (Y, X, wide, count, L, w) in enumerate(((436, 850, 26, 3, 0.15, 0.07), (412, 856, 44, 5, 0.165, 0.074), (386, 860, 58, 6, 0.17, 0.078), (360, 858, 64, 7, 0.17, 0.076), (336, 852, 66, 7, 0.16, 0.072), (316, 846, 66, 7, 0.14, 0.066))):
        for i in range(count):
            q = (i + 0.35 * (r % 2)) / (count - 1 + 0.35 * (r % 2)) * 2 - 1; p = S(X - 26 * abs(q) ** 2, Y + 4 * math.sin(3 * i), wide * q * 1.12)
            f.tuft("bib", p, (-0.35 * q, -0.05, -1), L * rs.uniform(0.92, 1.12), w, near, "head" if r > 3 else "body", flick=0.018, thick=0.42, n=8)
    # the ruff behind the cheeks
    for i, (X, Y, x, L) in enumerate(((820, 300, 60, 0.13), (808, 330, 70, 0.14), (790, 360, 78, 0.14), (828, 330, 62, 0.13), (812, 362, 72, 0.14), (800, 300, 68, 0.12))):
        for s in (1, -1):
            f.tuft("ruff", S(X, Y, x * s), (0.25 * s, 0.75, -0.9), L, 0.06, near, "head" if Y < 320 else "body", flick=0.03, thick=0.42, n=8)


# --- the plate ---------------------------------------------------------------------------------------------------------
def dome(X, Y, l):
    """The pauldron's own surface in the sheet's pixels: a deep dome over the shoulder, its rim close to the body."""
    X, Y, l = (np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(X, Y, l)); P = []
    for a, c, h in zip(X, Y, l):
        u, v = (a - 752) / 84, (c - 408) / 126; e = (abs(u) ** 2.3 + abs(v) ** 2.3); g = max(1 - min(e, 0.985), 0.015) ** (1 / 2.3)
        x = 40 + 106 * g; P.append(S(a, c, x) + unit(0.35 + g, -u * 1.1, -v * 0.6) * h)
    return np.array(P)


def add_pauldrons(b):
    lay = lambda nm, O, l, t, sunk=0.022, f=14.0: metal(b, nm, cutout(dome, O, l, sunk, f), t, "body", True)
    smooth = lambda L, n=5: [tuple(p) for p in spline([(*q, 0) for q in L], per=n)[:, :2]]
    top = smooth([(684, 408), (690, 360), (712, 318), (752, 292)], 5) + smooth([(752, 292), (794, 314), (818, 356), (827, 420)], 5)[1:]
    low = smooth([(827, 420), (802, 392), (776, 374), (750, 369), (724, 374), (704, 388), (684, 408)], 4)
    # below: three lames, the last of steel
    lay("lame2", [(698, 420), (702, 452), (726, 466), (752, 474), (778, 466), (796, 450), (804, 420)], -0.012, STEEL, 0.02); rim(b, "lame2rim", dome, [(702, 452), (726, 466), (752, 475), (778, 466), (796, 450)], 0.0065, -0.008, STEEL, "body", True)
    lay("lame1", [(692, 400), (697, 436), (724, 446), (752, 452), (780, 446), (803, 432), (812, 400)], -0.002, BLUE, 0.02); rim(b, "lame1rim", dome, [(693, 424), (700, 438), (724, 447), (752, 453), (780, 447), (802, 434), (811, 420)], 0.0085, 0.003, GOLD, "body", True)
    lay("lame0", [(690, 390), (692, 410), (722, 423), (752, 428), (782, 423), (812, 408), (818, 390), (752, 366)], 0.006, BLUE, 0.02); rim(b, "lame0rim", dome, [(690, 402), (697, 414), (722, 425), (752, 430), (782, 425), (808, 413), (815, 402)], 0.0085, 0.011, GOLD, "body", True)
    # above: an iron plate to a point, a blue one on it under a gold line, an iron arch
    lay("guard", top + low[1:-1], 0.014, IRON, 0.03); c = np.array([752.0, 372.0])
    inner = smooth([(692, 398), (698, 366), (720, 336), (752, 320)], 5) + smooth([(752, 320), (786, 334), (810, 364), (818, 402)], 5)[1:] + smooth([(818, 402), (790, 382), (752, 369), (716, 380), (692, 398)], 4)[1:-1]
    lay("field", inner, 0.022, BLUE, 0.02); rim(b, "fieldrim", dome, [(690, 402), (697, 366), (720, 335), (752, 319), (786, 333), (811, 363), (820, 406)], 0.0095, 0.022, GOLD, "body", True)
    lay("point", [(731, 324), (752, 316), (773, 324), (766, 336), (752, 344), (738, 336)], 0.029, GOLD, 0.016, 9.0)
    rim(b, "arch", dome, [(691, 403), (706, 389), (726, 376), (750, 370), (776, 376), (799, 390), (815, 406)], 0.0135, 0.02, IRON, "body", True)
    lay("corner", [(806, 366), (822, 374), (826, 402), (815, 408), (802, 388), (808, 380)], 0.028, GOLD, 0.016, 9.0); lay("corner2", [(700, 366), (686, 374), (683, 398), (692, 404), (704, 386), (698, 380)], 0.028, GOLD, 0.016, 9.0)


def add_plates(b, tree):
    F, H, T = FORE.at(tree), HIND.at(tree), TRUNK.at(tree, 0.12); L, D = "leg{s}", "hind{s}"
    # the fore legs: blue sleeves behind, a knee piece edged in gold, a greave with a cuff at the ankle
    band(b, "sleeve", F, (92, 180, 268), (42, 42, 42), (76, 80, 76), 0.008, 0.012, BLUE, L, True)
    band(b, "greave", F, (-98, 0, 98), (58, 58, 58), (90, 93, 90), 0.0125, 0.014, STEEL, L, True); rim(b, "shinline", F, [(0, 68), (0, 80), (0, 92)], 0.0075, 0.0135, STEEL, L, True)
    band(b, "knee", F, (-80, -40, 0, 40, 80), (44, 36, 28, 36, 44), (53, 60, 69, 60, 53), 0.021, 0.02, BLUE, L, True, nu=17)
    rim(b, "kneetop", F, [(-84, 45), (-42, 36.5), (0, 27), (42, 36.5), (84, 45)], 0.0085, 0.022, GOLD, L, True, straight=True); rim(b, "kneelow", F, [(-80, 52), (-38, 60), (0, 71), (38, 60), (80, 52)], 0.0105, 0.022, GOLD, L, True, straight=True)
    band(b, "cuff", F, (-105, -40, 0, 40, 105), (85, 81, 77, 81, 85), (92, 95, 97, 95, 92), 0.021, 0.02, STEEL, L, True, nu=15)
    # the hind legs: a garter, a knee, a greave
    band(b, "hknee", H, (-80, 0, 80), (46, 43, 46), (56, 66, 56), 0.017, 0.02, BLUE, D, True)
    rim(b, "garter", H, [(a, 45 - 3.5 * math.cos(math.radians(a))) for a in range(0, 360, 30)], 0.0105, 0.015, GOLD, D, True, closed=True, per=3)
    band(b, "hcalf", H, (78, 180, 282), (60, 55, 60), (90, 91, 90), 0.009, 0.014, BLUE, D, True)
    band(b, "hgreave", H, (-86, 0, 86), (66, 61, 66), (90, 93, 90), 0.0135, 0.014, STEEL, D, True)
    band(b, "hcuff", H, (-105, 0, 105), (85, 80, 85), (92, 97, 92), 0.021, 0.02, STEEL, D, True, nu=13)
    # the saddle: one steel plate over the back, falling to a point on each flank
    band(b, "saddle", T, (-96, -70, -56, 0, 56, 70, 96), (46, 34, 27, 24, 27, 34, 46), (56, 48, 45, 44, 45, 48, 56), 0.005, 0.02, STEEL, "body", nu=21, nv=6)
    rim(b, "saddlerim", T, [(-96, 47), (-70, 34), (-56, 27), (0, 24), (56, 27), (70, 34), (96, 47)], 0.008, 0.007, STEEL, "body")
    # the blue bands of the belly, three a side, a little gold clasp on each
    for i, (v0, v1) in enumerate(((60, 74), (49, 60), (38, 49))):
        for s in (1, -1):
            band(b, f"band{i}{s}", T, (78 * s, 180 * s), (v0, v0 + 1), (v1 + 0.4, v1 + 0.4), 0.016 - 0.004 * i, 0.018, BLUE, "body", nu=8); metal(b, f"clasp{i}{s}", cutout(T, [(97 * s, v0 + 0.5), (103 * s, v0 + 2.4), (112 * s, v0 + 0.5), (104 * s, v0 - 1.4)], 0.025 - 0.004 * i, 0.014, 20.0), GOLD, "body")
    # the breastplate under the cape, its edge a line of gold to a point
    at = caster(tree, lambda x, Y: (S(900, Y, x) + (0, -0.2, 0), np.array([0, 1.0, 0])))
    band(b, "breast", at, (-66, -60, -30, 0, 30, 60, 66), (400,) * 7, (402, 446, 474, 492, 474, 446, 402), 0.014, 0.03, STEEL, "body", nu=17, nv=5)
    rim(b, "breastrim", at, [(-70, 410), (-61, 448), (-30, 477), (0, 496), (30, 477), (61, 448), (70, 410)], 0.0095, 0.012, GOLD, "body")


# --- the head ------------------------------------------------------------------------------------------------------------
OUT = [(580, 133), (610, 121), (650, 115), (700, 118), (760, 132), (820, 154), (880, 186), (920, 214), (945, 243), (958, 269), (935, 249), (908, 241), (890, 246), (884, 262), (852, 262), (822, 240), (806, 222), (804, 208), (788, 190), (760, 174), (722, 163), (692, 160), (667, 169), (650, 156), (626, 144)]


def add_blade(b):
    """The crest: turned out from the midline, so that both of the game's cameras see its face."""
    w = math.radians(30); c, s = math.cos(w), math.sin(w); big = lambda P: [tuple(HC + (np.array(p, float)[:2] - HC) * 1.2 + (2, -1)) for p in P]; O = big(OUT); R = hd(866, 250); N = np.array([c, -s, 0])
    def place(X, Y):
        d = S(X, Y) - R; return R + np.array([d[1] * s, d[1] * c, d[2]])
    at = sheetblade(place, N, O, 0.021, 0.003, 17)
    def lay(nm, P, l, t):
        metal(b, nm, cutout(at, big(P) if len(P[0]) == 2 else P, l, 2 * l, 24.0), t, "head")
    lay("blade", OUT, 1.0, BLADE)
    field = [(636, 131), (700, 134), (757, 149), (812, 171), (862, 199), (902, 226), (884, 233), (872, 250), (846, 248), (826, 230), (820, 206), (800, 183), (766, 165), (724, 153), (690, 149), (668, 155), (654, 144)]
    lay("bladein", field, 1.13, INNER)
    line = lambda i, L, wd, l=1.3: lay(f"bladeline{i}", so.stroke(L, wd), l, BLADE)
    line(0, [(796, 166), (822, 190), (836, 214), (840, 246)], 6); line(1, [(826, 179), (846, 202), (855, 224), (858, 248)], 6); line(2, [(852, 193), (858, 210), (872, 222), (900, 217)], 5.5); line(3, [(868, 246), (876, 234), (898, 226), (912, 226)], 5)
    line(4, [(690, 142), (742, 151), (790, 170), (812, 194)], 5)


def add_head(b, tree):
    side = caster(tree, lambda X, Y: (hd(X, Y, 70) + (0, -0.09, 0), unit(-1, 0.55, 0)))
    O = [(846, 232), (859, 244), (859, 264), (870, 279), (866, 304), (846, 291), (836, 276), (841, 254)]
    metal(b, "cheek", cutout(side, O, 0.012, 0.03, 9.0), BLUE, "head", True); rim(b, "cheekrim", side, O, 0.0065, 0.013, IRON, "head", True, closed=True, straight=True)
    # the brows: a heavy plate over each eye that runs up into a point, and a second point behind it
    for i, (P, R) in enumerate(((((895, 271, 5), (884, 261, 17), (870, 250, 26), (854, 238, 31), (840, 220, 34)), (0.012, 0.0195, 0.021, 0.0165, 0.0015)), (((868, 250, 18), (858, 236, 20), (856, 218, 20)), (0.017, 0.0145, 0.0015)))):
        metal(b, f"brow{i}", lick([hd(*p) for p in P], R, (0.5, 0.3, -1) if i == 0 else (1, 0, 0), 0.72), BLADE, "head", True)
    # the ears of steel, a long pair and a short, held out and back
    for i, (P, R) in enumerate(((((838, 256, 20), (816, 236, 36), (798, 219, 46), (784, 202, 52)), (0.024, 0.031, 0.024, 0.0015)), (((836, 270, 24), (818, 266, 42), (800, 256, 54), (786, 244, 60)), (0.016, 0.022, 0.017, 0.0015)))):
        metal(b, f"ear{i}", lick([hd(*p) for p in P], R, (0.75, -0.35, 0.5), 0.5), BLADE, "head", True)
    # the muzzle: a dark nose, a deep line for the mouth, a ridge from brow to nose, points of iron under the lip
    front = caster(tree, lambda x, Y: (hd(920, Y, x) + (0, -0.15, 0), np.array([0, 1.0, 0])))
    b.add("nose", cutout(front, [(-9, 275), (9, 275), (10, 280), (4, 287), (-4, 287), (-10, 280)], 0.006, 0.02, 6.0), NOSE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        Q_ = [np.array(tree.find_nearest(Vector(hd(*p) * (s, 1, 1)))[0]) for p in ((914, 294, 1), (911, 295, 10), (900, 299, 20), (888, 304, 25), (879, 309, 26))]
        b.add(f"mouth{s}", outward(tube(spline(Q_, n=14), np.interp(np.linspace(0, 1, 14), [0, 0.6, 1], [0.0045, 0.0045, 0.002]), seg=6, per=1)), NOSE, "head", fuse=False)
        for i, (X, Y, x) in enumerate(((900, 308, 7), (889, 311, 17))):
            p = hd(X, Y, x * s); metal(b, f"beard{i}{s}", hull([p + (0.016, 0, 0.018), p + (-0.016, 0, 0.018), p + (0, -0.016, 0.014), p + (0, 0.02, 0.014), p + (0, -0.01, -0.044)]), VISOR, "head")
    metal(b, "ridge", hull([hd(908, 274, 6), hd(908, 274, -6), hd(876, 258, 9), hd(876, 258, -9), hd(910, 269, 0), hd(878, 249, 0)]), VISOR, "head")


# --- the hindquarters ----------------------------------------------------------------------------------------------------
HIPY, HIPX = (330, 360, 385, 410, 440, 470, 505, 540), (66, 68, 74, 84, 100, 115, 121, 118)       # how far out the shell over a haunch stands, down its height
HIPC, HIPD = (578, 580, 582, 584, 584, 577, 563, 545), (58, 62, 66, 68, 66, 62, 54, 46)            # its middle line and its half depth, both in the sheet's pixels


def haunch(X, Y, l=0.0):
    """A smooth shell over the thigh and the hip, for the plates of the haunch: nothing of the skin's own dents shows in them."""
    X, Y, l = (np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(X, Y, l))
    def at(X, Y):
        f = lambda T: np.interp(Y, HIPY, T); e = np.clip(np.abs((X - f(HIPC)) / f(HIPD)), 0, 0.985) ** 2.5; x = f(HIPX) * (1 - e) ** (1 / 2.5)
        return np.stack([x * S.q, (S.x0 - X) * S.q * S.sign, (S.y0 - Y) * S.q], 1)
    P = at(X, Y); N = np.cross(at(X, Y + 6) - at(X, Y - 6), at(X + 6, Y) - at(X - 6, Y)); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(N[:, :1] + 1e-9)
    return P + N * l[:, None]


def add_rump(b, tree):
    # over each haunch a great steel crescent that ends in a point above the back, a broad blue one behind it: even nets between two curves
    def plate(nm, Y, front, back, l, t, top):
        c = lambda T: (lambda y: np.array(spline([(a, x, 0) for a, x in zip(Y, T)], n=80))[:, 1][np.clip(((np.ravel(y) - Y[0]) / (Y[-1] - Y[0]) * 79).round().astype(int), 0, 79)])
        at = lambda u, v, l: haunch(v, u, np.where(np.ravel(l) < 0, np.ravel(np.broadcast_to(l, np.shape(u))) * smoothstep(top, top + 60, np.ravel(u)), np.ravel(np.broadcast_to(l, np.shape(u)))))
        metal(b, nm, panel(at, Y[0], Y[-1], c(back), c(front), l, 0.03, 25, 7), t, "body", True)
    plate("cuisse", (352, 380, 410, 440, 470, 500), (560, 568, 584, 592, 594, 584), (548, 538, 531, 530, 535, 546), 0.004, BLUE, 330)
    plate("hipblade", (318, 350, 380, 410, 440, 470, 502), (561, 576, 598, 616, 624, 621, 606), (559, 552, 556, 568, 577, 580, 570), 0.015, STEEL, 318)
    line = lambda y: np.interp(y, (346, 380, 410, 440, 470, 492), (563, 578, 594, 603, 603, 594)); y = np.linspace(346, 492, 14); rim(b, "hipline", haunch, list(zip(line(y), y)), 0.0075, 0.0165, STEEL, "body", True, taper=(0.3, 1, 1, 1, 0.3))
    # the croup: one blue plate from the saddle to the tail, a line of gold round its hem
    T = TRUNK.at(tree, 0.12); U = (-84, -58, -30, 0, 30, 58, 84)
    band(b, "croup", T, U, (12, 8, 4, 1.5, 4, 8, 12), (31, 30, 29, 28.5, 29, 30, 31), 0.012, 0.024, BLUE, "body", nu=21, nv=6)
    rim(b, "croupline", T, [(-86, 13), (-58, 8.5), (-30, 4.5), (0, 2), (30, 4.5), (58, 8.5), (86, 13)], 0.0085, 0.013, GOLD, "body")


TAILP = [(560, 388, 0), (528, 390, 10), (499, 414, 36), (484, 452, 68), (472, 484, 100), (450, 492, 128)]
TAILR = [25, 23, 21, 19, 16.5, 13]


def add_tail(b):
    P = [S(*p) for p in TAILP]; R = np.array(TAILR, float) * Q; n = 90
    b.add("tail", outward(tube(P, R, seg=18, per=6)), HIDED, "tail", fuse=False)
    L = spline(P, n=n); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R)
    up = np.array([0.35, 0.75, 0.65]); A = up - T * (T @ up)[:, None]; A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); g = lambda M, t: np.stack([np.interp(np.ravel(t) * (n - 1), np.arange(n), M[:, i]) for i in range(M.shape[1])], 1)
    K = 6; E = np.linspace(0.02, 0.965, K + 1)
    for i in range(K):                                                                   # six broad plates down its back, each lying over the next
        a, z = E[i], E[i + 1] + 0.035
        def at(u, v, l, a=a, z=z):
            u, v, l = (np.ravel(np.asarray(q, float)) for q in np.broadcast_arrays(u, v, l)); th = np.radians(u); t = np.clip(a + (z - a) * v, 0, 1)
            return g(L, t) + (g(A, t) * np.cos(th)[:, None] + g(B, t) * np.sin(th)[:, None]) * (g(r[:, None], t)[:, 0] * (1.06 + 0.2 * v) + l)[:, None]
        metal(b, f"tailplate{i}", panel(at, -112, 112, lambda u: np.zeros_like(u), lambda u: 1 - 0.3 * (np.abs(u) / 112) ** 1.6, 0.004, 0.014, 15, 5), STEEL, "tail")
    # the scythe: a great blade that stands up from the tail's end over the back's height, in a plane both cameras see
    e = L[-1]; ex, N = unit(0.85, 0.53, 0), unit(0.53, -0.85, 0); pl = lambda u, v: e + ex * u * Q + np.array([0, 0, v * Q])
    blade = sabre([pl(*q) for q in ((-30, -8), (4, -6), (28, 12), (44, 36), (53, 64), (56, 94), (52, 126), (42, 158))], np.array([10, 19, 23, 23, 21, 18, 12, 0.6]) * Q, N, 0.02)
    metal(b, "scythe", blade, STEEL, "tail")
    for i, P in enumerate((((-6, 0), (-8, 24), (-22, 44)), ((22, 14), (14, 42), (0, 60)), ((24, 2), (44, -4), (62, -18)))):      # its barbs: two within, one below
        metal(b, f"scythebarb{i}", sabre([pl(*q) for q in P], np.array([13, 9, 0.6]) * Q, N, 0.015), STEEL, "tail")


def sabre(pts, wide, normal, thick, n=22):
    """A curved blade in a plane (normal its side): a line and its half widths there, thick along a ridge, sharp at both edges."""
    L = spline(pts, n=n); w = np.maximum(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(wide)), wide), 0.001); N = np.array(normal, float); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(N, T); A /= np.linalg.norm(A, axis=1, keepdims=True)
    prof = [(-1, 0), (-0.45, 0.62), (0.05, 1), (0.5, 0.6), (1, 0), (0.5, -0.6), (0.05, -1), (-0.45, -0.62)]; m = len(prof)
    V = np.concatenate([[L[i] + A[i] * w[i] * a + N * min(thick, w[i] * 0.6) * h for a, h in prof] for i in range(n)])
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [list(range(m))[::-1], [(n - 1) * m + j for j in range(m)]]
    return outward((V, F))


def cobaltarch(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_body(b); tree = b.skin(0.0125); whole = k.parts[:]; k.parts = [p for p in whole if not p["name"].startswith("cape")]; bare = b.skin(0.0125); k.parts = whole
    add_cape(b, tree); add_plates(b, bare); add_rump(b, bare); add_pauldrons(b); add_blade(b); add_head(b, tree); add_tail(b)
    b.build(voxel=0.0125, smooth=4, band=0.008, wband=0.05)
    a, h = 0.0395, 0.0215; E = [so.Face(tree, hd(873, 266, 24), (0.6, -0.8, 0.05), s) for s in (1, -1)]
    shape = lambda g: [(x * a * g, y * h * g) for x, y in [(-1.1, -0.75), (-0.6, -0.1), (0.0, 0.35), (0.6, 0.75), (1.05, 0.95), (0.95, 0.1), (0.5, -0.6), (-0.1, -0.95), (-0.7, -1.0)]]
    def lay(state):
        for f, sd in zip(E, "RL"):
            if state in ("Open", "Fierce"):
                b.add("socket" + sd, cutout(f.at, shape(1.45), 0.0016, 0.008, 0.02), INK, "head", fuse=False, surface="skin")
            so.eye(b, f, "eye" + sd, state, [(shape(1.0), "#F4F7FA", None, 0.006), (so.oval(a * 0.2, h * 0.5, (-0.1 * a, -0.15 * h), n=14), "#2B3A5C", None, 0.0085)], (a, h), INK, brow=(0.0, 0.62), line=0.4, fine=0.012)
    states(b, lay)
    k.export(out)


if __name__ == "__main__":
    cobaltarch(*args())
