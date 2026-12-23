# Furnapede (No. 2851 of our own, grown from Centiskorch) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/furnapede.py -- <the export's Furnapede.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2851-Furnapede.jpg) and its three views: Centiskorch built like an iron
# stove: a great centipede of dark red barrels, reared in an S so that its head hangs forward over its own breast; in
# every barrel a furnace door, a black frame with four bars and the fire behind them, down the front of the raised part,
# on the flanks of the arch and all along the rear; black hooked legs; a broad helmet of a head, sooted over the snout,
# with two great toothed pincers as black as coal; three pairs of whips that end in flame, and a chimney for a tail.
# The drawing has no eye that can be made out: Centiskorch's yellow scowl is kept, small and lit, in the soot of the brow.
# Every barrel is a loose piece with all it wears, and keeps one set of weights from its place along the skeleton.
# For others: Barrels (barrels along a Serpent with places on each), door (a barred fire door on any surface), jawed.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, slab, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

Golem = sibling("regimonolith").Golem
ex = sibling("excavabbit"); eyes_of, lit, solid, ramp = ex.eyes_of, ex.lit, ex.solid, ex.ramp
cutout = sibling("totemsight").cutout
reweigh = sibling("nimbolga").reweigh
Serpent = sibling("naganapex").Serpent

RED, BACK, FLANK, RIM, DEEP = "#8A2A22", "#6E2224", "#8E3220", "#C4541E", "#2A120E"
IRON, IRONLT, IRONDK = "#2B2828", "#4A4646", "#191717"
FIRE = [(0.0, "#FFE05A"), (0.35, "#FFB02A"), (0.7, "#F8741A"), (1.0, "#D8420F")]
LIT = (0.55, 0.25, 0.06)

LINE = [(0.276, 0.452, 0.150), (0.264, 0.384, 0.104), (0.246, 0.302, 0.092), (0.222, 0.215, 0.092), (0.162, 0.110, 0.096), (0.078, 0.018, 0.102), (0.012, -0.062, 0.128),
        (-0.014, -0.102, 0.205), (-0.012, -0.086, 0.300), (-0.004, -0.044, 0.400), (0.0, -0.002, 0.500), (0.0, 0.020, 0.600), (0.0, 0.004, 0.690), (0.0, -0.058, 0.744), (0.0, -0.132, 0.728), (0.0, -0.172, 0.700)]
RADII = [0.052, 0.063, 0.072, 0.080, 0.087, 0.094, 0.101, 0.105, 0.104, 0.101, 0.097, 0.094, 0.092, 0.091, 0.088, 0.082]
D, F_ = (0, 0, -1.0), (0, -1.0, 0)
BELLY = [D, D, D, D, D, (0, -0.15, -1), (0, -0.7, -0.75), F_, F_, F_, F_, (0, -1, 0), (0, -0.75, -0.6), (0, -0.1, -1), (0, 0.4, -1), (0, 0.5, -1)]
JOINTS = [("body", 2.0), ("seg1", 3.1), ("seg2", 4.15), ("seg3", 5.1), ("seg4", 6.05), ("seg5", 6.85), ("seg6", 8.2), ("seg7", 9.45), ("seg8", 10.7), ("head", 14.6)]


class Barrels:
    """The body cut into barrels of equal length: place(i, deg, x, lift) lies on the i-th, deg round from its belly toward
    +X and x along it from its middle (-1 to 1, toward the head)."""

    def __init__(self, n):
        self.w = Serpent(LINE, RADII, BELLY); self.n = n; self.long = self.w.long / n
        self.joint = [(b, float(np.interp(q, np.arange(len(LINE)), self.w.knots))) for b, q in JOINTS]

    def mid(self, i):
        return (i + 0.5) * self.long

    def r(self, s, x):
        return np.interp(s, self.w.cum, self.w.r) * (1.02 - 0.155 * np.abs(x) ** 3.4)

    def place(self, i, deg, x, lift=0.0):
        deg, x, lift = np.broadcast_arrays(np.asarray(deg, float), np.asarray(x, float), np.asarray(lift, float)); s = np.clip(self.mid(i) + x * self.long * 0.5, 0, self.w.long); q = np.radians(deg)
        m = 2.7; sq = (np.abs(np.cos(q)) ** m + np.abs(np.sin(q)) ** m) ** (-1 / m)                # a barrel a little squared
        rr = self.r(self.mid(i), x) * (0.45 + 0.55 * sq) + lift; W = self.w
        return W.of(W.P, s) + (W.of(W.B, s) * np.cos(q)[..., None] + W.of(W.S, s) * np.sin(q)[..., None]) * rr[..., None]

    def shares(self, s):
        """How much of each bone a place s along the body follows: the bone whose joint it has last passed, eased over the next."""
        w = {}; left = 1.0
        for b, at in self.joint[::-1]:
            g = float(smoothstep(at - 0.045, at + 0.045, np.array([s]))[0]) if b != "body" else 1.0
            if g * left > 0.004:
                w[b] = g * left
            left *= 1 - g
        return w


def add_barrels(b, B):
    q = np.linspace(0, 360, 34, endpoint=False); X = np.array([-1.04, -1.0, -0.93, -0.80, -0.45, 0.0, 0.45, 0.80, 0.93, 1.0, 1.04]); inn = np.array([0.80, 0.93, 0.985, 1, 1, 1, 1, 1, 0.985, 0.93, 0.80])
    for i in range(B.n):
        R = []
        for x, g in zip(X, inn):
            P = B.place(i, q, np.full(34, x)); c = B.place(i, q, np.full(34, x)).mean(0); R.append(c + (P - c) * g)
        V, F = solid(np.array(R)); deg = np.tile(np.minimum(q, 360 - q), len(X)); x = np.repeat(X, 34)
        up = B.w.of(B.w.B, B.mid(i))[2]                                       # how far its belly looks down: the rear, the arch
        C = ramp(deg, [(0, "#7E2F1E"), (45, FLANK), (100, RED), (130, BACK), (180, BACK)]) if up < -0.4 else ramp(deg, [(0, "#7E2E1F"), (60, RED), (110, RED), (150, BACK), (180, BACK)])
        e = (smoothstep(0.62, 0.95, np.abs(x)) * (np.abs(x) < 1.02) * np.clip((150 - deg) / 60, 0.10, 1) * 0.55)[:, None]; C = C * (1 - e) + srgb(RIM) * e
        C[np.abs(x) > 0.985] = srgb(DEEP); C = np.vstack([C, srgb(DEEP)[None], srgb(DEEP)[None]])
        b.add(f"s{i}_barrel", (V, F), None, "body", tint=C, fuse=False, surface="shell")


def door(b, name, at, w, h, bars=4, arch=0.0, bone="body", latch=1):
    """A stove's door on a surface at(u, v, lift), u across it and v up: a thick black frame, the fire behind, four bars."""
    def shape(a, c, arc):
        P = [(-a, -c), (a, -c), (a, c - arc)] + ([(a * math.cos(t), c - arc + arc * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] if arc else []) + [(-a, c - arc)]
        return P
    b.add(name + "plate", cutout(at, shape(w, h, arch), 0.0095, 0.022, w * 0.55), IRON, bone, fuse=False, surface="metal")
    V, F = cutout(at, shape(w * 0.76, h * 0.72, arch * 0.8), 0.0112, 0.004, w * 0.34); lo, hi = at([0], [-h * 0.72], [0.011])[0], at([0], [h * 0.72], [0.011])[0]; t = np.clip((V - lo) @ (hi - lo) / ((hi - lo) @ (hi - lo)), 0, 1)
    side = np.abs((V - (lo + hi) / 2) @ unit(*(at([w * 0.5], [0], [0])[0] - at([-w * 0.5], [0], [0])[0]))) / w
    b.add(name + "fire", (V, F), None, bone, tint=ramp(np.clip(t * 0.85 + side * 0.25, 0, 1), FIRE), fuse=False, glow=LIT, surface="skin")
    L = [at([u], [v], [0.0125])[0] for u, v in shape(w * 0.88, h * 0.86, arch * 0.9)]                     # the raised rim round the opening
    b.add(name + "rim", outward(tube(L + L[:1], [w * 0.105] * (len(L) + 1), seg=6, per=1)), IRONLT, bone, fuse=False, surface="metal")
    for j in range(bars - 1):
        u = (j - (bars - 2) / 2) * w * 1.52 / bars; top = h * 0.78 - (arch * 0.8 * (1 - math.sqrt(max(1 - (u / (w * 0.76)) ** 2, 0))) if arch else 0)
        b.add(f"{name}bar{j}", outward(tube([at([u], [v], [0.0145])[0] for v in (-h * 0.78, 0, top)], [w * 0.085] * 3, seg=6, per=2)), IRON, bone, fuse=False, surface="metal")
    if latch:
        b.add(name + "latch", outward(ell(at([w * 1.03 * latch], [0], [0.010])[0], (w * 0.17,) * 3, sub=1)), IRONLT, bone, fuse=False, surface="metal")


def add_doors(b, B):
    long = B.long
    for i in range(B.n):
        s = B.mid(i); up = B.w.of(B.w.B, s); r = float(B.r(s, 0)); k = 57.3 / r
        if up[1] < -0.75 and up[2] > -0.30:                                                     # the raised part: one on its breast
            at = lambda u, v, l, i=i: B.place(i, 6 - np.ravel(u) * k * -1.0, np.ravel(v) / long * 2, l)
            door(b, f"s{i}_front", at, r * 0.60, long * 0.355, 4, long * 0.20)
        if up[2] < -0.45 or B.w.P[int(s / B.w.long * 419)][2] > 0.55:                           # the rear and the arch: one on each flank
            if i == 0:
                continue
            m = 96 if up[2] < -0.45 and s < B.w.long * 0.5 else 92
            for g in (1, -1):
                at = lambda u, v, l, i=i, g=g, m=m: B.place(i, g * (m + np.ravel(v) * k), np.ravel(u) / long * 2, l)
                door(b, f"s{i}_side{'R' if g > 0 else 'L'}", at, long * 0.315, r * 0.42, 4, 0.0, latch=g)


def claw(b, name, P, r, bone="body"):
    V, F = outward(tube(P, r, seg=8, per=4)); b.add(name, (V, F), None, bone, tint=lit(V, F, (IRONDK, IRON, "#5A5656")), fuse=False, surface="shell")


def add_legs(b, B):
    for i in range(B.n):
        s = B.mid(i); up = B.w.of(B.w.B, s); r = float(B.r(s, 0)); T = B.w.of(B.w.T, s)
        for g in (1, -1):
            nm = f"s{i}_leg{'R' if g > 0 else 'L'}"
            if up[2] < -0.45 and s < B.w.long * 0.5:                                            # on the ground: a knee thrown out, a hook down to it
                p = B.place(i, g * 52, 0.0, -0.012); o = B.place(i, g * 75, 0.0, 0) - B.w.of(B.w.P, s); o = unit(o[0], o[1], 0); low = p[2]
                k = p + o * 0.040 + np.array([0, 0, 0.012]); t = k + o * 0.034; t[2] = 0.003
                if low > 0.10:
                    t[2] = low - 0.075
                claw(b, nm + "a", [p, (p + k) / 2 + (0, 0, -0.004), k], [0.0145, 0.0135, 0.0150]); claw(b, nm + "b", [k - o * 0.004 + (0, 0, 0.006), k + o * 0.026 + (0, 0, -0.012), (k + o * 0.034) * (1, 1, 0) + np.array([0, 0, (k[2] + t[2]) / 2 - 0.006]), t], [0.0150, 0.0145, 0.0100, 0.0008])
            elif i < B.n - 1:                                                                   # on the raised part: a hook that hangs from each side
                p = B.place(i, g * (66 if up[1] < -0.75 else 48), -0.1, -0.010); o = unit(*(B.place(i, g * 72, 0, 0) - B.w.of(B.w.P, s)))
                k = p + o * 0.034; dn = -T * 0.75 + up * 0.35 if up[1] < -0.6 else up
                claw(b, nm, [p, k, k + o * 0.016 + dn * 0.034, k + dn * 0.080 + o * 0.004], [0.0150, 0.0165, 0.0125, 0.0008])


def add_chimney(b, B):
    p, d = np.array(LINE[0]), -B.w.T[0]; p = p + d * 0.004; d = unit(*(d + np.array([0, 0, 0.35])))
    V, F = outward(lathe(p, d, [(0, -0.02), (0.050, -0.02), (0.046, 0.012), (0.043, 0.040), (0.049, 0.072), (0.060, 0.096), (0.064, 0.106), (0.062, 0.114), (0.052, 0.114), (0.046, 0.094), (0, 0.090)], seg=30)); h = (V - p) @ d
    b.add("s0_chimney", (V, F), None, "body", tint=ramp(h, [(-0.02, RED), (0.0, "#7A3018"), (0.05, "#6A3A20"), (0.088, "#3A2620"), (0.112, IRONDK)]), fuse=False, surface="metal")
    b.add("s0_ember", outward(lathe(p + d * 0.090, d, [(0, 0), (0.0475, 0), (0.044, 0.010), (0, 0.014)], seg=24)), "#FF9A2A", "body", fuse=False, glow=LIT, surface="skin")
    x = unit(*np.cross(d, (0, 0, 1.0))); y = np.cross(d, x)
    for j in range(7):
        a = 2 * math.pi * (j + 0.3) / 7; o = lambda e: x * math.cos(e) + y * math.sin(e); q = lambda e, h_, l: p + d * h_ + o(a + e) * (np.interp(h_, [0.012, 0.040, 0.072, 0.096], [0.046, 0.043, 0.049, 0.060]) + l)
        P = [q(0, 0.022, 0.001), q(0, 0.042, 0.0015), q(0, 0.066, 0.0015), q(0, 0.082, 0.001)]; b.add(f"s0_slot{j}", outward(tube(P, [0.004, 0.0088, 0.0092, 0.004], seg=7, per=3)), "#FFA02C", "body", fuse=False, glow=LIT, surface="skin")
    for g in (1, -1):                                                                          # two hooks beneath it
        e = B.place(0, g * 62, -0.6, -0.006); o = unit(*(e - p)); claw(b, f"s0_hook{g}", [e, e + o * 0.034 + d * 0.012, e + o * 0.034 + d * 0.040 + (0, 0, 0.014), e + o * 0.014 + d * 0.066 + (0, 0, 0.036)], [0.013, 0.0135, 0.0095, 0.0008])


# ==== the head ================================================================================================================
HC = np.array([0, -0.232, 0.672])


def add_head(b):
    A = lambda n, c, r, rot=(0, 0, 0), m=False: b.add(n, ell(np.array(c) + HC, r, rot=rot), RED, "head", mirror=m)
    A("skull", (0, 0.010, 0.008), (0.098, 0.100, 0.066), (18, 0, 0)); A("snout", (0, -0.066, -0.032), (0.058, 0.050, 0.044), (20, 0, 0)); A("cheek", (0.074, -0.010, -0.034), (0.040, 0.066, 0.046), (12, 0, -8), True)
    A("brow", (0.044, -0.062, 0.010), (0.044, 0.036, 0.024), (24, 14, -16), True); b.add("nape", tube([(0, -0.120, 0.722), (0, -0.175, 0.704), HC], [0.074, 0.080, 0.078], seg=18), RED, "head")
    b.add("lip", tube([HC + (-0.040, -0.088, -0.064), HC + (0, -0.106, -0.066), HC + (0.040, -0.088, -0.064)], [0.013, 0.017, 0.013], seg=12), "#8E3024", "head")
    # soot over the snout, thinning up the brow, and a crease down the middle
    rs = np.random.RandomState(3); G = rs.uniform(0, 6.28, (6, 2)); K = rs.uniform(55, 130, (6, 3))
    grain = lambda P: sum(np.sin(P @ k + g[0]) for k, g in zip(K, G)) / 6
    def soot(P):
        q = P - HC; d = np.sqrt((q[:, 0] / 0.074) ** 2 + ((q[:, 1] + 0.105) / 0.075) ** 2 + ((q[:, 2] + 0.022) / 0.052) ** 2); return inside(d - 0.92 + grain(P) * 0.30, 0.22) * 0.88
    b.paint(soot, "#1F1918"); b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.0042, 0.003) * inside(P[:, 1] - HC[1] + 0.050, 0.02), "#2A1412", on=["skull", "snout", "brow"])


def jawed(b):
    """The pincers: each a thick toothed blade cut from one outline, in the plane that falls forward from the face, with a
    raised bevelled back along its outer edge."""
    ez = unit(0, -0.70, -0.72); n = unit(0, -0.72, 0.70); o = HC + (0, -0.030, -0.040)
    O = [(0.056, 0.000), (0.118, -0.012), (0.146, 0.030), (0.166, 0.092), (0.160, 0.158), (0.128, 0.212), (0.086, 0.246), (0.036, 0.262), (0.058, 0.232), (0.068, 0.212), (0.060, 0.188), (0.082, 0.186), (0.098, 0.164), (0.084, 0.142), (0.106, 0.136), (0.114, 0.112), (0.104, 0.092), (0.118, 0.080), (0.100, 0.052), (0.074, 0.040)]
    I = [(0.070, 0.004), (0.114, 0.000), (0.136, 0.034), (0.154, 0.094), (0.148, 0.152), (0.120, 0.202), (0.080, 0.234), (0.056, 0.248), (0.080, 0.214), (0.108, 0.172), (0.122, 0.128), (0.126, 0.088), (0.108, 0.046)]
    def tone(V, hot):
        t = np.clip((V - o) @ ez / 0.26, 0, 1); up = np.clip((V - o) @ n / 0.022, -1, 1); return ramp(t, [(0, "#2C2A2B"), (0.45, "#383334"), (0.8, "#46322F"), (1, "#3A2624")]) * (1 + hot + 0.12 * up)[:, None]
    for nm, L, th, hot in (("jaw", O, 0.030, -0.12), ("jawback", I, 0.045, 0.22)):
        V, F = slab(L, o, (1, 0, 0), ez, th); b.add(nm, (V, F), None, "head", tint=np.clip(tone(V, hot), 0, 1), fuse=False, mirror=True, surface="shell")
    rs = np.random.RandomState(5)                                                             # ash on them
    for i in range(9):
        t = rs.uniform(0.1, 0.95); a, c = np.interp(t, np.linspace(0, 1, 6), [0.092, 0.128, 0.142, 0.130, 0.096, 0.056]), np.interp(t, np.linspace(0, 1, 6), [0.010, 0.048, 0.098, 0.150, 0.196, 0.232]); p = o + np.array([a + rs.uniform(-0.010, 0.010), 0, 0]) + ez * c + n * 0.0228; r = rs.uniform(0.0030, 0.0062)
        b.add(f"ash{i}", slab([(r * math.cos(q) * rs.uniform(0.7, 1.3), r * math.sin(q)) for q in np.arange(6) * math.pi / 3], p, (1, 0, 0), ez, 0.003), "#6E6562", "head", fuse=False, mirror=True, surface="shell")
    for g in (1, -1):                                                                          # the palps, and small teeth between them
        q = HC + (0.036 * g, -0.092, -0.062); claw(b, f"palp{g}", [q, q + (0.010 * g, -0.012, -0.024), q + (0.000, -0.018, -0.054)], [0.0145, 0.0125, 0.0008], "head")
    for i in range(4):
        q = HC + ((i - 1.5) * 0.0125, -0.105, -0.072); claw(b, f"tooth{i}", [q, q + (0, -0.002, -0.022)], [0.0062, 0.0040], "head")


def add_whips(b):
    for i, (P, r) in enumerate((([(0.046, -0.215, 0.722), (0.060, -0.205, 0.800), (0.094, -0.170, 0.868), (0.146, -0.115, 0.888), (0.200, -0.070, 0.866), (0.234, -0.040, 0.862)], 0.0105),
                                ([(0.090, -0.215, 0.700), (0.140, -0.190, 0.738), (0.200, -0.150, 0.768), (0.256, -0.110, 0.766), (0.296, -0.085, 0.752)], 0.0092),
                                ([(0.106, -0.225, 0.662), (0.150, -0.225, 0.630), (0.176, -0.220, 0.555), (0.180, -0.210, 0.470), (0.204, -0.195, 0.418), (0.244, -0.180, 0.432)], 0.0092))):
        P = np.array(P); b.add(f"socket{i}", outward(ell(P[0] + (P[1] - P[0]) * 0.14, (0.0175, 0.0175, 0.0175), sub=2)), RED, "head", fuse=False, mirror=True, surface="shell")
        V, F = tube(P, r * np.array([1.15, 1.05, 1.0, 0.95, 0.9, 0.85])[:len(P)], seg=8, per=5); L = spline(P, n=60); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1) / 59.0
        b.add(f"whip{i}", outward((V, F)), None, "head", tint=ramp(j, [(0, "#7A2A24"), (0.3, "#5E2422"), (0.7, "#3E2020"), (0.92, "#4A2018"), (1, "#C4541E")]), fuse=False, mirror=True, surface="skin")
        # the flame at its end: two unlike tongues, yellow at the root
        e = P[-1]; d = unit(*(P[-1] - P[-2])); up = np.array([0, 0, 1.0])
        for h, (a, L_, w) in enumerate(((0.55, 0.074, 0.0150), (1.25, 0.044, 0.0115))):
            q = unit(*(d + up * a)); T = [e - d * 0.012, e + d * 0.014 + q * L_ * 0.12, e + q * L_ * 0.55 + d * 0.012, e + q * L_ + up * 0.010 - d * 0.006]; V, F = tube(T, [r * 0.9, w, w * 0.62, 0.0008], seg=8, per=4); t = np.clip(np.linalg.norm(V - T[0], axis=1) / (L_ + 0.012), 0, 1)
            b.add(f"flame{i}{h}", outward((V, F)), None, "head", tint=ramp(t, [(0, "#F06A18"), (0.25, "#FFC23A"), (0.55, "#FF8A20"), (1, "#E2380F")]), fuse=False, glow=LIT, mirror=True, surface="skin")


EYEO = [(-1.0, -0.62), (-0.4, -0.02), (0.2, 0.42), (0.7, 0.78), (1.05, 0.92), (0.92, 0.22), (0.5, -0.45), (0.0, -0.85), (-0.55, -0.95)]


def furnapede(src, out):
    k = Kit(src, coat="shell"); b = Golem(k); B = Barrels(16)
    P = [B.w.of(B.w.P, s) for s in np.linspace(0.02, B.w.long, 26)]; R = [float(np.interp(s, B.w.cum, B.w.r)) * 0.5 for s in np.linspace(0.02, B.w.long, 26)]
    b.add("core", tube(P, R, seg=16, per=2), DEEP, "body"); add_head(b)
    parts = k.parts; k.parts = [p for p in parts if p["fuse"] and p["bone"] == "head"]; H = b.skin(0.0064); k.parts = parts
    add_barrels(b, B); add_doors(b, B); add_legs(b, B); add_chimney(b, B); jawed(b); add_whips(b)
    def weigh(P, W, bi):
        far = W[:, bi["head"]].copy(); M = np.zeros_like(W); s = B.w.place(P)[0]; q = np.round(s / 0.01).astype(int)
        for u in np.unique(q):
            for bone, w in B.shares(u * 0.01).items():
                M[q == u, bi[bone]] = w
        return M * (1 - far)[:, None] + W * far[:, None] * 0 + np.eye(W.shape[1])[bi["head"]] * far[:, None]
    k.weigh = weigh; loose = [dict(p) for p in k.parts]
    ob = b.build(voxel=0.0068, smooth=3, band=0.004, wband=0.03)
    for i in range(B.n):
        w = B.shares(B.mid(i)); reweigh(b, ob, loose, (f"s{i}_",), lambda Q, w=w: {g: np.full(len(Q), v) for g, v in w.items()})
    n = unit(0.50, -0.80, 0.36); p = HC + (0.046, -0.085, 0.012); p = np.array(H.ray_cast(tuple(p + n * 0.2), tuple(-n))[0])
    look = lambda u, v: ramp(np.hypot(u, v), [(0.1, "#FFF08A"), (0.6, "#FFC832"), (1.0, "#F88A1A")]); slit = [(-0.16, 0.42), (-0.03, 0.0), (-0.12, -0.80), (-0.26, -0.05)]
    eyes_of(b, H, p, n, (0.0270, 0.0165), EYEO, [(None, look, LIT), (slit, "#2A0E08", None)], "#140E0E", brow=(-0.02, 0.6), line=0.34, fine=0.010, rim=1.26, shut="#F2A02A")
    k.export(out)


if __name__ == "__main__":
    furnapede(*args())
