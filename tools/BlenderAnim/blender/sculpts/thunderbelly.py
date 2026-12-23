# Thunderbelly (No. 2939 of our own, grown from Bellibolt) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/thunderbelly.py -- <the export's Thunderbelly.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2939-Thunderbelly.jpg): Bellibolt grown into a storm toad: a hunched
# deep teal back with rows of warts and forked yellow veins, a wide sour mouth over a pale jaw, two great bulbs of eyes
# that shine yellow, two stalks between them, heavy arms that hang to webbed hands, squat legs on webbed feet, and where
# Bellibolt held its egg a drum of a belly, wound in ridges like a coil, yellow and grey, that turn in to one point; grey
# froth about its feet.
# Places are the sheet's side view's own pixels (px), its scale set by the export's height.
# To be imported: Globe (a ball with places on it, for eyes that are lamps in five states), coil (ridges wound over an
# ellipsoid into one point), froth (a bank of cloud with darker folds, in a mesh of its own).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, axes, outward, boxy, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
cast_on = sibling("pharaurum").cast_on
trace = sibling("colossurk").trace
states = sibling("raitenko").states

TEAL, TEALDK, TEALLT = "#1A5666", "#133F50", "#23707A"
JAW, JAWLT, SPOT = "#2F8E86", "#46A596", "#4FB0A0"
VEIN, YELLOW, YELLOWDK, GREY, GREYLT, NAVY = "#B7AE3E", "#D9B936", "#9C7F22", "#7D7F80", "#96989A", "#1C2F3A"
PAD, INK = "#C9AE3A", "#0C2028"
GLOW, GLOWLT, AMBER = "#FFD850", "#FFF7BE", "#EFA22C"
CLOUD, CLOUDLT, CLOUDDK = "#A9B5B9", "#C3CDD0", "#7C8A92"
K = 0.47 / 543


def px(X, Y, x=0.0):
    return np.array([x, (700 - X) * K, (667 - Y) * K])


# ==== the body ===============================================================================================================
def add_body(b):
    B = lambda n, c, r, col=TEAL, bone="body", rot=(0, 0, 0), **kw: b.add(n, ell(c, r, rot=rot, **kw), col, bone)
    B("back", px(658, 352), (0.124, 0.092, 0.15), rot=(6, 0, 0))
    B("hump", px(690, 255), (0.112, 0.092, 0.092))
    B("rump", px(668, 470), (0.118, 0.082, 0.08))
    B("chest", px(752, 300), (0.105, 0.062, 0.075), JAW)
    B("neck", px(752, 225), (0.1, 0.07, 0.07), bone="head")
    B("skull", px(792, 186), (0.1, 0.062, 0.047), bone="head", deform=boxy(2.3))
    B("snout", px(822, 184), (0.072, 0.034, 0.026), bone="head", rot=(-18, 0, 0))
    B("jaw", px(800, 236), (0.103, 0.06, 0.04), JAW, "head", deform=boxy(2.2))
    B("chin", px(806, 262), (0.078, 0.048, 0.036), JAW, "head")
    b.add("socket", ell(px(790, 160, 0.074), (0.046, 0.046, 0.045)), TEALDK, "head", mirror=True)
    b.add("delt", ell(px(716, 285, 0.112), (0.058, 0.056, 0.062), rot=(0, 18, 0)), TEAL, "body", mirror=True)
    b.add("thigh", ell(px(704, 480, 0.112), (0.07, 0.08, 0.084), rot=(-24, 0, 0)), TEAL, "body", mirror=True)
    b.add("knee", ell(px(742, 520, 0.124), (0.056, 0.052, 0.05)), TEAL, "leg{s}", mirror=True)
    b.add("shin", tube([px(735, 525, 0.122), px(716, 575, 0.122), px(708, 615, 0.12)], [0.054, 0.047, 0.04]), TEAL, "leg{s}", mirror=True)
    b.add("foot", ell(px(735, 640, 0.12), (0.04, 0.046, 0.022)), TEAL, "leg{s}", mirror=True)
    b.add("core", ell(DC, np.array(DR) - 0.004), NAVY, "body")
    # warts in rows down the spine and beside it
    rs = np.random.RandomState(3)
    for i, (X, Y) in enumerate(((694, 160), (664, 178), (634, 200), (608, 226), (590, 255), (575, 288), (565, 322), (560, 357), (562, 392), (570, 426))):
        b.add(f"wart{i}", ell(px(X, Y), (0.0165, 0.0165, 0.0175)), TEALDK, "body")
        for s in (1, -1):
            b.add(f"wartb{i}{s}", ell(px(X + 9 + 3 * (i % 2), Y + 10, s * (0.05 + 0.008 * rs.rand())), (0.0145, 0.0145, 0.0155), sub=3), TEALLT, "body", fuse=False, surface="skin")
    b.paint(lambda P: 0.75 * smoothstep(0.2, 0.06, P[:, 2]) * (P[:, 1] > -0.06), TEALDK, on=["back", "rump", "thigh"])
    b.paint(lambda P: 0.7 * smoothstep(0.06, 0.12, P[:, 1]) * inside(np.abs(P[:, 0]) - 0.07, 0.04), TEALDK, on=["back", "hump", "rump"])
    b.paint(lambda P: 0.55 * smoothstep(0.35, 0.42, P[:, 2]) * inside(np.abs(P[:, 0]) - 0.05, 0.03), TEALLT, on=["skull", "snout"])
    b.paint(lambda P: inside((P[:, 1] + 0.055) + 0.25 * (np.abs(P[:, 0]) - 0.08) + 0.012 * np.sin(P[:, 2] * 90), 0.006) * inside(P[:, 2] - (0.402 - 0.28 * (P[:, 1] + 0.14)), 0.004) * (P[:, 2] > 0.2) , JAW, on=["jaw", "chin", "neck", "chest", "back", "hump"])
    b.paint(lambda P: 0.6 * inside(np.hypot(P[:, 0] / 0.075, (P[:, 2] - 0.385) / 0.03) - 1, 0.4) * (P[:, 1] < -0.09), JAWLT, on=["jaw", "chin"])


# ==== the drum ===============================================================================================================
DC, DR = px(784, 420), (0.108, 0.08, 0.101)
EYE_OF = unit(0.34, -0.93, -0.16)                              # where the coil turns in, toward the front camera


def coil(c, r, d, arms, turns, reach, bulge, m=8, n=96, inner=0.05):
    """Ridges wound over an ellipsoid into one point along d: arms of them, each turns of the way round, out to reach (degrees
    from the point); gives each ridge's shape."""
    a, e = axes(d); c, r = np.array(c, float), np.array(r, float); d = unit(*d); R = math.radians(reach); out_ = []
    def at(f, th, l):
        v = d * np.cos(f)[..., None] + (a * np.cos(th)[..., None] + e * np.sin(th)[..., None]) * np.sin(f)[..., None]
        p = v / np.sqrt(((v / r) ** 2).sum(-1, keepdims=True)); q = p / r ** 2; return c + p + q / np.linalg.norm(q, axis=-1, keepdims=True) * np.asarray(l)[..., None]
    pitch = R / turns / arms                                   # the angle between two ridges next to each other
    for j in range(arms):
        t = np.linspace(0, 1, n); f = inner + (R - inner) * t; th = 2 * math.pi * (turns * t + j / arms)
        w = np.minimum(0.47 * pitch, 0.42 * f) * np.interp(t, [0, 0.04, 0.9, 1], [0.4, 1, 1, 0.15]); u = np.linspace(-1, 1, m)
        F0, TH = f[:, None] + w[:, None] * u[None], np.repeat(th[:, None], m, 1); h = bulge * np.sqrt(np.clip(1 - u ** 2, 0, 1))[None] * np.minimum(w / (0.47 * pitch), 1)[:, None]
        T, B = at(F0, TH, h), at(F0, TH, h * 0 - bulge * 0.7); V = np.vstack([T.reshape(-1, 3), B.reshape(-1, 3)]); o = n * m; F = []
        for i in range(n - 1):
            for k_ in range(m - 1):
                q = [i * m + k_, i * m + m + k_, i * m + m + k_ + 1, i * m + k_ + 1]; F += [q, [o + x for x in q[::-1]]]
            F += [[i * m, o + i * m, o + i * m + m, i * m + m], [i * m + m - 1, i * m + 2 * m - 1, o + i * m + 2 * m - 1, o + i * m + m - 1]]
        F += [[k_ + 1, o + k_ + 1, o + k_, k_] for k_ in range(m - 1)] + [[o - m + k_, 2 * o - m + k_, 2 * o - m + k_ + 1, o - m + k_ + 1] for k_ in range(m - 1)]
        out_.append((outward((V, F)), np.tile(np.abs(u), 2 * n)))
    return out_


def add_drum(b):
    for i, ((V, F), u) in enumerate(coil(DC, DR, EYE_OF, 8, 1.0, 104, 0.0078)):
        hi, mid, lo = ((YELLOW, "#C7A62E", YELLOWDK), (GREYLT, GREY, "#5A5E62"))[i % 2]
        b.add(f"ridge{i}", (V, F), None, "body", tint=ramp(u, [(0, hi), (0.55, mid), (1, lo)]), fuse=False, surface="shell")


# ==== marks ==================================================================================================================
def add_marks(b, tree):
    """Forked veins of yellow and flecks of pale green, written in the side view's pixels and cast from each side."""
    side = {s: cast_on(tree, (s, 0, 0)) for s in (1, -1)}; n = 0
    q = lambda s, X, Y: (s * (700 - X) * K, (667 - Y) * K)
    def vein(L, w, c=VEIN, sides=(1, -1)):
        nonlocal n
        for s in sides:
            P = np.array([q(s, X, Y) for X, Y in L]); W = np.interp(np.linspace(0, 1, len(L)), [0, 0.3, 0.75, 1], [0.25, 1, 0.8, 0.1]) * w; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1)
            O = [tuple(p + m * h) for p, m, h in zip(P, N, W)] + [tuple(p - m * h) for p, m, h in list(zip(P, N, W))[::-1]]
            b.add(f"vein{n}", cutout(side[s], O, 0.002, 0.006, 0.02), c, "body", fuse=False, surface="skin"); n += 1
    vein([(748, 168), (727, 178), (716, 196), (700, 208), (676, 214), (660, 232), (642, 250), (634, 268), (624, 280), (620, 300), (618, 318)], 0.0034)
    vein([(690, 178), (672, 190), (650, 196), (636, 208), (624, 226)], 0.003)
    vein([(603, 272), (596, 296), (590, 318), (596, 340), (606, 356), (618, 372)], 0.0036)
    vein([(684, 446), (692, 464), (706, 482), (720, 498), (728, 514)], 0.0034)
    vein([(660, 442), (662, 454), (666, 464)], 0.003)
    vein([(733, 243), (745, 248), (756, 256)], 0.0024)
    for i, (X, Y, r, c) in enumerate(((655, 212, 0.0058, SPOT), (642, 222, 0.0046, SPOT), (630, 246, 0.005, SPOT), (650, 256, 0.004, SPOT), (636, 285, 0.0062, SPOT), (622, 330, 0.0055, SPOT), (584, 368, 0.006, SPOT), (590, 398, 0.0056, SPOT), (582, 426, 0.005, SPOT), (640, 330, 0.004, SPOT), (672, 200, 0.004, SPOT),
                                    (712, 212, 0.004, SPOT), (600, 384, 0.0046, SPOT), (684, 455, 0.005, "#23707A"), (700, 436, 0.0042, SPOT))):
        for s in (1, -1):
            u, v = q(s, X, Y); O = [(u + r * math.cos(a) * 1.15, v + r * math.sin(a) * 0.95) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
            b.add(f"fleck{i}{s}", cutout(side[s], O, 0.0018, 0.005, 0.02), c, "body", fuse=False, surface="skin")
    # over the back, for the camera behind
    back = cast_on(tree, (0, 1, 0.12)); rs = np.random.RandomState(5)
    for i, (x, z, w) in enumerate(((0.05, 0.27, 0.007), (0.072, 0.245, 0.006), (0.058, 0.225, 0.0055), (0.08, 0.2, 0.0066), (0.062, 0.18, 0.005), (0.085, 0.165, 0.0056), (0.05, 0.2, 0.0045), (0.075, 0.29, 0.005))):
        for s in (1, -1):
            u = -s * x + rs.uniform(-0.004, 0.004); O = [(u + w * math.cos(a) * 0.8, z + w * math.sin(a) * 1.15) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
            b.add(f"backfleck{i}{s}", cutout(back, O, 0.0018, 0.005, 0.02), VEIN if i % 4 == 2 else SPOT, "body", fuse=False, surface="skin")
    for i, L in enumerate(([(0.05, 0.42), (0.062, 0.395), (0.052, 0.37), (0.068, 0.345), (0.06, 0.32), (0.072, 0.3)],)):
        for s in (1, -1):
            P = np.array([(-s * x, z) for x, z in L]); W = np.array([0.001, 0.0034, 0.0036, 0.0034, 0.003, 0.0006]); O = [(p[0] + h, p[1]) for p, h in zip(P, W)] + [(p[0] - h, p[1]) for p, h in list(zip(P, W))[::-1]]
            b.add(f"backvein{i}{s}", cutout(back, O, 0.002, 0.006, 0.02), VEIN, "body", fuse=False, surface="skin")
    # the brow's crackle and the chest's flecks, from ahead
    front = cast_on(tree, (0.1, -0.75, 0.65))
    for i, L in enumerate(([(-0.012, 0.055), (0.004, 0.046), (-0.004, 0.034), (0.014, 0.024), (0.008, 0.012), (0.024, 0.002)], [(0.018, 0.052), (0.028, 0.04), (0.022, 0.03), (0.036, 0.02)])):
        P = np.array(L) * 0.9 + (0.002, 0.258); W = np.interp(np.linspace(0, 1, len(L)), [0, 0.4, 1], [0.0008, 0.0026, 0.0006]); O = [(p[0] + h, p[1] + h * 0.4) for p, h in zip(P, W)] + [(p[0] - h, p[1] - h * 0.4) for p, h in list(zip(P, W))[::-1]]
        b.add(f"crackle{i}", cutout(front, O, 0.002, 0.006, 0.02), VEIN, "head", fuse=False, surface="skin")
    ahead = cast_on(tree, (0, -1, 0))
    for i, (x, z, w, h) in enumerate(((0.062, 0.312, 0.0075, 0.0032), (0.044, 0.306, 0.006, 0.0028), (0.075, 0.302, 0.005, 0.0024), (-0.06, 0.312, 0.0075, 0.0032), (-0.044, 0.306, 0.0055, 0.0028), (-0.076, 0.303, 0.005, 0.0024))):
        O = [(x + w * math.cos(a), z + h * math.sin(a) + w * math.cos(a) * (0.35 if x > 0 else -0.35)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        b.add(f"chestfleck{i}", cutout(ahead, O, 0.002, 0.005, 0.02), VEIN, "body", fuse=False, surface="skin")


def add_face(b, tree):
    """The wide sour mouth, the nostrils and the two stalks."""
    P = []
    for a in np.linspace(-72, 72, 33):
        q = math.radians(a); d = Vector((math.sin(q), -math.cos(q), 0)); z = 0.4005 - 0.0165 * (abs(a) / 72) ** 2.6 - 0.002 * math.cos(q * 5); o = Vector((0, -0.06, z)); h = tree.ray_cast(o + d * 0.3, -d); P.append(np.array(h[0]) + np.array(h[1]) * 0.0004)
    P = np.array(P); t = np.linspace(-1, 1, 33); b.add("mouth", outward(tube(P, 0.0046 - 0.0026 * np.abs(t) ** 4, seg=8, per=1)), INK, "head", fuse=False, surface="skin")
    for s in (1, -1):
        h = tree.ray_cast(Vector((0.02 * s, -0.5, 0.424)), Vector((0, 1, 0))); b.add(f"nostril{s}", ell(np.array(h[0]), (0.0055, 0.003, 0.003), rot=(0, 24 * s, 0), sub=2), INK, "head", fuse=False)
        q = [px(794, 146, 0.022 * s), px(797, 134, 0.024 * s), px(796, 126, 0.027 * s), px(790, 121, 0.031 * s)]
        b.add(f"stalk{s}", outward(tube(q, [0.0058, 0.0046, 0.0045, 0.0045], seg=9, per=3)), TEAL, "head", fuse=False, surface="skin"); b.add(f"stalktip{s}", ell(q[3] + (0.0015 * s, 0.001, 0.001), (0.0078, 0.007, 0.0066), sub=2), PAD, "head", fuse=False, surface="skin")


# ==== the arms and the feet ==================================================================================================
def digit(b, name, P, r, bone):
    """A round finger or toe that swells at its end, a yellow pad on its back."""
    b.add(name, outward(tube(P, [r, r * 0.86, r * 0.92, r * 1.14], seg=12, per=4)), TEAL, bone, fuse=False, surface="skin")


def web(b, name, tops, root, bone, dip=0.42):
    """The yellow skin between a hand's fingers: a thin fan from the palm to each finger's end, its hem drawn in between them."""
    V, F = [], []; T = np.array(tops, float); root = np.array(root, float); nr = unit(*np.cross(T[1] - T[0], root - T[0])) * 0.0028; hem = []
    for i in range(len(T) - 1):
        for f in np.linspace(0, 1, 7)[: 7 if i == len(T) - 2 else 6]:
            p = T[i] + (T[i + 1] - T[i]) * f; hem.append(p + (root - p) * dip * math.sin(math.pi * f))
    V = np.array([root + nr] + [h + nr for h in hem] + [root - nr] + [h - nr for h in hem]); m = len(hem); o = m + 1
    for i in range(1, m):
        F += [[0, i, i + 1], [o, o + i + 1, o + i], [i, o + i, o + i + 1, i + 1]]
    F += [[0, o, o + 1, 1], [m, o + m, o, 0]]
    b.add(name, outward((V, F)), PAD, bone, fuse=False, surface="skin")


def add_hands(b):
    H = px(788, 470, 0.176)                                            # the hands are grown about the wrist: they are the drawing's, a sixth of its height
    for s in (1, -1):
        sd = "R" if s > 0 else "L"; m = np.array([s, 1, 1.0]); bone = f"arm{sd}"; W, T = px(800, 482, 0.176), []
        for j, (e, n_) in enumerate((((788, 541, 0.196), (0.9, -0.2)), ((813, 546, 0.176), (0.6, -0.7)), ((838, 530, 0.152), (0.3, -0.9)), ((843, 487, 0.136), (0.0, -1)))):
            E = H + (px(*e) - H) * 1.28; k_ = W + (E - W) * 0.3; P = [W, k_ + (0.002, -0.004, 0), (k_ + E) / 2 + (0.004, -0.006, 0), E]; digit(b, f"finger{sd}{j}", np.array(P) * m, 0.0142, bone); T.append((k_ + (E - k_) * 0.8) * m)
            d = unit(n_[0], n_[1], 0.1) * m; b.add(f"pad{sd}{j}", ell(E * m + d * 0.0095, (0.0102, 0.0102, 0.0112), sub=3), PAD, bone, fuse=False, surface="skin")
        web(b, f"web{sd}", T, W * m, bone)


def add_toes(b):
    for s in (1, -1):
        sd = "R" if s > 0 else "L"; m = np.array([s, 1, 1.0]); bone = f"leg{sd}"; W, T = px(742, 646, 0.12), []
        for j, (x, y) in enumerate(((0.082, -0.088), (0.116, -0.108), (0.15, -0.1), (0.172, -0.068))):
            E = np.array([x, y, 0.0125]); P = [W, W + (E - W) * 0.4 + (0, 0, 0.002), W + (E - W) * 0.72, E]; digit(b, f"toe{sd}{j}", np.array(P) * m, 0.0128, bone); T.append((W + (E - W) * 0.82) * m * (1, 1, 1) + (0, 0, -0.004))
            b.add(f"toepad{sd}{j}", ell((E + (0, 0, 0.0085)) * m, (0.0085, 0.0095, 0.007), sub=2), PAD, bone, fuse=False, surface="skin")
        web(b, f"footweb{sd}", T, W * m + (0, 0, -0.012), bone)


def add_arms(b):
    """The heavy arms, a mesh of their own so that they never web to the drum: they leave the shoulder on the body and hang from the elbow."""
    A = [px(712, 280, 0.12), px(706, 335, 0.156), px(722, 385, 0.182), px(762, 432, 0.187), px(794, 470, 0.178)]
    b.add("upper", tube(A[:3], [0.056, 0.053, 0.047]), TEAL, "body", mirror=True); b.add("fore", tube(A[2:], [0.047, 0.048, 0.038]), TEAL, "arm{s}", mirror=True)
    b.add("palm", ell(px(803, 487, 0.174), (0.034, 0.041, 0.037), rot=(-20, 0, 0)), TEAL, "arm{s}", mirror=True)
    b.paint(lambda P: 0.7 * smoothstep(0.02, -0.02, np.abs(P[:, 0]) - 0.155 - 0.25 * (P[:, 1] + 0.05)) * smoothstep(0.31, 0.27, P[:, 2]) * smoothstep(0.17, 0.21, P[:, 2]), JAW, on=["upper", "fore"])
    tree = b.skin(0.0062); q = lambda X, Y: ((700 - X) * K, (667 - Y) * K)
    for s in (1, -1):
        at = cast_on(tree, (s, -0.0, 0)); sd = "R" if s > 0 else "L"
        for i, (X, Y, r) in enumerate(((750, 264, 0.007), (738, 262, 0.004), (730, 283, 0.0045), (744, 258, 0.003), (755, 270, 0.0035), (740, 352, 0.0055), (748, 366, 0.0056), (730, 372, 0.0045), (712, 310, 0.0035), (756, 432, 0.005), (784, 478, 0.004))):
            u, v = q(X, Y); O = [(s * u + r * math.cos(a), v + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]; b.add(f"armfleck{sd}{i}", cutout(at, O, 0.0018, 0.005, 0.02), SPOT, f"arm{sd}" if Y > 380 else "body", fuse=False, surface="skin")
        for i, (L, w) in enumerate((([(761, 383), (763, 398), (772, 410), (784, 428)], 0.0034), ([(744, 404), (751, 409), (757, 413)], 0.0036), ([(671, 381), (679, 386), (686, 395)], 0.004))):
            P = np.array([(s * q(*p)[0], q(*p)[1]) for p in L]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); W = w * np.interp(np.linspace(0, 1, len(L)), [0, 0.35, 0.8, 1], [0.2, 1, 0.7, 0.1])
            if i < 2:
                b.add(f"armvein{sd}{i}", cutout(at, [tuple(p + n_ * h) for p, n_, h in zip(P, N, W)] + [tuple(p - n_ * h) for p, n_, h in list(zip(P, N, W))[::-1]], 0.002, 0.006, 0.02), VEIN, f"arm{sd}", fuse=False, surface="skin")
    add_hands(b)
    parts = [p for p in b.k.parts if not p["fuse"]]; ob = b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.045, name="arms")
    follow(b, ob, parts, ("armfleck", "armvein"), "arms")


def follow(b, ob, parts, names, surface):
    """Loose marks whose names begin so take the weights of the skin of the mesh named surface (which ob is), point by point."""
    P, _, W = b.k.surfaces[surface]; kd = KDTree(len(P))
    for i, p in enumerate(P.tolist()):
        kd.insert(p, i)
    kd.balance(); at = len(P); G = [ob.vertex_groups[n] for n in b.k.bones]
    for p in parts:
        n = len(p["V"])
        if p["name"].startswith(names):
            for q in ob.vertex_groups:
                q.remove(list(range(at, at + n)))
            for i, q in enumerate(p["V"].tolist()):
                w = W[kd.find(q)[1]]; top = np.argsort(-w)[:4]; s = w[top].sum()
                for j in top.tolist():
                    if w[j] / s > 0.01:
                        G[j].add([at + i], float(w[j] / s), "REPLACE")
        at += n


# ==== the froth ==============================================================================================================
def froth(b, name, puffs, bone, voxel, tones=(CLOUDDK, CLOUD, CLOUDLT)):
    """A bank of cloud: puffs is [(place, radius)...], run together, their folds darker and their tops lit; a mesh of its own."""
    for i, (c, r) in enumerate(puffs):
        b.add(f"puff{i}", ell(c, (r, r, r * 0.92), sub=3), tones[1], bone)
    C, R = np.array([p[0] for p in puffs]), np.array([p[1] for p in puffs])
    def fold(P):
        D = np.sort(np.linalg.norm(P[:, None] - C[None], axis=2) / R[None], axis=1); return 0.75 * inside(D[:, 1] - D[:, 0] - 0.05, 0.09)
    b.paint(lambda P: 0.75 * smoothstep(0.25, 0.8, (lambda D: ((P - C[D.argmin(1)]) / R[D.argmin(1)][:, None]) @ unit(0.25, -0.35, 0.9))(np.linalg.norm(P[:, None] - C[None], axis=2) / R[None])), tones[2]); b.paint(fold, tones[0]); b.paint(lambda P: 0.6 * smoothstep(0.022, 0.0, P[:, 2]), tones[0])
    b.build(voxel=voxel, smooth=3, band=0.01, name=name)


def add_froth(b):
    Z = lambda x, y, r, z=None: ((x, y, (r * 0.8 if z is None else z)), r)
    froth(b, "froth", [Z(-0.2, 0.0, 0.034), Z(-0.19, 0.05, 0.043), Z(-0.14, 0.092, 0.04), Z(-0.212, 0.032, 0.028, 0.072), Z(-0.178, 0.07, 0.033, 0.092), Z(-0.142, 0.082, 0.025, 0.085), Z(-0.202, 0.058, 0.02, 0.105), Z(-0.09, 0.114, 0.031), Z(-0.045, 0.124, 0.025), Z(-0.214, -0.05, 0.03), Z(-0.21, -0.092, 0.024), Z(-0.19, -0.124, 0.017), Z(-0.162, -0.145, 0.012), Z(-0.136, -0.158, 0.0078),
                       Z(0.018, 0.122, 0.028), Z(0.062, 0.11, 0.033), Z(0.1, 0.088, 0.029), Z(0.082, 0.1, 0.021, 0.062), Z(0.15, 0.07, 0.031), Z(0.192, 0.045, 0.032), Z(0.172, 0.058, 0.024, 0.062), Z(0.212, 0.008, 0.024), Z(0.218, -0.028, 0.017), Z(0.214, -0.056, 0.0115), Z(0.202, -0.078, 0.0075)], "root", 0.0082)


# ==== the eyes: two lamps ====================================================================================================
class Globe:
    """A ball with places on it: at(u, v, lift) is u radians aside of its middle (outward) and v up, seen along d, on the side s."""

    def __init__(self, c, r, d, s=1):
        m = np.array([s, 1, 1.0]); self.c, self.r, self.d = np.array(c, float) * m, r, unit(*d) * m; self.up = unit(*(np.array([0, 0, 1.0]) - self.d * self.d[2])); self.x = np.cross(self.up, self.d) * s; self.s = s

    def at(self, u, v, l):
        u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); q = self.d * (np.cos(v) * np.cos(u))[..., None] + self.x * (np.cos(v) * np.sin(u))[..., None] + self.up * np.sin(v)[..., None]
        return self.c + q * (self.r + l)[..., None]

    def ball(self, big=1.0, sub=4):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=sub); return (V * self.r * big + self.c, F), np.degrees(np.arccos(np.clip(V @ self.d, -1, 1))), V


def lay_eyes(b):
    G = [Globe(px(799, 160, 0.0835), 0.0375, (0.66, -0.73, 0.17), s) for s in (1, -1)]
    lid = [(-1.45, -1.3), (1.45, -1.3), (1.45, 1.3), (-1.45, 1.3)]
    def lay(state):
        for g_ in G:
            tag = "R" if g_.s > 0 else "L"; shp, a, V = g_.ball(sub=3 if state in ("Shut", "Squeeze", "Smile") else 4)
            if state in ("Open", "Fierce"):
                gl = unit(*(g_.d + g_.x * 0.32 + g_.up * 0.42)); h = np.degrees(np.arccos(np.clip(V @ gl, -1, 1)))
                C = ramp(a, [(0, GLOWLT), (16, "#FFEB8C"), (38, GLOW), (56, "#F9BC3A"), (72, AMBER)]); q = smoothstep(13, 8, h)[:, None]; C = C * (1 - q) + np.ones(3) * q
                b.add(f"lamp{tag}", shp, None, "head", tint=C, fuse=False, glow=GLOW)
                if state == "Fierce":
                    O = [(-1.5, 0.02), (-0.9, 0.12), (0.0, 0.33), (0.9, 0.58), (1.5, 0.72), (1.5, 1.45), (0, 1.5), (-1.5, 1.45)]; b.add(f"lid{tag}", cutout(g_.at, O, 0.0042, 0.007, 0.16), TEAL, "head", fuse=False, surface="skin")
                    E = np.array(O[:5]); E = spline([(*p, 0) for p in E], n=17)[:, :2]; b.add(f"brow{tag}", outward(tube(g_.at(E[:, 0], E[:, 1], np.full(17, 0.0035)), np.full(17, 0.0034), seg=7, per=1)), TEALDK, "head", fuse=False, surface="skin")
                continue
            b.add(f"shut{tag}", shp, TEALLT, "head", fuse=False, surface="skin"); u = np.linspace(-0.92, 0.92, 21)
            L = [(u, {"Shut": -0.2 - 0.3 * (1 - (u / 0.92) ** 2), "Smile": -0.22 + 0.5 * (1 - (u / 0.92) ** 2)}.get(state, 0))] if state != "Squeeze" else [(u * 0.85, 0.42 * (u / 0.92 + 1) / 2), (u * 0.85, -0.42 * (u / 0.92 + 1) / 2)]
            for i, (x, v) in enumerate(L):
                b.add(f"line{tag}{i}", outward(tube(g_.at(x, v, np.full(21, 0.0008)), 0.0042 * np.interp(np.linspace(0, 1, 21), [0, 0.2, 0.8, 1], [0.35, 1, 1, 0.35]), seg=8, per=1)), GLOW, "head", fuse=False, glow=GLOW)
    return lay


def thunderbelly(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); tree = b.skin(0.0062)
    add_marks(b, tree); add_face(b, tree); add_drum(b); add_toes(b)
    b.build(voxel=0.0062, smooth=4, band=0.006, wband=0.045)
    states(b, lay_eyes(b))
    add_arms(b); add_froth(b)
    k.export(out)


if __name__ == "__main__":
    thunderbelly(*args())
