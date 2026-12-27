# Solarion (No. 2078 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/solarion.py -- <the export's Solarion.glb> <out.glb>
# From our drawing and its three views (ours_Solarion_art, _v1 to _v3): a horse cast in golden bronze that has taken fire.
# A deep-chested body on strong legs, an arched neck, a long wound horn of ember set forward from the brow, blank burning
# eyes; from its shoulders two bronze arms rise and carry wings of flame, spread back; its mane streams from the poll over
# the withers as long as the body, its tail falls behind in a great curl; scrolls are cut on its haunch and its neck, fire
# lies on its breast, and each hoof of cooling lava leaves flames. All fire is broad smooth masses, yellow at the root and
# red at the torn tips, each a mesh of its own that gives its own light (Flame, from ponyta.py, in these colours).
# The horse is written straight ahead and then turned a little to its left, its head some more (Stage), so that both of
# the game's cameras see the line of its neck, its horn and its back.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, blade, hull, lathe, torus, srgb, smoothstep, unit, spline, outward, sibling, args

pt = sibling("ponyta")
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

BRONZE, LIT, DARK, CUT = "#BE7C2C", "#E0A244", "#8E5521", "#7A471A"
GOLD, EDGE, HOOF, LAVA = "#B0702A", "#7E4A1A", "#34201C", "#FF8A22"
INK, HOT = "#4A2408", "#FFD23A"
pt.FIRE = [(0.0, "#FFE56E"), (0.26, "#FFC738"), (0.5, "#FF9A22"), (0.74, "#FA6C1A"), (1.0, "#E84A18")]


class Flame(pt.Flame):
    """Ponyta's flame, its streaks laid along each lick from root to tip (hers run with one wind for the whole flame, which
    crosses a tail that falls and a wing that rises)."""

    def lick(self, pts, radii, bone, heat=(0.0, 1.0), flat=None, face=None):
        super().lick(pts, radii, bone, heat, flat, face)
        C = self.L[-1][0]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        W = np.cross(self.b.way(unit(*(self.face if face is None else face))), T); W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9
        self.L[-1] = (*self.L[-1], W, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]))

    def build(self, voxel=0.0075, weigh=None):
        cache = {}
        def heat(P):
            if len(cache.get("h", ())) != len(P):
                w, h, k2, wave = np.full(len(P), 1e-9), np.zeros(len(P)), np.full(len(P), 1e-12), np.zeros(len(P))
                for j, (C, r, q, W, far) in enumerate(self.L):
                    D = np.sqrt(((P[:, None] - C[None]) ** 2).sum(2)) / r[None]; i = D.argmin(1); d = D[np.arange(len(P)), i]; k = np.exp(-2.2 * d ** 2)
                    w += k; h += k * (q[i] + 0.2 * np.clip(d - 0.4, 0, 1))
                    a = ((P - C[i]) * W[i]).sum(1); k2 += k ** 3; wave += k ** 3 * np.sin(a * 150 + 1.5 * np.sin(far[i] * 19 + j) + 1.9 * j)
                h /= w; cache["h"] = h + 0.085 * wave / k2 * smoothstep(0.06, 0.3, h)
            return cache["h"]
        for (t0, _), (t1, c) in zip(pt.FIRE, pt.FIRE[1:]):
            self.b.k.paint(lambda P, t0=t0, t1=t1: smoothstep(t0, t1, heat(P)), c)
        if weigh:
            self.b.k.weigh = weigh
        pt.crumbs(self.b.k.build(voxel=voxel, smooth=2, name=self.name, wband=0.05))


YAW, HEAD_YAW, HANG, POLL = -14.0, -15.0, 13.0, np.array([0, -0.245, 0.9])
HC = np.array([0, -0.306, 0.948])                                         # the head's middle, before it is turned
BIG = 1.13                                                                  # the head's growth over the drawing's


def rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


class Stage:
    """The kit seen by a horse that stands straight: every place is turned by YAW, and while head is set, grown about the
    poll, bowed by HANG and turned with the head first."""

    def __init__(self, k):
        self.k, self.B, self.H, self.head = k, rz(YAW), rz(HEAD_YAW) @ rx(HANG), False

    def out(self, V):
        V = np.asarray(V, float)
        return ((V - POLL) @ self.H.T * BIG + POLL if self.head else V) @ self.B.T

    def back(self, P):
        return np.asarray(P, float) @ self.B

    def way(self, d):
        d = np.asarray(d, float)
        return (d @ self.H.T if self.head else d) @ self.B.T

    def add(self, name, shape, colour, bone, mirror=False, **kw):
        V, F = shape; V = np.asarray(V, float)
        if not mirror:
            self.k.add(name, (self.out(V), F), colour, bone, **kw); return
        for s, side in ((1, "R"), (-1, "L")):
            self.k.add(name + side, (self.out(V * (s, 1, 1)), F if s > 0 else [f[::-1] for f in F]), colour, bone.format(s=side), **kw)

    def paint(self, mask, colour, on=None):
        self.k.paint(lambda P: mask(self.back(P)), colour, on=on)


# ---- the horse ----------------------------------------------------------------------------------------------------------------------
FORE = {"R": (0.088, -0.232), "L": (0.09, -0.178)}                         # each hoof: how far out, and where along the body
HIND = {"R": (0.09, 0.232), "L": (0.09, 0.29)}


def add_body(b):
    b.add("barrel", ell((0, 0.03, 0.548), (0.113, 0.215, 0.136)), BRONZE, "body")
    b.add("chest", ell((0, -0.15, 0.562), (0.124, 0.136, 0.16)), BRONZE, "body")
    b.add("croup", ell((0, 0.2, 0.578), (0.117, 0.125, 0.126)), BRONZE, "body")
    b.add("withers", ell((0, -0.085, 0.662), (0.056, 0.12, 0.05)), BRONZE, "body")
    b.add("pec", ell((0.052, -0.238, 0.54), (0.056, 0.05, 0.07)), BRONZE, "body", mirror=True)
    V, F = tube([(0, -0.115, 0.6), (0, -0.165, 0.7), (0, -0.198, 0.8), (0, -0.226, 0.89), (0, -0.268, 0.952)], [0.138, 0.127, 0.108, 0.091, 0.07], seg=24)
    b.add("neck", (V * (0.8, 1, 1), F), BRONZE, "head")
    for side, s in (("R", 1), ("L", -1)):
        x, y = FORE[side]; q = lambda X, Y, Z: np.array([X * s, Y, Z])
        b.add("shoulder" + side, ell(q(0.082, -0.165, 0.505), (0.06, 0.088, 0.125), rot=(14, 0, 0)), BRONZE, "leg" + side)
        b.add("fore" + side, tube([q(0.086, -0.18, 0.46), q(0.087, -0.19 + 0.35 * (y + 0.19), 0.36), q(x, y + 0.01, 0.262), q(x, y + 0.012, 0.16), q(x, y + 0.004, 0.075)], [0.068, 0.051, 0.0455, 0.036, 0.039], seg=18), BRONZE, "leg" + side)
        xh, yh = HIND[side]
        b.add("thigh" + side, ell(q(0.077, 0.205, 0.485), (0.068, 0.112, 0.142), rot=(-12, 0, 0)), BRONZE, "hind" + side)
        b.add("hind" + side, tube([q(0.084, 0.195, 0.43), q(0.088, 0.21 + 0.4 * (yh - 0.235), 0.345), q(xh, yh + 0.052, 0.262), q(xh, yh + 0.03, 0.16), q(xh, yh + 0.004, 0.075)], [0.08, 0.06, 0.044, 0.036, 0.039], seg=18), BRONZE, "hind" + side)
    trunk = ["barrel", "chest", "croup", "withers", "shoulder", "thigh", "neck"]
    b.paint(lambda P: 0.7 * smoothstep(0.57, 0.7, P[:, 2]) * smoothstep(-0.2, -0.08, P[:, 1]), LIT, on=trunk)
    b.paint(lambda P: 0.6 * (1 - smoothstep(0.41, 0.52, P[:, 2])), DARK, on=["barrel", "chest", "croup", "pec"])
    b.paint(lambda P: 0.45 * (1 - smoothstep(0.2, 0.38, P[:, 2])), DARK, on=["fore", "hind"])


def add_feet(b):
    for tag, table, dk in (("leg", FORE, 0.01), ("hind", HIND, 0.034)):
        for side, s in (("R", 1), ("L", -1)):
            x, y = table[side][0] * s, table[side][1]; bone = tag + side
            rim = [(-0.04, -0.012), (-0.022, -0.054), (0.022, -0.054), (0.04, -0.012), (0.035, 0.032), (0, 0.045), (-0.035, 0.032)]
            b.add("hoof" + bone, hull([(x + a * 1.2, y + c * 1.22, 0.0) for a, c in rim] + [(x + a, y + c + 0.004, 0.06) for a, c in rim] + [(x + a * 0.84, y + c * 0.82 + 0.004, 0.08) for a, c in rim]), HOOF, bone, fuse=False, surface="shell")
            for i, L in enumerate((((-0.021, -0.05, 0.064), (-0.012, -0.057, 0.044), (-0.021, -0.061, 0.024)), ((0.019, -0.05, 0.066), (0.012, -0.057, 0.042), (0.021, -0.0615, 0.022)), ((0.0375 * s, -0.006, 0.056), (0.0405 * s, 0.004, 0.034), (0.0435 * s, -0.004, 0.016)))):
                b.add(f"crack{bone}{i}", outward(tube([(x + p, y + q, z) for p, q, z in L], [0.004, 0.0068, 0.004], seg=6, per=2)), LAVA, bone, fuse=False, glow=LAVA)
            # the greave: a gold sleeve from the fetlock to under the knee, a diamond plate over the joint
            low, high = np.array([x, y + 0.006, 0.092]), np.array([x, y + (0.013 if tag == "leg" else 0.036), 0.208]); d = unit(*(high - low))
            b.add("greave" + bone, outward(tube([low, (low + high) / 2, high], [0.0435, 0.0405, 0.047], seg=20, per=5)), GOLD, bone, fuse=False, surface="metal")
            for i, (p, r) in enumerate(((low, 0.0435), (high, 0.047))):
                b.add(f"rim{bone}{i}", torus(p, d, r, 0.007, seg=24, rseg=8), EDGE, bone, fuse=False, surface="metal")
            c = np.array([x, y + dk - 0.054, 0.244])
            b.add("plate" + bone, hull([c + p for p in ((0, 0.008, 0.066), (0.036, 0.016, 0), (0, -0.008, -0.062), (-0.036, 0.016, 0), (0, -0.014, 0), (0, 0.04, 0))]), LIT, bone, fuse=False, surface="metal")


def add_head(b):
    b.head = True
    b.add("skull", ell(HC, (0.064, 0.09, 0.076)), BRONZE, "head")
    b.add("jowl", ell(HC + (0.028, 0.004, -0.038), (0.046, 0.07, 0.066)), BRONZE, "head", mirror=True)
    b.add("snout", tube([HC + (0, -0.04, 0.002), HC + (0, -0.096, -0.05), HC + (0, -0.136, -0.098)], [0.063, 0.051, 0.0455], seg=20), BRONZE, "head")
    b.add("nose", ell(HC + (0, -0.143, -0.112), (0.043, 0.044, 0.041), rot=(30, 0, 0)), BRONZE, "head")
    b.add("chin", ell(HC + (0, -0.113, -0.139), (0.031, 0.034, 0.022), rot=(30, 0, 0)), DARK, "head")
    b.add("brow", tube([HC + (0.036, -0.084, 0.02), HC + (0.057, -0.046, 0.042), HC + (0.059, 0.006, 0.052)], [0.018, 0.0245, 0.016]), BRONZE, "head", mirror=True)
    b.add("cheekbone", tube([HC + (0.047, 0.004, -0.018), HC + (0.05, -0.044, -0.034), HC + (0.041, -0.094, -0.066)], [0.018, 0.017, 0.011]), BRONZE, "head", mirror=True)
    E = [HC + p for p in ((0.03, 0.03, 0.05), (0.046, 0.032, 0.092), (0.056, 0.03, 0.126), (0.056, 0.02, 0.162))]
    b.add("ear", outward(blade(E, [0.027, 0.029, 0.02, 0.003], (0.35, 1, 0), 0.6)), BRONZE, "ear{s}", fuse=False, mirror=True)
    b.add("earin", outward(blade([p + (0.004, -0.012, 0) for p in E[:3]] + [E[3] + (0, -0.006, -0.014)], [0.013, 0.018, 0.012, 0.002], (0.35, 1, 0), 0.4)), CUT, "ear{s}", fuse=False, mirror=True)
    # the horn: a long cone of ember, orange at its root and pale gold at its point, one ridge wound round it
    a, d, L = HC + (0, -0.066, 0.052), unit(0, -0.45, 0.89), 0.315; R = lambda t: 0.032 * (1 - t) ** 0.85 + 0.0018; cuts = (0.0, 0.16, 0.34, 0.54, 0.76, 1.0)
    for i, c in enumerate(("#EE641C", "#F47820", "#FA8E28", "#FDA636", "#FFC04C")):
        t = np.linspace(cuts[i], cuts[i + 1], 6)
        b.add(f"horn{i}", lathe(a, d, [(0, cuts[i] * L)] + [(R(q), q * L) for q in t] + [(0, cuts[i + 1] * L * 1.002)], seg=20), c, "head", fuse=False, glow=c)
    u = unit(*np.cross(d, (1.0, 0, 0))); w = np.cross(d, u); q = np.linspace(0.02, 0.94, 60)
    b.add("wind", outward(tube([a + d * L * t + (u * math.cos(t * 9 * math.pi) + w * math.sin(t * 9 * math.pi)) * R(t) for t in q], 0.0088 * (1 - 0.66 * q), seg=8, per=2)), "#FFC864", "head", fuse=False, surface="shell")
    b.head = False


# ---- the fire -----------------------------------------------------------------------------------------------------------------------
def add_mane(b):
    """From behind the horn over the crown and down the whole crest, streaming back past the withers; some falls before the
    far side of the neck."""
    f = Flame(b, "flame.mane", (1, 0, 0), flat=0.62)
    q = lambda y, z, x=0.0: np.array([x, y + np.interp(z, [0.6, 0.8, 1.0], [0.012, 0.036, 0.058]), z + np.interp(z, [0.8, 1.0], [0.0, 0.026])])      # (the crest's own bow)
    # the crown's share leans with the turned head, so it starts where the poll stands
    f.lick([q(-0.375, 1.0, -0.03), q(-0.3, 1.065, -0.012), q(-0.17, 1.1, 0), q(-0.03, 1.09, 0.01), q(0.085, 1.125, 0.018), q(0.15, 1.215, 0.024)], [0.036, 0.074, 0.088, 0.074, 0.042, 0.003], "head", (0.0, 1.0))
    f.lick([q(-0.33, 0.965, -0.01), q(-0.21, 1.005, 0.012), q(-0.08, 1.0, 0.03), q(0.05, 0.995, 0.038), q(0.145, 1.035, 0.045)], [0.056, 0.088, 0.09, 0.054, 0.003], "head", (0.0, 1.0))
    f.lick([q(-0.27, 0.89, 0.01), q(-0.16, 0.92, -0.012), q(-0.04, 0.905, -0.02), q(0.06, 0.9, -0.02), q(0.14, 0.93, -0.02)], [0.056, 0.082, 0.08, 0.05, 0.003], "head", (0.0, 0.96))
    f.lick([q(-0.205, 0.81), q(-0.11, 0.835, 0.014), q(-0.01, 0.82, 0.02), q(0.075, 0.835, 0.024)], [0.054, 0.07, 0.054, 0.003], "head", (0.02, 0.9))
    f.lick([q(-0.15, 0.735), q(-0.065, 0.76, -0.01), q(0.02, 0.755, -0.012)], [0.042, 0.046, 0.003], "head", (0.05, 0.8))
    for pts, r, h in ((((-0.25, 1.07), (-0.16, 1.125), (-0.075, 1.15), (-0.015, 1.205)), 0.044, 0.4), (((-0.11, 1.1), (-0.03, 1.145), (0.03, 1.165), (0.055, 1.215)), 0.042, 0.45), (((0.0, 1.02), (0.08, 1.035), (0.15, 1.065), (0.19, 1.115)), 0.036, 0.55), (((-0.01, 0.92), (0.07, 0.95), (0.13, 0.985)), 0.034, 0.5)):
        f.lick([q(*p, 0.008) for p in pts], [r, r * 0.92, r * 0.5, 0.003][:len(pts) - 1] + [0.003], "head", (h, 1.0))
    f.lick([q(-0.29, 0.965, -0.025), q(-0.32, 0.87, -0.1), q(-0.335, 0.765, -0.126), q(-0.355, 0.67, -0.13), q(-0.4, 0.605, -0.138)], [0.05, 0.056, 0.053, 0.032, 0.003], "head", (0.12, 1.0), flat=0.7, face=(0.75, 0.65, 0))
    f.lick([q(-0.225, 0.94, -0.03), q(-0.245, 0.845, -0.095), q(-0.255, 0.75, -0.12), q(-0.262, 0.67, -0.124), q(-0.292, 0.61, -0.128)], [0.056, 0.06, 0.05, 0.03, 0.003], "head", (0.15, 0.95), flat=0.7, face=(0.75, 0.65, 0))
    f.build(0.0116, weigh=pt.shared(lambda P: smoothstep(-0.12, 0.14, b.back(P)[:, 1]), "head", "mane", 0.3))


def add_tail(b):
    """Out of the croup, up and over, and down behind in a great fall that curls under at its end."""
    side = unit(0.3, 0.95, 0); A = lambda u, z: np.array([0, 0.275, 0]) + side * (u - 0.275) + (0, 0, z)
    f = Flame(b, "flame.tail", np.cross(side, (0, 0, 1.0)), flat=0.55)
    f.torn([A(0.225, 0.6), A(0.31, 0.66), A(0.4, 0.692), A(0.49, 0.65), A(0.552, 0.54), A(0.555, 0.415), A(0.505, 0.31), A(0.425, 0.24), A(0.34, 0.215)], [0.02, 0.033, 0.062, 0.104, 0.13, 0.13, 0.104, 0.062, 0.004], None, "tail",
           ((0.3, 1, 0.15, 0.044, 34), (0.4, 1, 0.17, 0.048, 38), (0.53, 1, 0.17, 0.046, 40), (0.66, 1, 0.16, 0.042, 42), (0.8, 1, 0.13, 0.034, 40), (0.47, -1, 0.14, 0.04, 24), (0.6, -1, 0.14, 0.036, 26), (0.74, -1, 0.11, 0.028, 24)), (0.0, 0.95))
    f.build(0.0116)


ARM = [(0.0, 0.0), (0.075, 0.09), (0.128, 0.205), (0.178, 0.322), (0.282, 0.418), (0.4, 0.486)]
TIPS = [(0.625, 0.545), (0.645, 0.44), (0.61, 0.342), (0.565, 0.252), (0.505, 0.166), (0.43, 0.088), (0.345, 0.024), (0.25, -0.022), (0.15, -0.04)]


def add_wings(b):
    """Each a bronze arm that rises from the shoulder and carries a sail of flame spread back: long feathers of fire run
    together, torn at their tips, and shorter pale ones over their roots."""
    line = spline([(*p, 0) for p in ARM], n=101)[:, :2]
    for s, side, out in ((1, "R", (0.42, 0.9, 0.0)), (-1, "L", (0.3, 0.95, 0.0))):
        O = np.array([0.082, -0.065, 0.655]); B = unit(*out); Z = unit(0.16, -0.05, 1.0); Z = unit(*(Z - B * (Z @ B))); N = np.cross(B, Z)
        m = np.array([s, 1, 1.0]); at = lambda p, l=0.0: (O + B * p[0] + Z * p[1] + N * l) * m; bone = "wing" + side
        b.add("root" + side, ell((O + (-0.014, 0.0, -0.012)) * m, (0.046, 0.07, 0.058)), BRONZE, bone)
        b.add("arm" + side, outward(blade([at(p) for p in ARM], [0.05, 0.039, 0.033, 0.0285, 0.019, 0.004], N * m, 0.95)), BRONZE, bone, fuse=False)
        for i, pts in enumerate((((0.152, 0.262), (0.146, 0.345), (0.118, 0.415)),)):
            b.add(f"spur{side}{i}", outward(blade([at(p) for p in pts], [0.03, 0.023, 0.003], N * m, 0.8)), BRONZE, bone, fuse=False)
        f = Flame(b, "flame.wing" + side, N * m, flat=0.34)
        for i, tip in enumerate(TIPS):
            t = np.interp(i, [0, len(TIPS) - 1], [0.9, 0.1]); a, e = line[int(t * 100)], np.array(tip); a = a + (e - a) / np.linalg.norm(e - a) * (0.034 if t > 0.75 else 0.014); v = e - a; n = np.array([-v[1], v[0]])
            r = 0.056 - 0.0022 * i
            f.lick([at(a), at(a + v * 0.34 - n * 0.015), at(a + v * 0.66 - n * 0.02), at(a + v * 0.87 + n * 0.012), at(e + n * 0.075)], [r * 0.62, r, r * 0.88, r * 0.46, 0.003], bone, (0.0, 1.0))
            if i < len(TIPS) - 1:                                                  # a shorter red lick in each gap
                g = e * 0.5 + np.array(TIPS[i + 1]) * 0.5; g = a + (g - a) * 0.9
                f.lick([at(a + (g - a) * 0.45, -0.004), at(a + (g - a) * 0.76, -0.004), at(g + n * 0.03, -0.004)], [r * 0.7, r * 0.55, 0.003], bone, (0.5, 1.0))
        for i, t in enumerate(np.linspace(0.8, 0.14, 6)):                           # the pale short ones over their roots
            g = np.array([math.cos(w := math.radians(-20 + 46 * t)), math.sin(w)]); a = line[int(t * 100)] + g * 0.016; v = g * (0.15 + 0.05 * t); e = a + v
            f.lick([at(a, 0.004), at(a + v * 0.55, 0.009), at(e, 0.005)], [0.026, 0.033, 0.004], bone, (0.0, 0.2))
        f.build(0.0116)


def add_marks(b):
    """The fire that lies on its breast and shoulders, and what each hoof leaves behind it."""
    for s, side in ((1, "R"), (-1, "L")):
        f = Flame(b, "flame.breast" + side, (s, -0.55, 0), flat=0.5); m = np.array([s, 1, 1.0]); q = lambda *p: np.array(p) * m
        f.lick([q(0.104, -0.232, 0.505), q(0.122, -0.19, 0.58), q(0.108, -0.14, 0.655), q(0.095, -0.115, 0.725)], [0.022, 0.036, 0.024, 0.003], "body", (0.55, 1.0))
        f.lick([q(0.112, -0.2, 0.545), q(0.127, -0.14, 0.6), q(0.118, -0.085, 0.66)], [0.028, 0.026, 0.003], "body", (0.5, 0.9))
        f.lick([q(0.1, -0.24, 0.53), q(0.1, -0.24, 0.62), q(0.083, -0.225, 0.7)], [0.028, 0.026, 0.003], "body", (0.55, 1.0))
        f.lick([q(0.004, -0.292, 0.49), q(0.038, -0.294, 0.54), q(0.078, -0.268, 0.59)], [0.017, 0.022, 0.003], "body", (0.55, 0.85), face=(0.2 * s, -1, 0.1))
        f.build(0.0092)
        for tag, table in (("leg", FORE), ("hind", HIND)):
            x, y = table[side]; f = Flame(b, "flame." + tag + side, (0.8, -0.6, 0), flat=0.55); o = q(x, y + 0.026, 0.06)
            for p, r, h in ((((0.012, 0.055, 0.02), (0.022, 0.095, 0.075), (0.03, 0.098, 0.15)), 0.032, (0.15, 1.0)), (((0.012, 0.075, -0.016), (0.03, 0.135, 0.005), (0.042, 0.165, 0.055)), 0.028, (0.3, 1.0)), (((0.0, 0.04, 0.05), (0.004, 0.05, 0.11), (0.002, 0.036, 0.165)), 0.024, (0.3, 1.0))):
                f.lick([o] + [o + np.array(e) * m for e in p], [r * 0.8, r, r * 0.6, 0.003], tag + side, h)
            f.build(0.009)


SCROLLS = (("body", 0.0066, ((0.06, 0.615), (0.115, 0.635), (0.17, 0.612), (0.182, 0.568), (0.15, 0.552), (0.134, 0.578))), ("body", 0.0066, ((0.17, 0.612), (0.225, 0.63), (0.272, 0.59), (0.268, 0.535), (0.232, 0.52), (0.218, 0.552))),
           ("hind{s}", 0.0066, ((0.262, 0.53), (0.268, 0.47), (0.24, 0.415), (0.205, 0.432))), ("head", 0.0066, ((-0.205, 0.83), (-0.172, 0.775), (-0.19, 0.725), (-0.232, 0.732), (-0.235, 0.77))), ("head", 0.006, ((-0.19, 0.725), (-0.16, 0.695), (-0.175, 0.655))))


def add_scrolls(b, voxel, smooth):
    """The scrolls cut in the bronze, the mouth and the nostrils: laid along the skin of each side, swelling and running out."""
    P, F = b.k._fuse(voxel, smooth); tree = BVHTree.FromPolygons(P.tolist(), F)
    def on(y, z, s, sink):
        hit = tree.ray_cast(Vector(b.out((0.5 * s, y, z))), Vector(b.way((-s, 0, 0))))
        return None if hit[0] is None else np.array(hit[0]) - np.array(hit[1]) * sink
    def line(name, pts, r, colour, bone, power=0.6):
        L = spline([(*p, 0) for p in pts], per=6)
        for s, side in ((1, "R"), (-1, "L")):
            got = [g for g in (on(y, z, s, 0.001) for y, z, _ in L) if g is not None]
            b.k.add(name + side, outward(tube(got, r * np.sin(np.pi * np.linspace(0.08, 0.96, len(got))) ** power, seg=8, per=1)), colour, bone.format(s=side), fuse=False)
    for i, (bone, r, pts) in enumerate(SCROLLS):
        line(f"scroll{i}", pts, r * 1.35, CUT, bone, 1.1)
    b.head = True; y, z = HC[1], HC[2]
    line("mouth", ((y - 0.172, z - 0.13), (y - 0.145, z - 0.133), (y - 0.114, z - 0.126)), 0.004, INK, "head")
    for s in (1, -1):
        g = on(y - 0.166, z - 0.098, s, 0.0025)
        b.k.add(f"nostril{s}", outward(ell(g, (0.007, 0.0125, 0.0095), rot=(35, 0, 0), sub=2)), INK, "head", fuse=False, surface="skin")
    b.head = False


ALMOND = [(-1.0, -0.62), (-0.45, 0.06), (0.1, 0.46), (0.6, 0.7), (1.0, 0.7), (0.9, 0.0), (0.42, -0.6), (-0.15, -0.84), (-0.7, -0.88)]


def eye(u, v):
    """Blank fire: white-hot in its middle."""
    c = np.tile(srgb(HOT), (len(u), 1))
    c[np.hypot(u / 0.95, (v + 0.08) / 0.7) > 1] = srgb("#FF8A1C")
    c[np.hypot((u + 0.05) / 0.44, (v + 0.1) / 0.32) < 1] = srgb("#FFE868")
    return c


def solarion(src, out):
    k = Kit(src, coat="fur"); b = Stage(k); voxel, smooth = 0.0112, 4
    add_body(b); add_head(b); add_feet(b)
    # (the wings' bronze is the body's, so that it is one with the shoulder; their fire is laid after the eyes)
    fires = []
    add_scrolls(b, voxel, smooth)
    k.build(voxel=voxel, smooth=smooth, band=0.007, wband=0.055)
    b.head = True; E = []; up = b.way((0, 0.1, 1.0))
    for s in (1, -1):
        n = b.way(unit(0.88 * s, -0.46, 0.06)); p = b.out(HC + (0.056 * s, -0.046, 0.014)); E.append((steady(k, p, n, up, reach=0.0026), n))
    b.head = False
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.037, 0.0275), ALMOND, eye, BRONZE, INK, up=tuple(up), rimwide=1.14, shut=1.06, line=0.17, rings=22, segs=72))
    add_mane(b); add_tail(b); add_wings(b); add_marks(b)
    k.export(out)


if __name__ == "__main__":
    solarion(*args())
