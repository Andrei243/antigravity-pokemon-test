# Regigigas sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/regigigas.py -- <the export's Regigigas.glb> <out.glb>
#
# From the references: a white golem that is all trunk, broad as a barrel, with no head but a gold ridge that begins where
# a head would be and runs down its front to a point, black dots along it; three round gems on either side of the ridge
# (red, blue, grey, each with a glint and a black dash at each side); a great gold disc on each shoulder and a tuft of
# moss between disc and ridge; long arms that hang wide, banded and keyed in black, each ending in a gold ring as wide as
# its forearm is long, black inside, with three hooked white fingers; short legs set wide in boots of moss.
# Its marks are traced in the 3D picture's pixels and cast from the picture's own angle (View). The eyes' five states are
# laid on the six gems, as the older sculpts had them: they shine open and go dim behind a dark line when shut.
# For others: View (paint from outlines in a picture seen from any angle), moss (a jagged tuft in one piece).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, ell, tube, torus, lathe, srgb, inside, smoothstep, unit, spline, outward, _ico, sibling, args

fr = sibling("froslass")
Bird, ramp, within, far_from, rig, so, cutout = fr.Bird, fr.ramp, fr.within, fr.far_from, fr.rig, fr.so, fr.cutout
states = sibling("raitenko").states
UP = np.array([0, 0, 1.0])

WHITE, WHITE2, WHITE3, INK, INK2 = "#C3C8CC", "#D6DADC", "#9FA5AC", "#2B3535", "#3E4A4A"
GOLD, GOLD2, GOLD3, MOSS, MOSS2, MOSS3 = "#EFB92C", "#FFD548", "#C08F1E", "#0C8F58", "#1FAE6E", "#066B40"
RED, BLUE, GREY = ("#D8102E", "#FF4A5E", "#6E1A26"), ("#0AA2C8", "#3CC8EA", "#1B5364"), ("#949CA2", "#BCC3C8", "#5A6066")


class View:
    """A picture's own camera: right, away and up of it, a pixel's size, where the pixel (x0, y0) lies; outlines in its pixels
    become masks on whatever faces it (s = -1: the same from the mirrored side)."""

    def __init__(self, yaw, size, x0, y0, z0=0.0, middle=(0, 0, 0)):
        a = math.radians(yaw); self.e, self.n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); self.s, self.x0, self.y0, self.z0, self.c = size, x0, y0, z0, np.array(middle, float)

    def px(self, P, s=1):
        P = np.asarray(P, float) * (s, 1, 1); return np.stack([P @ self.e / self.s + self.x0, self.y0 - (P[:, 2] - self.z0) / self.s], 1), (P - self.c) @ self.n

    def field(self, poly, sides=(1,), soft=1.4, turn=False):
        """turn: the outline laid on the far side as well, turned about the upright, for a back the picture doesn't show."""
        L = np.array(list(poly) + [poly[0]], float)
        def mask(P):
            m = np.zeros(len(P))
            for s in sides:
                for t in ((1, -1) if turn else (1,)):
                    Q = P * (t, t, 1); q, d = self.px(Q, s); i = np.nonzero((d < 0.02) & (q[:, 0] > L[:, 0].min() - 9) & (q[:, 0] < L[:, 0].max() + 9) & (q[:, 1] > L[:, 1].min() - 9) & (q[:, 1] < L[:, 1].max() + 9))[0]
                    if len(i):
                        m[i] = np.maximum(m[i], inside(far_from(q[i], L) * np.where(within(q[i], poly), -1, 1), soft))
            return m
        return mask

    def cast(self, tree, s=1):
        """A surface for cutout: pixels cast on tree along the camera's way."""
        def at(u, v, l):
            R = []
            for x, y, h in zip(np.ravel(u), np.ravel(v), np.ravel(l)):
                o = (self.e * (x - self.x0) * self.s - self.n * 1.5) * (s, 1, 1) + (0, 0, self.z0 + (self.y0 - y) * self.s); q = tree.ray_cast(Vector(o), Vector(self.n * (s, 1, 1))); R.append(np.array(q[0]) + np.array(q[1]) * h if q[0] is not None else o)
            return np.array(R)
        return at


V_ = View(17, 0.00255, 255, 501)


def moss(c, r, seed, jag=0.2, flat=None):
    """A tuft of moss as one jagged piece, its hollows dark and its points light. flat: the height its foot is cut off at."""
    V, F = _ico(3); g = np.random.default_rng(seed); lump = sum(np.sin(V @ g.normal(size=3) * 3.2 + g.uniform(0, 6)) for _ in range(4)) / 4
    k = 1 + 0.1 * lump + jag * g.uniform(-0.75, 1, len(V)) * (g.uniform(size=len(V)) < 0.62); P = V * k[:, None] * r + c; t = np.clip((k - 0.88) / 0.3, 0, 1) * 0.7 + 0.3 * np.clip(V[:, 2] * 0.5 + 0.5, 0, 1)
    if flat is not None:
        P[:, 2] = np.maximum(P[:, 2], flat)
    return outward((P, F)), ramp(t, [(0, MOSS3), (0.45, MOSS), (1, MOSS2)])


def lit(V, c, r, tones, way=(-0.25, -0.5, 0.83)):
    return ramp((np.clip(((V - c) / r) @ unit(*way), -1, 1) + 1) / 2, [(0.1, tones[2]), (0.5, tones[0]), (0.95, tones[1])])


# ==== the trunk ======================================================================================================================
TRUNK = [(0.232, 0.06), (0.245, 0.13), (0.29, 0.183), (0.36, 0.214), (0.45, 0.226), (0.55, 0.226), (0.64, 0.215), (0.7, 0.19), (0.745, 0.14), (0.762, 0.06)]
COLLAR = [(272, 225), (276, 209), (281, 204), (298, 204), (292, 214), (290, 224)]
HOOK = [(305, 314), (326, 314), (348, 318), (348, 332), (342, 337), (332, 332), (319, 330), (316, 345), (302, 345)]
HIP = [(212, 419), (223, 405), (227, 409), (216, 422)]


def add_trunk(b):
    Z = np.array([z for z, _ in TRUNK]); L = spline([(z, r, 0) for z, r in TRUNK], n=40); a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    V = np.vstack([np.stack([np.cos(a) * r * 1.0, np.sin(a) * r * 0.84, np.full(40, z)], 1) for z, r in L[:, :2]]); F = [[i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j] for i in range(39) for j in range(40)] + [list(range(40))[::-1], [39 * 40 + j for j in range(40)]]
    b.add("trunk", outward((V, F)), WHITE, "body")
    for s, t in ((1, "R"), (-1, "L")):
        b.add("leg" + t, tube([(0.1 * s, 0, 0.32), (0.175 * s, -0.008, 0.245), (0.238 * s, -0.012, 0.15), (0.252 * s, -0.012, 0.1)], [0.098, 0.09, 0.082, 0.08]), WHITE, "leg" + t)
    b.paint(lambda P: 0.75 * smoothstep(0.45, 0.75, P[:, 2]), WHITE2); b.paint(lambda P: 0.7 * smoothstep(0.42, 0.25, P[:, 2]), WHITE3, on=["trunk"])
    b.paint(V_.field(COLLAR, (1, -1), turn=True), INK, on=["trunk"]); b.paint(V_.field(HOOK, (1, -1), turn=True), INK, on=["trunk"])
    def garter(P):                                                                             # a black band slanting round each thigh
        m = np.zeros(len(P))
        for s in (1, -1):
            d = unit(0.55 * s, 0, -0.83); q = P - np.array([0.205 * s, -0.01, 0.2]); m = np.maximum(m, inside(np.abs(q @ d) - 0.0175, 0.0035) * (np.linalg.norm(q, axis=1) < 0.13))
        return m
    b.paint(garter, INK, on=["leg"])


RIDGE = [(0, 0.075, 0.752, 0.052), (0, 0.02, 0.775, 0.068), (0, -0.055, 0.765, 0.079), (0, -0.118, 0.705, 0.078), (0, -0.15, 0.62, 0.066), (0, -0.166, 0.53, 0.051), (0, -0.172, 0.45, 0.037), (0, -0.168, 0.39, 0.027), (0, -0.158, 0.362, 0.018)]
DOTS = [(0.034, 0.835), (-0.034, 0.805), (0.034, 0.755), (-0.036, 0.715), (0.03, 0.665), (-0.02, 0.6), (0.012, 0.53), (-0.004, 0.455)]
GEMS = [(271, 258.5, RED), (269.5, 296, BLUE), (267, 331, GREY)]


def add_front(b, tree):
    L = spline([r[:3] for r in RIDGE], n=44); R = spline([(i, r[3], 0) for i, r in enumerate(RIDGE)], n=44)[:, 1]; V, F = outward(tube(L, R, seg=26, per=1)); j = ((V[:, None] - L[None]) ** 2).sum(2).argmin(1)
    b.add("ridge", (V, F), None, "body", tint=lit(V, L[j], R[j][:, None], (GOLD, GOLD2, GOLD3)), fuse=False, surface="metal")
    gold = BVHTree.FromPolygons(V.tolist(), F)
    for i, (x, z) in enumerate(DOTS):                                                          # cast square to the ridge from ahead and above
        o = np.array([x, -0.02, 0.64]) + (np.array([0, -0.6, 0.62]) if z > 0.74 else np.array([0, -0.8, z - 0.64])); t = np.array([x, -0.03 if z > 0.74 else 0.0, z if z < 0.74 else z - 0.05]); d = unit(*(t - o)); q = gold.ray_cast(Vector(o), Vector(d))
        f = so.Face(gold, np.array(q[0]), np.array(q[1])); b.add(f"dot{i}", cutout(f.at, so.oval(0.0105, 0.0105, n=16), 0.0025, 0.006, 0.02), INK, "body", fuse=False)
    spots = []
    for s in (1, -1):
        at = V_.cast(tree, s)
        for i, (x, y, c) in enumerate(GEMS):
            p, q = at([x], [y], [0.0])[0], at([x], [y], [0.01])[0]; n = unit(*(q - p)); spots.append((p, n, c)); side = unit(*np.cross((0, 0, 1.0), n))
            for t in (1, -1):
                e = at([x + 15 * t], [y - 1.0 * t], [0.0])[0]; b.add(f"dash{s}{i}{t}", ell(e, (0.0165, 0.0165, 0.011), sub=2), INK, "body", fuse=False)
    return spots


def add_shoulders(b):
    for s in (1, -1):
        c, n = np.array([0.262 * s, -0.004, 0.655]), unit(0.93 * s, -0.12, 0.2); up = unit(*((0, 0, 1.0) - n * n[2])); w = np.cross(up, n)
        V, F = _ico(4); q = np.sign(V[:, 0]) * np.abs(V[:, 0]) ** 0.8; P = c + np.outer(q * 0.062, n) + np.outer(V[:, 1] * 0.142, w) + np.outer(V[:, 2] * 0.172, up)
        b.add(f"disc{s}", outward((P, F)), None, "body", tint=ramp((np.clip(V[:, 2] * 0.75 - V[:, 1] * (w[1]) * 0.0 + q * s * 0.0 + 0.1, -1, 1) + 1) / 2, [(0.1, GOLD3), (0.45, GOLD), (0.9, GOLD2)]), fuse=False, surface="metal")
        t, C = moss(np.array([0.137 * s, 0.0, 0.768]), np.array([0.062, 0.07, 0.056]), 5 + s); b.add(f"tuft{s}", t, None, "body", tint=C, fuse=False, surface="leaf")
        t, C = moss(np.array([0.252 * s, -0.012, 0.075]), np.array([0.118, 0.12, 0.112]), 11 + s, flat=0.0); b.add(f"boot{s}", t, None, "leg" + ("R" if s > 0 else "L"), tint=C, fuse=False, surface="leaf")


# ==== the arms ========================================================================================================================
ARM = [(0.262, 0.0, 0.662), (0.318, -0.006, 0.622), (0.365, -0.018, 0.55), (0.392, -0.036, 0.465), (0.404, -0.058, 0.385)]


def add_arms(b):
    for s, t in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1]); P = np.array(ARM) * m; b.add("arm" + t, tube(P, [0.066, 0.069, 0.071, 0.07, 0.07], seg=24), WHITE, "arm" + t)
        L = spline(P, n=80); T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); o = unit(s, 0.0, 0.3)
        def keys(Q, L=L, T=T, s=s, o=o):
            """The bands: how far along the arm, how far round from its outer side; a band's place steps as it goes round."""
            j = np.concatenate([((q[:, None] - L[None]) ** 2).sum(2).argmin(1) for q in np.array_split(Q, max(len(Q) // 3000, 1))]); d = Q - L[j]; u = j / 79 + (d * T[j]).sum(1) / 0.33; x = o - T[j] * (T[j] @ o)[:, None]; x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(T[j], x)
            a = np.degrees(np.arctan2((d * y).sum(1), (d * x).sum(1))) * s; r = 0.33; e = 0.0035; near = np.linalg.norm(d, axis=1) < 0.085
            B = lambda c, w: inside((np.abs(u - c) - w) * r, e); A = lambda lo, hi: inside((np.abs(a - (lo + hi) / 2) - (hi - lo) / 2) * 0.0012, e)
            return near * np.max([B(0.21, 0.052), B(0.43, 0.05) * A(-200, 22), B(0.52, 0.12) * A(-28, 26), B(0.61, 0.05) * A(0, 200), B(0.83, 0.052)], 0)
        b.paint(keys, INK, on=["arm" + t])
        c, d = np.array([0.41 * s, -0.076, 0.318]), unit(0.08 * s, -0.72, -1); R, r = 0.106, 0.049; V, F = torus(c, d, R, r, seg=44, rseg=18); w = V - c; w = w - np.outer(w @ d, d); w = c + w / np.linalg.norm(w, axis=1, keepdims=True) * R
        b.add("ring" + t, (V, F), None, "arm" + t, tint=lit(V, w, r, (GOLD, GOLD2, GOLD3)), fuse=False, surface="metal")
        b.add("palm" + t, lathe(c, d, [(0, -0.035), (0.075, -0.03), (0.088, 0.0), (0.08, 0.021), (0, 0.026)], seg=30), INK, "arm" + t, fuse=False)
        x = unit(*np.cross(d, (0, 1, 0))); y = np.cross(d, x); f0 = unit(*(np.array([0, -1.0, 0]) - d * -d[1]))
        for i, (a, h, k) in enumerate(((52, 0.185, 1), (-52, 0.185, 1), (180, 0.165, 1))):                     # two fingers before, one behind, each hooked inward
            q = math.radians(a); g = f0 * math.cos(q) + np.cross(d, f0) * math.sin(q); Q = [c + g * 0.05 - d * 0.005, c + g * 0.068 + d * 0.045, c + g * 0.072 + d * 0.088 - UP * 0.008, c + g * 0.066 + d * (h - 0.075) - UP * 0.032, c + g * 0.052 + d * (h - 0.05) - UP * 0.072]
            V, F = outward(tube(Q, [0.0255, 0.0275, 0.0275, 0.026, 0.0215], seg=14, per=5)); L2 = spline(Q, n=30); j = ((V[:, None] - L2[None]) ** 2).sum(2).argmin(1); b.add(f"finger{t}{i}", (V, F), None, "arm" + t, tint=lit(V, L2[j], 0.027, (WHITE, WHITE2, WHITE3)), fuse=False, surface="shell")


def regigigas(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_trunk(b); tree = b.skin(0.0072, 5); spots = add_front(b, tree); add_shoulders(b); add_arms(b)
    b.build(voxel=0.0072, smooth=5, band=0.004, wband=0.03)
    def gems(state):
        dim = state in ("Shut", "Squeeze", "Smile")
        for i, (p, n, c) in enumerate(spots):
            x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); V, F = _ico(3); P = p + n * 0.004 + np.outer(V[:, 0], x) * 0.0345 + np.outer(V[:, 1], y) * 0.0345 + np.outer(V[:, 2], n) * 0.026; t = V @ unit(-0.2, 0.75, 0.6)
            C = np.tile(srgb(c[2]), (len(V), 1)) * (1 + 0.25 * t[:, None]) if dim else ramp((t + 1) / 2, [(0.1, c[2]), (0.45, c[0]), (0.95, c[1])]); b.add(f"gem{i}", outward((P, F)), None, "body", tint=C, fuse=False, surface="shell")
            q = lambda u, v, w: p + x * u + y * v + n * w
            if dim:                                                                                    # a dark line over the dimmed stone
                s = {"Shut": [(-0.026, 0.002), (0, -0.009), (0.026, 0.002)], "Smile": [(-0.026, -0.006), (0, 0.006), (0.026, -0.006)], "Squeeze": [(-0.026, 0.008), (0.0, -0.001), (0.026, 0.008)]}[state]
                b.add(f"line{i}", outward(tube([q(u, v, 0.004 + 0.027 * math.sqrt(max(1 - (u * u + v * v) / 0.0345 ** 2, 0.05))) for u, v in s], [0.003, 0.0052, 0.003], seg=8, per=5)), INK, "body", fuse=False)
            else:
                b.add(f"glint{i}", ell(q(-0.005, 0.006, 0.0225), (0.0125, 0.0125, 0.0125), sub=2), "#F4F6F6", "body", fuse=False)
                if state == "Fierce":
                    sg = 1 if p[0] > 0 else -1; b.add(f"brow{i}", outward(tube([q(-0.032 * sg, 0.006, 0.017), q(0, 0.021, 0.024), q(0.032 * sg, 0.034, 0.008)], [0.004, 0.0072, 0.004], seg=8, per=5)), INK, "body", fuse=False)
    states(b, gems)
    k.export(out)


if __name__ == "__main__":
    regigigas(*args())
