# Fungoliath (No. 2986 of our own, grown from Brute Bonnet) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/fungoliath.py -- <the export's Fungoliath.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2986-Fungoliath.jpg) and the side view of its three-view sheet, in
# whose pixels the cap is measured: Brute Bonnet's drum of a cap grown into a great dome of maroon and dark green, tilted
# back so that its mouth looks out: a row of fangs all round its lip and, its new feature, a second row on a lip of its own
# within. Pale scales and moss lie on it; it stands on a stump of old wood whose bark is torn open over two yellow eyes,
# on roots as thick as legs, one of them raised on its +X side like an arm. Its whole face is turned a little to +X.
# For others: Dome (a cap by a profile, top and mouth in one mesh, with places on its skin), fang.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import bpy
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, smoothstep, inside, outward, sibling, args

mc = sibling("myceliarch"); Facing = mc.Facing
ex = sibling("excavabbit"); eyes_of, so = ex.eyes_of, ex.so
ramp = sibling("glacirune").ramp
cutout = sibling("totemsight").cutout
ga = sibling("glaciarbor")
ropes = sibling("tanglewood").ropes
moss = sibling("crinolith").moss
eased = sibling("mephitarch").eased

RED, REDL, REDD = "#51292C", "#603437", "#3C1F24"
GREEN, GREENL = "#2B4236", "#3A5445"
LIP, LIPD, GILL, GILLD = "#5E3239", "#42242A", "#2C352B", "#171C18"
SCALE, SCALED = "#B7B3A6", "#8E8A7E"
TOOTH = [(0, "#8E8064"), (0.3, "#BFB293"), (1, "#DDD4BC")]
WOOD = ("#1F1D16", "#3F3B2D", "#55503D")
DARK, VINE, MOSS, MOSSD = "#1D1F17", ("#36452A", "#44542F"), "#5D6D33", "#46542A"
EYE = "#F0DC3C"

Q = 0.72 / 518
TILT = math.radians(39)
CC = np.array([0.0, -0.012, 0.447]); CX = np.array([1.0, 0, 0]); CB = np.array([0, math.cos(TILT), -math.sin(TILT)]); CU = np.array([0, math.sin(TILT), math.cos(TILT)])
RX, RY, H = 0.325, 0.265, 0.268
OUT = [(0.0, 1.0), (0.26, 0.965), (0.5, 0.86), (0.7, 0.69), (0.85, 0.47), (0.95, 0.24), (1.0, 0.06)]
OUTER, INNER = 0.955, 0.5


class Dome:
    """The cap: at(r, a, h) a place r of the way out, a round from the front toward +X, h up its axis; on(r, a) on its top."""

    @staticmethod
    def at(r, a, h):
        r, a, h = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float), np.asarray(h, float))
        w = 1 + (0.02 * np.sin(5 * a + 0.6) + 0.013 * np.sin(9 * a + 2)) * r ** 3
        for c, d in ((-0.62, 0.03), (0.75, 0.034), (2.2, 0.03), (-2.4, 0.03)):                      # the folds bitten into its brim
            w = w - d * np.exp(-((a - c) / 0.05) ** 2) * np.clip(r - 0.55, 0, 1) * 2.2 * (h > -0.02)
        y = h * H + 0.012 * np.sin(4 * a + 2.0) * r ** 4
        return CC + (r * w * np.sin(a) * RX)[..., None] * CX - (r * w * np.cos(a) * RY)[..., None] * CB + y[..., None] * CU

    @classmethod
    def on(cls, r, a):
        P = np.array(spline([(x, y, 0) for x, y in OUT], per=6)); g = lambda q: np.interp(q, P[:, 0], P[:, 1]); f = lambda q, w: cls.at(q, w, g(q))
        n = np.cross(f(r + 0.01, a) - f(r - 0.01, a), f(r, a + 0.02) - f(r, a - 0.02)); n = unit(*n)
        return f(r, a), n * (1 if n @ CU > -0.05 and n @ (f(r, a) - CC) > 0 else -1)

    @staticmethod
    def green(r, a):
        """How green the cap is at a place: great soft-edged patches."""
        x, y = r * np.sin(a), r * np.cos(a); q = 1.15 * x - 0.36 + 0.4 * np.sin(4.4 * x - 3.1 * y - 1.2) + 0.36 * np.sin(5.3 * y + 2.1 * x + 3.6) + 0.16 * np.sin(11 * x - 7 * y) + 0.13 * np.sin(9 * x + 13 * y + 1) + 0.07 * np.sin(23 * x + 17 * y)
        return smoothstep(-0.05, 0.12, q)


def fang(p, d, L, r, bend, seg=6):
    """A fang from p along d, bent on toward bend: its shape and, for each point, how far to its tip."""
    d = unit(*d); P = [p - d * r * 0.5, p + d * L * 0.4, p + d * L * 0.76 + bend * L * 0.05, p + d * L + bend * L * 0.17]
    V, F = outward(tube(P, [r, r * 0.86, r * 0.46, 0.0012], seg=seg, per=1)); return V, F, np.clip((V - p) @ d / L, 0, 1)


def add_cap(b):
    m = 176; A = np.linspace(-math.pi, math.pi, m, endpoint=False); rows, C = [], []
    def ring(r, h, c):
        rows.append(Dome.at(r, A, h)); C.append(np.broadcast_to(c, (m, 3)))
    red, redl, redd, gr, grl = (srgb(c) for c in (RED, REDL, REDD, GREEN, GREENL))
    for r, h, _ in spline([(r, h, 0) for r, h in OUT], per=4)[1:]:
        g = Dome.green(r, A)[:, None]; l = (0.5 + 0.5 * np.sin(6 * A + 11 * r) * np.sin(4 * A - 8 * r))[:, None]; e = smoothstep(0.93, 1.0, r)
        c = (red + (redl - red) * l) * (1 - g) + (gr + (grl - gr) * l) * g; ring(r, h, c * (1 - 0.6 * e) + srgb(LIPD) * 0.6 * e)
    ring(1.01, -0.03, srgb(LIPD)); ring(0.998, -0.085, srgb(LIP)); ring(0.965, -0.11, srgb(LIP)); ring(0.925, -0.075, srgb(LIPD))
    k = np.arange(m) % 8; pl = np.where(k < 2, 0.03, 0.0); g = np.where((k < 2)[:, None], srgb(GILLD), srgb(GILL))
    for r, h in ((0.9, 0.02), (0.78, 0.13), (0.66, 0.17), (0.585, 0.15)):
        ring(r, h + pl, g * (0.55 + 0.45 * r))
    # the inner mouth's own lip, hanging free of the gills
    for r, h, c in ((0.575, 0.03, LIPD), (0.565, -0.06, LIP), (0.515, -0.105, LIP), (0.465, -0.06, LIPD), (0.445, 0.05, GILLD), (0.3, 0.2, GILLD)):
        ring(r, h, srgb(c))
    V, F = ex.solid(np.array(rows)); b.add("cap", (V, F), None, "head", tint=np.clip(np.vstack([np.vstack(C), redl[None], srgb(GILLD)[None]]), 0, 1), fuse=False, surface="shell")


def add_fangs(b):
    """Two rows: long and short in turn, all in one mesh a row."""
    for nm, R, n, h, L0, r0, seed in (("fang", OUTER, 46, -0.095, 0.072, 0.0118, 3), ("inner", INNER + 0.012, 21, -0.09, 0.062, 0.0135, 5)):
        Vs, Fs, Ts, at = [], [], [], 0; rs = np.random.RandomState(seed)
        for i in range(n):
            a = 2 * math.pi * (i + rs.uniform(-0.12, 0.12)) / n; big = 1.0 if i % 2 == 0 else 0.58; front = 0.5 + 0.5 * math.cos(a)
            L = L0 * big * rs.uniform(0.85, 1.12) * (1.05 - 0.36 * front ** 3 if nm == "fang" else 1.0 - 0.1 * front); p = Dome.at(R, np.array(a), np.array(h)); o = unit(*(CX * math.sin(a) - CB * math.cos(a)))
            V, F, t = fang(p, unit(*(-CU * 0.8 + np.array([0, 0, -0.45]) + o * 0.1)), L, r0 * (0.72 + 0.28 * big), -o)
            Vs.append(V); Fs += [[q + at for q in f] for f in F]; Ts.append(t); at += len(V)
        b.add(nm, (np.vstack(Vs), Fs), None, "head", tint=ramp(np.concatenate(Ts), TOOTH), fuse=False, surface="shell")


def add_scales(b):
    """Pale flat stones, great and small, thicker toward the crown."""
    rs = np.random.RandomState(11); done = []; Vs, Fs, Cs, at = [], [], [], 0
    for i in range(900):
        r, a = 0.97 * rs.uniform(0, 1) ** 0.62, rs.uniform(-math.pi, math.pi); z = rs.choice([0.0265, 0.019, 0.0125], p=[0.3, 0.38, 0.32]); p, n = Dome.on(max(r, 0.03), a)
        if any(np.linalg.norm(p - q) < (z + y) * 1.28 + 0.008 for q, y in done) or len(done) >= 78:
            continue
        done.append((p, z)); x = unit(*np.cross(n, (0.3, 0.2, 1.0))); y = np.cross(n, x); m = 7; h = rs.uniform(0, 6); P = []
        for j in range(m):
            w = h + 2 * math.pi * j / m; q = z * rs.uniform(0.75, 1.12); d = x * math.cos(w) * 1.15 + y * math.sin(w) * 0.85; P += [p + d * q - n * z * 0.25, p + d * q * 0.74 + n * z * 0.32]
        V, F = hull(P); lit = np.array([0.72 + 0.34 * max(unit(*np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])) @ n, 0) for f in F for _ in f]); idx = np.array([q for f in F for q in f]); T = np.zeros(len(V)); T[idx] = lit
        Vs.append(V); Fs += [[q + at for q in f] for f in F]; at += len(V); Cs.append(srgb(SCALE) * T[:, None])
    b.add("scales", (np.vstack(Vs), Fs), None, "head", tint=np.clip(np.vstack(Cs), 0, 1), fuse=False, surface="shell")


def add_moss(b):
    """Ragged mats on the cap, and what hangs from its brim at the sides."""
    for i, (r, a, wide, long, s) in enumerate(((0.5, 0.75, 0.1, 0.05, 1), (0.84, 1.42, 0.07, 0.045, 2), (0.6, -1.0, 0.055, 0.036, 3), (0.84, -1.3, 0.07, 0.045, 4), (0.7, 2.55, 0.115, 0.07, 5), (0.45, -2.5, 0.085, 0.05, 6), (0.78, -0.42, 0.045, 0.026, 7))):
        rs = np.random.RandomState(s); n = 64; O = []
        for j in range(n):
            w = 2 * math.pi * j / n; g = rs.uniform(0.84, 1.06) * (1 + 0.2 * math.sin(2 * w + s) + 0.13 * math.sin(3 * w + 2 * s) + 0.07 * rs.uniform(-1, 1)); O.append((math.cos(w) * wide * g, math.sin(w) * long * g * (1.2 if math.sin(w) < 0 and j % 3 == 0 else 0.92)))
        def at(u, v, l, r=r, a=a):
            u, v, l = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(l, float)); P = []
            for x, y, h in zip(u.ravel(), v.ravel(), l.ravel()):
                q = min(max(r - y / 0.33, 0.04), 1.0); p, m = Dome.on(q, a + x / (RX * max(r, 0.25))); P.append(p + m * h)
            return np.array(P)
        V, F = cutout(at, O, 0.0095, 0.014, 0.0125); k = 0.6 * np.sin(V[:, 0] * 90 + 40 * V[:, 2] + s) * np.sin(V[:, 1] * 70 - 60 * V[:, 0]) + 0.3 * np.sin(V[:, 2] * 210 + V[:, 0] * 120); b.add(f"moss{i}", (V, F), None, "head", tint=np.clip(ramp(0.5 + 0.5 * k, [(0, MOSSD), (0.45, MOSS), (1, "#728240")]), 0, 1), fuse=False, surface="leaf")
    lines = []; rs = np.random.RandomState(8)
    for a, L in ((1.25, 0.07), (1.36, 0.12), (1.48, 0.085), (1.6, 0.05), (-1.2, 0.055), (-1.32, 0.115), (-1.45, 0.07), (2.3, 0.06), (2.45, 0.09), (-2.2, 0.075)):
        p = Dome.at(0.99, np.array(a), np.array(-0.05)); lines.append(([p + (0, 0, 0.012), p - (0, 0, L * 0.4), p - (rs.uniform(-0.006, 0.006), 0, L)], [0.0135, 0.0105, 0.002]))
    b_ = ropes; b_(b, "drips", lines, "head", (MOSSD, MOSS), seg=6)


# --- the stump: a dark core with the face, old wood round it, roots
def add_body(b):
    b.add("core", tube([(0, 0.01, 0.17), (0, 0.012, 0.25), (0, 0.004, 0.36), (0, 0.0, 0.46)], [0.09, 0.082, 0.078, 0.1]), DARK, "body")
    b.add("face", ell((0, -0.05, 0.388), (0.086, 0.062, 0.05)), DARK, "head"); b.add("brow", ell((0, -0.082, 0.428), (0.084, 0.034, 0.017), rot=(8, 0, 0)), DARK, "head")


def add_bark(b):
    """The trunk's bark: a sleeve of ridges, its upper edge torn into splints, low before the face and high at its sides."""
    m, n = 96, 22; A = np.linspace(-math.pi, math.pi, m, endpoint=False); rows, C = [], []; Zs = np.linspace(0, 1, n)
    top = 0.352 + 0.052 * np.clip((np.abs(A) - 0.55) / 0.5, 0, 1) + 0.03 * np.exp(-((np.abs(A) - 1.05) / 0.16) ** 2)
    tear = 0.5 + 0.5 * np.sin(9 * A + 1.1) * np.sin(4 * A + 0.4); top = top - 0.03 * (1 - tear) * (np.abs(A) > 0.35) - 0.022 * np.exp(-(A / 0.1) ** 2)
    ridge = np.clip(0.5 + 0.5 * np.cos(17 * A + 1.4 * np.sin(3 * A + 0.5)), 0, 1) ** 0.7
    for o in (1, 0):
        for z in (Zs if o else Zs[::-1]):
            h = 0.09 + (top - 0.09) * z; r = np.interp(h, [0.08, 0.13, 0.2, 0.27, 0.33, 0.4, 0.45], [0.158, 0.132, 0.106, 0.094, 0.095, 0.109, 0.122]); w = np.clip(0.5 + 0.5 * np.cos(17 * (A + 0.05 * np.sin(h * 40)) + 1.4 * np.sin(3 * A + 0.5 + h * 9)), 0, 1) ** 0.7
            r = r * (0.93 + 0.12 * w) - (0 if o else 0.017 * (1 - z ** 6))
            rows.append(np.stack([r * np.sin(A), 0.008 - r * np.cos(A) * 0.95, h], 1)); C.append(ramp(w, [(0, WOOD[0]), (0.45, WOOD[1]), (1, WOOD[2])]) if o else np.tile(srgb(WOOD[0]), (m, 1)))
    P = np.array(rows); k = len(P); V = P.reshape(-1, 3); F = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j] for i in range(k) for j in range(m)]
    b.add("bark", outward((V, F)), None, "body", tint=np.clip(np.vstack(C), 0, 1), fuse=False, surface="shell")


ROOTS = [  # bone, line, radii, toes
    ("legR", [(0.05, -0.05, 0.18), (0.105, -0.12, 0.148), (0.15, -0.165, 0.085), (0.14, -0.205, 0.037), (0.185, -0.268, 0.02)], [0.042, 0.05, 0.04, 0.034, 0.014], ((0.35, 0.05), (-0.75, 0.06), (1.1, 0.05))),
    ("legL", [(-0.05, -0.055, 0.18), (-0.085, -0.13, 0.14), (-0.068, -0.185, 0.08), (-0.075, -0.222, 0.036), (-0.125, -0.275, 0.018)], [0.04, 0.047, 0.038, 0.031, 0.013], ((0.75, 0.055), (-0.5, 0.045), (1.4, 0.05))),
    ("root", [(-0.07, -0.01, 0.18), (-0.155, -0.03, 0.155), (-0.215, -0.065, 0.085), (-0.29, -0.06, 0.034), (-0.39, -0.095, 0.014)], [0.038, 0.045, 0.036, 0.029, 0.007], ((-0.5, 0.075), (0.55, 0.06))),
    ("root", [(0.07, 0.03, 0.18), (0.16, 0.05, 0.145), (0.23, 0.095, 0.075), (0.3, 0.075, 0.03), (0.385, 0.12, 0.013)], [0.042, 0.045, 0.036, 0.025, 0.006], ((0.5, 0.06), (-0.6, 0.06))),
    ("hindL", [(-0.05, 0.06, 0.19), (-0.11, 0.125, 0.155), (-0.165, 0.175, 0.085), (-0.19, 0.24, 0.03), (-0.27, 0.285, 0.013)], [0.038, 0.043, 0.034, 0.026, 0.007], ((0.6, 0.06), (-0.5, 0.05))),
    ("hindR", [(0.05, 0.065, 0.19), (0.085, 0.14, 0.158), (0.13, 0.19, 0.085), (0.15, 0.255, 0.03), (0.225, 0.305, 0.013)], [0.038, 0.043, 0.034, 0.026, 0.007], ((0.6, 0.06), (-0.5, 0.05))),
    ("tail", [(0.0, 0.08, 0.19), (-0.01, 0.165, 0.16), (0.012, 0.22, 0.09), (-0.03, 0.275, 0.032), (-0.02, 0.36, 0.013)], [0.038, 0.043, 0.034, 0.027, 0.007], ((0.6, 0.06), (-0.55, 0.055))),
    ("armR", [(0.07, -0.01, 0.2), (0.155, -0.035, 0.14), (0.225, -0.05, 0.135), (0.27, -0.055, 0.19), (0.283, -0.058, 0.255), (0.315, -0.06, 0.318), (0.35, -0.065, 0.352)], [0.042, 0.05, 0.046, 0.038, 0.028, 0.017, 0.005], ()),
    ("armR", [(0.287, -0.058, 0.265), (0.315, -0.07, 0.3), (0.368, -0.085, 0.312), (0.425, -0.1, 0.292)], [0.022, 0.018, 0.012, 0.003], ()),
    ("armR", [(0.275, -0.055, 0.2), (0.3, -0.045, 0.232), (0.345, -0.05, 0.245)], [0.02, 0.014, 0.003], ()),
    ("armL", [(-0.07, 0.03, 0.215), (-0.15, 0.03, 0.235), (-0.195, 0.015, 0.2), (-0.205, 0.0, 0.11), (-0.222, -0.015, 0.018)], [0.024, 0.024, 0.021, 0.016, 0.006], ()),
]


def add_roots(b):
    for i, (bone, P, R, toes) in enumerate(ROOTS):
        P = np.array(P, float); h = np.hypot(P[:, 0], P[:, 1]); P[:, :2] *= (np.where(h > 0.16, 0.16 + (h - 0.16) * dict(armR=1.0, legR=1.15, hindL=1.1, legL=1.0, tail=0.92).get(bone, 0.84), h) / np.maximum(h, 1e-6))[:, None]; ga.wood(b, f"root{i}", P, R, bone, ridges=5 if max(R) > 0.03 else 3, twist=1.0, seg=20 if max(R) > 0.03 else 12, per=5, tones=WOOD, seed=i)
        d = unit(*((P[-1] - P[-2]) * (1, 1, 0)))
        for j, (w, L) in enumerate(toes):
            e = np.array([d[0] * math.cos(w) - d[1] * math.sin(w), d[0] * math.sin(w) + d[1] * math.cos(w), 0]); p = P[-2]
            ga.wood(b, f"toe{i}{j}", [p, p + e * L * 0.55 + (0, 0, -0.008), p + e * L * 1.15 + (0, 0, -p[2] + 0.011)], [R[-2] * 0.72, R[-2] * 0.5, 0.005], bone, ridges=3, seg=11, per=4, tones=WOOD, seed=i + 7 * j)
        if max(R) > 0.04:                                                   # moss on the root's shoulder
            q = P[1] + (0, 0, R[1] * 0.92); V, F = moss(q, unit(*(P[1] * (1, 1, 0) + (0, 0, 0.16))), 0.036, i, flat=0.45); b.add(f"cushion{i}", (V, F), (MOSS, MOSSD)[i % 2], bone, fuse=False, surface="leaf")
    rs = np.random.RandomState(4); lines = []
    for j in range(13):                                                     # rootlets between them
        a = 2 * math.pi * (j + 0.4) / 13; o = np.array([math.sin(a), -math.cos(a), 0]); r = rs.uniform(0.1, 0.17); lines.append(([o * 0.09 + (0, 0, 0.13), o * r * 0.95 + (0, 0, 0.082), o * r * 1.25 + (0, 0, 0.03), o * (r * 1.25 + 0.05) + (0, 0, 0.0095)], [0.02, 0.0165, 0.0125, 0.005]))
    ropes(b, "rootlets", lines, "root", (WOOD[1], "#665B46"), seg=7, per=3)


def add_vines(b):
    lines = []; w = lambda a, z, l=0.0: np.array([(np.interp(z, [0.08, 0.13, 0.2, 0.27, 0.33], [0.158, 0.134, 0.11, 0.1, 0.101]) + 0.008 + l) * math.sin(a), 0.008 - (np.interp(z, [0.08, 0.13, 0.2, 0.27, 0.33], [0.158, 0.134, 0.11, 0.1, 0.101]) + 0.008 + l) * 0.95 * math.cos(a), z])
    lines.append(([w(a, 0.275 + 0.05 * math.cos(a * 1.0 + 2.6), 0.002) for a in np.linspace(-1.9, 2.0, 9)], [0.0085] * 9)); lines.append(([w(a, 0.262 - 0.045 * math.cos(a) + 0.02 * a, 0.004) for a in np.linspace(-1.7, 2.6, 9)], [0.0075] * 9))
    lines.append(([w(-0.55, 0.25), w(-0.45, 0.2, 0.004), w(-0.62, 0.15, 0.01), w(-0.35, 0.11, 0.03), (-0.03, -0.2, 0.06), (0.0, -0.215, 0.016)], [0.008, 0.0085, 0.0085, 0.008, 0.007, 0.004]))
    lines.append(([w(0.95, 0.26), w(0.8, 0.2, 0.004), w(0.95, 0.15, 0.012), w(1.05, 0.115, 0.05), (0.2, -0.09, 0.1)], [0.0075, 0.008, 0.008, 0.0075, 0.003])); lines.append(([w(2.6, 0.3), w(2.9, 0.24, 0.003), w(3.3, 0.19, 0.006), w(3.5, 0.14, 0.02)], [0.008, 0.008, 0.008, 0.004]))
    q = [(-0.12, -0.06, 0.16), (-0.19, -0.115, 0.05), (-0.235, -0.125, 0.055), (-0.265, -0.11, 0.08), (-0.285, -0.085, 0.03), (-0.295, -0.05, 0.011)]; lines.append((q, [0.0085, 0.009, 0.0085, 0.008, 0.007, 0.003]))
    ropes(b, "vines", lines, "body", VINE, seg=7, per=5)
    ropes(b, "armvines", [([(0.36, -0.082, 0.318), (0.365, -0.105, 0.28), (0.36, -0.1, 0.215)], [0.0065, 0.006, 0.002]), ([(0.4, -0.095, 0.306), (0.41, -0.11, 0.27), (0.402, -0.108, 0.245)], [0.006, 0.0055, 0.002]), ([(0.2, -0.105, 0.15), (0.262, -0.1, 0.17), (0.3, -0.06, 0.2), (0.28, -0.015, 0.23), (0.25, -0.03, 0.25)], [0.0065, 0.0075, 0.0075, 0.007, 0.003])], "armR", VINE, seg=7, per=5)


def fungoliath(src, out):
    k = Kit(src, coat="shell"); b = Facing(k)
    add_body(b); tree = b.skin(0.0085)
    add_bark(b); add_cap(b); add_fangs(b); add_scales(b); add_moss(b); add_roots(b); add_vines(b)
    ob = b.build(voxel=0.0085, smooth=4, band=0.006, wband=0.05); eased(ob, "armR", "body", 0.45); eased(ob, "armL", "body", 0.3); eased(ob, "tail", "body", 0.35)
    eye = [(-0.98, -0.42), (-0.5, -0.1), (0.2, 0.42), (0.86, 0.94), (1.02, 0.4), (0.72, -0.4), (0.1, -0.86), (-0.6, -0.84)]
    glow = lambda u, v: ramp(np.clip(np.hypot(u - 0.05, v + 0.1), 0, 1), [(0, "#FBF08A"), (0.45, EYE), (1, "#D9B926")])
    eyes_of(b, tree, (0.041, -0.108, 0.387), (0.36, -0.93, 0.06), (0.0285, 0.0205), eye, [(None, glow, EYE)], "#0B0C09", brow=(0.05, 0.62), line=0.34, head="head", rim=1.34, shut="#B49A2C")
    for o in bpy.data.objects:                                              # a nod of the whole cap shuts its mouth over the eyes
        if o.type == "MESH":
            eased(o, "head", "body", 0.6)
    k.export(out)


if __name__ == "__main__":
    fungoliath(*args())
