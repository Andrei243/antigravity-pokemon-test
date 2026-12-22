# Sabrefin (No. 2119 of our own, grown from Seaking; the male) sculpted from nothing on the skeleton and clips of the
# game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sabrefin.py -- <the export's Sabrefin.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/kanto/2119-Sabrefin.jpg): Seaking drawn out long and lithe, a koi of
# pearl-white patched in orange and spotted in dark blue. The stub of a horn is a straight lance of ivory over half as
# long as its body, wound round with one groove; the fins are veils that stream back in long torn points, peach at
# the root and paling through lilac to the blue of ice. It swims in one gentle bend, its tail borne to its left hand.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, sheet, srgb, inside, smoothstep, unit, axes, polygon, spline, outward, sibling, args

ki = sibling("kirinine")
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes

PEARL, LILAC, LILAC2, ORANGE, ORANGE2, NAVY = "#F6ECEC", "#E3BFDD", "#C7A5D8", "#F07A3E", "#FA9A5C", "#25466E"
VEIL = ("#F6A985", "#F5B9A2", "#EAC3CF", "#BFE2F4")
RIB, HORN, HORN2, LINE, MOUTH, INK = "#D98974", "#F1ECEC", "#B5A5B8", "#A2809E", "#6E3F4C", "#1B1A26"

# the line of its body from the snout to the root of the tail, with half its width and half its depth at each
SPINE = [(-0.088, -0.318, 0.548), (-0.083, -0.3, 0.548), (-0.072, -0.262, 0.549), (-0.054, -0.2, 0.548), (-0.024, -0.09, 0.534), (0.016, 0.05, 0.503), (0.066, 0.19, 0.453), (0.122, 0.31, 0.402), (0.17, 0.395, 0.37), (0.183, 0.418, 0.363)]
WIDE = [0.006, 0.034, 0.057, 0.079, 0.094, 0.087, 0.066, 0.043, 0.026, 0.006]
DEEP = [0.008, 0.042, 0.072, 0.1, 0.122, 0.113, 0.086, 0.057, 0.039, 0.01]
N = 90
_t = np.linspace(0, 1, 10)
LINE_P = spline(SPINE, n=N)
_cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(SPINE), axis=0), axis=1))]); _s = np.linspace(0, _cum[-1], N)
_soft = lambda r: np.interp(_s, *(lambda q: (np.linspace(0, _cum[-1], len(q)), q))(np.interp(np.linspace(0, _cum[-1], 200), _cum, r)))
W, Dp = _soft(WIDE), _soft(DEEP)
for _i in range(12):                                                                   # the corners of the two tables eased
    for _a in (W, Dp):
        _a[1:-1] = (_a[:-2] + 2 * _a[1:-1] + _a[2:]) / 4
T = np.gradient(LINE_P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
SIDE = np.cross(T, (0, 0, 1.0)); SIDE /= np.linalg.norm(SIDE, axis=1, keepdims=True)
SIDE *= np.sign(SIDE[:, :1])                                                           # toward +X
UP = np.cross(SIDE, T); UP *= np.sign(UP[:, 2:])


def skin(s, a, lift=0.0):
    """A place on the body: s from the snout (0) to the tail (1), a degrees from the back down toward +X."""
    i = np.clip(s, 0, 1) * (N - 1); at = lambda A: np.array([np.interp(i, np.arange(N), A[:, j]) for j in range(3)])
    w, d = np.interp(i, np.arange(N), W), np.interp(i, np.arange(N), Dp); q = math.radians(a)
    c, x, u = at(LINE_P), unit(*at(SIDE)), unit(*at(UP))
    n = unit(*(x * math.sin(q) / w + u * math.cos(q) / d))
    return c + x * w * math.sin(q) + u * d * math.cos(q) + n * lift, n


def local(P):
    """Each point's s along the body and its angle from the back (degrees, + toward +X)."""
    i = np.argmin(((P[:, None] - LINE_P[None]) ** 2).sum(2), axis=1); q = P - LINE_P[i]
    return (i + np.clip((q * T[i]).sum(1) / 0.0098, -0.7, 0.7)) / (N - 1), np.degrees(np.arctan2((q * SIDE[i]).sum(1) / W[i], (q * UP[i]).sum(1) / Dp[i]))


def patch(blobs, seed):
    """A koi's patch: rounds run together, (s, angle, half its length, half its width in degrees), its edge wandering."""
    rs = np.random.RandomState(seed); f = rs.uniform(0, 6.28, 4)
    def m(P):
        s, a = local(P); best = np.full(len(P), 9.0)
        for s0, a0, l, w in blobs:
            x, y = (s - s0) / l, (a - a0) / w; th = np.arctan2(y, x)
            best = np.minimum(best, (np.hypot(x, y) - 1 - 0.09 * np.sin(3 * th + f[0]) - 0.07 * np.sin(5 * th + f[1]) - 0.04 * np.sin(8 * th + f[2])) * min(l, w / 260))
        return inside(best, 0.0042)
    return m


def add_body(k):
    V, F = [], []
    ang = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    for i in range(N):
        V += [LINE_P[i] + SIDE[i] * W[i] * math.sin(q) + UP[i] * Dp[i] * math.cos(q) for q in ang]
    for i in range(N - 1):
        F += [[i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j] for j in range(32)]
    F += [list(range(32))[::-1], [(N - 1) * 32 + j for j in range(32)]]
    V, F = outward((np.array(V), F)); cut = {"head": (0.0, 0.3), "body": (0.26, 0.74), "tail": (0.7, 1.0)}
    # one skin, handed to three bones in lengths that overlap
    for bone, (a, b) in cut.items():
        i0, i1 = int(a * (N - 1)), int(b * (N - 1))
        v = V[i0 * 32:(i1 + 1) * 32]; f = [[g - i0 * 32 for g in q] for q in F[:(N - 1) * 32] if min(q) >= i0 * 32 and max(q) < (i1 + 1) * 32]
        m = i1 - i0
        f += [list(range(32))[::-1], [m * 32 + j for j in range(32)]]
        k.add("skin" + bone, outward((v, f)), PEARL, bone)
    # the pearl's lilac under it, then the koi's colours
    k.paint(lambda P: 0.95 * smoothstep(112, 150, np.abs(local(P)[1])), LILAC)
    k.paint(lambda P: 0.55 * smoothstep(150, 176, np.abs(local(P)[1])) * smoothstep(0.1, 0.3, local(P)[0]), LILAC2)
    # the mask over the crown: down behind each eye, a white muzzle and cheek left under it
    k.paint(patch([(0.15, 0, 0.085, 70), (0.2, 62, 0.055, 38), (0.2, -62, 0.055, 38), (0.236, 96, 0.03, 30), (0.236, -96, 0.03, 30)], 1), ORANGE)
    k.paint(patch([(0.44, 18, 0.1, 78), (0.36, 48, 0.055, 44), (0.5, 72, 0.05, 40), (0.42, -72, 0.07, 42)], 2), ORANGE)
    k.paint(patch([(0.67, -14, 0.075, 88), (0.71, 62, 0.055, 50), (0.62, -78, 0.05, 36)], 3), ORANGE)
    k.paint(patch([(0.875, 40, 0.045, 70)], 4), ORANGE)
    for i, b in enumerate(([(0.425, 18, 0.05, 34), (0.46, 40, 0.032, 24), (0.41, -16, 0.03, 22)], [(0.52, 62, 0.02, 14)], [(0.375, 66, 0.017, 13)], [(0.655, 28, 0.042, 42), (0.69, 52, 0.028, 26)], [(0.655, -52, 0.032, 30)], [(0.6, 70, 0.016, 15)], [(0.29, 24, 0.0165, 13)], [(0.31, 42, 0.013, 10)],
                           [(0.29, -36, 0.016, 13)], [(0.44, -66, 0.026, 20)], [(0.79, 62, 0.027, 32)], [(0.8, -44, 0.024, 30)], [(0.91, 62, 0.02, 34)], [(0.36, -58, 0.015, 12)], [(0.735, 86, 0.013, 16)])):
        k.paint(patch(b, 20 + i), NAVY)


def trace(k, tree, name, L, r, colour, bone):
    """A drawn line lying on the skin."""
    q = []
    for p in L:
        a, n, _, _ = tree.find_nearest(Vector(p)); q.append(np.array(a) + np.array(n) * r * 0.3)
    k.add(name, outward(tube(q, [r * 0.35] + [r] * (len(q) - 2) + [r * 0.35], seg=7, per=2)), colour, bone, fuse=False, surface="skin")


def add_head(k):
    f = unit(*(np.array(SPINE[1]) - np.array(SPINE[3]))); x = SIDE[8]; u = UP[8]; M = np.array(SPINE[1]) + np.array([0, 0, -0.008])
    # the lips: a small pout, the upper over the lower, dark between
    for nm, h, o, r in (("up", 0.012, 0.0, 0.0145), ("low", -0.016, -0.007, 0.0135)):
        k.add("lip" + nm, tube([M + x * a * 0.036 + u * (h - (0.012 if h > 0 else -0.004) * a * a) + f * (0.028 + o - 0.038 * a * a) - u * 0.007 * a * a for a in (-1, -0.6, 0, 0.6, 1)], [r * 0.6, r * 0.95, r, r * 0.95, r * 0.6], seg=14, per=5), PEARL if h > 0 else LILAC, "head", surface="skin")
    k.add("gape", outward(tube([M + x * a * 0.0375 + u * (-0.003 - 0.013 * a * a) + f * (0.0345 - 0.037 * a * a) for a in (-1, -0.6, 0, 0.6, 1)], [0.004, 0.0072, 0.0075, 0.0072, 0.004], seg=10, per=4)), MOUTH, "head", fuse=False, surface="skin")
    # the lance: ivory, one groove wound up it
    b = skin(0.085, 0)[0] - u * 0.016; d = unit(-0.1, -0.68, 0.72); L = 0.47
    k.add("lance", outward(tube([b, b + d * L * 0.5, b + d * L], [0.036, 0.0215, 0.0025], seg=22, per=8)), HORN, "head", fuse=False, surface="shell")
    k.add("lancefoot", ell(b + d * 0.014, (0.043, 0.043, 0.036)), ORANGE, "head")
    a, c = axes(d); h = []
    for t in np.linspace(0.08, 0.9, 80):
        q = 2 * math.pi * 6.2 * t ** 0.86; r = np.interp(t, [0, 0.5, 1], [0.036, 0.0215, 0.0025])
        h.append((b + d * L * t + (a * math.cos(q) + c * math.sin(q)) * r * 0.985, max(r * 0.15, 0.0016)))
    k.add("groove", outward(tube([p for p, _ in h], [r for _, r in h], seg=6, per=2)), HORN2, "head", fuse=False, surface="shell")


def veil(k, name, bone, rays, cut=0.3, ripple=0.007, mirror=False, thick=0.0085, reach=1.0):
    """A fin like a veil: rays (each a line from its root to the tip of a streamer) with the web hung between them, torn
    back from tip to tip, in four tones from peach to ice, a rib down every ray and one between."""
    R = [spline(r, n=24) for r in rays]; m = len(R)
    def at(u, v):
        x = np.clip(v, 0, 1) * (m - 1); i = np.minimum(x.astype(int), m - 2); g = x - i
        e = g * g * (3 - 2 * g)
        l = 1 - cut * np.sin(np.pi * g) ** 1.05 * (1 + 0.15 * np.sin(np.pi * 5 * g) * np.sin(np.pi * g))
        q = np.clip(u * l * reach, 0, 1) * 23
        out_ = np.zeros(u.shape + (3,))
        for j in range(m - 1):
            s = i == j
            if s.any():
                a = np.stack([np.interp(q[s], np.arange(24), R[j][:, c]) for c in range(3)], -1)
                b = np.stack([np.interp(q[s], np.arange(24), R[j + 1][:, c]) for c in range(3)], -1)
                out_[s] = a + (b - a) * e[s][:, None]
                nr = np.cross(R[j][12] - R[j][0], R[j + 1][12] - R[j][0]); nr = nr / (np.linalg.norm(nr) + 1e-9)
                out_[s] += nr * (ripple * np.sin(np.pi * 4 * g[s]) * np.clip(u[s] * 2.5, 0, 1))[:, None]
        return out_
    nv = 12 * (m - 1) + 1
    U = np.linspace(0.0, 0.985, 10)
    for c in range(9):
        q = np.interp((c + 0.5) / 9, [0.12, 0.45, 0.68, 0.93], [0, 1, 2, 3]); a = min(int(q), 2)
        tone = srgb(VEIL[a]) * (1 - (q - a)) + srgb(VEIL[a + 1]) * (q - a)
        V, F = outward(sheet(lambda u, v, c=c: at(U[c] + (U[c + 1] - U[c]) * u, 0.002 + 0.996 * v), 4, nv, thick * (1 - 0.045 * c)))
        V, ends = list(V), 2 * (nv - 1)                                                # points of their own for the bands' ends, so the light runs on from one to the next
        for i in range(len(F) - ends, len(F)):
            V += [V[g] for g in F[i]]; F[i] = list(range(len(V) - 4, len(V)))
        k.add(f"{name}web{c}", (np.array(V), F), tone, bone, fuse=False, mirror=mirror, surface="skin")
    for j in range(2 * m - 1):
        v = j / (2 * m - 2); far = 0.9 if j % 2 == 0 else 0.86
        L = at(np.linspace(0.0, far, 11), np.full(11, min(max(v, 0.012), 0.988)))
        r = 0.0068 if j % 2 == 0 else 0.0056
        k.add(f"{name}rib{j}", outward(tube(L[:7], [r, r, r * 0.95, r * 0.9, r * 0.85, r * 0.8, r * 0.75], seg=6, per=2)), RIB, bone, fuse=False, mirror=mirror, surface="skin")
        k.add(f"{name}ribend{j}", outward(tube(L[6:], [r * 0.75, r * 0.7, r * 0.62, r * 0.52, r * 0.4], seg=6, per=2)), "#C79CB4", bone, fuse=False, mirror=mirror, surface="skin")


def add_fins(k):
    top = lambda s, o=0.02: skin(s, 0)[0] - np.array([0, 0, o])
    veil(k, "dorsal", "dorsal", [[top(0.33), (0.0, 0.0, 0.735), (0.045, 0.09, 0.82), (0.105, 0.2, 0.862), (0.165, 0.305, 0.862), (0.21, 0.375, 0.9), (0.225, 0.42, 0.885)],
                                 [top(0.43), (0.045, 0.12, 0.7), (0.105, 0.225, 0.76), (0.17, 0.33, 0.77), (0.22, 0.42, 0.72), (0.235, 0.475, 0.65)],
                                 [top(0.55), (0.07, 0.19, 0.615), (0.14, 0.3, 0.66), (0.205, 0.4, 0.645), (0.245, 0.465, 0.57), (0.26, 0.485, 0.49)],
                                 [top(0.66), (0.095, 0.235, 0.545), (0.15, 0.32, 0.565), (0.2, 0.395, 0.535), (0.225, 0.44, 0.475)]], cut=0.3)
    e = np.array(SPINE[8])
    pull = lambda rays: [r[:1] + [e + (np.array(p) - e) * (0.73, 0.76, 1.08) for p in r[1:]] for r in rays]
    veil(k, "tailup", "tailFin", pull([[e + (-0.01, -0.02, 0.022), (0.235, 0.41, 0.42), (0.3, 0.425, 0.485), (0.37, 0.44, 0.52), (0.42, 0.445, 0.575)],
                                  [e + (-0.01, -0.02, 0.008), (0.245, 0.425, 0.385), (0.32, 0.45, 0.405), (0.385, 0.465, 0.395), (0.435, 0.47, 0.43)],
                                  [e + (-0.01, -0.02, -0.004), (0.24, 0.435, 0.35), (0.3, 0.46, 0.33), (0.35, 0.475, 0.295)]]), cut=0.24)
    veil(k, "taillow", "tailFin", pull([[e + (-0.01, -0.02, 0.004), (0.24, 0.42, 0.335), (0.305, 0.44, 0.285), (0.355, 0.455, 0.235), (0.41, 0.46, 0.24)],
                                   [e + (-0.01, -0.02, -0.01), (0.22, 0.42, 0.305), (0.27, 0.435, 0.225), (0.32, 0.445, 0.16), (0.385, 0.45, 0.125)],
                                   [e + (-0.012, -0.02, -0.024), (0.195, 0.41, 0.28), (0.215, 0.42, 0.195), (0.25, 0.43, 0.14), (0.3, 0.435, 0.128)]]), cut=0.24)
    # breast fins held out and back, long belly fins under them, and one behind
    veil(k, "breast", "fin{s}", [[(0.06, -0.115, 0.478), (0.13, -0.085, 0.482), (0.195, -0.03, 0.462), (0.245, 0.04, 0.405), (0.262, 0.09, 0.345)],
                                 [(0.06, -0.1, 0.458), (0.12, -0.065, 0.443), (0.175, -0.01, 0.4), (0.212, 0.05, 0.34), (0.222, 0.1, 0.275)],
                                 [(0.055, -0.088, 0.44), (0.1, -0.05, 0.412), (0.142, 0.0, 0.362), (0.165, 0.045, 0.31)]], cut=0.2, mirror=True)
    veil(k, "belly", "body", [[(0.03, -0.045, 0.435), (0.05, -0.06, 0.35), (0.078, -0.05, 0.255), (0.105, -0.015, 0.17), (0.12, 0.035, 0.112)],
                              [(0.03, -0.01, 0.43), (0.05, 0.005, 0.34), (0.08, 0.035, 0.26), (0.1, 0.075, 0.19)],
                              [(0.03, 0.03, 0.42), (0.048, 0.055, 0.35), (0.068, 0.09, 0.29), (0.08, 0.13, 0.25)]], cut=0.2, mirror=True)
    veil(k, "vent", "tail", [[skin(0.68, 180)[0] + (0, 0, 0.015), (0.085, 0.235, 0.305), (0.12, 0.29, 0.225), (0.15, 0.34, 0.15), (0.14, 0.37, 0.12)],
                             [skin(0.8, 180)[0] + (0, 0, 0.012), (0.125, 0.31, 0.3), (0.155, 0.36, 0.245), (0.175, 0.4, 0.19)]], cut=0.2)


# ---- the eyes: round and grave, grey-blue in a dark lash -----------------------------------------------------------------
ALMOND = [(1.0, 0.1), (0.72, 0.68), (0.2, 0.95), (-0.35, 0.86), (-0.8, 0.42), (-1.0, -0.12), (-0.62, -0.72), (-0.05, -0.94), (0.55, -0.72)]


ALMOND = [tuple(p[:2]) for p in spline([(*p, 0) for p in ALMOND], per=5, closed=True)]


def eye(u, v):
    c = np.tile(srgb("#F2F0F6"), (len(u), 1)); r = np.hypot(u, v)
    c[r < 0.8] = srgb("#6F82A8")
    c[r < 0.68] = srgb("#A3B4D2")
    c[r < 0.5] = srgb(INK)
    c[np.hypot((u - 0.22) / 0.25, (v - 0.28) / 0.25) < 1] = (1, 1, 1)
    return c


def sabrefin(src, out):
    k = Kit(src, coat="scales")
    add_body(k)
    add_head(k)
    tree = ki.surface_of(k, 0.0056, 4)
    for s in (1, -1):
        trace(k, tree, f"gill{s}", spline([skin(a, b * s, 0.004)[0] for a, b in ((0.255, 48), (0.285, 78), (0.285, 108), (0.255, 136), (0.2, 158))], n=16), 0.0044, LINE, "head")
        trace(k, tree, f"cheek{s}", spline([skin(a, b * s, 0.004)[0] for a, b in ((0.215, 88), (0.215, 112), (0.185, 134), (0.14, 148))], n=12), 0.0034, LINE, "head")
    add_fins(k)
    k.build(voxel=0.0056, smooth=4, band=0.006, wband=0.05)
    E = []
    for s in (1, -1):
        p, n = skin(0.148, 74 * s, 0.0)
        n = unit(*(n + np.array([0.05 * s, -0.42, 0.0]))) if s < 0 else unit(*(n + np.array([0, -0.18, 0])))
        E.append((steady(k, p, n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.0345, 0.0335), ALMOND, eye, ORANGE, INK, rimwide=1.2, shut=1.0, line=0.17))
    k.export(out)


if __name__ == "__main__":
    sabrefin(*args())
