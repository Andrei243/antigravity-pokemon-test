# Anomalorex (No. 2348 of our own, grown from Armaldo) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/anomalorex.py -- <the export's Anomalorex.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/hoenn/2348-Anomalorex.jpg): the armoured shrimp that stood up, grown into
# the old seas' hunter: Armaldo's blades are gone for a pair of great curled grasping limbs, jointed, rimmed in red and
# toothed along their inner side; the eyes that sat in pods stand on stalks; its two back shells are a whole coat of
# grey plates laid like tiles from nape to tail, edged in red; the tail ends in a fan of paddles held high.
# Bones: body (0, 0, 0.506), tail (0, 0.084, 0.374), arm{s} (+-0.105, 0, 0.616), head (0, -0.031, 0.66),
# leg{s} (+-0.084, 0.021, 0.308).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, lathe, srgb, inside, smoothstep, unit, spline, outward, sibling, args

Bird = sibling("glacirune").Bird

BROWN, BROWN_DARK, BROWN_LIGHT = "#785B41", "#4C392B", "#937150"
TAN, TAN_DARK = "#B08048", "#7C5732"
GREY, GREY_DARK, GREY_LIGHT = "#7F7565", "#4E473E", "#958A78"
RED, TOOTH, CLAW, FAN = "#A93E24", "#D8C9A8", "#75675A", "#9C8868"


class Limb:
    """A bent, tapering body in its own measures: at(a, t, lift) is its surface a degrees round from the way ref looks, t
    along it (0 to 1). rn and rs are its half depth (along ref) and half width by share of its length."""

    def __init__(self, pts, rn, rs, ref, n=90):
        self.P = spline(pts, n=n); self.n = n; T = np.gradient(self.P, axis=0); self.T = T / np.linalg.norm(T, axis=1, keepdims=True)
        N = np.array(ref, float) - self.T * (self.T @ np.array(ref, float))[:, None]; self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.S = np.cross(self.T, self.N); t = np.linspace(0, 1, n)
        smooth = lambda r: np.array([np.interp(q, np.linspace(0, 1, len(self._s(r))), self._s(r)) for q in t])
        self.rn, self.rs = smooth(rn), smooth(rs)

    @staticmethod
    def _s(r):
        return spline([(i, v, 0) for i, v in enumerate(r)], per=6)[:, 1]

    def at(self, a, t, lift=0.0):
        a, t, lift = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(t, float), np.asarray(lift, float))
        f = np.clip(t, 0, 1) * (self.n - 1); i = np.minimum(f.astype(int), self.n - 2); g = (f - i)[..., None]
        L = lambda X: X[i] * (1 - g) + X[i + 1] * g
        rn, rs = L(self.rn[:, None]), L(self.rs[:, None]); N, S = L(self.N), L(self.S); c, s = np.cos(a)[..., None], np.sin(a)[..., None]
        n = N * c / rn + S * s / rs; n = n / np.linalg.norm(n, axis=-1, keepdims=True)
        return L(self.P) + L(self.T) * (t - np.clip(t, 0, 1))[..., None] * 0.6 + N * rn * c + S * rs * s + n * lift[..., None]

    def solid(self, t0=0.0, t1=1.0, nt=26, na=28):
        t = np.linspace(t0, t1, nt); a = np.linspace(0, 360, na, endpoint=False)
        V = self.at(a[None].repeat(nt, 0), t[:, None].repeat(na, 1)).reshape(-1, 3)
        F = [[i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j] for i in range(nt - 1) for j in range(na)]
        c = [np.array(V[:na]).mean(0), np.array(V[-na:]).mean(0)]; V = np.vstack([V, c]); m = nt * na
        F += [[m, (j + 1) % na, j] for j in range(na)] + [[m + 1, m - na + j, m - na + (j + 1) % na] for j in range(na)]
        return outward((V, F))


def tile(b, name, limb, t0, t1, a0, a1, lift, colour, bone, rim=RED, jag=None, thick=0.012, r=0.0062, nu=25, nv=6, mirror=False, dark=GREY_DARK):
    """
    A plate of the coat: a curved tile over the limb from t0 to its free edge at t1 (moved along by jag(u), u from -1 to 1
    across), standing off by lift at its root and at its edge, darker at the root, a rolled rim of red along its free edge.
    """
    u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); e = np.array([jag(x) for x in u]) if jag else np.zeros(nu)
    a = (a0 + a1) / 2 + (a1 - a0) / 2 * u
    A = a[:, None].repeat(nv, 1); T = t0 + (t1 + e - t0)[:, None] * v[None]; L = lift[0] + (lift[1] - lift[0]) * v[None] ** 1.3 * np.ones((nu, 1))
    L = L * (1 - 0.8 * np.abs(u[:, None]) ** 5)                                       # its sides lie down on the body
    top, low = limb.at(A, T, L), limb.at(A, T, L - thick * (1 - 0.35 * v[None])); N = nu * nv; q = lambda i, j: i * nv + j
    F = [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)] for i in range(nu - 1) for j in range(nv - 1)]; F += [[N + x for x in f[::-1]] for f in F]
    ring = [q(i, 0) for i in range(nu)] + [q(nu - 1, j) for j in range(1, nv)] + [q(i, nv - 1) for i in range(nu - 2, -1, -1)] + [q(0, j) for j in range(nv - 2, 0, -1)]
    F += [[d, c, N + c, N + d] for c, d in zip(ring, ring[1:] + ring[:1])]
    k = np.interp(v, [0, 0.35, 0.8, 1], [0.55, 0.9, 1.0, 1.08])[None, :, None] * (1 + 0.05 * np.sin(u * 9))[:, None, None]
    C = np.clip(srgb(colour) * k, 0, 1); C = np.concatenate([C.reshape(-1, 3), np.tile(srgb(dark), (N, 1))])
    b.add(name, outward((np.concatenate([top.reshape(-1, 3), low.reshape(-1, 3)]), F)), None, bone, tint=C, fuse=False, mirror=mirror, surface="shell")
    if rim:
        E = np.concatenate([top[0, nv // 2:], top[1:-1, -1], top[-1, nv // 2:][::-1]]); m = len(E)
        b.add(name + "rim", outward(tube(E, r * np.interp(np.linspace(0, 1, m), [0, 0.08, 0.92, 1], [0.35, 1, 1, 0.35]), seg=6, per=1)), rim, bone, fuse=False, mirror=mirror, surface="shell")


def fang(b, name, p, d, L, r, colour, bone, side=(1, 0, 0), hook=0.25, mirror=False, n=6):
    """A curved tooth or claw, five or six sided, drawn to a point and bent toward side."""
    p, d = np.array(p, float), unit(*d); s = np.array(side, float); s = unit(*(s - d * (s @ d))); w = np.cross(d, s); V = []
    for t, g in ((-0.15, 0.95), (0.35, 0.82), (0.72, 0.46)):
        V += [p + d * L * t + s * hook * L * t * abs(t) + (s * math.cos(q) + w * math.sin(q) * 0.85) * r * g for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    V.append(p + d * L + s * hook * L); F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(2) for j in range(n)]
    F += [list(range(n))[::-1]] + [[2 * n + j, 2 * n + (j + 1) % n, 3 * n] for j in range(n)]
    V = np.array(V); k = np.concatenate([np.full(n, 0.72), np.full(n, 0.95), np.full(n, 1.08), [1.15]])[:, None]
    b.add(name, outward((V, F)), None, bone, tint=np.clip(srgb(colour) * k, 0, 1), fuse=False, mirror=mirror, surface="shell")


# ---- the trunk and the tail, one line from nape to tail's end -------------------------------------------------------------------------------
SPINE = Limb([(0, -0.085, 0.79), (0, -0.015, 0.755), (0, 0.035, 0.665), (0, 0.045, 0.565), (0, 0.05, 0.465), (0.005, 0.095, 0.375), (0.03, 0.175, 0.305), (0.07, 0.262, 0.285), (0.105, 0.33, 0.32)],
             [0.075, 0.118, 0.135, 0.122, 0.112, 0.1, 0.075, 0.052, 0.034], [0.085, 0.142, 0.156, 0.14, 0.13, 0.108, 0.078, 0.055, 0.036], (0, 1, 0.35))


def add_body(b):
    b.add("trunk", SPINE.solid(0.0, 0.62), BROWN, "body")
    b.add("tail", SPINE.solid(0.56, 1.0), BROWN, "tail")
    b.add("chest", ell((0, -0.055, 0.672), (0.128, 0.088, 0.088), rot=(12, 0, 0)), TAN, "body")
    b.add("belly", ell((0, -0.03, 0.545), (0.105, 0.085, 0.09)), TAN, "body")
    b.add("hips", ell((0, 0.03, 0.42), (0.132, 0.1, 0.075)), BROWN, "body")
    b.add("neck", tube([(0, -0.05, 0.76), (0, -0.105, 0.785), (0, -0.14, 0.8)], [0.085, 0.078, 0.07]), BROWN, "head")
    # the soft tan of its front, to a point between the legs
    b.paint(lambda P: inside(np.abs(P[:, 0]) - (0.108 - 0.5 * np.clip(0.52 - P[:, 2], 0, 1) - 0.62 * np.clip(P[:, 2] - 0.67, 0, 1)), 0.004) * inside(P[:, 1] + 0.012, 0.01) * inside(P[:, 2] - 0.755, 0.004) * inside(0.38 - P[:, 2], 0.004), TAN, on=["trunk", "chest", "belly", "hips"])
    for i, (z, w, y) in enumerate(((0.61, 0.085, -0.1), (0.555, 0.078, -0.1), (0.5, 0.066, -0.09), (0.45, 0.046, -0.08))):       # the folds of its belly
        b.paint(lambda P, z=z, w=w: 0.85 * inside(np.abs(P[:, 2] - z - 0.012 * np.cos(P[:, 0] * 30)) - 0.0028, 0.0025) * inside(np.abs(P[:, 0]) - w, 0.008) * (P[:, 1] < -0.02), TAN_DARK, on=["trunk", "chest", "belly", "hips"])
    b.paint(lambda P: 0.85 * inside(np.abs(P[:, 0]) - 0.003, 0.0025) * inside(0.64 - P[:, 2], 0.006) * inside(P[:, 2] - 0.72, 0.006) * (P[:, 1] < -0.05), TAN_DARK, on=["chest"])


def add_coat(b):
    """The back's tiles, laid from the tail up so that each lies over the next one down."""
    wave = lambda k, d=0.018: (lambda u: d * (0.55 * abs(math.sin(k * math.pi / 2 * (u + 1))) + 0.6 * (1 - abs(u)) - 0.35))
    spiky = lambda u: 0.044 * (1 - abs((((u + 1) * 2.5) % 1) - 0.5) * 2) ** 1.0 - 0.014 + 0.012 * (1 - abs(u))
    rows = [(0.0, 0.125, 88, (0.004, 0.056), wave(3, 0.032), RED, GREY_LIGHT), (0.075, 0.205, 100, (0.008, 0.062), spiky, RED, GREY), (0.155, 0.275, 106, (0.012, 0.056), spiky, GREY_DARK, GREY_LIGHT), (0.22, 0.345, 110, (0.012, 0.05), spiky, RED, GREY), (0.3, 0.42, 112, (0.01, 0.04), wave(3, 0.024), RED, GREY_LIGHT),
            (0.38, 0.505, 112, (0.012, 0.032), wave(3), RED, GREY_LIGHT), (0.468, 0.588, 112, (0.012, 0.032), wave(3), RED, GREY), (0.55, 0.67, 112, (0.012, 0.03), wave(2), RED, GREY_LIGHT), (0.635, 0.745, 118, (0.01, 0.026), wave(2), RED, GREY),
            (0.715, 0.82, 122, (0.009, 0.023), wave(2, 0.014), RED, GREY_LIGHT), (0.795, 0.895, 125, (0.008, 0.02), wave(2, 0.012), RED, GREY)]
    for i, (t0, t1, a, lift, jag, rim, c) in enumerate(rows):
        tile(b, f"coat{i}", SPINE, t0, t1, -a, a, lift, c, "body" if t1 < 0.64 else "tail", rim=rim, jag=jag, nu=29, r=0.0066 if rim == RED else 0.004)
    # the hump of the shoulders under the first tiles
    b.add("hump", ell((0, 0.035, 0.775), (0.13, 0.1, 0.075)), GREY_DARK, "body")


def paddle(b, name, p, d, L, w, face, seed):
    """A paddle of the tail's fan: a long rounded blade, a rib down each face."""
    d = unit(*d); f = np.array(face, float); f = unit(*(f - d * (f @ d))); s = np.cross(d, f); t = np.linspace(0, 1, 13)
    g = w * np.interp(t, [0, 0.12, 0.4, 0.68, 0.86, 0.96, 1], [0.35, 0.55, 0.92, 1.0, 0.74, 0.36, 0.06]); h = 0.0095 * np.interp(t, [0, 0.3, 1], [1.2, 1, 0.35]); p = np.array(p, float)
    V = np.concatenate([[p + d * L * a + s * x * k + f * (y * q - 0.03 * L * a * a) for x, y in ((-1, 0.25), (-0.12, 0.75), (0, 1.15), (0.12, 0.75), (1, 0.25), (1, -0.25), (0, -1.05), (-1, -0.25))] for a, k, q in zip(t, g, h)])
    F = [[i * 8 + j, i * 8 + (j + 1) % 8, i * 8 + 8 + (j + 1) % 8, i * 8 + 8 + j] for i in range(12) for j in range(8)] + [list(range(8))[::-1], [96 + j for j in range(8)]]
    c = np.array([0.9, 0.8, 1.22, 0.8, 0.9, 0.85, 1.05, 0.85])[None].repeat(13, 0) * np.interp(t, [0, 0.3, 1], [0.7, 1, 1.04])[:, None]
    b.add(name, outward((V, F)), None, "tail", tint=np.clip(srgb(FAN) * c.reshape(-1, 1), 0, 1), fuse=False, surface="shell")


def add_fan(b):
    o = np.array([0.1, 0.322, 0.325]); face = unit(0.52, -0.85, 0.17); s = np.array([0.852, 0.523, 0]); z = np.array([0, 0, 1.0])
    for i, (a, L, w) in enumerate(((-44, 0.175, 0.033), (-20, 0.215, 0.037), (6, 0.25, 0.043), (32, 0.245, 0.042), (58, 0.215, 0.038), (82, 0.17, 0.032))):
        q = math.radians(a)
        paddle(b, f"paddle{i}", o + s * 0.012 * (i - 2.5) + face * 0.006 * (i % 2), z * math.cos(q) + s * math.sin(q), L, w, face, i)
    b.add("fanroot", ell(o - z * 0.004, (0.036, 0.032, 0.034)), GREY_DARK, "tail")
    for j, (a, L) in enumerate(((-75, 0.075), (105, 0.085), (140, 0.07))):                     # splinters of the last tile
        q = math.radians(a); fang(b, f"tailspine{j}", o - z * 0.012, z * math.cos(q) + s * math.sin(q) + np.array([0, 0.2, 0]), L, 0.019, RED if j == 1 else GREY, "tail", side=(0, 0, 1), hook=-0.1)


# ---- the head ----------------------------------------------------------------------------------------------------------------------------------
H = np.array([0.0, -0.168, 0.8])
BALL = np.array([0.08, -0.176, 0.892]); BR = 0.0335


def add_head(b):
    b.add("skull", ell(H + (0, 0.012, 0.006), (0.082, 0.078, 0.064)), BROWN, "head")
    b.add("face", ell(H + (0, -0.04, -0.018), (0.062, 0.05, 0.048)), BROWN, "head")
    b.add("cheek", ell(H + (0.058, -0.012, -0.022), (0.034, 0.045, 0.036)), BROWN, "head", mirror=True)
    b.add("ridge", tube([H + (0, 0.03, 0.066), H + (0, -0.03, 0.056), H + (0, -0.076, 0.012)], [0.017, 0.02, 0.0165]), BROWN_LIGHT, "head")
    b.add("brow", tube([H + (0.075, -0.012, 0.018), H + (0.05, -0.052, 0.024), H + (0.016, -0.08, 0.004)], [0.0135, 0.0175, 0.014]), BROWN_LIGHT, "head", mirror=True)
    b.add("bump", ell(H + (0.027, -0.083, -0.006), (0.0155, 0.011, 0.012)), BROWN_DARK, "head", mirror=True)
    b.add("stalk", tube([H + (0.036, 0.0, 0.045), H + (0.056, -0.002, 0.066), BALL - (0.008, 0, 0.012)], [0.023, 0.0165, 0.0185], seg=14), BROWN_LIGHT, "head", mirror=True)
    b.add("maw", ell(H + (0, -0.066, -0.05), (0.042, 0.026, 0.02)), "#2A1C16", "head")
    b.paint(lambda P: 0.45 * smoothstep(0.02, 0.06, P[:, 2] - H[2]) * (P[:, 1] < -0.1), BROWN_DARK, on=["skull"])
    for s in (1, -1):                                                                   # four fangs over the mouth, and the hooked jaws at its sides
        fang(b, f"fang{s}0", H + (0.0125 * s, -0.09, -0.034), (0, -0.1, -1), 0.046, 0.0105, TOOTH, "head", side=(-s, 0, 0), hook=0.12)
        fang(b, f"fang{s}1", H + (0.033 * s, -0.082, -0.033), (0, -0.1, -1), 0.035, 0.0095, TOOTH, "head", side=(-s, 0, 0), hook=0.12)
        L = Limb([H + np.array(q) * (s, 1, 1) for q in ((0.055, -0.055, -0.026), (0.084, -0.09, -0.03), (0.088, -0.115, -0.064), (0.066, -0.128, -0.096), (0.036, -0.13, -0.1))], [0.022, 0.024, 0.021, 0.0135, 0.002], [0.019, 0.021, 0.018, 0.0115, 0.002], (s, -0.3, 0.2), n=40)
        V, F = L.solid(nt=20, na=12); k = np.concatenate([np.repeat(np.linspace(0, 1, 20), 12), [0, 1]])[:, None]
        b.add(f"mandible{s}", (V, F), None, "head", tint=srgb(BROWN_LIGHT) * (1 - k) + srgb(CLAW) * k, fuse=False, surface="shell")
        for i, t in enumerate((0.52, 0.72)):
            fang(b, f"barb{s}{i}", L.at([180], [t])[0], L.at([180], [t], [0.1])[0] - L.at([180], [t])[0] + (0, 0, -0.02), 0.019, 0.0065, TOOTH, "head", hook=0.0)
        b.add(f"cuffstalk{s}", outward(tube([BALL * (s, 1, 1) + np.array([-0.012 * s, 0, -0.026]), BALL * (s, 1, 1) + np.array([-0.0065 * s, 0, -0.0165])], [0.0225, 0.024], seg=14, per=2)), BROWN, "head", fuse=False, surface="shell")


# ---- the legs ----------------------------------------------------------------------------------------------------------------------------------------
def add_legs(b):
    KNEE, HOCK, FOOT = (0.165, -0.082, 0.272), (0.168, 0.058, 0.15), (0.166, -0.012, 0.055)
    b.add("haunch", ell((0.108, 0.018, 0.4), (0.085, 0.092, 0.095)), BROWN, "leg{s}", mirror=True)
    thigh = Limb([(0.1, 0.02, 0.44), (0.138, -0.018, 0.36), KNEE], [0.092, 0.088, 0.062], [0.094, 0.093, 0.062], (1, -0.35, 0), n=50)
    b.add("thigh", thigh.solid(0.05, 1.0), BROWN, "leg{s}", mirror=True)
    b.add("kneeball", ell(KNEE, (0.05, 0.05, 0.048)), BROWN_DARK, "leg{s}", mirror=True)
    b.add("shin", tube([KNEE, (0.168, -0.004, 0.21), HOCK], [0.05, 0.047, 0.038]), BROWN, "leg{s}", mirror=True)
    meta = Limb([(0.168, 0.066, 0.165), (0.168, 0.03, 0.105), FOOT], [0.04, 0.041, 0.043], [0.042, 0.043, 0.046], (0.15, -1, 0.5), n=40)
    b.add("meta", meta.solid(0.0, 1.0), BROWN, "leg{s}", mirror=True)
    b.add("foot", ell((0.166, -0.04, 0.036), (0.054, 0.062, 0.035)), BROWN_DARK, "leg{s}", mirror=True)
    # the plates: a long one down the thigh's outer side, a cap on the knee, a greave over the foot's long bone
    tile(b, "cuisse", thigh, 0.16, 0.86, -88, 74, (0.0, 0.026), GREY, "leg{s}", mirror=True, jag=lambda u: 0.07 * (1 - abs(u)) - 0.03, nu=21, nv=8, r=0.0068)
    b.add("kneecap", outward(ell(np.array(KNEE) + (0.004, -0.024, -0.004), (0.043, 0.036, 0.048), rot=(14, 0, 0), sub=3)), GREY, "leg{s}", fuse=False, mirror=True, surface="shell")
    tile(b, "greave", meta, 0.02, 0.8, -112, 112, (0.002, 0.024), GREY, "leg{s}", mirror=True, jag=lambda u: 0.13 * (1 - abs(u)) - 0.05, nu=21, nv=6, r=0.0066)
    fang(b, "spur", (0.17, 0.086, 0.155), (0.05, 0.75, 0.4), 0.075, 0.024, CLAW, "leg{s}", side=(0, 0, 1), hook=0.35, mirror=True)
    for i, (dx, dy, a) in enumerate(((-0.036, 0.004, -20), (0.002, -0.012, 2), (0.04, 0.004, 24))):
        q = math.radians(a); d = np.array([math.sin(q), -math.cos(q), 0]); p = np.array([0.166 + dx, -0.066 + dy, 0.03])
        b.add(f"toe{i}", tube([p, p + d * 0.03 + (0, 0, 0.004), p + d * 0.05], [0.0245, 0.0245, 0.021]), BROWN, "leg{s}", mirror=True)
        fang(b, f"claw{i}", p + d * 0.056 + (0, 0, 0.002), d * 1.0 + np.array([0, 0, -0.12]), 0.058, 0.0185, CLAW, "leg{s}", side=(0, 0, -1), hook=0.22, mirror=True)
    fang(b, "hindclaw", (0.168, 0.022, 0.032), (0, 1, -0.16), 0.058, 0.0175, CLAW, "leg{s}", side=(0, 0, -1), hook=0.16, mirror=True)


# ---- the grasping limbs --------------------------------------------------------------------------------------------------------------------------------
def add_arms(b):
    SH, EL = np.array([0.15, -0.005, 0.692]), np.array([0.2, -0.012, 0.545])
    b.add("ball", ell(SH, (0.066, 0.066, 0.062)), BROWN, "arm{s}", mirror=True)
    upper = Limb([(0.135, 0.0, 0.745), (0.178, -0.004, 0.66), EL + (0.0, 0, -0.012)], [0.062, 0.06, 0.044], [0.066, 0.058, 0.044], (1, -0.35, 0.15), n=50)
    b.add("upper", upper.solid(0.15, 1.0), BROWN, "arm{s}", mirror=True)
    b.paint(lambda P: inside(np.abs(P[:, 0]) - 0.2, 0.004) * inside(P[:, 1] + 0.01, 0.006) * inside(P[:, 2] - 0.63, 0.004), TAN, on=["upper"])
    for i, (t0, t1, a, l0, l1) in enumerate(((0.33, 0.74, 118, 0.006, 0.024), (0.13, 0.5, 120, 0.004, 0.034), (0.0, 0.27, 122, -0.012, 0.044))):
        tile(b, f"pauldron{i}", upper, t0, t1, -a, a, (l0, l1), (GREY, GREY_LIGHT, GREY)[i], "arm{s}", mirror=True, jag=lambda u: 0.05 * abs(math.sin(2 * math.pi * (u + 1) / 2 * 1.5)) + 0.03 * (1 - abs(u)), nu=25, r=0.007)
    # the limb itself: out from the elbow, over, and round into a hook, a chain of jointed rings
    out_ = 0.16; f = lambda y, z: np.array([EL[0] + 0.012 - out_ * (y + 0.012), y, z])
    L = Limb([EL + (0.0, 0.03, -0.012), f(-0.085, 0.575), f(-0.17, 0.638), f(-0.262, 0.63), f(-0.33, 0.55), f(-0.335, 0.445), f(-0.275, 0.367), f(-0.19, 0.362), f(-0.142, 0.42), f(-0.15, 0.468)],
             [0.05, 0.054, 0.053, 0.05, 0.047, 0.044, 0.038, 0.031, 0.022, 0.004], [0.052, 0.054, 0.052, 0.049, 0.045, 0.041, 0.036, 0.029, 0.02, 0.004], (0, -1, 0.6), n=140)
    # which side is out of the curl: away from its middle
    mid = f(-0.24, 0.47); N = L.P - mid; N -= L.T * (N * L.T).sum(1, keepdims=True); N /= np.linalg.norm(N, axis=1, keepdims=True); L.N = N; L.S = np.cross(L.T, N)
    E = [0.0, 0.17, 0.3, 0.41, 0.51, 0.605, 0.69, 0.765, 0.835, 0.9]; n = len(E)
    for i, t0 in enumerate(E):
        t1 = E[i + 1] + 0.028 if i + 1 < n else 0.995; last = i + 1 == n
        rows = [(0.0, 0.86), (0.2, 1.0), (0.72, 1.05), (0.855, 1.06), (0.86, 1.13)] + ([(1.0, 1.13), (1.0, 0.9)] if not last else [(1.0, 1.0)])
        na = 18; a = np.linspace(0, 360, na, endpoint=False); V, C = [], []
        for v, g in rows:
            t = t0 + (t1 - t0) * v; p = L.at(a, np.full(na, t)); c = L.at([0, 180], [t, t]).mean(0); V.append(c + (p - c) * g)
            rim = v >= 0.86 and not last
            shade = 0.5 + 0.5 * np.cos(np.radians(a)); base = srgb(BROWN_LIGHT)[None] * shade[:, None] + srgb("#68452E")[None] * (1 - shade[:, None])
            C.append(np.tile(srgb(RED), (na, 1)) if rim else base * (0.7 if v == 0 else 1.0))
        m = len(rows); V = np.vstack(V); C = np.vstack(C); F = [[x * na + j, x * na + (j + 1) % na, x * na + na + (j + 1) % na, x * na + na + j] for x in range(m - 1) for j in range(na)] + [list(range(na))[::-1], [(m - 1) * na + j for j in range(na)]]
        if last:
            C = C * 0.55 + srgb(RED)[None] * 0.45
        b.add(f"joint{i}", outward((V, F)), None, "arm{s}", tint=np.clip(C, 0, 1), fuse=False, mirror=True, surface="shell")
    b.add("elbow", ell(EL + (0.0, 0.03, -0.006), (0.055, 0.052, 0.054)), BROWN, "arm{s}", mirror=True)
    T = np.concatenate([np.linspace(0.1, 0.27, 4), np.linspace(0.33, 0.93, 13)])
    for i, t in enumerate(T):                                                                 # the teeth along its inner side, long and short by turns
        r = np.interp(t, np.linspace(0, 1, 140), L.rn); p, q = L.at([180, 180], [t, t], [-0.004, 0.05]); k = np.interp(t, [0, 0.5, 0.93], [1, 1, 0.5])
        fang(b, f"tooth{i}", p, (q - p) + L.T[int(t * 139)] * 0.018, (0.058 if i % 2 else 0.042) * k, 0.0135 * k ** 0.6, TOOTH, "arm{s}", side=L.T[int(t * 139)], hook=0.18, mirror=True, n=5)


def dense(R, n=9):
    return [(np.interp(t, np.linspace(0, 1, len(R)), [q[0] for q in R]), np.interp(t, np.linspace(0, 1, len(R)), [q[1] for q in R])) for t in np.linspace(0, 1, n)]


def anomalorex(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_body(b); add_coat(b); add_fan(b); add_head(b); add_legs(b)
    b.build(voxel=0.0072, smooth=3, band=0.006, wband=0.04)
    add_arms(b)
    b.build(voxel=0.0072, smooth=3, band=0.006, wband=0.04, name="arms")

    # the eyes are the balls on the stalks, whole in every state, their colour worked out by the way each point looks
    CREAM, IRIS, IRIS2, DARK, WHITE, LID, LINE = (srgb(c) for c in ("#E4DCC4", "#8C8A66", "#6B6A4C", "#201C18", "#FFFFFF", BROWN_LIGHT, "#2A1C14"))
    def turned(c, axis, rows, r, seg=40):
        """A ball, or a cap of one, turned about axis: rows of (degrees from the pole, colour), a colour's edge a row twice."""
        V, F = lathe(c, axis, [(0, r * math.cos(math.radians(rows[0][0])))] + [(r * math.sin(math.radians(q)), r * math.cos(math.radians(q))) for q, _ in rows] + [(0, r * math.cos(math.radians(rows[-1][0])))], seg=seg)
        return (V, F), np.vstack([rows[0][1][None]] + [np.tile(h, (seg, 1)) for _, h in rows] + [rows[-1][1][None]])
    def eyes(state):
        for s in (1, -1):
            n = unit(0.3 * s, -1, 0.06); x = unit(*np.cross((0, 0, 1.0), n)) * s; y = unit(*np.cross(n, x)) * s; c = BALL * (s, 1, 1)
            st = dict(fuse=False, surface="skin")
            if state in ("Open", "Fierce"):
                rows = [(4, DARK), (14, DARK), (24, DARK), (24.3, IRIS2), (33, IRIS2), (33.3, IRIS), (44, IRIS), (44.3, LINE), (50, LINE), (50.3, CREAM), (62, CREAM), (75, CREAM), (88, CREAM), (104, CREAM), (104.5, LID), (118, LID), (135, LID), (155, LID), (174, LID)]
                sh, C = turned(c, n, rows, BR); b.add(f"eyeball{s}", sh, None, "head", tint=C, **st)
                for i, (u, v, r, h) in enumerate(((-0.27, 0.3, 0.2, "#FFFFFF"), (0.2, -0.28, 0.1, "#DDD8BE"))):
                    d = unit(*(x * u + y * v + n * 0.88)); b.add(f"glint{s}{i}", outward(tube([c + d * BR * 0.9, c + d * BR * 1.012], [BR * r, BR * r * 0.96], seg=12, per=1)), h, "head", **st)
                # the lid: a cap turned about its own axis, so that its edge is one clean line, tipped toward the nose when fierce
                tip = 0.0 if state == "Open" else -0.52; axis = unit(*(y * 1.0 + x * tip - n * 0.42)); a = 62 if state == "Open" else 76
                sh, C = turned(c, axis, [(q, LID) for q in np.linspace(4, a - 7, 6)] + [(a - 6.5, LINE), (a, LINE)], BR * 1.045); b.add(f"lid{s}", sh, None, "head", tint=C, **st)
            else:
                sh, C = turned(c, n, [(q, LID) for q in np.linspace(5, 175, 16)], BR); b.add(f"eyeball{s}", sh, None, "head", tint=C, **st)
                f = {"Shut": lambda q: -0.05 - 0.36 * (1 - q * q), "Smile": lambda q: -0.28 + 0.5 * (1 - q * q)}.get(state); U = np.linspace(-0.85, 0.85, 11)
                for j, R in enumerate([[(u, f(u)) for u in U]] if f else [[(-0.82, 0.0), (0, 0.24), (0.76, 0.5)], [(-0.82, 0.0), (0, -0.24), (0.76, -0.5)]]):
                    L = [c + unit(*(x * u + y * v + n * math.sqrt(max(1 - u * u - v * v, 0.02)))) * BR for u, v in (dense(R) if len(R) == 3 else R)]
                    b.add(f"line{s}{j}", outward(tube(L, BR * 0.16 * np.interp(np.linspace(0, 1, len(L)), [0, 0.3, 0.7, 1], [0.35, 1, 1, 0.35]), seg=8, per=2)), "#2A1C14", "head", **st)
    plain = k.build
    def coloured(**kw):
        k.build = plain; ob = b.build(**kw); k.build = coloured
        return ob
    k.build = coloured; k.eye_states(eyes); k.build = plain
    k.export(out)


if __name__ == "__main__":
    anomalorex(*args())
