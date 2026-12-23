# Mesmerquid (No. 2687 of our own, grown from Malamar) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/mesmerquid.py -- <the export's Mesmerquid.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kalos/2687-Mesmerquid.jpg): Malamar risen into a robed thing of the deep. The
# fins of its head have grown into a wide hood with a crest and a beak that comes down between two yellow eyes in the dark,
# and a mantle that spreads under it; its body is wrung like a rope and set all round with spots of light that climb it in a
# spiral; it stands on ten arms, indigo above and mauve beneath, three of them with a torn web, curling at their ends and
# written over with light. The arms' fan is turned 22 degrees so that both of the game's cameras see it broad. Measures are
# shares of its height.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, sheet, loop, srgb, inside, smoothstep, unit, spline, args, outward, sibling

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
eyes5 = sibling("pharaurum").eyes5
reweigh = sibling("nimbolga").reweigh
sm = sibling("somnarna"); stroke, oval = sm.stroke, sm.oval

SIZE = 0.888
INDIGO, INDIGOLT, INDIGODK = "#343B68", "#465082", "#201C42"
PLUM, PLUMLT, PURPLE = "#61407C", "#835A98", "#3B2858"
MAUVE, MAUVEDK, SUCKER = "#A66E96", "#7C4A74", "#CC9CBC"
VOID, LIGHT, PALE, WEB = "#120C26", "#FFF07A", "#FFFBC4", "#4A2A60"


# ==== the wrung body ============================================================================================================
RZ = np.array([(0.33, 0.004), (0.35, 0.04), (0.372, 0.074), (0.42, 0.087), (0.48, 0.091), (0.54, 0.086), (0.6, 0.077), (0.65, 0.082), (0.7, 0.094), (0.75, 0.088)])
STRANDS, TWIST = 6, 6.6                                                       # ropes in the body, radians each turns to the height


def body_at(th, z, lift=0.0):
    """The body's skin at th radians round from the front toward +X, th followed up a rope: a rope runs at one th."""
    th, z = np.asarray(th, float), np.asarray(z, float); a = th + TWIST * (z - 0.5); r = np.interp(z, RZ[:, 0], RZ[:, 1])
    f = np.abs(np.cos(th * STRANDS / 2)) ** 0.75; r = r * (0.84 + 0.2 * f) + lift
    return np.stack([r * np.sin(a), 0.004 - r * 0.94 * np.cos(a), z], -1)


def add_body(b):
    nz, na = 46, 97; z = np.linspace(0.33, 0.75, nz); th = np.linspace(0, 2 * math.pi, na)[:-1]
    G = body_at(np.repeat(th[None], nz, 0), np.repeat(z[:, None], na - 1, 1)); m = na - 1; f = np.abs(np.cos(th * STRANDS / 2))[None].repeat(nz, 0)
    q = np.repeat(z[:, None], m, 1); C = ramp(f.ravel(), [(0, INDIGODK), (0.35, PURPLE), (0.7, INDIGO), (1, INDIGOLT)]); w = smoothstep(0.52, 0.36, q.ravel())[:, None]
    C = C * (1 - w) + ramp(f.ravel(), [(0, "#1C1236"), (0.5, "#38265A"), (1, "#4A3878")]) * w
    F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(nz - 1) for j in range(m)] + [list(range(m))[::-1], [(nz - 1) * m + j for j in range(m)]]
    b.add("rope", outward((G.reshape(-1, 3), F)), None, "body", tint=C, fuse=False)
    # the lights: a run of spots up every rope, great and small, two curls among them
    at = lambda u, v, l: body_at(u, v, np.asarray(l, float)); rs = np.random.RandomState(4)
    for s in range(STRANDS):
        c = 2 * math.pi * s / STRANDS; z0 = 0.375 + 0.03 * (s % 2); i = 0
        while z0 < 0.715:
            big = (0.0085, 0.0135, 0.0068, 0.0165, 0.0095, 0.012)[(i + 2 * s) % 6]; big *= 0.75 + 0.45 * math.exp(-((z0 - 0.52) / 0.12) ** 2); R = np.interp(z0, RZ[:, 0], RZ[:, 1])
            dx = (-0.1, 0.14, 0.02, -0.16, 0.1)[(i + s) % 5]
            O = [(c + dx + u / R, z0 + v) for u, v in oval(big * 0.86, big, n=14)]
            b.add(f"spot{s}_{i}", cutout(at, O, 0.0035, 0.007, 0.085), LIGHT, "body", fuse=False, glow=LIGHT)
            if big > 0.011 or i % 3 == 0:                                         # a crumb of light beside it
                k = -1 if dx > 0 else 1; O = [(c + dx + (k * (big + 0.0125) + u) / R, z0 + 0.012 + v) for u, v in oval(0.0052, 0.0062, n=10)]
                b.add(f"crumb{s}_{i}", cutout(at, O, 0.0035, 0.007, 0.085), LIGHT, "body", fuse=False, glow=LIGHT)
            z0 += big * 2 + 0.0135 + 0.004 * rs.rand(); i += 1
    # and the light that runs with them: arcs that climb the body, open at both ends, drawn to points
    for i, (a0, z0, a1, z1, w) in enumerate(((-2.2, 0.425, 0.95, 0.525, 0.0095), (0.5, 0.445, 3.0, 0.545, 0.0085), (-1.5, 0.555, 1.35, 0.635, 0.0085), (1.7, 0.565, 4.2, 0.65, 0.008))):
        t = np.linspace(0, 1, 26); a, z_ = a0 + (a1 - a0) * t, z0 + (z1 - z0) * (t + 0.08 * np.sin(2 * math.pi * t)); r = np.interp(z_, RZ[:, 0], RZ[:, 1]) + 0.014 + 0.012 * np.abs(2 * t - 1) ** 3
        P = np.stack([r * np.sin(a), 0.004 - r * 0.96 * np.cos(a), z_], 1); N = unit_rows(np.stack([np.sin(a), -np.cos(a), 0 * a], 1)); h = np.maximum(w * np.sin(math.pi * np.clip(t, 0.02, 0.98)) ** 0.6, 0.0012)
        T = unit_rows(np.gradient(P, axis=0)); U = np.cross(N, T); G2 = np.stack([P - U * h[:, None], P + N * 0.002, P + U * h[:, None]], 1)
        b.add(f"arc{i}", outward(sheet(lambda u, v, G2=G2: G2, 26, 3, 0.0065)), LIGHT, "body", fuse=False, glow=LIGHT)


def unit_rows(A):
    return A / np.maximum(np.linalg.norm(A, axis=-1, keepdims=True), 1e-9)


# ==== the head ==================================================================================================================
def add_head(b):
    b.add("face", ell((0, -0.04, 0.785), (0.084, 0.072, 0.072)), VOID, "head")
    b.add("gullet", tube([(0, -0.055, 0.77), (0, -0.07, 0.72), (0, -0.068, 0.675)], [0.05, 0.036, 0.014]), VOID, "head")
    b.add("throat", ell((0, 0.01, 0.74), (0.092, 0.08, 0.06)), INDIGO, "body")
    b.add("skull", ell((0, 0.015, 0.87), (0.095, 0.085, 0.075)), INDIGODK, "head")


def cloth(b, name, inner, outer, bulge, bone, stops, under, nv, folds, edge, gap=None, thick=0.012, deep=0.35):
    """A fin of the head between two lines, its middle swelling out and up; dark folds run down it and a roll of flesh
    along its rim."""
    n = len(inner); v = np.linspace(0, 1, nv); t = np.linspace(0, 1, n); c = np.array([0, 0.01, 0])
    out_ = unit_rows((inner + outer) / 2 * (1, 1, 0) - c * (1, 1, 0)); swell = np.sin(math.pi * v[None] ** 0.85)[..., None]
    G = inner[:, None] * (1 - v)[None, :, None] + outer[:, None] * v[None, :, None] + (out_[:, None] * bulge[0] + np.array([0, 0, bulge[1]])) * swell
    f = 0.5 - 0.5 * np.cos(2 * math.pi * folds * t)[:, None]; G = G - (out_[:, None] * 0.6 + np.array([0, 0, 0.8])) * (0.011 * (1 - f) * np.sin(math.pi * v[None]) ** 0.7)[..., None]
    C = ramp(np.repeat(v[None], n, 0).ravel(), stops) * (1 - deep * (1 - f) * np.repeat(np.sin(math.pi * np.clip(v, 0.05, 0.95))[None], n, 0)).reshape(-1, 1)
    V, F = sheet(lambda u, w: G, n, nv, thick); m = n * nv; top = V[:m].mean(0)[2] > V[m:].mean(0)[2]; D = np.tile(srgb(under), (m, 1))
    b.add(name, outward((V, F)), None, bone, tint=np.vstack([C, D] if top else [D, C]), fuse=False)
    b.add(name + "rim", outward(tube(outer[::2], np.maximum(0.0095 * np.ones(len(outer[::2])), 0.003), seg=8, per=2)), edge, bone, fuse=False)
    return G


def mirrored(P):
    """The +X half of a line from front to back, and the other half back to the front."""
    P = np.array(P, float); return P, np.vstack([P, (P * (-1, 1, 1))[::-1][1:]])


def add_hood(b):
    # the hood: a beak between the eyes, a wing either side whose tip hangs, a low back
    _, R = mirrored([(0, -0.14, 0.79), (0.026, -0.132, 0.828), (0.07, -0.115, 0.862), (0.12, -0.085, 0.876), (0.172, -0.058, 0.86), (0.212, -0.04, 0.815), (0.232, -0.03, 0.772), (0.226, -0.004, 0.815), (0.182, 0.045, 0.838), (0.1, 0.092, 0.848), (0, 0.112, 0.862)])
    R = spline(R, n=121); a = np.linspace(0, 2 * math.pi, 121); I = np.stack([0.022 * np.sin(a), 0.045 - 0.035 * np.cos(a), 0.972 + 0 * a], 1)
    cloth(b, "hood", I, R, (0.026, 0.032), "head", [(0, INDIGO), (0.35, INDIGO), (0.68, INDIGOLT), (0.86, PLUM), (1, PLUMLT)], INDIGODK, 15, 14, PLUMLT)
    b.add("hoodcap", outward(ell((0, 0.045, 0.968), (0.03, 0.044, 0.018), sub=3)), INDIGO, "head", fuse=False)
    P = spline([(0, -0.145, 0.788), (0, -0.138, 0.85), (0, -0.112, 0.905), (0, -0.068, 0.952), (0, -0.01, 0.985), (0, 0.05, 1.0), (0, 0.088, 0.99)], n=30)
    t = np.linspace(0, 1, 30); V, F = tube(P, np.interp(t, [0, 0.12, 0.4, 0.75, 0.93, 1], [0.003, 0.018, 0.021, 0.026, 0.021, 0.006]), seg=12, per=1); V = V * (0.72, 1, 1)
    j = ((V[:, None] - P[None]) ** 2).sum(2).argmin(1); b.add("crest", outward((V, F)), None, "head", tint=ramp(t[j], [(0, PLUMLT), (0.3, PLUM), (0.8, PLUM), (1, PLUMLT)]), fuse=False)
    # the mantle under it: open before the face, meeting in a point at the breast, two long arms to the sides, a notch behind
    O, _ = mirrored([(0.008, -0.108, 0.65), (0.066, -0.102, 0.678), (0.11, -0.08, 0.722), (0.15, -0.065, 0.722), (0.195, -0.045, 0.685), (0.24, -0.022, 0.652), (0.272, -0.01, 0.662), (0.262, 0.012, 0.692), (0.215, 0.045, 0.722), (0.15, 0.085, 0.735), (0.08, 0.108, 0.752), (0, 0.105, 0.79)])
    O = spline(np.vstack([O, (O * (-1, 1, 1))[::-1][1:]]), n=141); a = np.linspace(math.radians(66), math.radians(294), 141); I = np.stack([0.092 * np.sin(a), 0.0 - 0.092 * np.cos(a), 0.842 + 0.01 * np.cos(a)], 1)
    cloth(b, "mantle", I, O, (0.018, 0.03), "body", [(0, INDIGODK), (0.2, INDIGO), (0.6, INDIGOLT), (0.82, PLUM), (1, PLUMLT)], PURPLE, 13, 17, PLUMLT, deep=0.42)


# ==== the arms ==================================================================================================================
TURN = math.radians(22)
ARMS = [  # the drawing's own pixels; how far before (-) or behind; which side its suckers are on; web; root radius
    ([(470, 575), (420, 607), (350, 598), (285, 582), (215, 612), (180, 695), (196, 790), (232, 850), (232, 888)], (0.0, 0.0), 1, True, 0.037),
    ([(480, 600), (430, 655), (365, 672), (315, 715), (312, 785), (365, 820), (425, 802), (462, 815), (462, 850)], (-0.05, -0.1), 1, False, 0.034),
    ([(495, 610), (460, 672), (412, 678), (388, 740), (412, 815), (418, 880), (372, 903), (347, 872), (374, 852)], (-0.075, -0.17), -1, False, 0.033),
    ([(520, 600), (528, 680), (510, 745), (460, 752), (432, 715), (425, 690)], (-0.085, -0.13), 1, False, 0.036),
    ([(545, 610), (556, 690), (530, 772), (506, 838), (535, 884), (582, 893), (592, 938), (560, 966), (543, 943)], (-0.07, -0.12), -1, False, 0.035),
    ([(560, 600), (606, 655), (670, 700), (708, 755), (686, 806), (630, 806), (580, 812), (586, 846), (612, 836)], (-0.055, -0.09), -1, False, 0.034),
    ([(570, 590), (630, 635), (710, 658), (780, 690), (814, 760), (800, 838), (764, 888), (762, 926), (786, 926)], (0.0, 0.0), -1, True, 0.036),
    ([(565, 560), (615, 603), (672, 598), (722, 558), (778, 516), (842, 532), (868, 600), (846, 652), (860, 702)], (0.04, 0.05), -1, True, 0.036),
    ([(490, 600), (470, 690), (430, 770), (450, 860), (420, 925), (385, 935), (380, 905)], (0.06, 0.15), 1, False, 0.034),
    ([(555, 600), (590, 690), (640, 770), (628, 850), (665, 915), (706, 912), (702, 885)], (0.06, 0.14), -1, False, 0.034)]


class Arm:
    """An arm along its line: at(s, a, lift) is its skin, s along it (0 to 1), a the angle round it from its outer side
    toward the front camera."""

    def __init__(self, px, depth, side, r0):
        P = np.array([((x - 520) / 935, 0, (975 - y) / 935) for x, y in px]); P[0, 2] = max(P[0, 2], 0.385); q = np.linspace(0, 1, len(P)); P[:, 1] = depth[0] * smoothstep(0, 0.25, q) + (depth[1] - depth[0]) * np.sin(math.pi * np.clip(q, 0, 0.8) / 1.6)
        c, s = math.cos(TURN), math.sin(TURN); P = np.stack([P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c, P[:, 2]], 1)
        self.L = spline(P, n=61); self.n = 61; self.T = unit_rows(np.gradient(self.L, axis=0)); f = np.array([s, -c, 0]); self.U = unit_rows(np.cross(self.T, f)); bend = np.gradient(self.T, axis=0); self.U *= np.sign((self.U * bend)[8:45].sum()); self.B = np.cross(self.T, self.U)
        self.B *= np.sign(self.B[30] @ f) or 1; self.r = np.interp(np.linspace(0, 1, 61), [0, 0.25, 0.55, 0.8, 0.95, 1], [r0, r0 * 0.88, r0 * 0.72, r0 * 0.5, r0 * 0.33, r0 * 0.04])
        self.r = np.minimum(self.r, np.maximum(self.L[:, 2] - 0.0, 0.004) if self.L[:, 2].min() < 0.03 else self.r)

    def at(self, s, a, lift=0.0):
        s, a = np.asarray(s, float) * 60, np.asarray(a, float); g = lambda M: np.stack([np.interp(s, np.arange(61), M[:, i]) for i in range(3)], -1); r = (np.interp(s, np.arange(61), self.r) + lift)[..., None]
        return g(self.L) - g(self.U) * np.cos(a)[..., None] * r + g(self.B) * np.sin(a)[..., None] * r


def add_arms(b):
    for i, (px, depth, side, web, r0) in enumerate(ARMS):
        A = Arm(px, depth, side, r0); ns, na = 61, 18; s, a = np.meshgrid(np.linspace(0, 1, ns), np.linspace(0, 2 * math.pi, na, endpoint=False), indexing="ij")
        G = A.at(s, a, 0); u = -np.cos(a); V = G.reshape(-1, 3); F = [[p * na + j, p * na + (j + 1) % na, p * na + na + (j + 1) % na, p * na + na + j] for p in range(ns - 1) for j in range(na)] + [list(range(na))[::-1], [(ns - 1) * na + j for j in range(na)]]
        C = ramp(s.ravel(), [(0, INDIGODK), (0.3, "#3C3468"), (0.75, "#472C66"), (1, "#3C2456")]) * (1 + 0.22 * (np.cos(a).ravel() > 0.6))[:, None]; M = ramp(s.ravel(), [(0, MAUVEDK), (0.3, MAUVE), (0.85, MAUVE), (1, "#472C66")]); k = smoothstep(0.42, 0.62, u.ravel())[:, None] * (s.ravel() < 0.93)[:, None]
        b.add(f"arm{i}", outward((V, F)), None, "body", tint=np.clip(C * (1 - k) + M * k, 0, 1), fuse=False)
        for j, q in enumerate(np.linspace(0.2, 0.84, 13 if not web else 9)):          # suckers along both edges of its underside
            r = np.interp(q, np.linspace(0, 1, 61), A.r); p = A.at(q, math.pi + (0.5 if j % 2 else -0.5), -r * 0.1); b.add(f"cup{i}_{j}", outward(ell(p, (r * 0.4,) * 3, sub=1)), SUCKER, "body", fuse=False)
        if web:                                                                        # a torn web along its inner side
            t = np.linspace(0.4, 0.93, 34); W = np.linspace(0, 1, 5); wide = 0.062 * np.sin(math.pi * np.clip((t - 0.4) / 0.53, 0.03, 0.97)) ** 0.7 * (0.8 + 0.2 * np.sin(t * 46 + i)); g = lambda M: np.stack([np.interp(t * 60, np.arange(61), M[:, d]) for d in range(3)], -1)
            H = g(A.L)[:, None] + g(A.U)[:, None] * (wide[:, None] * W[None])[..., None] + g(A.B)[:, None] * (0.012 * np.sin(t * 46 + i + 1.5)[:, None] * W[None] ** 1.5)[..., None]
            Q, E = sheet(lambda x, y, H=H: H, 34, 5, 0.008); b.add(f"web{i}", outward((Q, E)), None, "body", tint=np.tile(ramp(np.tile(W, 34), [(0, WEB), (0.75, "#5E3874"), (0.95, MAUVE), (1, MAUVE)]), (2, 1)), fuse=False)
        # what is written on it in light: two waved lines and a scatter of points, toward the front and again behind
        at = lambda x, y, l, A=A: A.at(x, y, np.asarray(l, float))
        for h, sg in enumerate((1, -1)):
            s0 = (0.42, 0.5, 0.5, 0.42, 0.66, 0.5, 0.52, 0.5, 0.45, 0.45)[i]; m = 0.62
            b.add(f"line{i}_{h}", cutout(at, [(x, sg * y) for x, y in wave(s0, s0 + 0.15, 1.35, 0.42, 0.3)], 0.0028, 0.006, 0.3), LIGHT, "body", fuse=False, glow=LIGHT)
            b.add(f"dash{i}_{h}", cutout(at, [(x, sg * y) for x, y in wave(s0 + 0.03, s0 + 0.11, 0.62, -0.3, 0.26)], 0.0028, 0.006, 0.3), LIGHT, "body", fuse=False, glow=LIGHT)
            for j, (x, y, d) in enumerate(((s0 - 0.04, 1.1, 1.0), (s0 - 0.075, 0.8, 0.8), (s0 + 0.185, 0.9, 1.05), (s0 + 0.225, 1.25, 0.7), (s0 - 0.115, 1.15, 0.65))):
                r = np.interp(x, np.linspace(0, 1, 61), A.r); L = 1.35; b.add(f"dot{i}_{h}{j}", cutout(at, [(x + u, sg * (y + v)) for u, v in oval(0.0062 * d / L * 1.2, 0.0062 * d / r, n=10)], 0.0028, 0.006, 0.3), LIGHT, "body", fuse=False, glow=LIGHT)


def wave(s0, s1, a0, amp, w):
    t = np.linspace(0, 1, 13); c = a0 + amp * np.sin(2 * math.pi * t); h = w * np.sin(math.pi * np.clip(t, 0.06, 0.94)) ** 0.5 / 2; s = s0 + (s1 - s0) * t
    return list(zip(s, c + h)) + list(zip(s, c - h))[::-1]


ALMOND = [(-1.0, -0.72), (-0.5, 0.12), (0.03, 0.46), (0.6, 0.76), (1.05, 0.95), (0.86, 0.1), (0.5, -0.5), (0.04, -0.86), (-0.55, -0.98)]


def look(u, v):
    C = np.tile(srgb(LIGHT), (len(u), 1)); C[np.hypot(u / 0.62, (v + 0.12) / 0.5) < 1] = srgb(PALE); return C


def mesmerquid(src, out):
    k = Kit(src, coat="skin"); b = Bird(k, SIZE)
    add_head(b); add_body(b); add_hood(b); add_arms(b)
    parts = [dict(p) for p in k.parts]
    ob = b.build(voxel=0.0085, smooth=3, band=0.004, wband=0.03)
    def limb(P):
        h = 0.62 * smoothstep(0.05, 0.2, np.linalg.norm(P - np.array([0, 0, 0.38]), axis=1)); r = 0.5 + 0.5 * np.clip(P[:, 0] / 0.08, -1, 1)
        return {"body": 1 - h, "legR": h * r, "legL": h * (1 - r)}
    reweigh(b, ob, parts, tuple(f"{n}{i}" for n in ("arm", "cup", "web", "line", "dash", "dot") for i in range(10)), limb)
    P, F, _ = k.surfaces[k.name]; t = BVHTree.FromPolygons(P.tolist(), F); places = []
    for s in (1, -1):
        n = unit(s * 0.42, -0.9, 0.06); o = b.out((s * 0.046, -0.08, 0.783)); h = t.ray_cast(Vector(o + n * 0.15), Vector(-n)); places.append((np.array(h[0]), n))
    eyes5(Bird(k), k.name, places, (0.032 * SIZE, 0.0215 * SIZE), ALMOND, look, VOID, LIGHT, glass=look, glow=LIGHT, cut=(0.1, 0.55), gfine=0.16, lw=0.2, lift=-0.001)
    k.export(out)


if __name__ == "__main__":
    mesmerquid(*args())
