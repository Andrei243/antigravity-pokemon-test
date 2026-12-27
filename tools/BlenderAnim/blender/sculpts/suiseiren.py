# Suiseiren (No. 2245 of our own) sculpted again from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/suiseiren.py -- <the export's Suiseiren.glb> <out.glb>
# From its drawing and its three views, laid out in the pixels of the side one (S: along, down, and metres aside): a tall fine
# beast of deep blue and white on long legs, its neck arched, its flanks a lighter water with waves, bubbles and diamonds in
# it. A splash of water stands over its brow and holds a window of cut ice, the crest; behind that the water piles up into a
# mane, pours off the crown and streams away over the back in one broad band; and four more bands, its new feature, flow
# round it: a long pair that hangs in a loop before the breast and runs back along the flanks, a short pair thrown up from
# the shoulders. Its tail is raised, with a whale's flukes, and mist gives a little light at each foot.
# Water is made two ways: what piles up is one fused skin (splash), what flows is a band (stream), thin at its edges, whose
# broad side looks to the game's cameras and turns a little as it goes, its end torn into fingers.
# Joints: body (0, 0.021, 0.504), tail (0, 0.294, 0.546), head (0, -0.252, 0.63), leg (0.089, -0.189, 0.462), hind (0.089, 0.231, 0.462).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, inside, smoothstep, unit, spline, frames, tri, outward, sibling, args

r = sibling("raitenko"); Bird, Skin, cutout, steady, lay_eyes, lick = r.Bird, r.Skin, r.cutout, r.steady, r.lay_eyes, r.lick
ramp = sibling("glacirune").ramp

BLUE, BLUEDK, MIDB, LIGHT, WHITE, WHITE2 = "#3A62C4", "#2E50AC", "#4A86D6", "#6FB8EA", "#E2F0F8", "#C3D8EA"
WATER, PALEW, DEEPW, FOAM = "#8CC8EC", "#BFE3F5", "#5C9FD6", "#F2FAFF"
CLAW, NOSE, INK, MIST = "#7FA6D6", "#22355A", "#1B2A4C", "#9FDFFF"
Q = 0.00168


def S(X, Y, x=0.0):
    return np.array([x, (X - 275) * Q, (592 - Y) * Q])


HC, HS = S(92, 170), 0.0875


def h(x, y, z):
    return HC + np.array([x, y, z]) * HS


def hp(shape):
    return np.asarray(shape[0]) * HS + HC, shape[1]


# ==== the body =====================================================================================================================
def wave(y, amp=0.013, long=0.085):
    """The crest of the water on its side: round troughs, each crest leaning over to a point."""
    q = (y / long) % 1.0; return amp * (np.abs(np.sin(np.pi * q)) ** 0.6 * -1.6 + 1 + 0.5 * np.exp(-((q - 0.93) / 0.07) ** 2))


NECK = [S(158, 306), S(136, 256), S(124, 216), S(108, 186)]


def add_body(b):
    A = lambda n, s, bone="body", c=BLUE, **kw: b.add(n, s, c, bone, **kw)
    A("chest", ell(S(154, 314), (0.1, 0.108, 0.136))); A("breast", ell(S(118, 330), (0.08, 0.084, 0.112)), c=WHITE)
    V, F = tube([S(176, 322), S(255, 332), S(330, 320), S(396, 314)], [0.1, 0.099, 0.09, 0.09], seg=26, per=8); A("trunk", (V * (0.98, 1, 1), F)); A("rump", ell(S(394, 316), (0.098, 0.078, 0.084)))
    V, F = tube(NECK, [0.105, 0.081, 0.063, 0.056], seg=26, per=8); A("neck", (V * (0.92, 1, 1), F), "head")
    for s, sd in ((1, "R"), (-1, "L")):
        P = lambda X, Y, x, s=s: S(X, Y, x * s)
        A("foretop" + sd, tube([P(156, 320, 0.066), P(168, 385, 0.084), P(174, 428, 0.092)], [0.064, 0.053, 0.045], seg=20), c=MIDB); A("fore" + sd, tube([P(174, 424, 0.092), P(172, 480, 0.098), P(169, 530, 0.1), P(166, 562, 0.1)], [0.0455, 0.0345, 0.0295, 0.031], seg=20), "leg" + sd, MIDB)
        A("hindtop" + sd, tube([P(392, 320, 0.066), P(370, 372, 0.078), P(376, 418, 0.09)], [0.07, 0.067, 0.056], seg=20), c=MIDB); A("hind" + sd, tube([P(376, 414, 0.09), P(414, 466, 0.099), P(426, 502, 0.102), P(424, 556, 0.102)], [0.056, 0.0415, 0.0315, 0.0315], seg=20), "hind" + sd, MIDB)
    r.beast_paw(b, "paw", "leg{s}", WHITE, CLAW, (0.103, S(146, 0)[1], 0.0), (0.05, 0.06, 0.037), claws=0.8); r.beast_paw(b, "hpaw", "hind{s}", WHITE, CLAW, (0.105, S(406, 0)[1], 0.0), (0.047, 0.057, 0.034), claws=0.7)
    A("tail", tube([S(408, 312), S(446, 298, 0.004), S(478, 266, 0.01), S(489, 226, 0.016), S(474, 188, 0.022), S(455, 160, 0.026)], [0.062, 0.049, 0.037, 0.0305, 0.0245, 0.0185], seg=22, per=8), "tail")
    # the lighter water over shoulder, flank and thigh, its surface in waves under the back
    trunk = ["chest", "trunk", "rump", "fore", "hind"]; legs = ["fore", "hind"]
    def water(P):
        top = 0.478 + wave(P[:, 1], 0.015, 0.092) + 0.018 * np.cos(P[:, 1] * 9) - 0.12 * smoothstep(-0.2, -0.27, P[:, 1]); return inside(P[:, 2] - top, 0.005) * inside(0.03 - np.abs(P[:, 0]), 0.01)
    b.paint(water, LIGHT, on=trunk)
    b.paint(lambda P: smoothstep(0.345, 0.245, P[:, 2] + 0.25 * np.maximum(P[:, 1] - 0.17, 0)), MIDB, on=legs)
    b.paint(lambda P: 0.85 * smoothstep(0.27, 0.19, P[:, 2]) * smoothstep(0.2, 0.25, P[:, 1] - 0.0), BLUE, on=["hind", "fur"])
    line = lambda P, z, f=0.0: P[:, 2] - z - 0.009 * np.sin(62 * (np.abs(P[:, 0]) + 0.7 * P[:, 1] + f)) - 0.004 * np.sin(131 * (np.abs(P[:, 0]) - 0.5 * P[:, 1]))
    b.paint(lambda P: inside(line(P, 0.182), 0.004), FOAM, on=legs); b.paint(lambda P: inside(line(P, 0.17), 0.004), LIGHT, on=legs); b.paint(lambda P: inside(line(P, 0.112, 0.02), 0.004), WHITE, on=legs + ["paw", "hpaw"])
    # white: the belly, the hind of the rump and of the tail, the breast and the throat to a ragged edge
    b.paint(lambda P: inside(P[:, 2] - 0.362 - 0.018 * np.cos(P[:, 1] * 13) - 0.008 * tri(P[:, 1] / 0.04), 0.005), WHITE, on=["trunk", "chest", "rump"])
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.046 - 0.008 * tri(P[:, 2] / 0.04), 0.004) * inside(0.2 - P[:, 1], 0.006) * inside(P[:, 2] - 0.47, 0.01), WHITE, on=["rump", "trunk"])
    T = spline([S(408, 312), S(446, 298, 0.004), S(478, 266, 0.01), S(489, 226, 0.016), S(474, 188, 0.022), S(455, 160, 0.026)], n=50); G = np.gradient(T, axis=0); G /= np.linalg.norm(G, axis=1)[:, None]; O = np.stack([np.zeros(50), G[:, 2], -G[:, 1]], 1)
    def under(P):                                                         # the outer side of the tail's curve, to a point below the flukes
        j = ((P[:, None] - T[None]) ** 2).sum(2).argmin(1); t = j / 49; a = ((P - T[j]) * O[j]).sum(1) / np.interp(t, [0, 0.4, 1], [0.055, 0.035, 0.019]); return inside(np.interp(t, [0, 0.25, 0.68, 0.84], [-0.1, 0.25, 0.5, 1.3]) + 0.1 * tri(t * 5) - a, 0.09)
    b.paint(under, WHITE, on=["tail"])
    L = spline(NECK, n=60); G = np.gradient(L, axis=0); G /= np.linalg.norm(G, axis=1)[:, None]; K = np.stack([np.zeros(60), -G[:, 2], G[:, 1]], 1)
    def throat(P):
        j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); a = ((P - L[j]) * K[j]).sum(1) / np.interp(j / 59, [0, 0.35, 0.7, 1], [0.105, 0.081, 0.063, 0.056]); return inside(np.interp(j / 59, [0, 0.4, 0.8, 1], [0.28, 0.16, 0.12, 0.1]) + 0.16 * tri(P[:, 2] / 0.055) - a, 0.09)
    b.paint(throat, WHITE, on=["neck", "chest", "breast"]); b.paint(lambda P: 0.6 * smoothstep(-0.25, -0.8, ((P - L[((P[:, None] - L[None]) ** 2).sum(2).argmin(1)]) * K[((P[:, None] - L[None]) ** 2).sum(2).argmin(1)]).sum(1) / 0.07), BLUEDK, on=["neck"])


def add_fur(b, tree):
    """The breast's long white fur and the tufts behind the joints: locks fused with the hide, only their points off it."""
    n = 0
    def tuft(p, nr, d, L, w, c, bone, flick=0.3):
        nonlocal n
        d = np.array(d, float); d = unit(*(d - nr * (d @ nr) * 0.75)); b.add(f"fur{n}", lick([p - nr * w * 0.7 - d * L * 0.2, p + d * L * 0.25 - nr * w * 0.1, p + d * L * 0.66 + nr * w * 0.2, p + d * L * 1.15 + nr * L * flick], [w * 0.8, w * 1.05, w * 0.72, w * 0.12], nr, 0.62), c, bone); n += 1
    from mathutils import Vector
    cast = lambda o, d: (lambda q: (np.array(q[0]), np.array(q[1])) if q[0] is not None else (None, None))(tree.ray_cast(Vector(o), Vector(unit(*d))))
    for Y, X, L, w, step, off in ((394, 150, 0.066, 0.021, 24, 0), (346, 138, 0.07, 0.021, 30, 15)):
        for a in np.radians(np.arange(-72, 73, step) + off):
            d = np.array([math.sin(a), -math.cos(a), 0]); p, nr = cast(S(X, Y) + d * 0.4, -d)
            if p is not None:
                tuft(p, nr, (0.2 * math.sin(a), 0.12, -1), L * (0.9 + 0.35 * abs(math.sin(5 * a + Y))), w, WHITE, "body", flick=0.12)
    for s, sd in ((1, "R"), (-1, "L")):
        for bone, X, Y, x, L in (("leg" + sd, 230, 418, 0.096, 0.05), ("leg" + sd, 230, 440, 0.098, 0.045), ("hind" + sd, 500, 452, 0.1, 0.052), ("hind" + sd, 500, 474, 0.102, 0.046)):
            p, nr = cast(S(X, Y, x * s), (0, -1, 0))
            if p is not None:
                tuft(p, nr, (0.1 * s, 0.7, -1), L, 0.0165, MIDB if bone[0] == "l" else BLUE, bone, flick=0.4)


def add_marks(b, tree):
    """What drifts in the water of its side: diamonds and bubbles."""
    at = Skin(tree).side(); st = dict(fuse=False, mirror=True); y_ = lambda X: (X - 275) * Q; z_ = lambda Y: (592 - Y) * Q; dia = lambda X, Y, a, c, lean=0.1: [(y_(X) + a * lean, z_(Y) + c), (y_(X) + a, z_(Y) + c * 0.08), (y_(X) - a * lean, z_(Y) - c), (y_(X) - a, z_(Y) - c * 0.08)]
    for i, (X, Y, a, c, bone) in enumerate(((158, 352, 0.026, 0.047, "body"), (166, 398, 0.0125, 0.0205, "body"), (366, 350, 0.031, 0.056, "body"), (374, 409, 0.0155, 0.029, "body"))):
        b.add(f"diamond{i}", cutout(at, dia(X, Y, a, c), 0.0045, 0.012, 0.016), FOAM, bone, **st)
        if i == 2:
            b.add("diamondin", cutout(at, dia(X, Y, a * 0.62, c * 0.62), 0.0068, 0.012, 0.016), PALEW, bone, **st)
    disc = lambda X, Y, q, m=16: [(y_(X) + q * math.cos(t), z_(Y) + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
    for i, (X, Y, q, bone) in enumerate(((205, 356, 0.012, "body"), (228, 346, 0.0075, "body"), (262, 334, 0.0125, "body"), (290, 350, 0.0085, "body"), (318, 344, 0.0115, "body"), (392, 376, 0.0125, "body"), (346, 398, 0.0075, "body"), (388, 432, 0.011, "hind{s}"), (184, 458, 0.0085, "leg{s}"))):
        b.add(f"bubble{i}", cutout(at, disc(X, Y, q), 0.004, 0.012, 0.02), FOAM, bone, **st)
        if q > 0.0105:
            b.add(f"bubblein{i}", cutout(at, [(u - q * 0.1, v - q * 0.1) for u, v in disc(X, Y, q * 0.62)], 0.0065, 0.012, 0.02), LIGHT, bone, **st)


# ==== water that flows =============================================================================================================
OUTW = (0.74, -0.58, 0.34)


def stream(b, name, pts, width, face, bone, f=0.17, n=96, twist=(0, 0), mirror=False, deep=False):
    """A band of water: its middle line, half its breadth at each place, the way its broad side looks, and how far it turns
    along the way (degrees); clear, with a white light along its upper edge and a deeper shade under it."""
    P = spline(pts, n=n); t = np.linspace(0, 1, n); W = np.interp(t, np.linspace(0, 1, len(width)), width); T, A, B = frames(P, face=face); q = np.radians(np.interp(t, np.linspace(0, 1, len(twist)), twist))[:, None]; A, B = A * np.cos(q) + B * np.sin(q), B * np.cos(q) - A * np.sin(q)
    up = np.sign(A[:, 2] + 1e-9); flip = 1.0 if np.sum(A[:, 2]) > 0 else -1.0; a = np.concatenate([[1, 0.86, 0.6, 0.3, 0.08, -0.12, -0.45, -0.8, -1], [-0.8, -0.45, -0.12, 0.08, 0.3, 0.6, 0.86]]); side = np.r_[np.ones(9), -np.ones(7)]; seg = 16; V = []
    for i in range(n):
        th = np.maximum(f * W[i], min(0.0062, W[i] * 0.8)) * (1 - np.abs(a) ** 2.2) ** 0.62; V.append(P[i] + np.outer(a * W[i], A[i]) + np.outer(side * th + 0.2 * W[i] * (1 - a ** 2), B[i]))
    V = np.vstack(V + [P[:1] - T[:1] * W[0] * 0.4, P[-1:] + T[-1:] * W[-1] * 0.6]); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    u = np.repeat(t, seg); e = np.tile(a, n) * np.repeat(np.where(up == 0, 1, up), seg); C = ramp(e, [(-1, DEEPW), (-0.45, DEEPW), (-0.12, WATER), (0.08, WATER), (0.3, PALEW), (0.6, PALEW), (0.86, FOAM), (1, FOAM)])
    if deep:
        C = C * 0.94
    end = smoothstep(0.86, 0.97, u)[:, None]; C = C * (1 - end) + srgb(FOAM) * end; C = np.vstack([C, C[:1], srgb(FOAM)[None]]); b.add(name, outward((V, F)), None, bone, tint=np.clip(C, 0, 1), fuse=False, mirror=mirror, surface="skin"); return P, W, T, A, B


def finger(b, name, p, d, L, w, bone, bend=(0, 0, 0), mirror=False, c=PALEW):
    """A finger of water torn off an edge: drawn thin and held at its end in a round drop."""
    p, d, bend = np.array(p, float), unit(*d), np.array(bend, float); P = [p - d * L * 0.3, p + d * L * 0.15, p + d * L * 0.5 + bend * 0.35, p + d * L * 0.85 + bend * 0.85, p + d * L + bend]
    b.add(name, outward(tube(P, np.array([0.7, 1.1, 0.74, 0.9, 0.6]) * w, seg=10, per=4)), c, bone, fuse=False, mirror=mirror, surface="skin")


def add_streams(b):
    # the mane's band: out of the pile behind the crest, down behind the neck, up over the back in an arch and curled over at its end
    P, W, T, A, B = stream(b, "mane", [S(196, 118, 0.03), S(222, 164, 0.055), S(250, 196, 0.078), S(284, 188, 0.092), S(310, 146, 0.098), S(336, 100, 0.105), S(376, 68, 0.114), S(422, 62, 0.124), S(456, 84, 0.132), S(466, 118, 0.132), S(446, 138, 0.122), S(428, 126, 0.112)],
                           np.array([32, 33, 28, 19, 15, 23, 32, 31, 21, 15, 10, 3]) * Q, OUTW, "head", f=0.22, n=92, twist=(0, 0, 16, -30, 12, 6, -26, -10))
    for i, (j, e, d, L, w) in enumerate(((58, 1, (0.1, 1, 0.3), 0.085, 0.0095),)):
        q = P[j] + A[j] * W[j] * 0.75 * e * np.sign(A[j][2]); finger(b, f"lash{i}", q, d, L, w, "head", bend=(0, 0.012, -0.024))
    # the long pair: a loop before the breast, up over the shoulder, down along the flank, up and curled behind
    P, W, T, A, B = stream(b, "long", [S(72, 384, 0.002), S(74, 376, 0.05), S(94, 342, 0.112), S(126, 288, 0.158), S(160, 250, 0.182), S(198, 246, 0.19), S(238, 274, 0.194), S(280, 308, 0.197), S(326, 314, 0.196), S(366, 288, 0.192), S(402, 250, 0.186), S(440, 226, 0.178), S(480, 226, 0.168), S(508, 250, 0.158), S(506, 284, 0.15), S(480, 296, 0.146)],
                           np.array([10, 11, 14, 20, 24, 21, 14, 10, 14, 22, 25, 21, 13, 12, 9, 3]) * Q, (0.62, -0.72, 0.3), "body", mirror=True, n=100, twist=(0, 6, -6, 0, 34, -4, 0, -30, 0))
    for i, (j, e, d, L, w) in enumerate(((69, 1, (0.0, 0.85, 0.45), 0.08, 0.009),)):
        q = P[j] + A[j] * W[j] * 0.75 * e * np.sign(A[j][2]); finger(b, f"spray{i}", q, d, L, w, "body", bend=(0, 0.012, -0.006), mirror=True)
    # a second thread under the front loop, as water parts
    b.add("thread", outward(tube([S(120, 316, 0.146), S(92, 366, 0.112), S(74, 400, 0.055), S(70, 404, 0.0)], [0.004, 0.0085, 0.0095, 0.0095], seg=10, per=7)), PALEW, "body", fuse=False, mirror=True, surface="skin")
    # the short pair, thrown up from behind the shoulders
    P, W, T, A, B = stream(b, "short", [S(196, 286, 0.07), S(228, 268, 0.108), S(262, 262, 0.136), S(296, 240, 0.152), S(322, 204, 0.16), S(356, 184, 0.162), S(392, 188, 0.156), S(414, 212, 0.146), S(410, 236, 0.138)], np.array([9, 14, 20, 22, 17, 11, 17, 12, 3]) * Q, OUTW, "body", mirror=True, n=66, twist=(0, 4, 30, -6, -20))
    for i, (j, e, d, L, w) in enumerate(((40, 1, (0.0, 0.95, 0.3), 0.065, 0.0085),)):
        q = P[j] + A[j] * W[j] * 0.75 * e * np.sign(A[j][2]); finger(b, f"toss{i}", q, d, L, w, "body", bend=(0, 0.01, -0.008), mirror=True)


# ==== water that piles up ==========================================================================================================
def add_splash(b):
    """What stands over its brow and falls behind: one skin of water with arms thrown out of it."""
    A = lambda n, s: b.add(n, s, WATER, "head")
    A("cap", hp(ell((0, -0.04, 0.56), (0.66, 0.82, 0.4), rot=(14, 0, 0)))); A("brow", hp(tube([(0, -0.5, 0.62), (0, -0.82, 0.42), (0, -1.06, 0.14), (0, -1.2, -0.02)], [0.42, 0.29, 0.13, 0.05], seg=16)))
    V, F = tube([S(84, 126), S(116, 104, 0.004), S(156, 98, 0.012), S(192, 116, 0.026), S(216, 150, 0.048), S(236, 180, 0.066)], np.array([28, 39, 43, 40, 33, 24]) * Q, seg=24, per=8); A("pile", (V * (0.98, 1, 1) + (0, 0, 0), F))
    arms = lambda n, P, w, mirror=True: [A(f"{n}{s}", hp(tube(np.array(P) * (s, 1, 1), np.array(w), seg=12, per=5))) for s in ((1, -1) if mirror else (1,))]
    arms("horn", [(0.4, -0.5, 0.55), (0.72, -0.62, 0.95), (0.74, -0.46, 1.5), (0.86, -0.4, 1.95), (0.9, -0.42, 2.12)], [0.24, 0.17, 0.115, 0.12, 0.09])
    arms("limb", [(0.46, 0.05, 0.75), (0.86, 0.5, 1.2), (1.08, 1.05, 1.62), (1.3, 1.6, 2.1), (1.5, 2.05, 2.28), (1.62, 2.28, 2.2)], [0.26, 0.185, 0.145, 0.115, 0.125, 0.09]); arms("bough", [(0.5, -0.4, 0.5), (0.9, -0.16, 0.7), (1.2, 0.2, 0.82), (1.36, 0.42, 0.8)], [0.2, 0.135, 0.1, 0.09])
    for i, (a, d, L) in enumerate(((S(214, 92, 0.05), (0.45, 0.8, 0.4), 0.07), (S(236, 142, 0.085), (0.5, 0.85, -0.12), 0.07), (S(222, 210, 0.05), (0.2, 0.35, -0.9), 0.065))):
        a, d = np.array(a), unit(*d); A(f"jet{i}", tube([a - d * 0.045, a, a + d * L * 0.6 + (0, 0, -0.004), a + d * L + (0, 0.006, -0.012)], [0.021, 0.0135, 0.0095, 0.0105], seg=12, per=5))


def wet(ob, tones):
    """The pile's colours: by how its skin looks at the sky, with long lights that run back along it as it flows."""
    me = ob.data; P = np.array([v.co[:] for v in me.vertices]); M = np.array([v.normal[:] for v in me.vertices]); x = M @ unit(-0.25, -0.35, 0.9); L = spline([S(60, 140), S(84, 110), S(120, 82, 0.004), S(160, 74, 0.012), S(200, 96, 0.026), S(226, 140, 0.05), S(246, 186, 0.07)], n=80); C = ramp(x, tones)
    j = ((P[:, None] - L[None]) ** 2).sum(2).argmin(1); w = (P[:, 0] - L[j, 0]) / 0.07; s = np.sin(2 * math.pi * (1.55 * w + 0.22 * np.sin(j / 9.0))); back = P[:, 1] > S(104, 0)[1]
    a = (smoothstep(0.8, 0.93, s) * back * smoothstep(-0.2, 0.1, x))[:, None]; C = C * (1 - a) + srgb(FOAM) * a; a = (smoothstep(-0.78, -0.93, s) * back * smoothstep(-0.6, -0.3, x))[:, None] * 0.7; C = C * (1 - a) + srgb(DEEPW) * a
    loops = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", loops); me.color_attributes["Color"].data.foreach_set("color", np.concatenate([C[loops], np.ones((len(loops), 1))], 1).astype(np.float32).ravel())


def add_window(b):
    """The crest: a tall six-sided window of cut ice, thick in the bar, a ridge down its front and its back."""
    ez = unit(0, 0.33, 1); ex = np.array([1.0, 0, 0]); ey = np.cross(ez, ex); o = S(66, 134); out_ = np.array([(0, -0.012), (0.056, 0.045), (0.066, 0.152), (0.0, 0.226), (-0.066, 0.152), (-0.056, 0.045)]); inn = np.array([(0, 0.034), (0.026, 0.06), (0.034, 0.138), (0.0, 0.178), (-0.034, 0.138), (-0.026, 0.06)]); ri = (out_ + inn) / 2; at = lambda q, y: o + ex * q[0] + ez * q[1] + ey * y
    V, C, F = [], [], []
    for i in range(6):
        j = (i + 1) % 6
        for (a, ya), (e, ye), c in (((out_, -0.007), (ri, -0.021), "#E4F5FC"), ((ri, -0.021), (inn, -0.006), "#8CC4E6"), ((inn, -0.006), (inn, 0.006), "#5C9FD6"), ((inn, 0.006), (ri, 0.021), "#A9D8F0"), ((ri, 0.021), (out_, 0.007), "#C9E8F6"), ((out_, 0.007), (out_, -0.007), FOAM)):
            F.append(list(range(len(V), len(V) + 4))); V += [at(a[i], ya), at(a[j], ya), at(e[j], ye), at(e[i], ye)]; C += [np.clip(srgb(c) * (1.06 if i in (1, 2) else 0.94), 0, 1)] * 4
    b.add("window", outward((np.array(V), F)), None, "head", tint=np.array(C), fuse=False, surface="shell")


# ==== the head =====================================================================================================================
def add_head(b):
    A = lambda n, s, c, **kw: b.add(n, hp(s), c, "head", **kw)
    A("skull", ell((0, 0, 0.02), (0.84, 1.0, 0.82)), BLUE); A("snout", tube([(0, -0.55, -0.06), (0, -1.1, -0.26), (0, -1.54, -0.4)], [0.56, 0.41, 0.285], seg=18), BLUE); A("jaw", tube([(0, -0.15, -0.5), (0, -0.9, -0.64), (0, -1.4, -0.66)], [0.46, 0.31, 0.2], seg=16), WHITE); A("cheekw", ell((0.42, -0.28, -0.38), (0.4, 0.56, 0.36)), WHITE, mirror=True)
    # white below a line from the nose up over the cheek; the bridge stays blue, and a blue blot lies under the eye
    def pale(P):
        q = (P - HC) / HS; line = np.interp(q[:, 1], [-1.9, -1.4, -0.9, -0.45, 0.1, 0.5], [-0.3, -0.24, -0.1, -0.02, 0.06, -0.4]); return inside(q[:, 2] - line, 0.045) * inside(0.16 - np.abs(q[:, 0]) - np.clip(-0.42 - q[:, 2], 0, 1) * 3, 0.03) * inside(np.linalg.norm(q * (1, 0.6, 1), axis=1) - 1.5, 0.05)
    b.paint(pale, WHITE, on=["skull", "snout", "jaw", "cheekw"]); b.k.decal(h(0.62, -0.6, -0.27), unit(0.8, -0.58, -0.1), (0.032, 0.0145), BLUE, up=(-0.25, -0.35, 1), eps=0.003, rings=10, segs=40, mirror=True)
    A("nose", hull([(-0.22, -1.78, -0.23), (0.22, -1.78, -0.23), (0, -1.92, -0.5), (-0.15, -1.58, -0.07), (0.15, -1.58, -0.07), (0, -1.54, -0.03), (-0.17, -1.91, -0.33), (0.17, -1.91, -0.33), (0, -1.56, -0.45)], merge=1), NOSE, fuse=False, surface="shell")
    for s in (1, -1):
        A(f"lip{s}", outward(tube([(0.0, -1.81, -0.52), (0.13 * s, -1.68, -0.6), (0.27 * s, -1.34, -0.58), (0.38 * s, -0.98, -0.52), (0.47 * s, -0.74, -0.44)], [0.022, 0.03, 0.033, 0.03, 0.012], seg=8, per=5)), INK, fuse=False)
    for i, (x, y, z, d, L, w, c) in enumerate(((0.72, 0.0, -0.18, (0.55, 1, 0.1), 0.75, 0.17, WHITE), (0.68, -0.05, -0.45, (0.5, 1, -0.25), 0.72, 0.17, WHITE2), (0.52, -0.1, -0.68, (0.35, 1, -0.5), 0.62, 0.15, WHITE))):          # the white fur of its cheeks, swept back
        p, d = np.array((x, y, z)), unit(*d); A(f"ruff{i}", lick([p - d * 0.3, p + d * L * 0.25, p + d * L * 0.65, p + d * L + (0, 0, 0.05)], [w * 1.1, w, w * 0.6, 0.008], (1, -0.4, 0.2), 0.5), c, fuse=False, mirror=True)
    # great ears laid back and out, pale within
    root, d = np.array([0.58, 0.1, 0.36]), unit(0.74, 0.66, 0.44); f = np.array([0.55, -0.75, 0.1]); f = unit(*(f - d * (f @ d))); up = np.cross(d, f); up = up if up[2] > 0 else -up
    for nm, g, off, T in (("ear", 1.0, 0.0, (BLUE, BLUEDK)), ("earin", 0.7, 0.1, (WHITE2, "#9DB6DA"))):
        def lap(V):
            V = V.copy(); t = (V[:, 0] + 1) / 2; w = np.sin(np.pi * np.clip(t, 0.0, 1) ** 0.62) ** 0.9 + 0.3 * (1 - t) * (nm == "ear"); V[:, 2] *= np.maximum(w, 0.02); V[:, 1] *= 0.25 + 0.75 * np.clip(w, 0, 1); return V
        V, F = ell((0, 0, 0), (1, 1, 1), deform=lap, sub=3); t = (V[:, 0] + 1) / 2; L = 1.95 if nm == "ear" else 1.4; x = t * L + (0 if nm == "ear" else 0.24)
        P = root + np.outer(x, d) + np.outer(V[:, 2] * 0.5 * g + 0.05 * x ** 2, up) + np.outer(V[:, 1] * (0.13 if nm == "ear" else 0.08) + off, f); b.add(nm, outward(hp((P, F))), None, "head", tint=ramp(t, [(0, T[0]), (1, T[1])]), fuse=False, mirror=True)
    for i, (x, w) in enumerate(((0.35, 0.09), (0.62, 0.085))):           # fur at the ear's root
        p = root + d * x - up * 0.4 + f * 0.06; A(f"earfur{i}", lick([p - d * 0.1, p + d * 0.12 - up * 0.1, p + d * 0.28 - up * 0.36], [w * 1.5, w, 0.008], f, 0.6), BLUE, fuse=False, mirror=True)


def add_flukes(b):
    """A whale's flukes at the end of the tail: two broad lobes whose points turn up, blue behind, white before; turned a
    little about the tail so that neither camera sees them edge on."""
    o = S(452, 158, 0.027); c, s_ = math.cos(math.radians(16)), math.sin(math.radians(16)); ax, ay = np.array([c, s_, 0]), np.array([-s_, c, 0]); n, seg = 40, 20; t = np.linspace(0, 1, n)
    M = spline([(-82, 60, -9), (-73, 44, -3), (-52, 27, 2), (-26, 19, 2), (0, 13, 0), (26, 19, 2), (52, 27, 2), (73, 44, -3), (82, 60, -9)], n=n); H = np.interp(t, np.linspace(0, 1, 9), [1.0, 10, 18, 20, 15, 20, 18, 10, 1.0]); T = np.gradient(M[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; W = np.stack([-T[:, 1], T[:, 0]], 1); an = np.arange(seg) * 2 * math.pi / seg; V, C = [], []
    for i in range(n):
        u = np.cos(an) * H[i]; v = np.sin(an) * min(H[i] * 0.8, 6.0) * np.abs(np.sin(an)) ** 0.3; q = M[i, :2] + W[i] * u[:, None]; dip = np.where(u > 0, u * 0.35 * math.exp(-(M[i, 0] / 15) ** 2), 0)      # the notch between the lobes
        V.append(o + np.outer(q[:, 0], ax) * Q + np.outer(v + M[i, 2] - 0.0022 * q[:, 0] ** 2 * 0.35, ay) * Q + np.outer(q[:, 1] - dip, (0, 0, 1)) * Q); C.append(np.where((np.sin(an) < 0.12)[:, None], np.where((np.cos(an) > 0.55)[:, None], srgb(FOAM), srgb(WHITE)), srgb(BLUE)))
    V = np.vstack(V + [V[0].mean(0)[None], V[-1].mean(0)[None]]); C = np.vstack(C + [srgb(BLUE)[None], srgb(BLUE)[None]]); F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)] + [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    b.add("flukes", outward((V, F)), None, "tail", tint=C, fuse=False)


def add_mist(b):
    """A breath of mist behind each foot: a low bank of it and a curl that climbs from it, giving a little light."""
    for tag, bone, x, y in (("mf", "leg{s}", 0.158, -0.166), ("mh", "hind{s}", 0.156, 0.288)):
        o = np.array([x, y, 0.0]); K = dict(fuse=False, mirror=True, glow=MIST)
        for i, (p, q) in enumerate((((0, 0, 0.018), (0.02, 0.038, 0.018)), ((0.002, 0.034, 0.023), (0.016, 0.02, 0.019)))):
            b.add(f"{tag}bank{i}", ell(o + np.array(p), q, sub=3), MIST, bone, **K)
        P = [o + np.array(p) for p in ((0.0, 0.03, 0.035), (0.006, 0.05, 0.066), (0.006, 0.036, 0.1), (0.002, 0.008, 0.108), (0.0, 0.0, 0.086), (0.0, 0.014, 0.078))]; b.add(f"{tag}curl", outward(tube(P, [0.015, 0.0125, 0.0105, 0.0085, 0.0065, 0.003], seg=10, per=5)), MIST, bone, **K)
        P = [o + np.array(p) for p in ((0.0, -0.026, 0.026), (0.006, -0.04, 0.056), (0.004, -0.028, 0.085), (0.002, -0.036, 0.115))]; b.add(f"{tag}wisp", outward(tube(P, [0.013, 0.011, 0.0075, 0.001], seg=10, per=5)), MIST, bone, **K)


def ease(b, ob, parts, names, share):
    """Loose pieces whose names begin so shared out between head and body after the build: share(P) is the head's part, so
    that the long band bends as the head bows, where on one bone it would swing up like a pole."""
    at = len(b.k.surfaces[b.k.name][0]); head, body = ob.vertex_groups["head"], ob.vertex_groups["body"]
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith(names):
            for i, w in enumerate(np.round(share(p["V"]), 3).tolist()):
                head.remove([at + i]); body.remove([at + i])
                if w > 0.01:
                    head.add([at + i], w, "REPLACE")
                if w < 0.99:
                    body.add([at + i], 1 - w, "REPLACE")
        at += n


EYE = [(-1.0, -0.6), (-0.6, 0.05), (-0.05, 0.42), (0.5, 0.6), (1.0, 0.66), (0.86, 0.0), (0.45, -0.55), (-0.1, -0.76), (-0.6, -0.8)]


def look(u, v):
    q = np.hypot((u + 0.02) / 0.66, (v - 0.02) / 0.88); C = np.tile(srgb("#F4FAFF"), (len(u), 1)); C[q < 1] = srgb("#5E9CD0"); C[q < 0.55] = srgb(INK); C[np.hypot((u + 0.2) / 0.17, (v - 0.26) / 0.2) < 1] = 1; return C


def suiseiren(src, out):
    k = Kit(src, coat="fur"); b = Bird(k); far = lambda P: 1 - np.clip((P[:, 1] + 0.27) / 0.36, 0, 1) ** 0.9
    add_splash(b)
    def weigh(P, W, bi):
        s = far(P); W[:, bi["body"]] += W[:, bi["head"]] * (1 - s); W[:, bi["head"]] *= s; return W
    k.weigh = weigh; ob = b.build(voxel=0.0072, smooth=4, name="splash"); k.weigh = None
    wet(ob, [(-0.8, DEEPW), (-0.3, WATER), (0.35, WATER), (0.7, "#AAD8F2"), (0.95, "#C6E6F6")])
    add_body(b); add_head(b); tree = b.skin(0.0078)
    add_marks(b, tree); add_fur(b, tree); add_streams(b); add_window(b); add_flukes(b); add_mist(b)
    parts = [p for p in k.parts if not p["fuse"] and not p["carve"]]; ob = b.build(voxel=0.0085, smooth=4, band=0.005, wband=0.045); ease(b, ob, parts, ("mane", "lash"), far)
    V = []
    for s in (1, -1):
        n = unit(0.72 * s, -0.68, 0.1); V.append((steady(k, h(0.55 * s, -0.68, 0.12), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, V, (0.0325, 0.0225), EYE, look, BLUE, INK, rimwide=1.2, shut=1.0, line=0.17 if state == "Squeeze" else 0.21, rings=26, segs=84))
    k.export(out)


if __name__ == "__main__":
    suiseiren(*args())
