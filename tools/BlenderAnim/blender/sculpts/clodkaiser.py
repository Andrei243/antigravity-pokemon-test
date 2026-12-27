# Clodkaiser (No. 2980 of our own, grown from Clodsire) sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/clodkaiser.py -- <the export's Clodkaiser.glb> <out.glb>
#
# From its drawing: Clodsire's loaf grown into a bog emperor: a round placid head that is its broadest part, a mouth that runs
# right round its front in one long smile, heavy-lidded eyes; a crusted back whose spines have become a crown of poison quills
# (the new feature: brown and muddy at their roots, purple from there, notched, wet at the tips); lilac spots down its flanks, legs
# and tail; short bowed legs with round toes; a tail broadened into a fin that sweeps round on its +X side and lies on the ground.
# The side view's own pixels are the measure: P(X, Y, x) is a place from them.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, outward, sibling, args
_g = sibling("glacirune"); Bird, ramp = _g.Bird, _g.ramp
Limb = sibling("anomalorex").Limb
_v = sibling("voltcourser"); side, poly = _v.side, _v.poly
cutout = sibling("totemsight").cutout
oval = sibling("somnarna").oval
eyes_of = sibling("excavabbit").eyes_of
build_worn = sibling("scimitail").build_worn
ease = sibling("aurelias").ease

BACK, FACE, UNDER, LOW = "#5A4E3F", "#6D5E4F", "#4A3C3B", "#7F705F"                       # LOW: all that is under its smile and its flanks, pale in its shiny
PURPLE, PURPLE_LT, PURPLE_DK, MUD, MUD_DK = "#74487A", "#9560A2", "#54315E", "#4E4826", "#363115"
SPOT, WET, INK, LINE = "#9682AC", "#C49AE6", "#17120F", "#2B2120"
Q = 0.0016


def P(X, Y, x=0.0):
    return np.array([x, -0.12 + (X - 620) * Q, (566 - Y) * Q])


def yz(X, Y):
    return P(X, Y)[1:]


HEAD_C, HEAD_R = P(532, 415), np.array([0.222, 0.142, 0.15])


def tapered(M, n=15):
    """A limb through places that each bring their own half height and half thickness: (x, y, z, high, thick)."""
    M = np.array(M, float); L = spline(M[:, :3], per=12); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); t = d[::12] / d[-1]; q = np.linspace(0, 1, n)
    return Limb(M[:, :3], np.interp(q, t, M[:, 3]), np.interp(q, t, M[:, 4]), (0, 0, 1))


# the tail: a deep fin as it leaves the rump, falling all the way round its sweep to a low, blunt, rounded end beside the hind foot
TAIL = tapered([(0, 0.17, 0.205, 0.105, 0.125), (0.004, 0.255, 0.2, 0.108, 0.092), (0.026, 0.335, 0.186, 0.124, 0.066), (0.072, 0.402, 0.156, 0.126, 0.052), (0.133, 0.434, 0.115, 0.098, 0.048),
                (0.19, 0.416, 0.084, 0.076, 0.046), (0.226, 0.364, 0.064, 0.058, 0.045), (0.238, 0.3, 0.05, 0.045, 0.042), (0.234, 0.244, 0.04, 0.035, 0.036), (0.226, 0.206, 0.034, 0.024, 0.026)])


def fin(a, t, lift=0.0):
    """The tail's surface: round and fleshy below, drawn in to an edge along its top."""
    a = np.asarray(a, float); V, M = TAIL.at(a, t, lift), TAIL.at(-a, t, lift); w = 0.26 * np.clip(np.cos(np.radians(np.broadcast_to(a, V.shape[:-1]))), 0, 1) ** 1.2
    return V - (V - M) * w[..., None]


def add_body(b):
    b.add("head", ell(HEAD_C, HEAD_R), FACE, "head")
    b.add("jaw", ell(P(532, 446), (0.208, 0.136, 0.118)), FACE, "head")
    b.add("lipf", ell(P(492, 397), (0.166, 0.08, 0.054)), FACE, "head")
    b.add("nape", ell(P(598, 425), (0.19, 0.105, 0.148)), BACK, "body")
    V, F = tube([P(600, 425), P(670, 430), P(740, 434), P(820, 440)], [0.143, 0.15, 0.144, 0.108], seg=30)
    b.add("trunk", (V * (1.16, 1, 1), F), BACK, "body")
    for tag, bone, X, y0, r in (("fore", "leg{s}", 622, 0, 1.0), ("hind", "hind{s}", 796, 0, 1.03)):
        b.add(tag + "mass", ell(P(X + 2, 468, 0.13), (0.066 * r, 0.074 * r, 0.09), rot=(0, -18, 0)), BACK, bone, mirror=True)
        b.add(tag, tube([P(X, 478, 0.146), P(X + 2, 512, 0.166), P(X - 6, 532, 0.17)], [0.063 * r, 0.058 * r, 0.052], seg=18), BACK, bone, mirror=True)
        c = P(X - 12, 553, 0.176)
        b.add(tag + "foot", ell(c, (0.055, 0.061, 0.0225)), BACK, bone, mirror=True)
        for i, a in enumerate((-46, -14, 18, 52)):                                 # round toes, no claws
            d = np.array([math.sin(math.radians(a + 8)), -math.cos(math.radians(a + 8)), 0])
            b.add(f"{tag}toe{i}", ell(c + d * (0.053, 0.060, 0) + (0, 0, -0.001), (0.0225, 0.0245, 0.0195), sub=3), FACE, bone, mirror=True)
    nt, na = 44, 30; V = fin(np.linspace(0, 360, na, endpoint=False)[None].repeat(nt, 0), np.linspace(0, 1, nt)[:, None].repeat(na, 1)).reshape(-1, 3); m = nt * na
    F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(nt - 1) for j in range(na)] + [[m, (j + 1) % na, j] for j in range(na)] + [[m + 1, m - na + j, m - na + (j + 1) % na] for j in range(na)]
    b.add("tail", outward((np.vstack([V, V[:na].mean(0), V[-na:].mean(0)]), F)), BACK, "tail")
    b.add("tailtip", ell((0.2265, 0.21, 0.033), (0.027, 0.03, 0.027)), BACK, "tail")
    b.add("tailkeel", tube([TAIL.at(180, t)[()] * (1, 1, 0) + (0, 0, max(TAIL.at(180, t)[2], 0.024)) for t in (0.45, 0.6, 0.75, 0.92)], [0.02, 0.024, 0.026, 0.022], seg=12), BACK, "tail")


def add_crust(b):
    """Lumps of dried mud along the flanks and on the brow, sunk in the hide."""
    tree = b.skin(0.0064, 3); at = side(tree)
    for i, (X, Y, r, h) in enumerate(((606, 354, 17, 12), (634, 378, 19, 14), (660, 372, 13, 10), (688, 376, 22, 14), (716, 366, 15, 12), (742, 376, 19, 13), (772, 378, 14, 10), (798, 390, 13, 9),
                                      (642, 442, 15, 8), (672, 452, 19, 9), (706, 447, 16, 9), (742, 438, 19, 9), (772, 428, 12, 8), (842, 408, 11, 8))):
        p = at(*yz(X, Y), -0.003)[0]
        b.add(f"crust{i}", ell(p, (0.017, r * Q, h * Q), sub=3), BACK, "body", mirror=True)
    for i, (x, X, Y, r) in enumerate(((0.05, 512, 348, 0.017), (-0.075, 520, 352, 0.014), (0.105, 535, 350, 0.018), (0.02, 545, 338, 0.014), (-0.02, 500, 352, 0.012), (0.125, 560, 362, 0.014), (-0.12, 556, 358, 0.016), (0.075, 566, 344, 0.013))):
        o = P(X, Y, x); d = unit(*(o - HEAD_C)); q = tree.ray_cast(tuple(o + d * 0.3), tuple(-d))[0]
        b.add(f"wart{i}", ell(np.array(q) - d * 0.004, (r * 1.15, r * 1.15, r), sub=3), FACE, "head")


SMILE_A, SMILE_Z = np.radians([0, 15, 30, 44, 58, 70, 80]), np.array([0.2455, 0.243, 0.2355, 0.2285, 0.227, 0.232, 0.2455])


def smile_z(a):
    """How high the long smile runs at an angle round the head from straight ahead."""
    return np.interp(np.abs(a), SMILE_A, SMILE_Z)


def paints(b):
    # A paler belly under a scalloped hem of crust, all of it darker toward the ground
    H = [(560, 420), (590, 462), (640, 454), (662, 456), (680, 446), (696, 452), (714, 444), (732, 446), (750, 434), (775, 430), (800, 440), (820, 480), (800, 600), (560, 600)]
    b.paint(poly(H, yz, 0.005), LOW, on=["trunk", "nape"])
    b.paint(lambda V: 0.55 * (1 - smoothstep(0.03, 0.09, V[:, 2])), UNDER, on=["fore", "hind"])
    b.paint(lambda V: 0.75 * (1 - smoothstep(0.02, 0.13, V[:, 2])) * (V[:, 1] > 0.24), UNDER, on=["tail"])
    # the hollow side of the tail's sweep, dark and with no spots, so that its end stands out before it
    c = np.array([0.112, 0.318]); L = TAIL.P[int(0.36 * TAIL.n):, :2] - c; o = np.argsort(np.arctan2(L[:, 1], L[:, 0])); th, R = np.arctan2(L[:, 1], L[:, 0])[o], np.linalg.norm(L, axis=1)[o]
    b.paint(lambda V: inside(np.hypot(V[:, 0] - c[0], V[:, 1] - c[1]) - np.interp(np.arctan2(V[:, 1] - c[1], V[:, 0] - c[0]), th, R) + 0.004, 0.004) * smoothstep(0.352, 0.37, V[:, 1] + 0.9 * np.maximum(V[:, 0] - 0.03, 0)), UNDER, on=["tail"])
    # the face's paler round against the crusted neck
    b.paint(lambda V: inside(V[:, 2] - smile_z(np.arctan2(np.abs(V[:, 0]), HEAD_C[1] + 0.02 - V[:, 1])), 0.0035), LOW, on=["head", "jaw", "lipf"])
    b.paint(lambda V: smoothstep(-0.162, -0.154, V[:, 1] + 0.12 * (V[:, 2] - 0.24) + 0.5 * np.maximum(0.2 - V[:, 2], 0)), BACK, on=["head", "jaw"])


def quill(b, name, tree, root, tip, r, barbs=(), seed=0, wet=False):
    """One quill of the crown: rooted in the hide, muddy at its foot with a torn edge to the purple, a little bent, some with barbs."""
    root, tip = np.array(root, float), np.array(tip, float); d = root - tip; L0 = np.linalg.norm(d); d /= L0
    q = tree.ray_cast(tuple(tip), tuple(d), L0 + 0.12)[0]; root = np.array(q) if q is not None else root
    v = tip - root; L = np.linalg.norm(v); bow = unit(0, -1, 0.35); bow = (bow - unit(*v) * (bow @ unit(*v))) * L * 0.075
    pts = [root - v * 0.12, root + v * 0.14 + bow * 0.4, root + v * 0.42 + bow, root + v * 0.74 + bow * 0.75, tip]
    line = spline(pts[1:], n=60)
    V, F = tube(pts, [r * 0.95, r * 1.05, r * 0.82, r * 0.42, 0.0016], seg=12, per=5)
    A = unit(*v); x = unit(*np.cross(A, (0, 1, 0.3))); y = np.cross(A, x)
    t = np.clip((V - root) @ A / L, 0, 1); a = np.arctan2((V - root) @ y, (V - root) @ x)
    edge = 0.33 + 0.09 * np.sin(3 * a + seed) + 0.05 * np.sin(5 * a + 2.1 * seed)
    C = np.where((t < edge)[:, None], ramp(t, [(0, MUD_DK), (0.12, MUD), (1, MUD)]), ramp(t, [(0, PURPLE_DK), (0.45, PURPLE), (0.8, PURPLE_LT), (1, PURPLE)]))
    C = C * (0.86 + 0.2 * np.cos(a - 0.6))[:, None]
    b.add(name, outward((V, F)), None, "body", tint=np.clip(C, 0, 1), fuse=False, surface="shell")
    for i, (s, g, h) in enumerate(barbs):                                          # a notch: a short point standing off the shaft
        o = line[int(s * 59)]; w = unit(*(x * math.cos(g) + y * math.sin(g))); e = o + w * r * 0.4
        V, F = tube([e, e + w * r * 0.42 + A * h * 0.45, e + w * r * 0.72 + A * h], [r * 0.6, r * 0.4, 0.0012], seg=7, per=2)
        b.add(f"{name}b{i}", outward((V, F)), None, "body", tint=ramp((V - e) @ A / h, [(0, PURPLE), (1, PURPLE_LT)]), fuse=False, surface="shell")
    if wet:                                                                        # a bead of poison near the tip
        o = line[40] + np.array([0.5, -0.3, 0]) * r
        b.add(name + "wet", ell(o, (0.007, 0.007, 0.016), sub=2), WET, "body", fuse=False, glow=WET, surface="skin")


def add_crown(b, tree):
    B = 0.0
    big = [(584, 338, 570, 262, -0.012, -0.03, 0.017, (), 0), (600, 336, 590, 224, 0.03, 0.05, 0.026, (), 1), (604, 336, 604, 236, -0.055, -0.088, 0.024, (), 0),
           (632, 334, 644, 194, -0.004, -0.004, 0.034, ((0.45, 2.6, 0.03),), 1), (664, 334, 668, 222, 0.062, 0.1, 0.03, (), 0), (668, 334, 684, 222, -0.066, -0.108, 0.029, (), 0),
           (694, 332, 764, 184, 0.012, 0.03, 0.041, ((0.5, 0.4, 0.045), (0.36, 3.4, 0.035)), 1), (724, 334, 756, 236, -0.058, -0.1, 0.03, ((0.5, 3.6, 0.028),), 0), (742, 336, 800, 240, 0.046, 0.085, 0.031, ((0.46, 0.6, 0.03),), 1),
           (768, 340, 806, 268, -0.03, -0.05, 0.026, (), 0), (786, 348, 818, 296, 0.022, 0.045, 0.023, (), 0), (806, 356, 838, 326, -0.014, -0.02, 0.018, (), 0), (826, 366, 852, 358, 0.01, 0.018, 0.013, (), 0)]
    for i, (X, Y, U, W, x0, x1, r, barbs, wet) in enumerate(big):
        quill(b, f"quill{i}", tree, P(X, Y, x0), P(U, W, x1), r, barbs, i * 1.3, wet)
    for i, (X, Y, U, W, x0, x1, r) in enumerate(((586, 350, 584, 304, 0.09, 0.135, 0.0145), (640, 356, 654, 292, 0.105, 0.165, 0.0225), (700, 352, 722, 308, 0.105, 0.15, 0.0165), (752, 354, 776, 314, 0.095, 0.142, 0.019), (800, 372, 818, 350, 0.075, 0.105, 0.0135))):
        for s in (1, -1):
            quill(b, f"flank{i}{s}", tree, P(X, Y, x0 * s), P(U, W, x1 * s), r, (), i + s)


def add_marks(b):
    tree = b.skin(0.0064, 4); at = side(tree)
    for i, (X, Y, a, h, bone) in enumerate(((620, 426, 8, 6, "body"), (635, 402, 11, 7.5, "body"), (659, 409, 9, 5.5, "body"), (704, 399, 16, 9.5, "body"), (738, 402, 7, 4.5, "body"), (678, 420, 7, 4.5, "body"), (742, 420, 7, 5, "body"),
                                            (777, 408, 13, 8.5, "body"), (812, 403, 8, 5.5, "body"), (621, 473, 8, 7.5, "leg{s}"), (643, 484, 7, 6.5, "leg{s}"), (795, 472, 8.5, 9, "hind{s}"), (772, 474, 5.5, 7, "hind{s}"), (780, 492, 6, 6.5, "hind{s}"))):
        t = math.radians(-14); O = [(u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)) for u, v in oval(a * Q * 1.12, h * Q * 1.12, n=20)]; c = yz(X, Y)
        b.add(f"spot{i}", cutout(at, [(c[0] + u, c[1] + v) for u, v in O], 0.0028, 0.008, 0.02), SPOT, bone, fuse=False, mirror=True, surface="skin")
    def on_tail(u, v, l):                                                          # u along it, v degrees up its outer side
        return fin(np.asarray(v) * 100, np.asarray(u), l)
    n = 0
    for sg in (1, -1):
        for t, a, w, h in [q for q in ((0.2, 78, 0.026, 0.13), (0.27, 58, 0.014, 0.08), (0.34, 84, 0.028, 0.15), (0.43, 66, 0.015, 0.1), (0.5, 92, 0.022, 0.13), (0.63, 72, 0.018, 0.12), (0.74, 92, 0.024, 0.15), (0.86, 78, 0.016, 0.12)) if sg < 0 or q[0] < 0.36]:
            b.add(f"tspot{n}", cutout(on_tail, [(t + u, sg * a / 100 + v) for u, v in oval(w * 0.9, h, n=18)], 0.0045, 0.0105, 0.09), SPOT, "tail", fuse=False, surface="skin"); n += 1
    return tree


def add_face(b, tree):
    """The long smile laid right round the head, ticked at its ends; nostrils; the folds under the heavy lids."""
    def ring(a, z):
        d = np.array([math.sin(a), -math.cos(a), 0]); o = np.array([0, HEAD_C[1] + 0.02, z]); q = tree.ray_cast(tuple(o + d * 0.4), tuple(-d)); return np.array(q[0]) + np.array(q[1]) * 0.0012
    A = np.radians(np.linspace(-80, 80, 41)); R = np.interp(np.degrees(np.abs(A)), [0, 70, 80], [0.0050, 0.0050, 0.0020])
    b.add("smile", outward(tube([ring(a, float(smile_z(a))) for a in A], R, seg=8, per=2)), LINE, "head", fuse=False, surface="skin")
    for s in (1, -1):
        b.add(f"tick{s}", outward(tube([ring(s * math.radians(77), 0.262), ring(s * math.radians(82), 0.25), ring(s * math.radians(83), 0.236)], [0.002, 0.0046, 0.002], seg=7, per=3)), LINE, "head", fuse=False, surface="skin")
        p = ring(s * 0.16, 0.272); b.add(f"nostril{s}", ell(p, (0.0076, 0.0045, 0.0052), sub=2), LINE, "head", fuse=False, surface="skin")


LID = [(-1.0, 0.34), (-0.5, 0.40), (0.1, 0.40), (0.95, 0.30), (0.92, -0.1), (0.6, -0.55), (0.1, -0.74), (-0.45, -0.62), (-0.88, -0.2)]


def clodkaiser(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); add_crust(b); paints(b); tree = add_marks(b); add_crown(b, tree); add_face(b, tree)
    ob = build_worn(b, ("spot", "tspot"), voxel=0.0067, smooth=6, band=0.008, wband=0.05); ease(ob, {"tail": 0.5})                # its end lies on the ground: the tail follows its bone by half
    a = 0.62; d = np.array([math.sin(a), -math.cos(a), 0.0]); o = np.array([0, HEAD_C[1] + 0.02, 0.302]); q, m, *_ = tree.ray_cast(tuple(o + d * 0.4), tuple(-d))
    n = unit(*(np.array(m) * 0.6 + np.array([0.42, -0.8, 0.12])))

    eyes_of(b, tree, np.array(q), n, (0.0255, 0.0168), LID, [(None, INK, None), (oval(0.27, 0.32, (-0.10, 0.08), n=16), "#FFFFFF", None)], INK, brow=(0.12, 0.36), line=0.27, fine=0.008, rim=1.2)
    k.export(out)


if __name__ == "__main__":
    clodkaiser(*args())
