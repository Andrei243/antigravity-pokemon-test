# Dunsprawl (No. 2982 of our own, grown from Dudunsparce) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunsprawl.py -- <the export's Dunsprawl.glb> <out.glb>
#
# From its drawing: Dudunsparce grown into a land serpent of four segments (the new feature): a reared head and chest over the first
# great round belly, two humps that fold over their own bellies, a fourth that rises into a drill of ridged tiers; a cream front and
# underside, cream slashes on the flanks, a row of blunt nubs along the spine; a broad sleepy head, its eyes half open under heavy
# lids, a great cream lower lip with two pegs under it, two horns; small arms with teal claws hung from the shoulders; pale blue
# feathered wings raised from the nape on arms of the body's own yellow; two stub feet under the first belly and two under the second,
# as its three views have them (the front drawing hides them).
# The side view's own pixels are the measure: P(X, Y, x) is a place from them; the rear half swings out to +X (swing). The first belly
# is broad: half as wide again as the head.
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
_v = sibling("voltcourser"); side, poly = _v.side, _v.poly

YELLOW, YELLOW_DK, STRIPE, CREAM, CREAM_DK = "#E9CD6C", "#C9A64C", "#FBF1C6", "#E8DFC2", "#BFA6A6"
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


NAPE, BIG = P(585, 330), 1.12


def H(X, Y, x=0.0):
    """A place on the head, which stands an eighth larger than the drawing's."""
    return NAPE + (P(X, Y, x) - NAPE) * BIG


def yz(X, Y):
    return P(X, Y)[1:]


BALLS = [  # centre X, Y, half length, half height, half width (pixels), bone
    ("seg0", 592, 461, 101, 95, 118, "body"), ("seg1", 762, 478, 68, 78, 98, "seg1"), ("seg2", 890, 482, 68, 73, 86, "seg2")]
HUMPS = [("hump1", 694, 420, 66, 80, 92, "body"), ("hump2", 832, 446, 61, 68, 80, "seg1")]


ARMLINE = [P(590, 348, 0.066), P(574, 366, 0.114), P(560, 394, 0.141), P(552, 420, 0.158)]


def add_body(b):
    for n, X, Y, a, c, w, bone in BALLS + HUMPS:
        b.add(n, ell(P(X, Y), (w * Q, a * Q, c * Q)), YELLOW, bone)
    V, F = tube([P(594, 440), P(590, 390), P(588, 340), P(580, 300)], np.array([82, 66, 58, 57]) * Q, seg=24); b.add("chest", (V * (1.2, 1, 1), F), YELLOW, "head")
    V, F = tube([P(905, 480), P(938, 462), P(957, 438)], np.array([57, 47, 31]) * Q, seg=22); c = P(930, 460)[0]; b.add("tailup", ((V - (c, 0, 0)) * (1.22, 1, 1) + (c, 0, 0), F), YELLOW, "seg3")
    # Arms that hang from the shoulders before the belly, a small hand at the end; stub feet under the first two bellies
    b.add("arm", tube(ARMLINE, [0.027, 0.027, 0.024, 0.025], seg=14), YELLOW, "body", mirror=True)
    for i, a in enumerate((-0.017, 0.0, 0.017)):
        p = P(550, 430, 0.164) + np.array([0.004 - abs(a) * 0.3, a, -0.008]); b.add(f"claw{i}", lick([p + (0, 0, 0.014), p, p + (0.002, a * 0.2 - 0.004, -0.024)], [0.0095, 0.0105, 0.0014], (1, 0, 0), 0.85), TEAL, "body", fuse=False, mirror=True, surface="shell")
    for n, X, Y, x, q, bone in (("foot", 570, 528, 0.108, (0.036, 0.056, 0.035), "body"), ("foota", 776, 530, 0.082, (0.032, 0.045, 0.0325), "seg1")):
        for s in (1, -1):
            o = P(X, Y); b.add(f"{n}{s}", ell(o + (x * s, 0, 0), q, rot=(0, 0, 16 * s)), YELLOW, bone)


def add_head(b):
    b.add("skull", ell(H(545, 284), tuple(BIG * q for q in (0.1, 0.082, 0.071))), YELLOW, "head")
    b.add("muzzle", ell(H(497, 299), tuple(BIG * q for q in (0.085, 0.052, 0.031))), YELLOW, "head")
    b.add("snout", ell(H(480, 292), tuple(BIG * q for q in (0.062, 0.037, 0.028))), YELLOW, "head")
    b.add("lip", ell(H(503, 330), tuple(BIG * q for q in (0.094, 0.057, 0.038))), CREAM, "head")
    b.add("jowl", ell(H(533, 322, 0.05), tuple(BIG * q for q in (0.05, 0.052, 0.044))), CREAM, "head", mirror=True)
    b.add("lidf", ell(H(512, 272, 0.063), tuple(BIG * q for q in (0.03, 0.026, 0.02)), rot=(0, 10, 0)), YELLOW, "head", mirror=True)
    # Horns, nubs on the brow, pegs under the lip
    for nm, p, q, r in (("horn", H(551, 240, 0.062), H(566, 212, 0.082), 0.0185), ("nub0", H(516, 236, 0.022), H(517, 224, 0.024), 0.0095), ("nub1", H(504, 246, 0.045), H(500, 233, 0.049), 0.0095)):
        m = (p + q) / 2 + np.array([0.004, -0.004, 0.0]); V, F = lick([p - (q - p) * 0.3, p, m, q], np.array([r, r * 1.05, r * 0.8, r * 0.18]) * BIG, (0, 1, 0), 0.92)
        b.add(nm, (V, F), None, "head", tint=ramp((V[:, 2] - p[2]) / max(q[2] - p[2], 1e-4), [(0, HORN_DK), (0.4, HORN), (1, "#DDD0B2")]), fuse=False, mirror=True, surface="shell")
    V, F = lick([H(488, 344, 0.047), H(487, 352, 0.048), H(487, 369, 0.049)], [0.012, 0.0115, 0.002], (0, 1, 0), 0.9); b.add("peg", (V, F), None, "head", tint=ramp((V[:, 2] - V[:, 2].min()) / 0.035, [(0, CREAM), (1, CREAM_DK)]), fuse=False, mirror=True, surface="shell")


def paints(b):
    # The cream front: a panel down the chest and the first belly, crescents under the others
    def front(V):
        w = np.interp(V[:, 2], [0.0, 0.06, 0.13, 0.2, 0.3], [0.12, 0.125, 0.106, 0.07, 0.062])
        return inside(np.abs(V[:, 0]) - w, 0.004) * inside(V[:, 1] - np.interp(V[:, 2], [0, 0.02, 0.1, 0.26, 0.3], [0.05, 0.0, -0.075, -0.045, -0.045]), 0.004)
    b.paint(front, CREAM, on=["seg0", "chest"])
    for n, X, Y, a, c, w, _ in BALLS[1:]:
        o = P(X, Y); b.paint(lambda V, o=o, r=np.array([w, a, c]) * Q: inside(0.52 - ((V - o) / r) @ unit(-0.05, -0.42, -0.9), 0.05), CREAM, on=[n])
    b.paint(lambda V: 0.75 * inside(V[:, 2] - 0.028, 0.03), CREAM_DK, on=["seg0", "seg1", "seg2"])   # (the feet stay yellow)
    b.paint(lambda V: 0.7 * inside(np.abs(V[:, 2] - H(0, 354)[2]) - 0.011, 0.014) * inside(V[:, 1] + 0.045, 0.01), CREAM_DK, on=["chest"])
    b.paint(lambda V: 0.6 * inside(V[:, 2] - H(0, 342)[2], 0.012), CREAM_DK, on=["lip"])
    # Shade behind the arms, and the folds where one segment lies on the next
    L = spline(ARMLINE, n=24); b.paint(lambda V: 0.5 * inside(np.sqrt(((np.abs(V[:, None]) * (1, 0, 0) + V[:, None] * (0, 1, 1) - L[None]) ** 2).sum(2)).min(1) - 0.036, 0.018), YELLOW_DK, on=["seg0", "chest"])
    for A, B, on in ((HUMPS[0], BALLS[1], None), (HUMPS[1], BALLS[2], None), (BALLS[0], BALLS[1], None), (BALLS[1], BALLS[2], None)):
        ca, ra, cb, rb = P(A[1], A[2]), np.array([A[5], A[3], A[4]]) * Q, P(B[1], B[2]), np.array([B[5], B[3], B[4]]) * Q
        b.paint(lambda V, ca=ca, ra=ra, cb=cb, rb=rb: 0.75 * np.clip(1 - np.abs(np.linalg.norm((V - ca) / ra, axis=1) - np.linalg.norm((V - cb) / rb, axis=1)) / 0.09, 0, 1) * (V[:, 2] < 0.17), YELLOW_DK, on=[A[0], B[0]])


def slash(u, v0, v1, w, lean=0.0):
    """A cream slash: broad above, drawn to a point low on the flank."""
    L = [(u + lean * t, v0 + (v1 - v0) * t, w * h) for t, h in ((0, 0.35), (0.12, 0.8), (0.35, 1), (0.65, 0.75), (1, 0.03))]
    return [(p + h / 2, q) for p, q, h in L] + [(p - h / 2, q) for p, q, h in L[::-1]]


def add_slashes(b):
    """Painted, few and broad: laid on, each was ringed with ink at the game's size. Told by the angle from the hump's middle: u along
    the body, v degrees over from its spine, in hundredths; on the neck, bands that run round it from the spine."""
    for o, on, rows in ((P(694, 420), ["hump1"], ((-0.05, 0.12, 1.05, 0.0), (0.0, 0.1, 0.98, 0.0), (0.046, 0.12, 0.86, 0.0))),
                        (P(832, 446), ["hump2"], ((-0.048, 0.12, 1.0, 0.0), (0.002, 0.1, 0.92, 0.0), (0.046, 0.12, 0.8, 0.0))),
                        (P(918, 470), ["tailup", "seg2"], ((-0.012, 0.14, 0.95, 0.0), (0.036, 0.14, 0.85, 0.0)))):
        def flat(V, o=o):
            d = V - o; d = d / np.linalg.norm(d, axis=1, keepdims=True); return np.stack([d[:, 0], np.arcsin(np.clip(d[:, 1], -1, 1)) * 0.08, np.degrees(np.arctan2(np.abs(d[:, 0]), d[:, 2])) / 1000], 1)
        for u, v0, v1, lean in rows:
            m = poly(slash(u, v0, v1, 0.028, lean), lambda q, v: (q, v * 0.1), 0.0035); b.paint(lambda V, m=m, f=flat: m(f(V)), STRIPE, on=on)
    def bands(V):
        g = np.degrees(np.arctan2(np.abs(V[:, 0]), V[:, 1] + 0.06)) / 90; return np.max([inside(np.abs(V[:, 2] - z - 0.022 * g) - 0.0125 * np.clip(1 - (g / e) ** 3, -1, 1), 0.004) for z, e in ((0.368, 0.95), (0.322, 1.05), (0.276, 0.75))], axis=0)
    b.paint(bands, STRIPE, on=["chest", "skull"])


def add_marks(b, tree):
    # Teal flecks at the folds and behind the jowls
    from_side = lambda sg: (lambda u, v, l: np.array([(lambda q: np.array(q[0]) + np.array(q[1]) * h)(tree.ray_cast((sg * 0.4 + float(swing(a)), a, c), (-sg, 0, 0))) for a, c, h in zip(np.ravel(u), np.ravel(v), np.ravel(l))]))
    throat = only(b, ("chest", "skull", "jowl"), 0.0067)                             # the first lies on the throat, whatever arm stands before it
    for i, (X, Y, a, h, t, bone) in enumerate(((580, 326, 8, 15, 0.1, "head"), (598, 452, 6.5, 15, -0.5, "body"), (709, 452, 6, 12, -0.2, "body"), (757, 432, 7, 15, -0.55, "body"), (771, 463, 5, 12, 0.35, "seg1"), (835, 470, 6, 10, -0.35, "seg1"))):
        for s in (1, -1):
            c = yz(X, Y); O = [(c[0] + (u * math.cos(t) - v * math.sin(t)), c[1] + (u * math.sin(t) + v * math.cos(t))) for u, v in oval(a * Q, h * Q, n=18)]
            b.add(f"fleck{i}{s}", cutout(from_side(s) if i else side(throat, (-s, 0, 0)), O, 0.0026, 0.008, 0.02), TEAL if i else TEAL_DK, bone, fuse=False, surface="skin")
    # The nubs down the spine
    for i, (X, Y, U, W, bone) in enumerate(((598, 242, 614, 236, "head"), (622, 270, 636, 266, "head"), (639, 330, 653, 338, "head"), (657, 356, 662, 342, "body"), (686, 340, 698, 328, "body"), (722, 342, 736, 336, "body"), (745, 364, 758, 364, "body"),
                                            (762, 398, 772, 402, "body"), (788, 402, 793, 388, "seg1"), (812, 384, 823, 371, "seg1"), (846, 380, 859, 374, "seg1"), (870, 398, 883, 400, "seg1"), (884, 424, 894, 430, "seg1"))):
        p, q = P(X, Y), P(U, W); d = unit(*(q - p)); h = tree.ray_cast(tuple(q + d * 0.03), tuple(-d), 0.09)[0]; p = np.array(h) if h is not None else p; L = 0.0245
        V, F = lick([p - d * 0.012, p + d * L * 0.25, p + d * L * 0.7 + (0, 0.002, 0), p + d * L + (0, 0.006, 0)], [0.012, 0.0125, 0.009, 0.0025], (1, 0, 0), 0.75)
        b.add(f"spine{i}", (V, F), None, bone, tint=ramp((V - p) @ d / L, [(0, HORN_DK), (0.45, HORN), (1, "#DDD0B2")]), fuse=False, surface="shell")


def add_drill(b):
    """The drill: four tiers, each a flared skirt standing over the next, ending in a point; it leans back and up."""
    o, e = P(952, 446), P(1008, 352); e = e + np.array([0.03, 0, 0]); d = unit(*(e - o)); L = np.linalg.norm(e - o) * 1.12; R0 = 0.059; cut = [0.0, 0.3, 0.55, 0.76, 1.0]; pr = [(0, -0.01), (R0 * 0.8, -0.01)]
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
ARM = [(388, 414), (404, 392), (420, 352), (430, 318), (449, 288), (474, 262), (500, 236)]
LONG = [((446, 330), (572, 172), 62), ((450, 352), (592, 254), 56), ((448, 374), (578, 328), 50), ((442, 392), (534, 386), 44), ((430, 404), (498, 418), 38), ((416, 410), (456, 436), 34)]
SHORT = [((432, 336), (510, 286), 42), ((434, 358), (508, 330), 38), ((432, 376), (496, 366), 34), ((424, 392), (474, 396), 30)]


def add_wings(b):
    K = 0.00098; root = P(630, 316, 0.072); ex = unit(0.9, 0.43, 0.0); ez = np.array([0, 0, 1.0]); f = np.cross(ex, ez); f = f if f[1] < 0 else -f
    def at(u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); x, z = (u * 100 - 390) * K, (415 - v * 100) * K
        return root + ex * x[..., None] + ez * z[..., None] + f * (l - 1.1 * np.clip(x, 0, 1) ** 2)[..., None]
    # The wing's joint stands far before its root, at the head's: a wing given to it whole left the back at every beat. Its root goes
    # with the neck, and the wing with its joint the more the further out.
    def hold(side):
        def w(V, nb, bi):
            t = 0.62 * smoothstep(0.0, 0.26, np.linalg.norm(V * (side, 1, 1) - root, axis=1)); W = np.zeros((len(V), nb)); W[:, bi["wing" + "RL"[side < 0]]] = t; W[:, bi["head"]] = 1 - t; return W
        return w
    # The left wing isn't the right one's mirror alone, which stood edge on to both cameras: it is turned about its root, further out
    a = math.radians(18); turn = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]]); left = root * (-1, 1, 1)
    def both(nm, V, F, tint, surface):
        b.add(nm + "R", (V, F), None, hold(1), tint=tint, fuse=False, surface=surface); b.add(nm + "L", ((V * (-1, 1, 1) - left) @ turn.T + left, [q[::-1] for q in F]), None, hold(-1), tint=tint, fuse=False, surface=surface)
    def feather(nm, r, t, w, off, thick, stops):
        A, D = np.array(r, float), np.array(t, float) - r; N = np.array([-D[1], D[0]]) / np.linalg.norm(D); g = np.array([0, 0.15, 0.4, 0.65, 0.82, 0.92, 0.98, 1.0]); h = np.array([0.4, 0.72, 0.98, 1.0, 0.86, 0.62, 0.32, 0.0]) * w / 2
        m = A + D * g[:, None] - N * (np.linalg.norm(D) * 0.3 * g * (1 - g))[:, None]; O = [tuple(q / 100) for q in m + N * h[:, None]] + [tuple(q / 100) for q in (m - N * h[:, None])[-2::-1]]; V, F = cutout(at, O, off + thick / 2, thick, 0.3)
        q = np.stack([(V - root) @ ex / K + 390, 415 - (V - root) @ ez / K], 1); d = np.array(t, float) - r; L = np.linalg.norm(d); s = (q - r) @ d / L ** 2; c = (q - r) @ np.array([-d[1], d[0]]) / L / w
        both(nm, V, F, ramp(s, stops) * (1 - 0.22 * np.clip(c + 0.1, 0, 1))[:, None], "leaf")
    for i, (r, t, w) in enumerate(LONG):
        feather(f"long{i}", r, t, w * 1.12, 0.0022 * (i % 3) - 0.002, 0.0095, [(0, WING_DK), (0.35, WING), (0.8, WING), (1, WING_LT)])
    for i, (r, t, w) in enumerate(SHORT):
        feather(f"short{i}", r, t, w * 1.12, 0.002 * (i % 2), 0.0195, [(0, WING), (0.5, WING_LT), (1, WING_LT)])
    # The arm is the wing's own leading edge: broad at the back, over the feathers' roots, and drawn out along the first of them
    A = [at(x / 100, y / 100, 0.0).reshape(3) for x, y in ARM]; A[0] = A[0] - ex * 0.03 - f * 0.012
    V, F = lick(A, [0.026, 0.024, 0.021, 0.0195, 0.0165, 0.012, 0.003], f, 0.68); both("warm", V, F, np.tile(srgb(YELLOW), (len(V), 1)), "scales")
    b.add("scapula", ell(root + (-0.016, -0.008, -0.006), (0.027, 0.036, 0.046), rot=(0, 24, 0)), YELLOW, "head", mirror=True)


def add_face(b, tree):
    """The seam of the mouth, high in the middle, dipping at the cheeks; the nostrils."""
    def cast(x, z, h=0.001):
        q = tree.ray_cast((x, -0.5, z), (0, 1.0, 0)); return np.array(q[0]) + np.array(q[1]) * h
    L = [cast(NAPE[0] + (x - NAPE[0]) * BIG, NAPE[2] + (z - NAPE[2]) * BIG) for x, z in ((0.0, 0.307), (0.02, 0.3075), (0.042, 0.311), (0.062, 0.3085), (0.076, 0.313), (0.0865, 0.324), (0.093, 0.333))]
    L = [p * (-1, 1, 1) for p in L[:0:-1]] + L
    b.add("mouth", outward(tube(L, [0.0012] + [0.0038] * (len(L) - 2) + [0.0012], seg=7, per=5)), "#5B4A35", "head", fuse=False, surface="skin")
    for s in (1, -1):
        # the fold over the lid: the eye is a round one, its upper half always covered
        n = unit(0.55 * s, -0.83, 0.05); o = H(511, 280, 0.066) * (s, 1, 1); right = unit(*np.cross((0, 0, 1.0), n)) * s; A = []
        for u, v in ((-1.12, 0.42), (-0.85, 0.86), (-0.3, 1.16), (0.35, 1.1), (0.88, 0.72), (1.2, 0.14)):
            q = tree.ray_cast(tuple(o + right * u * 0.027 + np.array([0, 0, 1.0]) * v * 0.026 + n * 0.2), tuple(-n)); A.append(np.array(q[0]) + np.array(q[1]) * 0.0004)
        b.add(f"fold{s}", outward(tube(A, [0.0009, 0.0026, 0.0031, 0.0031, 0.0026, 0.0009], seg=7, per=5)), "#A87F35", "head", fuse=False, surface="skin")
        p = cast(0.031 * s, H(0, 291)[2], 0.0); b.add(f"nostril{s}", ell(p, (0.0085, 0.0034, 0.0045), rot=(0, 22 * s, 0), sub=2), "#5B4A35", "head", fuse=False, surface="skin")


EYE = [(-1.0, 0.3), (0.0, 0.16), (1.0, -0.04), (0.98, -0.3), (0.72, -0.64), (0.3, -0.84), (-0.15, -0.86), (-0.6, -0.66), (-0.92, -0.2)]


def dunsprawl(src, out):
    k = Kit(src, coat="scales"); b = Bird(k)
    add_body(b); add_head(b); add_wings(b); paints(b); add_slashes(b); tree = b.skin(0.0067, 4)
    add_marks(b, tree); add_drill(b); add_face(b, tree)
    build_worn(b, ("fleck", "spine"), stiff=("spine",), voxel=0.0067, smooth=4, band=0.005, wband=0.045)
    n = unit(0.55, -0.83, 0.05); o = H(511, 280, 0.066); q = tree.ray_cast(tuple(o + n * 0.2), tuple(-n))[0]
    iris = [(-0.46, 0.3), (0.0, 0.24), (0.46, 0.12), (0.42, -0.16), (0.24, -0.42), (0.0, -0.5), (-0.24, -0.42), (-0.42, -0.14)]
    pupil = [(u * 0.5, 0.05 + (v - 0.05) * (0.62 if v < 0.05 else 1.0)) for u, v in iris]
    eyes_of(b, tree, np.array(q), n, (0.027, 0.026), EYE, [(None, WHITE, None), (iris, "#5C4C42", None), (pupil, INK, None)], INK, brow=(0.0, 0.32), line=0.2, fine=0.007, rim=1.17,
            lashes=([(-1.18, 0.34), (0, 0.2), (1.2, -0.04)], 0.005))
    k.export(out)


if __name__ == "__main__":
    dunsprawl(*args())
