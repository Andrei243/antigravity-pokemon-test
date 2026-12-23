# Zerofin (No. 2964 of our own, grown from Palafin's Zero Form) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/zerofin.py -- <the export's Zerofin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2964-Zerofin.jpg) and the side view of its three-view sheet, traced
# in the sheet's own pixels: Palafin grown long and lean, never a hero: a swimmer in racing colours, two pale stripes from
# its brow over its back to the tail, a leaf of teal and a saddle of navy on each flank, a ring on its brow, and all of its
# fins drawn out long and swept back. The smile and the pale belly are Palafin's own.
# It is written on a fish that lies straight, head to -Y, and turned as it is added some 22 degrees, its tail toward +X.
# Shared through sibling("zerofin"): `foil` (a fin between any two edges in space, its colours in crisp bands along the
# chord) and `share` (a loose or fused part's points passed from one bone to another by place).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, unit, spline, smoothstep, inside, outward, sibling, args

sw = sibling("shoalwraith")
Limb, cutout, so, ex, loft, build_worn = sw.Limb, sw.cutout, sw.so, sw.ex, sw.loft, sw.build_worn
vc = sibling("voltcourser")
cast_on = sibling("pharaurum").cast_on

BLUE, BLUEL, ROYAL, NAVY, TEAL, TEALD = "#2F8AB6", "#57A9CC", "#2F62AE", "#22406E", "#54BDB2", "#33968F"
PALE, PALED, STRIPE, INK = "#C6DEEA", "#94B4CC", "#BFE6E2", "#12253C"
Q, YAW = 0.00142, math.radians(22)


def S(X, Y, x=0.0):
    """A place of the sheet's side view: (X, Y) its pixels, x how far out in pixels too."""
    return np.array([x * Q, (X - 690) * Q, 0.066 + (577 - Y) * Q])


S.q = Q


class Fish(sw.Swimmer):
    """Shoalwraith's kit of a fish written straight, turned by this fish's own angle."""

    def _turn(self, V, a):
        V = np.asarray(V, float); c, s = math.cos(a), math.sin(a)
        return np.stack([c * V[..., 0] + s * V[..., 1], c * V[..., 1] - s * V[..., 0], V[..., 2]], -1)

    def out(self, V):
        return self._turn(V, YAW)

    def back(self, V):
        return self._turn(V, -YAW)


# --- shared --------------------------------------------------------------------------------------------------------------
def foil(b, name, lead, trail, thick, bands, bone, mirror=False, m=22, surface="scales", tip=0.12):
    """
    A fin as thick as flesh between two edges in space (its leading and its trailing one, each a line of places from root
    to tip). bands: (colour, where along the chord it ends: a number or one a place of the span), the front one first.
    """
    A, B = spline(lead, n=m), spline(trail, n=m); t = np.linspace(0, 1, m); e = 0.012
    ends = [np.interp(t, np.linspace(0, 1, len(np.atleast_1d(z))), np.atleast_1d(z)) for _, z in bands[:-1]]
    cols = [srgb(c) for c, _ in bands]; V, C = [], []; T = np.gradient((A + B) / 2, axis=0); N = np.cross(T, B - A); last = None
    for i in range(m):                                                           # the tip's chord has no length: its normal is the one before
        n = np.linalg.norm(N[i]); N[i] = N[i] / n if n > 1e-9 and np.linalg.norm(B[i] - A[i]) > 1e-4 else last; last = N[i]
    big = np.maximum(np.clip(np.linalg.norm(B - A, axis=1) / np.linalg.norm(B - A, axis=1).max(), 0, 1) ** 0.6, tip)
    stops = np.vstack([np.zeros(m), np.full(m, 0.05), np.full(m, 0.14)] + [z for f in ends for z in (f - e, f + e)] + [np.full(m, 0.92), np.ones(m)])
    stops = np.maximum.accumulate(stops, axis=0); k = len(stops); kind = [0, 0, 0] + [j for i in range(len(ends)) for j in (i, i + 1)] + [len(ends)] * 2
    prof = lambda v: np.interp(v, [0, 0.05, 0.14, 0.34, 0.8, 1], [0.1, 0.62, 0.9, 1.0, 0.45, 0.12]) * thick / 2
    for s in (1, -1):
        for j in range(k):
            v = stops[j]; V.append(A + (B - A) * v[:, None] + N * (prof(v) * big * s)[:, None]); C.append(np.tile(cols[kind[j]], (m, 1)))
    V, C = np.vstack(V), np.vstack(C); g = lambda s, j, i: (s * k + j) * m + i; F = []
    for j in range(k - 1):
        for i in range(m - 1):
            F += [[g(0, j, i), g(0, j + 1, i), g(0, j + 1, i + 1), g(0, j, i + 1)], [g(1, j, i), g(1, j, i + 1), g(1, j + 1, i + 1), g(1, j + 1, i)]]
    for i in range(m - 1):
        F += [[g(0, 0, i), g(0, 0, i + 1), g(1, 0, i + 1), g(1, 0, i)], [g(0, k - 1, i), g(1, k - 1, i), g(1, k - 1, i + 1), g(0, k - 1, i + 1)]]
    for j in range(k - 1):
        F += [[g(0, j, 0), g(1, j, 0), g(1, j + 1, 0), g(0, j + 1, 0)], [g(0, j, m - 1), g(0, j + 1, m - 1), g(1, j + 1, m - 1), g(1, j, m - 1)]]
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False, mirror=mirror, surface=surface)


def share(ob, bone, to, at):
    """After a build: the weight each point has on bone is passed to another but for the share at(P) keeps."""
    ga, gb = ob.vertex_groups[bone], ob.vertex_groups[to]; P = np.array([v.co[:] for v in ob.data.vertices]); K = np.clip(at(P), 0, 1)
    for v in ob.data.vertices:
        w = {g.group: g.weight for g in v.groups}; a = w.get(ga.index, 0.0)
        if a > 0:
            ga.add([v.index], a * float(K[v.index]), "REPLACE"); gb.add([v.index], w.get(gb.index, 0.0) + a * (1 - float(K[v.index])), "REPLACE")


# --- the body --------------------------------------------------------------------------------------------------------------
BODY = Limb(S, [(484, 350, 44, 0, 44), (510, 338, 61, 0, 60), (550, 331, 71, 0, 70), (600, 331, 78, 0, 75), (650, 328, 77, 0, 74), (700, 329, 70, 0, 68), (750, 335, 62, 0, 58),
                (795, 348, 52, 0, 46), (842, 376, 41, 0, 35), (884, 416, 32, 0, 26), (914, 457, 24, 0, 19), (932, 489, 17, 0, 14)], ref=(0, 0, 1), n=2.05)


def add_body(b):
    b.add("trunk", BODY.shape(32), BLUE, "body")
    b.add("melon", ell(S(488, 341), np.array((46, 33, 40)) * Q), BLUE, "body")
    b.add("beak", loft([(S(X, Y), (1, 0, 0), unit(0, -0.15, 1), w * Q, h * Q) for X, Y, w, h in ((500, 362, 40, 20), (474, 367, 35, 17), (450, 371, 30, 15.5), (431, 374, 23, 12))], seg=24), BLUE, "body")
    b.add("jaw", loft([(S(X, Y), (1, 0, 0), (0, 0, 1), w * Q, h * Q) for X, Y, w, h in ((510, 382, 40, 17), (478, 386, 33, 12.5), (452, 389, 28, 11), (430, 388, 21, 9))], seg=24), PALE, "body")
    b.add("cheek", ell(S(512, 376, 34), np.array((22, 30, 20)) * Q), PALE, "body", mirror=True)
    # the pale underside, whose edge is the smile itself and then a wave along the flank
    belly = [(415, 387), (450, 387), (476, 379), (494, 367), (505, 359), (522, 355), (550, 363), (580, 384), (640, 380), (680, 374), (708, 361), (745, 356), (800, 363), (842, 384), (874, 418), (893, 446), (880, 470), (700, 470), (415, 470)]
    b.paint(vc.poly(belly, lambda X, Y: S(X, Y)[1:], 0.0022), PALE)
    b.paint(lambda P: 0.75 * smoothstep(-0.55, -0.98, under(P)), PALED)
    b.paint(lambda P: 0.55 * smoothstep(0.72, 0.99, under(P)) * smoothstep(-0.34, -0.2, P[:, 1]), BLUEL, on=["trunk", "melon"])


def under(P):
    """How near the back (1) or the belly (-1) a place on the trunk is."""
    return np.concatenate([(lambda j, q: ((q - BODY.C[j]) * BODY.D[j]).sum(1) / BODY.h[j])(((q[:, None] - BODY.C[None]) ** 2).sum(2).argmin(1), q) for q in (P[i:i + 4000] for i in range(0, len(P), 4000))])


def add_marks(b, tree):
    at = vc.side(tree); px = lambda O: [tuple(S(X, Y)[1:]) for X, Y in O]; n = [0]
    def mark(O, c, lift=0.0028, curved=True, fine=0.014):
        n[0] += 1; L = spline([(*p, 0) for p in O], per=4, closed=True)[:, :2] if curved else O
        b.add(f"mark{n[0]}", cutout(at, px(L), lift, 0.007, fine), c, "body", fuse=False, mirror=True, surface="scales")
    mark([(518, 353), (521, 330), (533, 309), (560, 294), (600, 284), (650, 282), (700, 289), (735, 300), (760, 316), (720, 330), (670, 352), (640, 378), (582, 380), (552, 361), (534, 352)], ROYAL)
    mark([(573, 374), (582, 357), (612, 344), (642, 333), (664, 316), (690, 302), (720, 301), (752, 307), (790, 326), (830, 356), (868, 398), (900, 442), (890, 440), (850, 402), (800, 372), (740, 356), (706, 361), (680, 373), (630, 380)], NAVY, 0.0044)
    mark([(520, 352), (532, 333), (560, 314), (595, 303), (630, 299), (662, 299), (646, 318), (628, 333), (590, 333), (552, 336)], TEAL, 0.0060)
    mark([(700, 362), (722, 348), (736, 326), (748, 321), (772, 325), (800, 337), (832, 361), (862, 394), (888, 430), (907, 466), (898, 462), (880, 432), (850, 396), (812, 370), (770, 357), (735, 355)], TEAL, 0.0060)
    for X in (671, 696):
        mark([(X, 300), (X + 15, 301), (X - 13, 331), (X - 29, 331)], TEAL, 0.0060, False)
    for X in (738, 764):
        mark([(X, 328), (X + 17, 334), (X + 2, 351), (X - 17, 350)], ROYAL, 0.0076, False)
    # the racing stripes: from a lobe over the beak up past the eye, over the back and down to the tail
    ring = BODY.at(tree); L = np.array([(82, 0.5, 4), (70, 3, 10), (54, 7, 13), (42, 13, 11), (36, 22, 9), (34, 34, 8), (34, 48, 7.5), (35, 62, 7.5), (37, 74, 8), (39, 84, 8), (42, 93, 4)], float)
    L = spline(L, n=46); up, lo = [(a - w, v) for a, v, w in L], [(a + w, v) for a, v, w in L]
    for j, (a, z) in enumerate(((0, 16), (15, 31), (30, 45))):
        b.add(f"stripe{j}", cutout(ring, up[a:z + 1] + lo[a:z + 1][::-1], 0.0042, 0.008, 9.0), STRIPE, "body", fuse=False, mirror=True, surface="scales")
    # the ring on the brow and the blowhole behind it
    o = S(478, 318); brow = cast_on(tree, unit(0, -0.84, 0.54), o=o); E = so.oval
    b.add("ring", cutout(brow, E(25 * Q, 35 * Q), 0.0032, 0.008, 0.012), STRIPE, "body", fuse=False, surface="scales")
    b.add("ringin", cutout(brow, E(17 * Q, 27 * Q), 0.0050, 0.008, 0.012), BLUE, "body", fuse=False, surface="scales")
    b.add("blow", cutout(cast_on(tree, unit(0, -0.45, 0.89), o=S(528, 270)), E(16 * Q, 10 * Q), 0.0022, 0.008, 0.012), INK, "body", fuse=False, surface="scales")
    # the smile, turned up at its corner
    M = [at([S(X, Y)[1]], [S(X, Y)[2]], [0.0006])[0] for X, Y in ((421, 384), (434, 387), (452, 386), (470, 381), (484, 374), (494, 366), (499, 358))]
    M = [np.array([0, S(417, 383)[1], S(417, 383)[2]])] + M[1:]
    b.add("smile", outward(tube(M, np.array([2.6, 2.8, 2.8, 2.8, 2.8, 2.6, 1.0]) * Q, seg=7, per=4)), INK, "body", fuse=False, mirror=True, surface="skin")


def add_fins(b):
    foil(b, "dorsal", [S(*p) for p in ((632, 262), (668, 244), (710, 220), (755, 200), (805, 191), (850, 194), (884, 207))], [S(*p) for p in ((786, 292), (764, 268), (764, 248), (780, 230), (812, 216), (848, 210), (884, 208))],
         19 * Q, [(BLUE, (0.3, 0.42, 0.5, 0.46, 0.4)), (NAVY, (0.74, 0.74, 0.72, 0.8, 0.96)), (TEAL, 1)], "body")
    lead = [S(*p) for p in ((584, 362, 50), (578, 392, 82), (598, 430, 104), (640, 474, 124), (694, 509, 142), (742, 526, 152), (782, 531, 158))]
    trail = [S(*p) for p in ((640, 368, 56), (656, 392, 74), (676, 422, 92), (698, 456, 112), (726, 487, 132), (756, 511, 148), (784, 530, 158))]
    foil(b, "fin", lead, trail, 22 * Q, [(BLUE, (0.62, 0.5, 0.48, 0.5, 0.56, 0.62)), (NAVY, (0.9, 0.98, 0.62, 0.6, 0.62, 0.66)), (TEAL, 1)], "finR", mirror=True)
    for p in b.k.parts[-1:]:
        p["bone"] = "finL"
    # three creases across the teal of each breast fin
    A, B = spline(lead, n=60), spline(trail, n=60); N = np.cross(np.gradient(A, axis=0), B - A); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    for i, (j0, j1) in enumerate(((22, 28), (30, 37), (38, 46))):
        for s in (1, -1):
            f = np.linspace(0.62, 0.97, 6); j = np.linspace(j0, j1, 6).astype(int); P = A[j] + (B[j] - A[j]) * f[:, None] + N[j] * (s * np.interp(f, [0.6, 1], [6.3, 1.7]) * Q)[:, None]
            b.add(f"crease{i}{s}", outward(tube(P, np.array([1.2, 1.6, 1.6, 1.6, 1.4, 0.8]) * Q, seg=5, per=1)), "#2A7F86", "finR", fuse=False, mirror=True)
            b.k.parts[-1]["bone"] = "finL"
    # the fluke, its two lobes swept down and back
    foil(b, "fluke", [S(*p) for p in ((908, 462, 6), (930, 486, 30), (952, 512, 60), (974, 546, 86), (993, 582, 100))], [S(*p) for p in ((930, 512, 0), (950, 541, 17), (964, 556, 46), (980, 571, 78), (993, 583, 100))],
         16 * Q, [(NAVY, (0.46, 0.34, 0.34, 0.46, 0.9)), (TEALD, 1)], "tail", mirror=True, tip=0.2)
    b.add("notch", outward(ell(S(931, 497), np.array((13, 15, 22)) * Q, rot=(35, 0, 0), sub=2)), NAVY, "tail", fuse=False, surface="scales")


def add_eyes(b, tree):
    out = [(-0.98, -0.12), (-0.72, 0.56), (-0.1, 0.96), (0.56, 0.84), (0.98, 0.32), (0.86, -0.42), (0.3, -0.9), (-0.46, -0.82)]
    iris = so.oval(0.74, 0.92, (-0.2, 0.0)); look = lambda u, v: srgb("#2C6FB4")[None] * (1 - smoothstep(0.1, -0.7, v)[:, None]) + srgb("#58BCEB")[None] * smoothstep(0.1, -0.7, v)[:, None]
    ex.eyes_of(b, tree, S(503, 340, 52), (0.86, -0.5, 0.08), (17.5 * Q, 15 * Q), out, [(None, "#EEF6FA", None), (iris, look, None), (so.oval(0.42, 0.56, (-0.24, 0.02)), "#0C1626", None), (so.oval(0.2, 0.22, (-0.06, 0.4)), "#FFFFFF", None)],
               INK, brow=(0.45, 0.5), head="body", rim=1.2, fine=0.015)


def zerofin(src, dst):
    k = Kit(src, coat="scales"); b = Fish(k); V = 0.0065
    add_body(b); tree = b.skin(V, 4); add_marks(b, tree); add_fins(b)
    y = lambda P: b.back(P)[:, 1]
    k.weigh = lambda P, W, bi: tail_of(P, W, bi, y)
    ob = build_worn(b, ("mark", "stripe"), voxel=V, smooth=4, band=0.006, wband=0.03)
    share(ob, "tail", "body", lambda P: 0.75 * smoothstep(0.17, 0.33, y(P)))
    for s in "RL":
        share(ob, "fin" + s, "body", lambda P: 0.5 * smoothstep(0.34, 0.12, P[:, 2]))
    add_eyes(b, tree); k.export(dst)


def tail_of(P, W, bi, y):
    """The stock goes over to the tail's bone along its length."""
    W = np.zeros_like(W); t = smoothstep(0.14, 0.3, y(P)); W[:, bi["body"]] = 1 - t; W[:, bi["tail"]] = t; return W


if __name__ == "__main__":
    zerofin(*args())
