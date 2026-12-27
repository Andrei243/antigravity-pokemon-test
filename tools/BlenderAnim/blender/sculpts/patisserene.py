# Patisserene (No. 2869 of our own) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py), the second time (2026-12-27):
#   blender --background --factory-startup --python sculpts/patisserene.py -- <the export's Patisserene.glb> <out.glb>
# From our drawing and its three views, measured in shares of the height: a wedding cake of three soft round tiers (0.70,
# 0.40 and 0.33 wide), every edge of them turned over so that they read as round where the light divides them; the lowest
# a bell of a skirt under one great smooth drapery of cream caught up at five places, over a rolled hem; the middle her body with two small arms; the top
# her head, turned a little to the viewer, with a small sweet face, blushing and smiling. Piped pink hearts, ribbons and
# red berries, few and bold, and a crown of eight kisses of cream round a pink heart heaped with berries.
# Joints: body (0, 0, 0.22), head (0, 0, 0.26), arm (0.1, -0.02, 0.21).
# Importable: tier (a soft round tier of a cake), drapery (cream hung in folds round a turned body), rope (piped cream).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, lathe, srgb, unit, axes, smoothstep, outward, spline, sibling, args

gl = sibling("glacirune"); Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout; so = sibling("somnarna"); states = sibling("raitenko").states; eased = sibling("mephitarch").eased

CREAM, LIGHT, SHADE = "#EADBC4", "#F3E8D5", "#D2BDA3"
WHIP, ICING, SUGAR, SWEET, FRUIT = ("#CFC6C4", "#F0EAE6", "#FBF7F4"), ("#D27F98", "#F2A9BE", "#F9C9D5"), ("#C85C80", "#EC84A3", "#F7B3C6"), ("#C04370", "#EA6691", "#F7A0BC"), ("#8A1C2E", "#C92F43", "#EC6A74")
INK, IRIS, BLUSH = "#3A151F", "#7A3044", "#F0A09C"
FA = 17.0                                                                            # her face looks a little toward the viewer
SKZ, SKR = [0.0, 0.03, 0.07, 0.11, 0.15, 0.2, 0.22], [0.149, 0.151, 0.141, 0.127, 0.113, 0.099, 0.096]
MID, TOP, Z1, Z2, Z3 = 0.0965, 0.08, 0.203, 0.307, 0.399


def way(a, up=0.0):
    """The direction a degrees round from the front, toward +X."""
    return unit(math.sin(math.radians(a)), -math.cos(math.radians(a)), up)


def lit(b, name, shape, tones, bone, dim=None, light=(0.25, -0.5, 0.83)):
    """A loose piece in three tones by how its skin looks at the sky; dim darkens each point (a cleft)."""
    V, F = outward(shape); N = np.zeros_like(V)
    for f in F:
        N[f] += np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); C = ramp(N @ unit(*light), [(-0.8, tones[0]), (-0.05, tones[1]), (0.5, tones[1]), (0.95, tones[2])])
    b.add(name, (V, F), None, bone, tint=C if dim is None else np.clip(C * np.asarray(dim)[:, None], 0, 1), fuse=False, surface="skin")


def closed(R):
    """Rings of points (n x m x 3) one after another: the last joined to the first."""
    n, m = R.shape[:2]; return R.reshape(-1, 3), [[i * m + j, i * m + (j + 1) % m, (i + 1) % n * m + (j + 1) % m, (i + 1) % n * m + j] for i in range(n) for j in range(m)]


def tier(z0, z1, R, taper=0.0, p=4.0, n=26, seg=72):
    """A round tier with its edges turned well over: a barrel whose light divides along a curve, never down a straight line."""
    t = np.linspace(0, 1, n); t = 0.5 - 0.5 * np.cos(math.pi * t); r = R * np.clip(1 - np.abs(2 * t - 1) ** p, 0, 1) ** (1 / p) * (1 + taper * (1 - t))
    return lathe((0, 0, 0), (0, 0, 1), [(0 if i in (0, n - 1) else q, z0 + (z1 - z0) * s) for i, (q, s) in enumerate(zip(r, t))], seg=seg)


def rope(b, name, z, R, r, tones, bone, waves=9, sway=0.45, lift=0.4, twist=18, ridges=2, n=168, m=12, phase=0.0):
    """Cream piped round a ring of radius R at the height z: r its half breadth; it goes out and up in waves, twisted of a few strands."""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); f = np.linspace(0, 2 * math.pi, m, endpoint=False); w = waves * a + phase
    A, G = np.meshgrid(a, f, indexing="ij"); g = np.abs(np.cos((ridges * G + twist * A) / 2)) ** 0.8; q = r * (0.84 + 0.22 * g)
    e = R + r * sway * np.sin(w)[:, None] + np.cos(G) * q; h = z + r * lift * np.sin(w + 1.1)[:, None] + np.sin(G) * q
    lit(b, name, closed(np.stack([e * np.sin(A), -e * np.cos(A), h], -1)), tones, bone, dim=(0.86 + 0.15 * g).ravel())


def drapery(b, name, base, G, top, sag, deep, tones, bone, folds=3, n=200, m=33, low=0.026):
    """
    Cream hung round a turned body in swags, one smooth mass: caught up at the angles G, each swag a few great rolls that
    run together where it is caught and part in its middle. base(z) is the body's radius, sag how far each hangs, deep
    how far it stands off.
    """
    a = np.linspace(0, 360, n, endpoint=False); G = np.array(G, float); k = len(G); i = (np.searchsorted(G, a, side="right") - 1) % k; span = (np.roll(G, -1) - G) % 360; t = ((a - G[i]) % 360) / span[i]
    t = np.where(i % 2 == 0, t ** 0.8, 1 - (1 - t) ** 0.8); s = np.linspace(0, 1, m); belly = np.sin(math.pi * t) ** 0.85; fall = low + sag * belly * (1 + 0.1 * np.sin(2.3 * i)); P, D = [], []
    for q in s:
        g = np.abs(np.sin(math.pi * np.minimum(q ** 0.92 * folds, folds))) ** 0.5; prof = smoothstep(0, 0.14, q) * (0.62 + 0.38 * q) * (0.56 + 0.44 * g) * (math.sqrt(max(1 - ((q - 0.86) / 0.14) ** 2, 0)) if q > 0.86 else 1)
        z = top - fall * q; r = base(z) - 0.003 + deep * (0.3 + 0.7 * belly ** 0.7) * prof; P.append(np.stack([r * np.sin(np.radians(a)), -r * np.cos(np.radians(a)), z], 1)); D.append(np.full(n, 0.74 + 0.27 * smoothstep(0.1, 0.75, g)) if 0.04 < q < 0.99 else np.full(n, 0.76))
    for q in (0.9, 0.1):                                                              # its hidden inner side
        z = top - fall * q; r = base(z) - 0.012; P.append(np.stack([r * np.sin(np.radians(a)), -r * np.cos(np.radians(a)), z], 1)); D.append(np.full(n, 0.76))
    R = np.array(P).transpose(1, 0, 2); lit(b, name, closed(R), tones, bone, dim=np.array(D).T.ravel(), light=(0.2, -0.35, 0.92))


def kiss(b, name, p, d, r, h, tones, bone, out, bend=0.2, ridges=5, turn=0.9, n=15, m=25):
    """A dollop of cream drawn up to a point that leans toward out, softly ribbed."""
    d = unit(*d); x, y = axes(d); t = np.linspace(0, 1, n); f = np.linspace(0, 2 * math.pi, m, endpoint=False); w = r * np.interp(t, [0, 0.12, 0.3, 0.5, 0.72, 0.88, 1], [0.74, 0.97, 1.02, 0.92, 0.58, 0.27, 0.03]); T, A = np.meshgrid(t, f, indexing="ij")
    g = np.abs(np.cos(ridges * (A + turn * T) / 2)) ** 0.8; q = w[:, None] * (0.88 + 0.14 * g); P = np.array(p, float) + d * (T * h)[..., None] + np.array(out, float) * (bend * h * T ** 2.4)[..., None] + x * (np.cos(A) * q)[..., None] + y * (np.sin(A) * q)[..., None]
    V = np.vstack([P.reshape(-1, 3), P[0].mean(0)[None], P[-1].mean(0)[None]]); F = [[i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j] for i in range(n - 1) for j in range(m)] + [[n * m, (j + 1) % m, j] for j in range(m)] + [[n * m + 1, n * m - m + j, n * m - m + (j + 1) % m] for j in range(m)]
    lit(b, name, (V, F), tones, bone, dim=np.concatenate([(0.87 + 0.14 * g).ravel(), [0.8, 1]]))


def heart(b, name, p, n, size, tones, bone, thick=0.4, m=30, tilt=0.0):
    """A plump heart, size its half breadth, its face to n."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); c, s = math.cos(tilt), math.sin(tilt); x, y = x * c + y * s, y * c - x * s
    a = np.linspace(0, 2 * math.pi, m, endpoint=False); O = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a) + 2.5], 1) / 16
    rows = [(0.32, 0.96), (0.62, 0.84), (0.82, 0.62), (0.95, 0.32), (1.0, 0.0), (0.95, -0.32), (0.82, -0.62), (0.62, -0.84), (0.32, -0.96)]; p = np.array(p, float)
    V = np.vstack([p + (O[:, :1] * x + O[:, 1:] * y) * size * q + n * size * thick * h for q, h in rows] + [[p + n * size * thick], [p - n * size * thick]]); k = len(rows)
    F = [[i * m + j, i * m + m + j, i * m + m + (j + 1) % m, i * m + (j + 1) % m] for i in range(k - 1) for j in range(m)] + [[k * m, j, (j + 1) % m] for j in range(m)] + [[k * m + 1, k * m - m + (j + 1) % m, k * m - m + j] for j in range(m)]
    lit(b, name, (V, F), tones, bone)


def berry(b, name, p, r, bone, tones=FRUIT):
    V, F = outward(ell(p, (r, r, r * 0.95), sub=3)); C = ramp((V - np.array(p)) @ unit(0.25, -0.5, 0.83) / r, [(-1, tones[0]), (0, tones[1]), (0.6, tones[1]), (1, tones[2])]); b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="skin")


def on(R):
    """Places on a tier: degrees round from the front, a height, and how far off its side."""
    def at(a, z, l):
        a, z = np.broadcast_arrays(np.radians(np.asarray(a, float)), np.asarray(z, float)); r = (np.interp(z, SKZ, SKR) if R is None else R) + l; return np.stack([r * np.sin(a), -r * np.cos(a), z], -1)
    return at


skirt, mid, top = on(None), on(MID), on(TOP)


def thread(b, name, at, pts, r, tones, bone, seg=9):
    """A piped line on a tier through (degrees round, height), thickest in its middle."""
    L = spline([(*p, 0) for p in pts], per=6)[:, :2]; P = at(L[:, 0], L[:, 1], r * 0.35); lit(b, name, tube(P, r * np.interp(np.linspace(0, 1, len(P)), [0, 0.3, 0.7, 1], [0.7, 1, 1, 0.7]), seg=seg, per=1), tones, bone)


def add_tiers(b):
    b.add("skirt", lathe((0, 0, 0), (0, 0, 1), [(0, 0.004), (0.144, 0.004)] + [(r, z) for r, z in zip(SKR[1:], SKZ[1:])] + [(0, 0.22)], seg=72), CREAM, "body")
    b.add("mid", tier(0.17, Z2, MID, 0.02), CREAM, "body"); b.add("top", tier(0.268, Z3, TOP, 0.02), CREAM, "head")
    b.paint(lambda P: 0.4 * smoothstep(0.075, 0.045, P[:, 2]), SHADE)


def add_skirt(b):
    rope(b, "hem", 0.0215, 0.151, 0.0205, WHIP, "body", waves=10, sway=0.4, lift=0.26, twist=20, n=200)
    drapery(b, "drape", lambda z: np.interp(z, SKZ, SKR), [61 - 72 + 360 - 288 + 72 * i for i in range(5)], 0.206, 0.092, 0.047, WHIP, "body")
    for i in range(9):                                                                # hearts and berries by turns over the hem
        a = 12 + 40 * i; heart(b, f"hemheart{i}", skirt(a, 0.053, 0.004), way(a, 0.25), 0.0205, SUGAR, "body", thick=0.42, tilt=0.12 * (-1) ** i)
        berry(b, f"hemberry{i}", skirt(a + 20, 0.0455, 0.006), 0.0098, "body")
        thread(b, f"hemline{i}", skirt, [(a - 20, 0.044), (a - 10, 0.041), (a, 0.05), (a + 10, 0.041), (a + 20, 0.044)], 0.0032, ICING, "body", seg=7)


def add_body(b):
    rope(b, "waist", Z1, 0.104, 0.0155, WHIP, "body", waves=9, sway=0.42, lift=0.36, twist=17, n=150)
    for i in range(8):
        a = 31.5 + 45 * i; berry(b, f"waistberry{i}", mid(a - 22.5, Z1 + 0.0135, 0.0165), 0.0102, "body")
        heart(b, f"midheart{i}", mid(a, 0.2665, 0.002), way(a), 0.0185, SUGAR, "body", thick=0.36)
        thread(b, f"ribbon{i}", mid, [(a, 0.258), (a + 11, 0.243), (a + 22.5, 0.238), (a + 34, 0.243), (a + 45, 0.258)], 0.0053, ICING, "body")
        berry(b, f"dot{i}", mid(a + 22.5, 0.275, 0.0), 0.0064, "body", tones=ICING)


def add_head(b):
    rope(b, "frill", 0.3085, 0.0835, 0.0142, ICING, "head", waves=8, sway=0.42, lift=0.36, twist=15, n=130)
    for i, a in enumerate((-16, 50, 110, 170, 230, 290)):
        berry(b, f"frillberry{i}", top(a, 0.32, 0.0165), 0.0088, "head")
    for i, (a0, a1) in enumerate(((66, 122), (126, 180), (184, 238), (242, 288))):       # ribbons round the sides and the back, none before her face
        m = (a0 + a1) / 2; q = (a1 - a0) / 2; thread(b, f"loop{i}", top, [(a0, 0.379), (a0 + 0.3 * q, 0.366), (m, 0.356), (a1 - 0.3 * q, 0.366), (a1, 0.379)], 0.0062, ICING, "head")
        berry(b, f"knot{i}", top(a0 - 1, 0.381, 0.0), 0.0074, "head", tones=ICING); berry(b, f"loopdot{i}", top(m, 0.3755, -0.0005), 0.0054, "head", tones=ICING)
    berry(b, "knot4", top(289, 0.381, 0.0), 0.0074, "head", tones=ICING)
    # the curl of pink cream on her brow
    c, n = top(FA - 3, 0.3795, 0.0), way(FA - 3, 0.18); x = unit(*np.cross((0, 0, 1), n)); y = np.cross(n, x); q = np.linspace(0, 1, 34); r = 0.0165 * (1 - q) ** 0.8
    P = c + (x * np.cos(q * 11 + 2.2)[:, None] + y * np.sin(q * 11 + 2.2)[:, None]) * r[:, None] + n * (0.002 + 0.0115 * q)[:, None]; lit(b, "curl", tube(P, np.interp(q, [0, 0.12, 0.8, 1], [0.0025, 0.0068, 0.0068, 0.0045]), seg=10, per=1), ICING, "head")
    # the crown: kisses of cream round a heart, berries between them and heaped on it
    for i in range(8):
        a = 9 + 45 * i; o = way(a); kiss(b, f"kiss{i}", o * 0.05 + (0, 0, Z3 - 0.01), o * 0.34 + (0, 0, 1), 0.0235, 0.056 if i % 2 else 0.05, WHIP, "head", o)
        if i % 2:
            berry(b, f"topberry{i}", way(a + 22.5) * 0.0725 + (0, 0, Z3 - 0.003), 0.0086, "head")
    heart(b, "sweet", (0, 0, 0.441), way(30, 0.04), 0.0405, SWEET, "head", thick=0.56, m=48)
    g = way(30); x = np.array([-g[1], g[0], 0]); w = np.array([0, 0, 0.4695])
    for i, (u, v, h) in enumerate(((-0.0125, 0.0, 0.002), (0.0125, 0.0, 0.002), (0.0, -0.0105, 0.0), (0.0, 0.0105, 0.0), (0.0, 0.0, 0.0115))):
        berry(b, f"heap{i}", w + x * u - g * v + (0, 0, h), 0.0094, "head")


class Spot:
    """A place on her face, a degrees round and z high: u outward (s is the side), v up, for somnarna's eyes."""

    def __init__(self, tree, a, z, s=1):
        self.n = way(a); self.p = np.array(top(a, z, 0.0)); self.x = unit(*np.cross((0, 0, 1.0), self.n)) * s; self.y = np.array([0, 0, 1.0]); self.at = so.caster(tree, lambda u, v: (self.p + self.x * u + self.y * v + self.n * 0.25, -self.n))


def add_face(b, tree):
    disc = lambda x, y, r, h, n=22: [(x + r * math.cos(q), y + h * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for s in (1, -1):
        g = Spot(tree, FA + 37 * s, 0.334)
        for i, (r, c) in enumerate(((1.0, "#EFC5B8"), (0.72, "#F1ACA5"))):
            b.add(f"blush{s}{i}", cutout(g.at, disc(0, 0, 0.0142 * r, 0.0092 * r), 0.0016 + 0.0007 * i, 0.004, 0.01), c, "head", fuse=False)
    at = Spot(tree, FA, 0.3355).at
    b.add("mouth", cutout(at, [(-0.0125, 0.0008), (-0.0062, -0.0016), (0.0, 0.0008), (0.0062, -0.0016), (0.0125, 0.0008), (0.0098, -0.0085), (0.0, -0.0148), (-0.0098, -0.0085)], 0.0022, 0.004, 0.006), INK, "head", fuse=False)
    b.add("tongue", cutout(at, [(-0.0066, -0.0078), (0.0, -0.0052), (0.0066, -0.0078), (0.0045, -0.0112), (0, -0.0128), (-0.0045, -0.0112)], 0.0034, 0.004, 0.006), "#F07F88", "head", fuse=False)
    b.add("lip", cutout(at, so.stroke([(-0.0172, 0.0052), (-0.0085, -0.0012), (0.0, 0.003), (0.0085, -0.0012), (0.0172, 0.0052)], 0.0034), 0.0036, 0.004, 0.006), INK, "head", fuse=False)


def add_arms(b):
    """Two small arms of cream, each ending in a soft mitten of two lobes, held out a little and up."""
    for nm, bone, a in (("R", "armR", 76), ("L", "armL", -78)):
        o = way(a); s = 1 if a > 0 else -1; t = np.array([-o[1], o[0], 0]) * s; f = -t * 0.35; c = np.array(mid(a, 0.244, -0.012)); e = c + o * 0.043 + f * 0.05 + (0, 0, 0.003 if s > 0 else 0.009)
        w = unit(*(o + f * 0.6)); b.add("arm" + nm, tube([c, c + (e - c) * 0.5 - (0, 0, 0.004), e, e + w * 0.012], [0.019, 0.0165, 0.0215, 0.0205], seg=18), CREAM, bone)
        for j, (deg, l, r) in enumerate(((64, 0.0165, 0.0155), (12, 0.0225, 0.0168), (-38, 0.0165, 0.015))):         # the soft scallops of its mitten
            q = math.radians(deg); b.add(f"lobe{nm}{j}", ell(e + w * (0.006 + l * math.cos(q)) + np.array([0, 0, l * math.sin(q)]), (r, r, r), sub=3), CREAM, bone)
    b.paint(lambda P: 0.4 * smoothstep(0.236, 0.216, P[:, 2]), SHADE)


def patisserene(src, dst):
    k = Kit(src, coat="skin"); b = Bird(k)
    add_tiers(b); tree = b.skin(0.0052, 3)
    add_skirt(b); add_body(b); add_head(b); add_face(b, tree)
    ob = b.build(voxel=0.0057, smooth=3, band=0.004, wband=0.02)
    P, F, _ = k.surfaces[k.name]; tree = BVHTree.FromPolygons(P.tolist(), F); half = (0.0108, 0.0152)
    dark = lambda u, v: ramp(-v / half[1], [(-1, INK), (0.0, INK), (0.8, IRIS), (1.0, IRIS)])
    disc = lambda x, y, r, h, n=26: [((x + r * math.cos(q)) * half[0], (y + h * math.sin(q)) * half[1]) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    def lay(state):
        for s in (1, -1):
            f = Spot(tree, FA + 21.5 * s, 0.353, s)
            so.eye(b, f, f"eye{s}", state, [(disc(0, 0, 1, 1), dark, None, 0.003), (disc(-0.22 * s, 0.4, 0.38, 0.32, 14), "#FFFFFF", None, 0.005), (disc(0.28 * s, -0.42, 0.2, 0.16, 10), "#F6D3D8", None, 0.005)], half, INK, brow=(0.5, 0.3), bone="head", line=0.24, fine=0.006, width=1.15)
    states(b, lay)
    add_arms(b); arms = b.build(name="arms", voxel=0.0052, smooth=6, band=0.004, wband=0.02)
    for side in "RL":
        eased(arms, "arm" + side, "body", 0.6)
    for o in [ob] + [q for q in bpy.data.objects if q.name.startswith("eyes.")]:               # she bows by half, or her chin goes under the frill
        eased(o, "head", "body", 0.5)
    k.export(dst)


if __name__ == "__main__":
    patisserene(*args())
