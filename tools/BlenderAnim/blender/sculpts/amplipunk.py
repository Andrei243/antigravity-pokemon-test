# Amplipunk (No. 2849 of our own, grown from Toxtricity) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/amplipunk.py -- <the export's Amplipunk.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2849-Amplipunk.jpg) and its three views: Toxtricity as a headliner: a
# tall purple lizard of a punk, chest out, knees bent, with a mohawk of six lit yellow spikes, horns and studs round its
# jaw, cyan eyes under a scowl; a rack of lit strings, yellow to cyan, stretched down its breast between two bridges, and
# its new feature, a second set on its back, two bundles of lit cables that leap from the nape and run down to the hips;
# a loudspeaker on each shoulder, forearms and thighs flamed in yellow and blue, a row of thorns down each forearm, and a
# thick tail that swings out to +X and up through three steel amplifiers.
# The marks are traced in the drawing's own pixels and cast on the body from where the drawing looks (Traced).
# For others: Traced, spiky (a ridged flat-faced spike), crate (a loudspeaker's box with its grille), clawed (a long hand).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, torus, srgb, inside, smoothstep, unit, spline, outward, sibling, args

Golem = sibling("regimonolith").Golem
ex = sibling("excavabbit"); eyes_of, lit, ramp = ex.eyes_of, ex.lit, ex.ramp
cutout = sibling("totemsight").cutout
seen = sibling("dryadeon").seen
cling = sibling("prismaria").cling

PURPLE, DEEP, LILAC, PANEL = "#563A7C", "#3C265C", "#80569C", "#34274A"
YELLOW, BLUE, IVORY = "#F2DE34", "#2B86E8", ("#C9BE98", "#A2977A", "#6F6554")
STEEL = ("#A79FB0", "#83788E", "#5B5168")
CYAN, HOT, INK = "#27E4EA", "#FFF27A", "#1B1228"
LIT = (0.2, 0.5, 0.5)
S, X0, Z0 = 0.001046, 430, 1005                                           # the drawing's pixels in the model's measure
VIEW = 30.0


class Traced:
    """Outlines traced on an enlarged cut of the drawing (its corner, its factor), cast on a surface from the drawing's side."""

    def __init__(self, b, tree, corner, factor=3.0, shift=(0.0, 0.0)):
        a = math.radians(VIEW); self.b, self.o, self.f, self.d = b, corner, factor, shift; self.at = seen(tree, (0, 0, 0), (math.sin(a), -math.cos(a), 0)); self.n = 0

    def px(self, P):
        return [((self.o[0] + x / self.f - X0) * S + self.d[0], (Z0 - self.o[1] - y / self.f) * S + self.d[1]) for x, y in P]

    def __call__(self, name, P, colour, bone, lift=0.0032, mirror=True, glow=None, fine=0.013):
        self.n += 1
        self.b.add(f"{name}{self.n}", cutout(self.at, self.px(P), lift, 0.007, fine), colour, bone, fuse=False, mirror=mirror, glow=glow, surface="skin")


class Sleeve(Traced):
    """The same wrapped round a limb: how far a place lies aside of the limb's axis in the drawing is how far round it goes."""

    def __init__(self, b, tree, corner, A, B, r, factor=3.0, shift=(0.0, 0.0)):
        super().__init__(b, tree, corner, factor, shift); A, B = np.array(A, float), np.array(B, float); a = math.radians(VIEW); x, d = np.array([math.cos(a), math.sin(a), 0]), np.array([math.sin(a), -math.cos(a), 0])
        def at(u, v, l):
            P = []
            for p, z, h in zip(np.ravel(u), np.ravel(v), np.ravel(np.broadcast_to(l, np.shape(u)))):
                c = A + (B - A) * (z - A[2]) / (B[2] - A[2]); q = np.clip((p - c @ x) / r, -2.6, 2.6); e = d * math.cos(q) + x * math.sin(q); t = tree.ray_cast(tuple(c + e * 0.12), tuple(-e))
                P.append((np.array(t[0]) if t[0] is not None else c + e * r) + e * h)
            return np.array(P)
        self.at = at


def spiky(b, name, p, tip, w, bone, tones, face=(0.5, -0.86, 0.1), mirror=False, seed=0, bow=0.0):
    """A spike of four faces from a broad root to its point, a ridge down each side."""
    p, tip = np.array(p, float), np.array(tip, float); d = unit(*(tip - p)); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); L = np.linalg.norm(tip - p); m = p + (tip - p) * 0.45 + s * L * bow
    P = [p + s * w, p - s * w, p + f * w * 0.75, p - f * w * 0.75, m + s * w * 0.62, m - s * w * 0.62, m + f * w * 0.5, m - f * w * 0.5, tip]
    if mirror:
        b.pair(name, lambda g, q: hull([v * (g, 1, 1) for v in P], merge=5), tones, bone, seed, surface="shell", wild=0.02)
    else:
        b.stone(name, hull(P, merge=5), tones, bone, seed, surface="shell", wild=0.02)


# ==== the body ================================================================================================================
def add_body(b):
    B = lambda n, c, r, col=PURPLE, bone="body", rot=(0, 0, 0): b.add(n, ell(c, r, rot=rot), col, bone)
    b.add("spine", tube([(0, 0.030, 0.355), (0, 0.022, 0.42), (0, 0.004, 0.49), (0, -0.012, 0.565), (0, -0.006, 0.63), (0, -0.012, 0.69)], [0.068, 0.066, 0.064, 0.078, 0.074, 0.052], seg=20), PURPLE, "body")
    B("chest", (0, -0.030, 0.590), (0.104, 0.070, 0.074)); B("ribs", (0, -0.012, 0.525), (0.084, 0.064, 0.070)); B("pelvis", (0, 0.022, 0.375), (0.080, 0.066, 0.052)); B("back", (0, 0.030, 0.615), (0.092, 0.050, 0.070))
    b.add("pec", ell((0.046, -0.062, 0.588), (0.050, 0.036, 0.046), rot=(0, 12, -10)), PURPLE, "body", mirror=True)
    b.add("neck", tube([(0, -0.004, 0.655), (0, -0.026, 0.705), (0, -0.040, 0.765)], [0.064, 0.054, 0.052], seg=18), PURPLE, "body")
    b.add("delt", ell((0.128, -0.006, 0.652), (0.046, 0.046, 0.052), rot=(0, -20, 0)), PURPLE, "arm{s}", mirror=True)
    # the legs: long thighs thrown forward to a bent knee, the heel high behind, the foot long and flat
    b.add("thigh", tube([(0.052, 0.018, 0.385), (0.086, -0.008, 0.320), (0.112, -0.040, 0.245)], [0.068, 0.062, 0.046], seg=18), PURPLE, "leg{s}", mirror=True)
    b.add("shin", tube([(0.112, -0.040, 0.245), (0.122, 0.000, 0.175), (0.126, 0.040, 0.105)], [0.046, 0.042, 0.030], seg=16), PURPLE, "leg{s}", mirror=True)
    b.add("foot", tube([(0.126, 0.042, 0.105), (0.130, 0.010, 0.060), (0.136, -0.040, 0.032), (0.140, -0.072, 0.026)], [0.031, 0.034, 0.033, 0.024], seg=16), PURPLE, "leg{s}", mirror=True)
    for i, (dx, dy) in enumerate(((-0.040, -0.082), (0.002, -0.100), (0.044, -0.086))):
        b.add(f"toe{i}", tube([(0.138 + dx * 0.45, -0.050, 0.026), (0.138 + dx * 0.95, -0.050 + dy * 0.62, 0.022)], [0.021, 0.0205], seg=12), PURPLE, "leg{s}", mirror=True)
    # the arms, held off the sides, elbows out, forearms heavy
    b.add("upper", tube([(0.130, -0.004, 0.648), (0.170, 0.016, 0.585), (0.196, 0.026, 0.522)], [0.043, 0.040, 0.036], seg=16), PURPLE, "arm{s}", mirror=True)
    b.add("fore", tube([(0.196, 0.026, 0.522), (0.214, 0.004, 0.455), (0.224, -0.026, 0.375)], [0.037, 0.044, 0.030], seg=16), PURPLE, "arm{s}", mirror=True)
    # the tail: out of the hips, low, round to +X and up
    b.add("tail", tube([(0, 0.050, 0.385), (0.020, 0.125, 0.300), (0.080, 0.215, 0.232), (0.170, 0.290, 0.225), (0.238, 0.318, 0.290), (0.262, 0.318, 0.375)], [0.060, 0.056, 0.050, 0.046, 0.041, 0.037], seg=18), PURPLE, "tail")
    b.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 2], [0.33, 0.37, 0.44, 0.50, 0.53, 0.59, 0.62, 0.66, 0.74], [0.020, 0.048, 0.060, 0.068, 0.066, 0.092, 0.078, 0.046, 0.036]), 0.005) * inside(P[:, 1] + np.interp(P[:, 2], [0.33, 0.38, 0.5, 0.65, 0.76], [0.012, 0.008, 0.028, 0.030, 0.050]), 0.005) * inside(P[:, 2] - 0.755, 0.004) * inside(0.330 - P[:, 2], 0.004), LILAC, on=["spine", "chest", "ribs", "pelvis", "pec", "neck"])


def add_head(b):
    b.add("skull", ell((0, -0.050, 0.812), (0.070, 0.082, 0.062)), PURPLE, "head")
    b.add("snout", tube([(0, -0.090, 0.798), (0, -0.142, 0.786), (0, -0.186, 0.776)], [0.052, 0.042, 0.027], seg=18), PURPLE, "head")
    b.add("jaw", tube([(0, -0.040, 0.762), (0, -0.110, 0.752), (0, -0.168, 0.752)], [0.052, 0.042, 0.026], seg=18), LILAC, "head")
    b.add("cheek", ell((0.044, -0.046, 0.772), (0.032, 0.046, 0.030)), LILAC, "head", mirror=True)
    b.add("muzzle", ell((0.020, -0.176, 0.782), (0.019, 0.026, 0.019)), PURPLE, "head", mirror=True)
    b.add("brow", tube([(0.022, -0.136, 0.822), (0.050, -0.108, 0.842), (0.066, -0.066, 0.856)], [0.0135, 0.0185, 0.0135], seg=12), PURPLE, "head", mirror=True)
    # the mouth: a long crooked line drawn up into the cheek, the lower jaw pale beneath it
    y, z = np.array([-0.25, -0.19, -0.15, -0.10, -0.055, -0.030, 0.02]), np.array([0.763, 0.763, 0.768, 0.763, 0.776, 0.790, 0.790])
    b.paint(lambda P: inside(P[:, 2] - np.interp(P[:, 1], y, z), 0.002) * inside(P[:, 1] + 0.022, 0.004) * inside(0.715 - P[:, 2], 0.004), LILAC, on=["skull", "snout", "jaw", "cheek", "muzzle"])
    b.paint(lambda P: inside(np.interp(P[:, 1], y, z) - P[:, 2], 0.002) * inside(P[:, 1] + 0.022, 0.004), PURPLE, on=["jaw", "cheek", "skull", "snout", "muzzle"])



def add_mouth(b, H):
    y = np.array([-0.206, -0.192, -0.17, -0.15, -0.125, -0.10, -0.075, -0.055, -0.040, -0.028]); z = np.interp(y, [-0.19, -0.15, -0.10, -0.055, -0.030], [0.763, 0.768, 0.763, 0.776, 0.791]); R = []
    for a, h in zip(y, z):
        o, d = (np.array([0.012, -0.4, h]), np.array([0, 1.0, 0])) if a < -0.2 else (np.array([0.3, a, h]), np.array([-1.0, 0, 0])); q = H.ray_cast(tuple(o), tuple(d))[0]; R.append(np.array(q) - d * 0.0004)
    f = np.array(H.ray_cast((0, -0.4, 0.761), (0, 1.0, 0))[0]); L = [r * (-1, 1, 1) for r in R[::-1]] + [f] + R
    b.add("mouth", outward(tube(L, np.interp(np.abs(np.arange(21) - 10), [0, 7, 10], [0.0034, 0.0034, 0.0012]), seg=7, per=3)), INK, "head", fuse=False, surface="skin")


def add_studs(b):
    # two purple horns over each brow, an ivory tusk curling up off each cheek, ivory studs along the jaw, a fang each side
    spiky(b, "horn", (0.050, -0.060, 0.852), (0.082, -0.042, 0.918), 0.017, "head", (PURPLE, "#4A3070", DEEP), mirror=True, bow=0.06)
    spiky(b, "hornlet", (0.034, -0.098, 0.858), (0.042, -0.096, 0.892), 0.011, "head", (PURPLE, "#4A3070", DEEP), mirror=True)
    P = [(0.062, -0.030, 0.800), (0.088, -0.034, 0.800), (0.114, -0.032, 0.812), (0.132, -0.024, 0.842)]
    V, F = outward(tube(P, [0.018, 0.0165, 0.012, 0.0015], seg=10, per=4)); b.add("tusk", (V, F), None, "head", tint=lit(V, F, IVORY[::-1]), fuse=False, mirror=True, surface="shell")
    for i, (p, t, w) in enumerate((((0.064, -0.052, 0.764), (0.100, -0.066, 0.752), 0.0125), ((0.046, -0.098, 0.732), (0.062, -0.112, 0.698), 0.0105), ((0.022, -0.158, 0.734), (0.026, -0.172, 0.698), 0.0105))):
        spiky(b, f"stud{i}", p, t, w, "head", IVORY, mirror=True, seed=i)
    spiky(b, "fang", (0.040, -0.128, 0.772), (0.043, -0.132, 0.748), 0.0065, "head", ("#E6DEC2", "#CFC5A2", "#9C927A"), mirror=True)
    for s in (1, -1):
        b.add(f"nostril{s}", outward(ell((0.018 * s, -0.198, 0.792), (0.0045, 0.005, 0.0065), rot=(30, 0, 25 * s), sub=2)), INK, "head", fuse=False, surface="skin")


def add_crest(b):
    # the mohawk: six spikes in one plane from the brow to the nape, that plane turned out to +X so that both cameras see it
    # broad; each a lit blade, amber at its point, with a paler heart, all rooted in one glowing ridge
    h = unit(0.55, 0.835, 0); n = unit(*np.cross(h, (0, 0, 1.0))); k_ = 1.0 / 0.905; o = np.array([0.010, -0.040, 0.0])
    at = lambda x, y, e=0.0: o + h * ((x - 418) * S * k_) + np.array([0, 0, (Z0 - y) * S]) + n * e
    T = [((303, 93), (338, 205), (365, 178)), ((380, 26), (358, 184), (412, 168)), ((467, 42), (404, 170), (456, 178)), ((536, 110), (448, 178), (490, 208)), ((543, 198), (478, 200), (497, 236)), ((520, 264), (482, 226), (494, 262))]
    for i, (t, a, c) in enumerate(T):
        t, a, c = (np.array(q, float) for q in (t, a, c)); m = (a + c) / 2; low = m + (m - t) * 0.22; mid = m * 0.62 + t * 0.38; w = 0.020 if i < 4 else 0.014
        P = [at(*t), at(*a), at(*c), at(*(low + (a - m) * 0.7)), at(*(low + (c - m) * 0.7)), at(*m, w), at(*m, -w), at(*mid, w * 0.72), at(*mid, -w * 0.72)]
        V, F = hull(P, merge=3); r = np.linalg.norm(V - at(*t), axis=1) / np.linalg.norm(at(*m) - at(*t))
        b.add(f"crest{i}", (V, F), None, "head", tint=ramp(r, [(0, "#F6CE36"), (0.3, "#FBE640"), (1.0, "#FDF488")]), fuse=False, glow=LIT, surface="skin")
        for g in (1, -1):                                                 # a forked streak of light up each face
            Q = [m + (t - m) * f + (c - a) * q for f, q in ((0.02, 0.10), (0.22, -0.10), (0.30, 0.10), (0.62, -0.02))]
            e = [w * (1 - f) + 0.0035 for f in (0.02, 0.20, 0.30, 0.55)]
            b.add(f"streak{i}{g}", outward(tube([at(*q, g * u) for q, u in zip(Q, e)], [0.0062, 0.0056, 0.0046, 0.0010], seg=5, per=1)), "#FFFBD2", "head", fuse=False, glow=LIT)
    R = [at(x, y) for x, y in ((345, 214), (372, 190), (412, 178), (452, 188), (486, 216), (496, 256))]
    b.add("ridge", outward(tube(R, [0.012, 0.024, 0.027, 0.026, 0.021, 0.010], seg=12, per=4)), "#FBEA70", "head", fuse=False, glow=LIT)


# ==== what it wears ===========================================================================================================
def bar(b, name, c, half, tones, bone, rot=(0, 0, 0), seed=0):
    b.stone(name, sibling_block(c, half, rot=rot, seed=seed, cham=0.22, jit=0.0), tones, bone, seed, surface="metal", wild=0.015)


sibling_block = sibling("regimonolith").block


def add_strings(b, T):
    # the breast: a dark hollow between the ribs, two steel bridges, six lit strings from yellow to cyan
    panel = [(-0.034, 0.612), (0.034, 0.612), (0.060, 0.618), (0.074, 0.590), (0.066, 0.556), (0.046, 0.528), (0.052, 0.500), (0.040, 0.470), (0.044, 0.440), (0.032, 0.408), (0.020, 0.372), (0, 0.362)]; panel = panel[1:] + [(-x, z) for x, z in panel[2:-1][::-1]] + [panel[0]]
    at = seen(T, (0, 0, 0), (0, -1.0, 0)); b.add("hollow", cutout(at, panel, 0.0030, 0.007, 0.014), PANEL, "body", fuse=False, surface="skin")
    for i, z in enumerate((0.532, 0.498, 0.464)):
        b.add(f"fret{i}", cutout(at, [(-0.044, z), (0, z + 0.006), (0.044, z), (0.044, z - 0.0045), (0, z + 0.0015), (-0.044, z - 0.0045)], 0.0045, 0.007, 0.012), "#1F172E", "body", fuse=False, surface="skin")
    f = lambda x, z, l: at([x], [z], [l])[0]
    top, low = f(0, 0.602, 0.012), f(0, 0.418, 0.012)
    bar(b, "bridge", top, (0.044, 0.013, 0.0135), STEEL, "body", rot=(8, 0, 0)); bar(b, "saddle", low, (0.036, 0.013, 0.0125), STEEL, "body", seed=3)
    for i, c in enumerate(("#FFE23C", "#F6F05A", "#A6F0A0", "#27E4EA", "#18C8F0")):
        x = (i - 2) * 0.0158; y0, y1 = top[1] - 0.0125, low[1] - 0.0125
        b.add(f"string{i}", outward(tube([(x * 1.04, y0, 0.606), (x * 0.95, (y0 + y1) / 2 - 0.001, 0.51), (x * 0.86, y1, 0.414)], [0.0043, 0.0043, 0.0043], seg=8, per=5)), c, "body", fuse=False, glow=LIT, surface="skin")


def add_cables(b):
    # the new feature: on its back two bundles of lit cables, each from a steel socket at the nape, out in a high arch and down
    # in a wave to the hips, cyan, their lower ends running to yellow
    for g in (1, -1):
        bar(b, f"socket{g}", (0.030 * g, 0.040, 0.742), (0.027, 0.018, 0.016), STEEL, "body", rot=(-35, 0, 0), seed=5); bar(b, f"plug{g}", (0.052 * g, 0.083, 0.392), (0.038, 0.016, 0.014), STEEL, "body", rot=(25, 0, 0), seed=6)
        for i in range(4):
            u = (i - 1.5); w = 0.0182
            P = [(g * (0.030 + u * 0.011), 0.045, 0.745), (g * (0.040 + u * w), 0.098 + 0.004 * i, 0.758), (g * (0.056 + u * w), 0.138 + 0.005 * i, 0.700), (g * (0.066 + u * w), 0.136 + 0.003 * i, 0.620),
                 (g * (0.054 + u * w), 0.112, 0.530), (g * (0.064 + u * w), 0.116, 0.450), (g * (0.054 + u * 0.0175), 0.088, 0.392)]
            V, F = tube(P, [0.0058] * 7, seg=8, per=6); t = np.clip((V[:, 2] - 0.40) / 0.14, 0, 1)
            b.add(f"cable{g}{i}", outward((V, F)), None, "body", tint=ramp(t, [(0, "#E8F06A"), (0.35, "#7CF0B8"), (1, "#16BFD0" if i % 2 else "#4FF3F2")]), fuse=False, glow=LIT, surface="skin")
    # a low row of thorns between them
    for i, (y, z) in enumerate(((0.082, 0.655), (0.084, 0.600), (0.076, 0.545), (0.076, 0.490), (0.082, 0.435))):
        spiky(b, f"spine{i}", (0, y - 0.008, z), (0, y + 0.026, z + 0.008), 0.014, "body", (PURPLE, "#4A3070", DEEP), face=(1, 0, 0))


def add_speakers(b):
    for g, s in ((1, "R"), (-1, "L")):
        c, d = np.array([0.150 * g, -0.032, 0.655]), unit(0.72 * g, -0.68, 0.10)
        b.add("can" + s, outward(lathe(c, d, [(0, -0.02), (0.042, -0.02), (0.044, 0.010), (0.041, 0.0165), (0.034, 0.0165), (0.031, 0.009), (0.013, 0.002), (0, 0.002)], seg=26)), "#8D8398", "arm" + s, fuse=False, surface="metal")
        b.add("cone" + s, outward(lathe(c, d, [(0, 0.0), (0.0325, 0.0), (0.0325, 0.0105), (0.030, 0.0112), (0.0145, 0.0048), (0, 0.0048)], seg=26)), "#4A4354", "arm" + s, fuse=False, surface="plastic")
        b.add("ring" + s, outward(torus(c + d * 0.0100, d, 0.0245, 0.0040, seg=22, rseg=6)), "#B5AEBC", "arm" + s, fuse=False, surface="plastic")
        b.add("cap" + s, outward(ell(c + d * 0.006, (0.0125,) * 3, sub=2)), "#29232F", "arm" + s, fuse=False, surface="plastic")


def crate(b, name, c, up, face, half, bone, seed=0):
    """An amplifier: a steel box about c, its grille toward face: a dark recess in a frame, meshed with crossed wires, and a
    scored panel on its back."""
    u = unit(*up); f = np.array(face, float); f = unit(*(f - u * (f @ u))); s = np.cross(u, f); w, h, d = half; c = np.array(c, float); P = lambda a, e, i: c + s * a + u * e + f * i
    b.stone(name, hull([P(a * w * p, e * h * q, i * d * r) for a in (1, -1) for e in (1, -1) for i in (1, -1) for p, q, r in ((1, 1, 0.9), (0.93, 0.9, 1), (0.93, 1, 0.98))], merge=3), STEEL, bone, seed, surface="metal", wild=0.015)
    g = [P(a * w * 0.78, e * h * 0.72, d + i) for a in (1, -1) for e in (1, -1) for i in (-0.004, 0.0022)]; b.add(name + "grille", hull(g), "#3B3446", bone, fuse=False, surface="metal")
    for q in (1, -1):
        for j in range(-4, 5):                                             # wires on the slant, each clipped to the frame
            x0 = j * w * 0.36; T = [t for t in np.linspace(-h * 0.72, h * 0.72, 25) if abs(x0 + q * t) < w * 0.78]
            if len(T) > 3:
                b.add(f"{name}wire{q}{j}", outward(tube([P(x0 + q * T[0], T[0], d + 0.0030), P(x0 + q * T[-1], T[-1], d + 0.0030)], [0.0022, 0.0022], seg=4, per=1)), "#A9A2B2", bone, fuse=False, surface="metal")
    L = [P(a * w, e * h, -d - 0.001) for a, e in ((-0.7, 0.55), (-0.2, 0.55), (-0.05, 0.15), (0.35, 0.1), (0.45, -0.5), (0.75, -0.55))]
    b.add(name + "score", outward(tube(L, [0.0030] * 6, seg=5, per=1)), "#443C50", bone, fuse=False, surface="metal")


def add_amps(b):
    L = [(0.262, 0.318, 0.375), (0.272, 0.314, 0.455), (0.286, 0.306, 0.530), (0.312, 0.292, 0.592), (0.352, 0.268, 0.628), (0.392, 0.246, 0.640)]
    V, F = outward(tube(L, [0.036, 0.033, 0.030, 0.025, 0.015, 0.0015], seg=14, per=6)); b.add("tailtip", (V, F), None, "tail", tint=lit(V, F, (DEEP, PURPLE, "#6C4C96")), fuse=False, surface="scales")
    for i, (c, up, half) in enumerate((((0.264, 0.317, 0.392), (0.06, 0, 1), (0.056, 0.037, 0.047)), ((0.274, 0.312, 0.474), (0.12, -0.05, 1), (0.051, 0.034, 0.043)), ((0.289, 0.304, 0.549), (0.22, -0.10, 1), (0.046, 0.031, 0.038)))):
        crate(b, f"amp{i}", c, up, (0.42, -0.90, 0), half, "tail", i)


def clawed(b):
    """A long hand hanging from each wrist: a fused palm, three long fingers and a thumb, each ending in a dark claw, yellow
    along the inner side of each."""
    W = np.array([0.224, -0.026, 0.372]); d = unit(0.02, -0.16, -1); n = unit(-0.95, -0.12, 0); n = unit(*(n - d * (n @ d))); s = np.cross(d, n) * -1; s = s * np.sign(s[0] - s[1])
    b.add("palm", ell(W + d * 0.040, (0.036, 0.030, 0.042), rot=(-9, 0, 76)), PURPLE, "arm{s}", mirror=True)
    for i, (u, L) in enumerate(((-0.95, 0.90), (0.0, 1.06), (0.92, 0.95))):
        p = W + d * 0.062 + s * 0.021 * u; e = unit(*(d + s * 0.26 * u + n * 0.05)); q = p + e * 0.038 * L; r = q + unit(*(e + n * 0.42)) * 0.034 * L; t = r + unit(*(e + n * 0.75)) * 0.034 * L
        V, F = outward(tube([p, q, r], [0.0145, 0.0140, 0.0115], seg=10, per=4)); inner = np.clip(((V - q) @ n) / 0.0135, -1, 1)[:, None]; C = srgb(PURPLE) * (1 - (inner > 0.55)) + srgb("#D8B838") * (inner > 0.55)
        b.add(f"finger{i}", (V, F), None, "arm{s}", tint=C, fuse=False, mirror=True, surface="scales")
        b.add(f"claw{i}", outward(tube([r - e * 0.004, r * 0.45 + t * 0.55 + n * 0.002, t], [0.0112, 0.0085, 0.0008], seg=8, per=3)), "#2C1C44", "arm{s}", fuse=False, mirror=True, surface="shell")
    p = W + d * 0.026 - s * 0.026 + n * 0.012; q = p + unit(*(d - s * 0.55 + n * 0.5)) * 0.036; r = q + unit(*(d + n * 0.4)) * 0.026
    b.add("thumb", outward(tube([p, q, r], [0.0135, 0.0125, 0.0100], seg=10, per=4)), PURPLE, "arm{s}", fuse=False, mirror=True, surface="scales"); b.add("thumbclaw", outward(tube([r - (0, 0, -0.004), r + d * 0.012 + n * 0.004, r + d * 0.026 + n * 0.012], [0.0098, 0.0075, 0.0008], seg=8, per=3)), "#2C1C44", "arm{s}", fuse=False, mirror=True, surface="shell")
    # thorns down the forearm's outer edge, the uppermost the longest
    for i, (p, L) in enumerate((((0.222, 0.036, 0.508), 0.070), ((0.250, 0.022, 0.462), 0.054), ((0.254, 0.002, 0.420), 0.047), ((0.250, -0.014, 0.386), 0.040))):
        p = np.array(p); spiky(b, f"thorn{i}", p - (0.014, 0.004, 0), p + np.array([0.52, 0.30, 0.80]) * L, 0.0150 - 0.001 * i, "arm{s}", (PURPLE, "#4A3070", DEEP), mirror=True, seed=i, bow=-0.05)


def add_marks(b, T, A):
    m = Traced(b, T, (280, 160))
    m("breast", [(610, 570), (520, 610), (474, 636), (440, 670), (520, 665), (556, 684), (576, 730), (560, 786), (505, 838), (486, 884), (536, 898), (592, 860), (628, 795), (622, 735), (584, 676), (572, 628)], YELLOW, "body")
    m("flank", [(622, 898), (572, 925), (478, 920), (522, 975), (498, 1030), (468, 1090), (492, 1150), (516, 1200), (480, 1280), (455, 1380), (504, 1330), (552, 1200), (522, 1100), (562, 1010), (580, 955)], YELLOW, "body")
    m("side", [(660, 955), (610, 985), (572, 1035), (526, 1082), (580, 1070), (626, 1030)], BLUE, "body")
    m("side", [(640, 1180), (580, 1230), (540, 1290), (520, 1336), (570, 1300), (618, 1250)], BLUE, "body")
    m("neck", [(628, 330), (612, 392), (566, 440), (530, 502), (574, 474), (640, 400)], YELLOW, "body", mirror=True)
    m("neck", [(648, 360), (640, 410), (590, 452), (552, 522), (600, 488), (664, 430)], BLUE, "body", mirror=True)
    q = Traced(b, T, (200, 440))
    q("thigh", [(918, 470), (890, 520), (872, 595), (900, 650), (926, 720), (945, 790), (962, 860), (962, 780), (944, 700), (912, 640), (900, 590)], BLUE, "leg{s}")
    q("thigh", [(930, 500), (900, 590), (912, 640), (944, 700), (950, 610), (975, 550)], YELLOW, "leg{s}")
    q("thigh", [(975, 575), (952, 640), (950, 740), (964, 890), (1000, 800), (1024, 740), (1000, 660)], YELLOW, "leg{s}", lift=0.0044)
    q("thigh", [(878, 705), (884, 800), (905, 850), (900, 780), (928, 740), (900, 750)], BLUE, "leg{s}")
    f = Sleeve(b, A, (200, 440), (0.196, 0.026, 0.522), (0.224, -0.026, 0.375), 0.037)
    f("arm", [(1190, 212), (1172, 330), (1200, 420), (1196, 600), (1240, 660), (1300, 690), (1362, 660), (1376, 560), (1366, 420), (1352, 300), (1316, 215), (1262, 200)], BLUE, "arm{s}")
    f("arm", [(1238, 140), (1200, 200), (1168, 330), (1130, 330), (1150, 400), (1190, 420), (1222, 262), (1244, 292), (1286, 214)], YELLOW, "arm{s}", lift=0.0046)
    for P in ([(1336, 290), (1276, 340), (1262, 450), (1300, 390), (1354, 350)], [(1366, 450), (1300, 470), (1256, 528), (1320, 500), (1372, 490)], [(1268, 560), (1310, 600), (1372, 600), (1372, 574), (1318, 572)], [(1200, 580), (1200, 606), (1244, 622), (1266, 660), (1262, 610), (1236, 588)], [(1228, 380), (1190, 460), (1200, 520), (1216, 470)]):
        f("arm", P, YELLOW, "arm{s}", lift=0.0046)
    f = Sleeve(b, A, (200, 440), (0.170, 0.016, 0.585), (0.196, 0.026, 0.522), 0.037)
    f("upper", [(1076, 6), (1106, 24), (1160, 20), (1200, -10), (1190, 30), (1130, 40)], YELLOW, "arm{s}")
    f("upper", [(1074, 32), (1120, 58), (1190, 48), (1180, 66), (1120, 66)], BLUE, "arm{s}")
    # and behind: flames over the rump and up from the hips, a blue lick on each side of the back
    at = seen(T, (0, 0, 0), (0, 1.0, 0)); put = lambda n, P, c: b.add(n, cutout(at, [(-x, z) for x, z in P], 0.0032, 0.007, 0.013), c, "body", fuse=False, mirror=True, surface="skin")
    put("rump", [(0.020, 0.372), (0.034, 0.340), (0.030, 0.312), (0.044, 0.288), (0.050, 0.322), (0.066, 0.300), (0.060, 0.340), (0.074, 0.360), (0.050, 0.352), (0.040, 0.372)], YELLOW)
    put("lick", [(0.090, 0.330), (0.078, 0.372), (0.086, 0.412), (0.070, 0.450), (0.096, 0.420), (0.098, 0.372)], BLUE)
    put("wing", [(0.064, 0.560), (0.082, 0.575), (0.092, 0.612), (0.076, 0.652), (0.100, 0.625), (0.104, 0.590), (0.090, 0.562)], YELLOW)
    put("lash", [(0.052, 0.500), (0.076, 0.512), (0.086, 0.540), (0.090, 0.505), (0.074, 0.492)], BLUE)


EYEO = [(-1.0, -0.42), (-0.5, 0.02), (0.05, 0.40), (0.6, 0.74), (1.02, 0.86), (0.96, 0.25), (0.62, -0.42), (0.05, -0.82), (-0.55, -0.80)]


def amplipunk(src, out):
    k = Kit(src, coat="scales"); b = Golem(k)
    add_body(b); add_head(b)
    parts = k.parts
    k.parts = [p for p in parts if p["fuse"] and p["bone"] not in ("head", "armL", "armR")]; T = b.skin(0.0072)
    k.parts = [p for p in parts if p["fuse"] and p["bone"] == "armR"]; A = b.skin(0.0072)
    k.parts = [p for p in parts if p["fuse"] and p["bone"] == "head"]; H = b.skin(0.0066); k.parts = parts
    add_mouth(b, H); add_studs(b); add_crest(b); add_strings(b, T); add_cables(b); add_speakers(b); add_amps(b); clawed(b); add_marks(b, T, A)
    h = Traced(b, H, (280, 160), shift=(0.012, -0.013)); h("tear", [(330, 246), (380, 250), (404, 226), (410, 196), (440, 196), (455, 180), (452, 200), (472, 210), (440, 216), (424, 232), (396, 262), (356, 264)], YELLOW, "head", lift=0.0030, fine=0.008)
    loose = [dict(p) for p in k.parts if not p["fuse"]]; ob = b.build(voxel=0.0070, smooth=3, band=0.004, wband=0.03)
    cling(b, ob, loose, ("rump", "lick", "lash", "wing", "thigh", "neck", "upper"))
    slit = [(-0.02, 0.62), (0.07, 0.0), (0.0, -0.70), (-0.10, -0.02)]; core = [(0.36 * math.cos(t) - 0.02, 0.86 * math.sin(t) - 0.06) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    look = lambda u, v: ramp(np.hypot(u, v), [(0.2, "#8CFBEF"), (0.95, "#1FD9DE")])
    n = unit(0.62, -0.78, 0.14); p = np.array(H.ray_cast(tuple(np.array([0.052, -0.110, 0.816]) + n * 0.2), tuple(-n))[0])
    eyes_of(b, H, p, n, (0.0290, 0.0200), EYEO, [(None, look, LIT), (core, "#F6E83E", LIT), (slit, INK, None)], INK, brow=(0.02, 0.55), line=0.30, fine=0.010, rim=1.20, shut="#2BD6DC")
    k.export(out)


if __name__ == "__main__":
    amplipunk(*args())
