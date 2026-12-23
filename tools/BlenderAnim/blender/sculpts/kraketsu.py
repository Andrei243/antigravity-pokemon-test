# Kraketsu (No. 2853 of our own, grown from Grapploct) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/kraketsu.py -- <the export's Kraketsu.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/galar/2853-Kraketsu.jpg) and its three views: Grapploct grown into a champion:
# a blue octopus of a wrestler with six muscled arms that end in fists, a pale sucker on every knuckle, two raised and
# flexed, two low and bent, one thrown forward on its right and one held down at its left hip; two long tentacles that
# fall from its face like a moustache and curl; a great mantle leaning back over a scowl; its new feature, a champion's
# belt of dark blue with an eight-sided plate; and four thick tentacles for legs, pale and suckered on their inner sides.
# (The brief speaks of eight arms ending in fists: the drawing has six, and four legs. The top and the low pair hang on
# arm2, the front pair on arm, each eased: the clips throw those bones straight back over the head.)
# For others: Tentacle (a tube with places round it, a pale underside and suckers), sucker, fist (closed on nothing),
# Hoop (an oval belt with places on it for plates).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, sheet, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

Bird = sibling("glacirune").Bird
ex = sibling("excavabbit"); eyes_of, lit, solid, ramp = ex.eyes_of, ex.lit, ex.solid, ex.ramp
cutout = sibling("totemsight").cutout
ease = sibling("aurelias").ease

BLUE, SHADE, LIGHT = "#366B92", "#274F6E", "#4A80A8"
CREAM, CREAMDK, CREAMLT = "#D6C9AA", "#A8987A", "#E4DABF"
NAVY, NAVYLT, NAVYDK, INK = "#1F3654", "#2F4D74", "#132238", "#14202E"


class Tentacle:
    """A limb along pts: at(t, a, lift) is its skin, t along it (0 to 1), a radians round it from its underside; under is the
    way that underside looks at each of its points."""

    def __init__(self, pts, radii, under, n=70):
        self.pts, self.radii, self.n = np.array(pts, float), radii, n; q = spline(pts, per=30); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        self.P = spline(pts, n=n); knots = c[::30] / c[-1]; self.long = c[-1]; t = np.linspace(0, 1, n); self.r = np.interp(t, knots, radii)
        T = np.gradient(self.P, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True); U = np.stack([np.interp(t, np.linspace(0, 1, len(under)), np.array(under, float)[:, i]) for i in range(3)], 1)
        U -= self.T * (U * self.T).sum(1, keepdims=True); self.U = U / np.linalg.norm(U, axis=1, keepdims=True); self.S = np.cross(self.T, self.U)

    def of(self, A, t):
        x = np.asarray(t, float) * (self.n - 1); return np.stack([np.interp(x, np.arange(self.n), A[:, i]) for i in range(3)], -1)

    def at(self, t, a, lift=0.0):
        t, a, lift = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float), np.asarray(lift, float)); r = np.interp(t * (self.n - 1), np.arange(self.n), self.r) + lift
        return self.of(self.P, t) + (self.of(self.U, t) * np.cos(a)[..., None] + self.of(self.S, t) * np.sin(a)[..., None]) * r[..., None]

    def body(self, b, name, bone, colour=BLUE, seg=16):
        b.add(name, tube(self.pts, self.radii, seg=seg), colour, bone)

    def under(self, b, name, bone, t0, t1, wide, cups, big=0.42, rows=1):
        """The pale strip along its underside, drawn to a point at each end, and suckers down it."""
        n = 30; w = lambda u: wide * np.sin(np.pi * np.clip(u * 0.93 + 0.05, 0, 1)) ** 0.45
        V, F = outward(sheet(lambda u, v: self.at(t0 + (t1 - t0) * u, (v - 0.5) * 2 * w(u), 0.0012 + 0.0022 * (1 - (2 * v - 1) ** 2)), n, 7, 0.007)); v = np.abs(np.tile(np.tile(np.linspace(-1, 1, 7), n), 2))
        b.add(name + "strip", (V, F), None, bone, tint=ramp(v, [(0, CREAM), (0.6, CREAM), (1, CREAMDK)]), fuse=False, surface="skin")
        s, i, last = t0 + 0.05 * (t1 - t0), 0, None
        while s < t1 - 0.02 and i < cups:
            r = float(np.interp(s, np.linspace(0, 1, self.n), self.r)); q = max(r * big, 0.0072); a = 0.0 if rows == 1 else (0.46 if i % 2 else -0.46); p = self.at(s, a, 0.001); sucker(b, f"{name}cup{i}", p, p - self.of(self.P, s), q, bone)
            s += q * (2.35 if rows == 1 else 1.35) / self.long; i += 1


def sucker(b, name, p, n, r, bone, tall=0.55):
    """A round pale cup with a dimple."""
    V, F = outward(lathe(p, n, [(0, -r * 0.4), (r, -r * 0.4), (r * 1.02, r * tall * 0.35), (r * 0.84, r * tall), (r * 0.52, r * tall * 0.95), (r * 0.30, r * tall * 0.45), (0, r * tall * 0.38)], seg=9)); d = np.linalg.norm(np.cross(V - np.asarray(p), unit(*n)), axis=1) / r
    b.add(name, (V, F), None, bone, tint=ramp(d, [(0, CREAMDK), (0.34, CREAMDK), (0.55, CREAMLT), (0.9, CREAMLT), (1.02, CREAMDK)]), fuse=False, surface="skin")


def fist(b, tag, c, way, back, R, bone, thumb=1):
    """A clenched fist about c: way the knuckles are driven, back the way the back of the hand looks; a sucker on three knuckles."""
    c = np.array(c, float); d = unit(*way); k = np.array(back, float); k = unit(*(k - d * (k @ d))); s = np.cross(d, k)
    P = lambda x, y, z: c + (s * x + k * y + d * z) * R
    V, F = ell((0, 0, 0), (0.98, 0.72, 0.86), sub=3); b.add("palm" + tag, (P(0, 0, 0) + ((V[:, :1] * s + V[:, 1:2] * k + V[:, 2:] * d) * R), F), BLUE, bone)
    for i in range(4):
        x = (i - 1.5) * 0.50; g = (0.94, 1.02, 1.0, 0.90)[i]; Q = [P(x * 0.94, 0.42, 0.30), P(x, 0.46, 0.78 * g), P(x, 0.02, 1.12 * g), P(x * 0.97, -0.52, 0.86 * g), P(x * 0.92, -0.62, 0.38)]
        V, F = outward(tube(Q, np.array([0.24, 0.285, 0.275, 0.265, 0.22]) * R, seg=10, per=4)); b.add(f"finger{tag}{i}", (V, F), None, bone, tint=lit(V, F, (SHADE, BLUE, LIGHT)), fuse=False, surface="skin")
        if i != (3 if thumb > 0 else 0):
            p = P(x, 0.60, 0.96 * g); sucker(b, f"knuckle{tag}{i}", p, k * 0.62 + d * 0.78, 0.235 * R, bone, 0.6)
    x = 0.98 * thumb; V, F = outward(tube([P(x * 0.9, 0.05, 0.05), P(x * 1.05, -0.42, 0.42), P(x * 0.62, -0.78, 0.80), P(x * 0.18, -0.84, 0.84)], np.array([0.27, 0.27, 0.25, 0.20]) * R, seg=10, per=4)); b.add("thumb" + tag, (V, F), None, bone, tint=lit(V, F, (SHADE, BLUE, LIGHT)), fuse=False, surface="skin")


# ==== the trunk and the head ==================================================================================================
def add_body(b):
    B = lambda n, c, r, rot=(0, 0, 0), m=False, bone="body": b.add(n, ell(c, r, rot=rot), BLUE, bone, mirror=m)
    B("chest", (0, -0.006, 0.500), (0.128, 0.084, 0.082)); B("belly", (0, -0.004, 0.405), (0.106, 0.084, 0.080)); B("hips", (0, 0.004, 0.302), (0.104, 0.088, 0.056)); B("traps", (0, 0.022, 0.560), (0.098, 0.066, 0.060))
    B("pec", (0.052, -0.062, 0.502), (0.056, 0.034, 0.046), (0, 10, -14), True); B("shoulder", (0.116, 0.010, 0.545), (0.048, 0.050, 0.048), (0, -20, 0), True); B("lat", (0.096, 0.020, 0.455), (0.044, 0.056, 0.058), (0, 0, 0), True)
    # the head: a broad face that runs down into the two tentacles, and the mantle leaning back over it, the largest mass
    B("face", (0, -0.034, 0.655), (0.092, 0.088, 0.080)); B("muzzle", (0, -0.082, 0.612), (0.060, 0.044, 0.056)); B("mantle", (0, 0.062, 0.712), (0.124, 0.124, 0.108), (-18, 0, 0)); B("crown", (0, 0.010, 0.728), (0.098, 0.092, 0.072), (-14, 0, 0))
    b.add("brow", tube([(0.012, -0.126, 0.672), (0.044, -0.116, 0.695), (0.078, -0.078, 0.716)], [0.0155, 0.0200, 0.0140], seg=12), BLUE, "body", mirror=True)
    b.add("nose", tube([(0, -0.112, 0.690), (0, -0.126, 0.650), (0, -0.126, 0.600)], [0.013, 0.021, 0.026], seg=12), BLUE, "body")
    b.add("cheek", ell((0.060, -0.074, 0.632), (0.030, 0.032, 0.026)), BLUE, "body", mirror=True)
    b.paint(lambda P: inside(P[:, 2] - 0.300, 0.02) * inside(np.abs(P[:, 0]) - 0.06, 0.03) * inside(np.abs(P[:, 1]) - 0.06, 0.03) * 0.7, SHADE)


BEARD = [(0.024, -0.124, 0.612), (0.025, -0.142, 0.562), (0.038, -0.148, 0.512), (0.074, -0.150, 0.482), (0.120, -0.146, 0.494), (0.142, -0.142, 0.540), (0.122, -0.140, 0.582), (0.086, -0.142, 0.574), (0.080, -0.146, 0.540), (0.101, -0.150, 0.531)]
BEARDR = [0.032, 0.031, 0.029, 0.0255, 0.022, 0.0185, 0.0150, 0.0118, 0.0092, 0.0060]


def add_beard(b):
    for g, s in ((1, "R"), (-1, "L")):
        m = 10 if g > 0 else 8; U = [(0.8, 0.2, 0.0), (0.9, 0.15, -0.1), (0.35, 0.1, -0.9), (-0.1, 0, -1), (0.6, 0, -0.8), (1, 0, 0.1), (0.3, 0, 1), (-0.8, 0, 0.6), (-0.8, 0, -0.6), (0, 0, -1)]
        T = Tentacle([np.array(p) * (g, 1, 1) for p in BEARD[:m]], BEARDR[:m - 1] + [0.006], [np.array(u) * (g, 1, 1) for u in U[:m]]); T.body(b, "beard" + s, "body"); T.under(b, "beard" + s, "body", 0.20, 0.86 if g > 0 else 0.94, 0.62, 16, 0.42)


def add_legs(b):
    for g, s in ((1, "R"), (-1, "L")):
        for y, bone, k in ((-1, "leg", 1.0), (1, "hind", 0.94)):
            f = lambda p: np.array([p[0] * g, p[1] * y + 0.004, p[2]])
            P = [f(p) for p in ((0.040, 0.030, 0.296), (0.108, 0.074, 0.288), (0.166, 0.116, 0.246), (0.180, 0.130, 0.165), (0.178, 0.132, 0.096), (0.198, 0.150, 0.043), (0.246, 0.182, 0.0280), (0.292, 0.200, 0.037), (0.318, 0.198, 0.060))]
            U = [np.array(u) * (g, y, 1) for u in ((0, 0, -1), (-0.3, -0.2, -1), (-0.8, -0.6, -0.5), (-0.8, -0.6, 0), (-0.8, -0.6, -0.1), (-0.6, -0.5, -0.8), (0, 0, -1), (0, 0, -1), (0.5, 0, -1))]
            T = Tentacle(P, np.array([0.064, 0.064, 0.060, 0.053, 0.043, 0.032, 0.0195, 0.0120, 0.0050]) * k, U); T.body(b, bone + s, bone + s, seg=18); T.under(b, bone + s, bone + s, 0.20, 0.80, 0.66, 15, 0.40, rows=2)
    # the suckers that show along the lower edges of the front legs from ahead are the same two rows, splayed


class Hoop:
    """An oval belt: at(u, z, lift), u metres round it from its front toward +X."""

    def __init__(self, c, rx, ry):
        q = np.linspace(-math.pi, math.pi, 721); m = 2.3; r = (np.abs(np.sin(q) / rx) ** m + np.abs(np.cos(q) / ry) ** m) ** (-1 / m); self.P = np.stack([c[0] + r * np.sin(q), c[1] - r * np.cos(q)], 1)
        d = np.gradient(self.P, axis=0); self.N = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True); g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))]); self.g = g - g[360]; self.half = g[-1] / 2

    def at(self, u, z, lift=0.0):
        u, z, lift = np.broadcast_arrays(np.asarray(u, float), np.asarray(z, float), np.asarray(lift, float)); u = (u + self.half) % (2 * self.half) - self.half; f = lambda A: np.stack([np.interp(u, self.g, A[:, i]) for i in (0, 1)], -1)
        return np.concatenate([f(self.P) + f(self.N) * lift[..., None], z[..., None]], -1)


def add_belt(b):
    H = Hoop((0, -0.004), 0.126, 0.105); u = np.linspace(-H.half, H.half, 72, endpoint=False); prof = [(-0.047, -0.012), (-0.050, 0.004), (-0.047, 0.010), (-0.036, 0.011), (-0.033, 0.0075), (0.033, 0.0075), (0.036, 0.011), (0.047, 0.010), (0.050, 0.004), (0.047, -0.012)]; zc = 0.400
    R = np.array([[H.at(a, zc + z, l) for z, l in prof] for a in u]); n, m = R.shape[:2]; V = R.reshape(-1, 3); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j] for i in range(n) for j in range(m)]
    c = np.tile(np.array([1, 1, 1, 1, 0, 0, 1, 1, 1, 1.0]), n)[:, None]; b.add("belt", outward((V, F)), None, "body", tint=srgb(NAVYDK) * (1 - c) + srgb(NAVY) * c, fuse=False, surface="leather")
    at = lambda x, z, l: H.at(np.ravel(x), zc + np.ravel(z), l)
    def plate(nm, u0, w, h, cut, l, tones, both=True):
        O = lambda q: [(u0 + x * q, y * q2) for x, y, q2 in ((-w + cut, -h, 1), (w - cut, -h, 1), (w, -h + cut, 1), (w, h - cut, 1), (w - cut, h, 1), (-w + cut, h, 1), (-w, h - cut, 1), (-w, -h + cut, 1))]
        for i, (q, dl, col) in enumerate(((1.0, 0.0, tones[0]), (0.84, 0.0050, tones[1]), (0.76, 0.0085, tones[2]))):
            P = [(u0 + (x - u0) * q, y * q) for x, y in O(1.0)]; b.add(f"{nm}{i}", cutout(at, P, l + dl, 0.018, 0.035), col, "body", fuse=False, surface="metal")
    plate("buckle", 0.0, 0.078, 0.067, 0.030, 0.021, (NAVYDK, NAVYLT, "#203A5E"))
    for g in (1, -1):
        plate(f"side{g}", 0.118 * g, 0.030, 0.043, 0.008, 0.015, (NAVYDK, NAVYLT, NAVY)); plate(f"hip{g}", 0.186 * g, 0.028, 0.040, 0.008, 0.014, (NAVYDK, NAVYLT, NAVY))
    sh = [(-0.044, 0.012), (-0.030, 0.034), (-0.012, 0.040), (-0.012, 0.034), (-0.027, 0.028), (-0.038, 0.010)]; b.add("shine", cutout(at, sh, 0.0315, 0.004, 0.02), "#5C80AC", "body", fuse=False, surface="metal")


# ==== the arms ================================================================================================================
def add_arms(b):
    for g, s in ((1, "R"), (-1, "L")):
        f = lambda *p: np.array(p) * (g, 1, 1)
        # the top pair, flexed: out from the shoulder, the forearm up, the fist turned in beside the mantle
        T = Tentacle([f(0.092, 0.022, 0.568), f(0.170, 0.034, 0.580), f(0.244, 0.030, 0.566), f(0.300, 0.014, 0.592), f(0.312, -0.004, 0.660), f(0.294, -0.018, 0.715)], [0.048, 0.055, 0.050, 0.046, 0.046, 0.030],
                     [f(0, 0, -1), f(0, 0, -1), f(0.3, 0, -1), f(0.9, 0, -0.6), f(1, 0.1, 0.1), f(1, 0.1, 0.2)]); T.body(b, "top" + s, "arm2" + s); T.under(b, "top" + s, "arm2" + s, 0.34, 0.95, 0.55, 10, 0.34)
        b.add("bicep" + s, ell(f(0.186, 0.018, 0.604), (0.050, 0.042, 0.036)), BLUE, "arm2" + s); fist(b, "top" + s, f(0.272, -0.026, 0.752), f(-0.55, -0.15, 0.82), f(0.35, -0.75, 0.45), 0.047, "arm2" + s, g)
        # the low pair, out from under the ribs, bent up
        T = Tentacle([f(0.088, 0.026, 0.470), f(0.160, 0.044, 0.420), f(0.226, 0.044, 0.392), f(0.290, 0.026, 0.410), f(0.316, 0.004, 0.462)], [0.044, 0.047, 0.041, 0.039, 0.026], [f(0, 0, -1), f(0, 0, -1), f(0.2, 0, -1), f(0.7, 0, -0.7), f(1, 0, 0)])
        T.body(b, "low" + s, "arm2" + s); T.under(b, "low" + s, "arm2" + s, 0.28, 0.94, 0.55, 10, 0.34); fist(b, "low" + s, f(0.316, -0.012, 0.502), f(-0.10, -0.25, 0.95), f(0.62, -0.75, 0.10), 0.042, "arm2" + s, g)
    # the front pair: its right thrown forward and out, its left hung heavy to the hip
    T = Tentacle([(-0.096, -0.004, 0.540), (-0.156, -0.066, 0.548), (-0.206, -0.128, 0.545), (-0.250, -0.196, 0.556), (-0.278, -0.236, 0.562)], [0.050, 0.055, 0.045, 0.043, 0.030], [(0, 0, -1)] * 5)
    T.body(b, "jab", "armL"); T.under(b, "jab", "armL", 0.30, 0.96, 0.55, 10, 0.34); fist(b, "jab", (-0.302, -0.268, 0.566), (-0.66, -0.74, 0.06), (0.30, -0.25, 0.92), 0.048, "armL", -1)
    T = Tentacle([(0.104, -0.002, 0.545), (0.176, -0.034, 0.520), (0.222, -0.060, 0.456), (0.222, -0.090, 0.396), (0.208, -0.112, 0.352)], [0.052, 0.060, 0.047, 0.044, 0.031], [(0.2, 0.8, -0.5), (0.4, 0.8, -0.4), (0.6, 0.8, 0), (0.5, 0.8, 0.1), (0.5, 0.8, 0.1)])
    T.body(b, "hang", "armR"); T.under(b, "hang", "armR", 0.30, 0.95, 0.55, 9, 0.34); fist(b, "hang", (0.198, -0.126, 0.314), (-0.18, -0.20, -0.96), (0.62, -0.78, 0.05), 0.050, "armR", -1)


def add_lines(b, tree):
    """The drawing's few creases, dark blue: under the breast, the belly, over the brow and down the mantle."""
    f = lambda x, z: np.array(tree.ray_cast((x, -0.6, z), (0, 1.0, 0))[0]) + (0, -0.0004, 0)
    for i, (P, r) in enumerate((([(0.010, 0.470), (0.045, 0.458), (0.090, 0.468), (0.112, 0.490)], 0.0030), ([(0.030, 0.738), (0.048, 0.752), (0.070, 0.758)], 0.0026), ([(0.012, 0.715), (0.016, 0.735)], 0.0028))):
        for g in (1, -1):
            b.add(f"crease{i}{g}", outward(tube([f(x * g, z) for x, z in P], [r * 0.3] + [r] * (len(P) - 2) + [r * 0.3], seg=6, per=4)), SHADE, "body", fuse=False, surface="skin")


EYEO = [(-1.0, -0.62), (-0.45, -0.10), (0.1, 0.30), (0.6, 0.62), (1.02, 0.80), (0.95, 0.12), (0.6, -0.48), (0.05, -0.84), (-0.55, -0.90)]


def kraketsu(src, out):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_body(b); tree = b.skin(0.0072); add_beard(b); add_legs(b); add_belt(b); add_lines(b, tree)
    b.build(voxel=0.0085, smooth=3, band=0.004, wband=0.035)
    disc = lambda r, c, n=16: [(c[0] + r * math.cos(t), c[1] + r * 1.35 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    n = unit(0.46, -0.88, 0.08); p = np.array(tree.ray_cast(tuple(np.array([0.046, -0.105, 0.662]) + n * 0.2), tuple(-n))[0])
    look = lambda u, v: ramp(v, [(-0.8, "#D5E1E8"), (0.2, "#BFD0DA"), (0.8, "#8FA6B4")])
    eyes_of(b, tree, p, n, (0.0300, 0.0195), EYEO, [(None, look, None), (disc(0.40, (-0.10, -0.12)), "#4E7C9C", None), (disc(0.23, (-0.12, -0.12)), INK, None)], INK, brow=(-0.05, 0.55), line=0.32, fine=0.010, rim=1.24, head="body")
    add_arms(b); ob = b.build(voxel=0.0095, smooth=3, band=0.004, wband=0.02, name="arms"); ease(ob, {"arm": 0.6, "arm2": 0.3})
    k.export(out)


if __name__ == "__main__":
    kraketsu(*args())
