# Dunsprawl (No. 2982 of our own, grown from Dudunsparce) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunsprawl.py -- <the export's Dunsprawl.glb> <out.glb>
#
# From its drawing: Dudunsparce grown into a land serpent of four segments (the new feature): a reared head and chest over the first
# great round belly, two humps that fold over their own bellies, a fourth that rises into a drill of ridged tiers; a cream front and
# underside, cream slashes on the flanks, a row of blunt nubs along the spine; a broad sleepy head, its eyes half open under heavy
# lids, a great cream lower lip with two pegs under it, two horns; small arms with teal claws; pale blue feathered wings raised from
# the nape on arms of the body's own yellow. No feet: the drawing has none.
# The side view's own pixels are the measure: P(X, Y, x) is a place from them; the rear half swings out to +X (swing).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, lathe, sibling, args
_g = sibling("glacirune"); Bird, ramp = _g.Bird, _g.ramp
cutout = sibling("totemsight").cutout
lick = sibling("kirinine").lick
oval = sibling("somnarna").oval
eyes_of = sibling("excavabbit").eyes_of
build_worn = sibling("scimitail").build_worn
only = sibling("abyssaurus").only

YELLOW, YELLOW_DK, STRIPE, CREAM, CREAM_DK = "#E9CD6C", "#C9A64C", "#FBF1C6", "#E8DFC2", "#B7A48F"
TEAL, TEAL_DK, HORN, HORN_DK = "#3E8C8A", "#2A6468", "#C9B998", "#8F7F66"
WING, WING_LT, WING_DK = "#A9C9DC", "#D3E6EF", "#7593AF"
DRILL, DRILL_LT, DRILL_DK = "#A99E88", "#CFC5AC", "#6C6257"
INK, WHITE = "#1A1614", "#F3F1EA"
Q = 0.00125


def swing(y):
    return 0.29 * np.clip(np.asarray(y, float) - 0.03, 0, 1) ** 1.12


def P(X, Y, x=0.0):
    y = -0.04 + (X - 590) * Q
    return np.array([x + float(swing(y)), y, (556 - Y) * Q])


NAPE, BIG = P(585, 330), 1.16


def H(X, Y, x=0.0):
    """A place on the head, which stands a sixth larger than the drawing's."""
    return NAPE + (P(X, Y, x) - NAPE) * BIG


def yz(X, Y):
    return P(X, Y)[1:]


BALLS = [  # centre X, Y, half length, half height, half width (pixels), bone
    ("seg0", 597, 465, 94, 92, 80, "body"), ("seg1", 762, 478, 66, 78, 69, "seg1"), ("seg2", 890, 482, 66, 72, 63, "seg2")]
HUMPS = [("hump1", 694, 420, 64, 80, 65, "body"), ("hump2", 832, 446, 59, 68, 58, "seg1")]


def add_body(b):
    for n, X, Y, a, c, w, bone in BALLS + HUMPS:
        b.add(n, ell(P(X, Y), (w * Q, a * Q, c * Q)), YELLOW, bone)
    b.add("chest", tube([P(596, 440), P(590, 390), P(588, 340), P(580, 300)], np.array([76, 60, 53, 56]) * Q, seg=24), YELLOW, "head")
    b.add("tailup", tube([P(905, 480), P(938, 462), P(957, 438)], np.array([56, 46, 33]) * Q, seg=22), YELLOW, "seg3")
    b.add("arm", tube([P(590, 372, 0.05), P(582, 392, 0.092), P(570, 420, 0.11)], [0.03, 0.028, 0.024], seg=14), YELLOW, "body", mirror=True)
    for i, a in enumerate((-0.013, 0.001, 0.015)):
        p = P(568, 430, 0.112) + np.array([0.003, a, -0.01]); b.add(f"claw{i}", lick([p + (0, 0, 0.014), p, p + (0.001, a * 0.25 - 0.004, -0.019)], [0.0075, 0.0085, 0.0012], (1, 0, 0), 0.8), TEAL, "body", fuse=False, mirror=True, surface="shell")


def add_head(b):
    b.add("skull", ell(H(545, 284), tuple(BIG * q for q in (0.1, 0.082, 0.071))), YELLOW, "head")
    b.add("muzzle", ell(H(497, 299), tuple(BIG * q for q in (0.085, 0.052, 0.031))), YELLOW, "head")
    b.add("snout", ell(H(480, 292), tuple(BIG * q for q in (0.062, 0.037, 0.028))), YELLOW, "head")
    b.add("lip", ell(H(503, 330), tuple(BIG * q for q in (0.094, 0.057, 0.038))), CREAM, "head")
    b.add("jowl", ell(H(533, 322, 0.05), tuple(BIG * q for q in (0.05, 0.052, 0.044))), CREAM, "head", mirror=True)
    b.add("lidf", ell(H(514, 275, 0.062), tuple(BIG * q for q in (0.026, 0.022, 0.0185))), YELLOW, "head", mirror=True)
    # Horns, nubs on the brow, pegs under the lip
    for nm, p, q, r in (("horn", H(551, 240, 0.062), H(566, 212, 0.082), 0.0185), ("nub0", H(516, 236, 0.022), H(517, 224, 0.024), 0.0095), ("nub1", H(504, 246, 0.045), H(500, 233, 0.049), 0.0095)):
        m = (p + q) / 2 + np.array([0.004, -0.004, 0.0]); V, F = lick([p - (q - p) * 0.3, p, m, q], np.array([r, r * 1.05, r * 0.8, r * 0.18]) * BIG, (0, 1, 0), 0.92)
        b.add(nm, (V, F), None, "head", tint=ramp((V[:, 2] - p[2]) / max(q[2] - p[2], 1e-4), [(0, HORN_DK), (0.4, HORN), (1, "#DDD0B2")]), fuse=False, mirror=True, surface="shell")
    V, F = lick([H(488, 344, 0.047), H(487, 352, 0.048), H(487, 369, 0.049)], [0.012, 0.0115, 0.002], (0, 1, 0), 0.9); b.add("peg", (V, F), None, "head", tint=ramp((V[:, 2] - V[:, 2].min()) / 0.035, [(0, CREAM), (1, CREAM_DK)]), fuse=False, mirror=True, surface="shell")


def paints(b):
    # The cream front: a panel down the chest and the first belly, crescents under the others
    c0 = P(597, 465)
    def front(V):
        d = (V - c0) / (np.array([80, 94, 92]) * Q); w = np.interp(V[:, 2], [0.0, 0.06, 0.13, 0.2, 0.3], [0.1, 0.082, 0.068, 0.052, 0.05])
        return inside(np.abs(V[:, 0]) - w, 0.004) * inside(V[:, 1] - np.interp(V[:, 2], [0, 0.02, 0.1, 0.26, 0.3], [0.05, 0.0, -0.075, -0.045, -0.045]), 0.004)
    b.paint(front, CREAM, on=["seg0", "chest"])
    for n, X, Y, a, c, w, _ in BALLS[1:]:
        o = P(X, Y); b.paint(lambda V, o=o, r=np.array([w, a, c]) * Q: inside(0.52 - ((V - o) / r) @ unit(-0.05, -0.42, -0.9), 0.05), CREAM, on=[n])
    b.paint(lambda V: 0.75 * inside(V[:, 2] - 0.028, 0.03), CREAM_DK, on=["seg0", "seg1", "seg2"])
    b.paint(lambda V: 0.7 * inside(np.abs(V[:, 2] - H(0, 354)[2]) - 0.011, 0.014) * inside(V[:, 1] + 0.045, 0.01), CREAM_DK, on=["chest"])
    b.paint(lambda V: 0.6 * inside(V[:, 2] - H(0, 342)[2], 0.012), CREAM_DK, on=["lip"])
    # The folds where one segment lies on the next
    for A, B, on in ((HUMPS[0], BALLS[1], None), (HUMPS[1], BALLS[2], None), (BALLS[0], BALLS[1], None), (BALLS[1], BALLS[2], None)):
        ca, ra, cb, rb = P(A[1], A[2]), np.array([A[5], A[3], A[4]]) * Q, P(B[1], B[2]), np.array([B[5], B[3], B[4]]) * Q
        b.paint(lambda V, ca=ca, ra=ra, cb=cb, rb=rb: 0.75 * np.clip(1 - np.abs(np.linalg.norm((V - ca) / ra, axis=1) - np.linalg.norm((V - cb) / rb, axis=1)) / 0.09, 0, 1) * (V[:, 2] < 0.17), YELLOW_DK, on=[A[0], B[0]])


def round_(tree, c, ax=(0, 1.0, 0)):
    """The skin of one hump from its middle: u along the body, v degrees over from its spine, in hundredths."""
    def at(u, v, l):
        R = []
        for a, t, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
            t = math.radians(t * 100); f = a / 0.08; d = unit(math.sin(t) * math.cos(f), math.sin(f), math.cos(t) * math.cos(f)); q = tree.ray_cast(tuple(c + d * 0.25), tuple(-d)); R.append(np.array(q[0]) + np.array(q[1]) * h)
        return np.array(R)
    return at


def slash(u, v0, v1, w, lean=0.0):
    """A cream slash: broad above, drawn to a point low on the flank."""
    L = [(u + lean * t, v0 + (v1 - v0) * t, w * h) for t, h in ((0, 0.35), (0.12, 0.8), (0.35, 1), (0.65, 0.75), (1, 0.03))]
    return [(p + h / 2, q) for p, q, h in L] + [(p - h / 2, q) for p, q, h in L[::-1]]


def add_marks(b, tree):
    for j, (c, bone, rows) in enumerate(((P(694, 420), "body", ((-0.058, 0.24, 1.05, 0.0), (-0.02, 0.22, 0.98, 0.0), (0.02, 0.22, 0.92, 0.0), (0.056, 0.26, 0.82, 0.0))),
                                         (P(832, 446), "seg1", ((-0.055, 0.24, 1.0, 0.0), (-0.018, 0.22, 0.95, 0.0), (0.02, 0.22, 0.9, 0.0), (0.054, 0.26, 0.8, 0.0))),
                                         (P(918, 470), "seg3", ((-0.015, 0.25, 0.9, 0.0), (0.028, 0.25, 0.85, 0.0))),
                                         (P(590, 322), "head", ((0.022, 0.3, 0.85, 0.02), (0.056, 0.26, 0.78, 0.025))))):
        at = round_(only(b, (("hump1",), ("hump2",), ("tailup", "seg2"), ("chest", "skull"))[j], 0.0067), c)       # each fold's own skin: a neighbour's may stand before it
        for i, (u, v0, v1, lean) in enumerate(rows):
            for s in (1, -1):
                b.add(f"slash{j}{i}{s}", cutout(at, [(p, s * q) for p, q in slash(u, v0, v1, 0.022, lean)], 0.003, 0.008, 0.05), STRIPE, bone, fuse=False, surface="skin")
    # Teal flecks at the folds and behind the jowls
    from_side = lambda sg: (lambda u, v, l: np.array([(lambda q: np.array(q[0]) + np.array(q[1]) * h)(tree.ray_cast((sg * 0.4 + float(swing(a)), a, c), (-sg, 0, 0))) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))]))
    for i, (X, Y, a, h, t, bone) in enumerate(((582, 328, 8, 15, 0.1, "head"), (598, 452, 6.5, 15, -0.5, "body"), (709, 452, 6, 12, -0.2, "body"), (757, 432, 7, 15, -0.55, "body"), (771, 463, 5, 12, 0.35, "seg1"), (835, 470, 6, 10, -0.35, "seg1"))):
        for s in (1, -1):
            c = yz(X, Y); O = [(c[0] + (u * math.cos(t) - v * math.sin(t)), c[1] + (u * math.sin(t) + v * math.cos(t))) for u, v in oval(a * Q, h * Q, n=18)]
            b.add(f"fleck{i}{s}", cutout(from_side(s), O, 0.0026, 0.008, 0.02), TEAL if i else TEAL_DK, bone, fuse=False, surface="skin")
    # The nubs down the spine
    for i, (X, Y, U, W, bone) in enumerate(((598, 242, 614, 236, "head"), (622, 270, 636, 266, "head"), (639, 330, 653, 338, "head"), (657, 356, 662, 342, "body"), (686, 340, 698, 328, "body"), (722, 342, 736, 336, "body"), (745, 364, 758, 364, "body"),
                                            (762, 398, 772, 402, "body"), (788, 402, 793, 388, "seg1"), (812, 384, 823, 371, "seg1"), (846, 380, 859, 374, "seg1"), (870, 398, 883, 400, "seg1"), (884, 424, 894, 430, "seg1"))):
        p, q = P(X, Y), P(U, W); d = unit(*(q - p)); h = tree.ray_cast(tuple(q + d * 0.03), tuple(-d), 0.09)[0]; p = np.array(h) if h is not None else p; L = 0.0245
        V, F = lick([p - d * 0.012, p + d * L * 0.25, p + d * L * 0.7 + (0, 0.002, 0), p + d * L + (0, 0.006, 0)], [0.012, 0.0125, 0.009, 0.0025], (1, 0, 0), 0.75)
        b.add(f"spine{i}", (V, F), None, bone, tint=ramp((V - p) @ d / L, [(0, HORN_DK), (0.45, HORN), (1, "#DDD0B2")]), fuse=False, surface="shell")


def add_drill(b):
    """The drill: four tiers, each a flared skirt standing over the next, ending in a point; it leans back and up."""
    o, e = P(952, 446), P(1008, 352); e = e + np.array([0.03, 0, 0]); d = unit(*(e - o)); L = np.linalg.norm(e - o) * 1.12; R0 = 0.0535; cut = [0.0, 0.3, 0.55, 0.76, 1.0]; pr = [(0, -0.01), (R0 * 0.8, -0.01)]
    r = lambda s: R0 * (1 - s) ** 0.9
    for i, (a, c) in enumerate(zip(cut, cut[1:])):
        pr += [(r(a) * 1.0 + 0.004, L * a - 0.004), (r(a) * 1.06 + 0.005, L * a + 0.004), (r(a) * 0.98 + 0.003, L * a + 0.012)]
        pr += [(r(c) * 0.93 + (0.0 if c < 1 else 0.0), L * c - (0.004 if c < 1 else 0))]
    pr = [(max(x, 0.0), z) for x, z in pr]; pr[-1] = (0.0, pr[-1][1]); V, F = lathe(o, d, pr, seg=36)
    s = (V - o) @ d; x = np.linalg.norm(V - o - np.outer(s, d), axis=1); w = np.zeros(len(V))
    for a, c in zip(cut, cut[1:]):
        m = (s >= L * a - 0.006) & (s <= L * c + 0.001); w[m] = np.clip((s[m] - L * a) / (L * (c - a)), 0, 1)
    lit = np.clip(0.55 + 0.5 * ((V - o - np.outer(s, d)) / np.maximum(x, 1e-6)[:, None]) @ unit(0.3, -0.5, 0.8), 0, 1)
    b.add("drill", (V, F), None, "seg3", tint=ramp(np.clip(0.9 * lit * (1 - 0.55 * w) + 0.12, 0, 1), [(0, DRILL_DK), (0.5, DRILL), (1, DRILL_LT)]), fuse=False, surface="shell")


# The wing, traced in the drawing's own pixels about its shoulder (390, 415)
ARM = [(388, 412), (404, 388), (414, 350), (418, 318), (440, 288), (474, 266), (503, 242)]
LONG = [((446, 330), (572, 172), 62), ((450, 352), (592, 254), 56), ((448, 374), (578, 328), 50), ((442, 392), (534, 386), 44), ((430, 404), (498, 418), 38), ((416, 410), (456, 436), 34)]
SHORT = [((432, 336), (510, 286), 42), ((434, 358), (508, 330), 38), ((432, 376), (496, 366), 34), ((424, 392), (474, 396), 30)]


def add_wings(b):
    K = 0.00098; root = P(636, 318, 0.052); ex = unit(0.9, 0.43, 0.0); ez = np.array([0, 0, 1.0]); f = np.cross(ex, ez); f = f if f[1] < 0 else -f
    def at(u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); x, z = (u * 100 - 390) * K, (415 - v * 100) * K
        return root + ex * x[..., None] + ez * z[..., None] + f * (l - 1.1 * np.clip(x, 0, 1) ** 2)[..., None]
    def feather(nm, r, t, w, off, thick, stops):
        A, D = np.array(r, float), np.array(t, float) - r; N = np.array([-D[1], D[0]]) / np.linalg.norm(D); g = np.array([0, 0.15, 0.4, 0.65, 0.82, 0.92, 0.98, 1.0]); h = np.array([0.4, 0.72, 0.98, 1.0, 0.86, 0.62, 0.32, 0.0]) * w / 2
        m = A + D * g[:, None] - N * (np.linalg.norm(D) * 0.3 * g * (1 - g))[:, None]; O = [tuple(q / 100) for q in m + N * h[:, None]] + [tuple(q / 100) for q in (m - N * h[:, None])[-2::-1]]; V, F = cutout(at, O, off + thick / 2, thick, 0.3)
        q = np.stack([(V - root) @ ex / K + 390, 415 - (V - root) @ ez / K], 1); d = np.array(t, float) - r; L = np.linalg.norm(d); s = (q - r) @ d / L ** 2; c = (q - r) @ np.array([-d[1], d[0]]) / L / w
        b.add(nm, (V, F), None, "wing{s}", tint=ramp(s, stops) * (1 - 0.22 * np.clip(c + 0.1, 0, 1))[:, None], fuse=False, mirror=True, surface="leaf")
    for i, (r, t, w) in enumerate(LONG):
        feather(f"long{i}", r, t, w * 1.12, 0.0022 * (i % 3) - 0.002, 0.0095, [(0, WING_DK), (0.35, WING), (0.8, WING), (1, WING_LT)])
    for i, (r, t, w) in enumerate(SHORT):
        feather(f"short{i}", r, t, w * 1.12, 0.002 * (i % 2), 0.0195, [(0, WING), (0.5, WING_LT), (1, WING_LT)])
    A = [at(x / 100, y / 100, 0.0).reshape(3) for x, y in ARM]; A[0] = A[0] - ex * 0.02
    b.add("warm", outward(tube(A, [0.017, 0.0165, 0.0165, 0.018, 0.0165, 0.013, 0.0055], seg=12, per=4)), YELLOW, "wing{s}", fuse=False, mirror=True)


def add_face(b, tree):
    """The seam of the mouth, high in the middle, dipping at the cheeks; the nostrils."""
    def cast(x, z, h=0.001):
        q = tree.ray_cast((x, -0.5, z), (0, 1.0, 0)); return np.array(q[0]) + np.array(q[1]) * h
    L = [cast(NAPE[0] + (x - NAPE[0]) * BIG, NAPE[2] + (z - NAPE[2]) * BIG) for x, z in ((0.0, 0.307), (0.02, 0.3075), (0.042, 0.311), (0.062, 0.3085), (0.076, 0.313), (0.0865, 0.324), (0.093, 0.333))]
    L = [p * (-1, 1, 1) for p in L[:0:-1]] + L
    b.add("mouth", outward(tube(L, [0.0012] + [0.0038] * (len(L) - 2) + [0.0012], seg=7, per=5)), "#5B4A35", "head", fuse=False, surface="skin")
    for s in (1, -1):
        p = cast(0.031 * s, H(0, 291)[2], 0.0); b.add(f"nostril{s}", ell(p, (0.0085, 0.0034, 0.0045), rot=(0, 22 * s, 0), sub=2), "#5B4A35", "head", fuse=False, surface="skin")


EYE = [(-1.0, 0.16), (0.0, 0.2), (1.0, 0.16), (0.96, -0.2), (0.7, -0.62), (0.3, -0.86), (-0.15, -0.9), (-0.6, -0.72), (-0.92, -0.3)]


def dunsprawl(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); paints(b); tree = b.skin(0.0067, 4)
    add_marks(b, tree); add_drill(b); add_wings(b); add_face(b, tree)
    build_worn(b, ("slash", "fleck", "spine"), stiff=("spine",), voxel=0.0067, smooth=4, band=0.005, wband=0.045)
    n = unit(0.55, -0.83, 0.05); o = H(511, 280, 0.066); q = tree.ray_cast(tuple(o + n * 0.2), tuple(-n))[0]
    iris = [(-0.42, 0.2), (0.0, 0.2), (0.42, 0.2), (0.36, -0.1), (0.18, -0.34), (0.0, -0.4), (-0.2, -0.34), (-0.37, -0.1)]
    eyes_of(b, tree, np.array(q), n, (0.027, 0.026), EYE, [(None, WHITE, None), (iris, INK, None)], INK, brow=(0.0, 0.32), line=0.2, fine=0.007, rim=1.17,
            lashes=([(-1.2, 0.2), (0, 0.27), (1.2, 0.2)], 0.0064))
    k.export(out)


if __name__ == "__main__":
    dunsprawl(*args())
