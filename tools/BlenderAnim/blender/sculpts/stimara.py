# Stimara (Carpathia No. 10181, Dragon / Water) sculpted from nothing on the skeleton and clips of the game's own export
# of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stimara.py -- <the export's Stimara.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10181-Stimara.jpg) and its brief (CP-dex-4, "181"): the serpent of
# a mountain lake: one long line that comes down from a lean head in profile through the great S of the neck to a deep
# breast, dips, rises over a hump and runs out into a tail that swings low, turns and climbs again to a fin like a leaf of
# water weed; silver plates down its throat and breast and under it; a mane of flowing fins behind the head and down the
# neck, a crest of them over the hump and along the tail; swept horns with a bud before each, webbed ears, a white jaw;
# four short sprawled legs with webbed, clawed feet. The mist drawn round it is an effect and is left out.
#
# The picture is laid on the plane the game's front camera sees (at, mirrored, since it faces right): its body lies some
# 24 degrees across the skeleton's line, so that both cameras have it in profile; the joints stay within a tenth.
# stimalaur.py calls lake_dragon(src, out, great=True): the same line grown great. stimalaurtale.py reads HEAD, hg and
# at and hands in its own fins' colours (pal). serpel.py, serpoaica.py and proteu.py take Cord and veil from here.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, polygon, outward, sibling, args

m = sibling("murgila")
ramp, mix, loft, tint, build, tress = m.ramp, m.mix, m.loft, m.tint, m.build, m.tress
surface_of = sibling("kirinine").surface_of
steady = sibling("tripluma").steady
lay_eyes = sibling("pincerex").lay_eyes
Frame = sibling("solzmeu").Frame

PLAIN = dict(blue="#2F687C", deep="#1F4656", lite="#3F7F92", belly="#D2DDE4", belly2="#A9B8C3", seam="#6C7F8D", jaw="#D6E1E7",
             fin="#7CC3C6", finlit="#A6DEDC", findark="#3F8C95", vein="#2F747F", horn="#7E98A5", hornlit="#A9BEC8", ear="#8DB4BE",
             claw="#D3DEE4", scale="#86A3AF")
GREAT = dict(blue="#2C6E80", deep="#1C4857", lite="#3C8899", belly="#C0DDE2", belly2="#92B6BF", seam="#5E8792", jaw="#C8E2E7",
             fin="#7ED6CC", finlit="#B4F0E4", findark="#3F9C9C", vein="#2E7F86", horn="#B4E6F1", hornlit="#DDF7FB", ear="#8FBEC8",
             claw="#D0EAF0", scale="#1F4F5E")
INK = "#12222C"
UPZ = np.array([0, 0, 1.0])
CAM = np.array((0.52, -0.85, 0))
SEEN = lambda r, z, e: np.array((0.853 * r + 0.52 * e, 0.522 * r - 0.85 * e, z))      # a place as the front camera has it: to its right, up, toward it


# ==== what the whole lot shares ==============================================================================================
class Cord:
    """
    A long round body along a curve that carries its back with it. pts, radii: its points; up: {point number: the way its
    back looks there}; stops: [(point number, bone)...]: it hangs whole on a bone at its stop and passes smoothly from one
    to the next between them.
    """

    def __init__(self, pts, radii, up, stops, n=241):
        self.C = spline(pts, n=n); self.n = n
        D = spline(pts, per=12); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]); self.L = float(s[-1])
        self.k = np.interp(np.linspace(0, s[-1], n), s, np.linspace(0, len(pts) - 1, len(D)))      # the point number at each station
        r = spline([(q, 0, 0) for q in radii], per=12)[:, 0]
        self.R = np.interp(self.k, np.linspace(0, len(pts) - 1, len(r)), r)
        self.T = np.gradient(self.C, axis=0); self.T /= np.linalg.norm(self.T, axis=1, keepdims=True)
        w = np.stack([np.interp(self.k, list(up), [v[c] for v in up.values()]) for c in range(3)], -1)
        u = w - self.T * (w * self.T).sum(1)[:, None]; self.U = u / np.linalg.norm(u, axis=1, keepdims=True)
        self.S = np.cross(self.T, self.U)
        self.stops = stops

    def i(self, k):
        return int(np.abs(self.k - k).argmin())

    def at(self, k):
        """The line's place, its way, its back's way, its side's and its radius at point number k."""
        f = np.interp(k, self.k, np.arange(self.n)); i = min(int(f), self.n - 2); g = f - i
        mixd = lambda A: A[i] * (1 - g) + A[i + 1] * g
        return mixd(self.C), unit(*mixd(self.T)), unit(*mixd(self.U)), unit(*mixd(self.S)), float(mixd(self.R))

    def on(self, k, a, lift=0.0):
        """The skin at k, a degrees round from the middle of its back toward its side; and the way out there."""
        c, t, u, s, r = self.at(k); d = u * math.cos(math.radians(a)) + s * math.sin(math.radians(a))
        return c + d * (r + lift), d

    def tube(self, a, b, seg=20, step=5):
        i = np.unique(np.append(np.arange(self.i(a), self.i(b), step), self.i(b)))
        return tube(self.C[i], self.R[i], seg=seg, per=2)

    def near(self, P):
        """For points: the nearest station, how far round from the back's middle (degrees, signed), how far out in radii."""
        j = np.concatenate([(((q[:, None] - self.C[None]) ** 2).sum(2) - self.R[None] ** 2).argmin(1) for q in np.array_split(P, max(len(P) // 4000, 1))])
        q = P - self.C[j]; u, s = (q * self.U[j]).sum(1), (q * self.S[j]).sum(1)
        return j, np.degrees(np.arctan2(s, u)), np.hypot(u, s) / self.R[j]

    def share(self, k):
        """The bones a point hangs on by its point number: {bone: weights}."""
        k = np.asarray(k, float); out_ = {}
        K = [q[0] for q in self.stops]
        i = np.clip(np.searchsorted(K, k, side="right") - 1, 0, len(K) - 1); j = np.minimum(i + 1, len(K) - 1)
        g = np.where(j > i, (k - np.take(K, i)) / np.maximum(np.take(K, j) - np.take(K, i), 1e-9), 0); g = np.clip(g, 0, 1); g = g * g * (3 - 2 * g)
        for q, (_, bone) in enumerate(self.stops):
            out_[bone] = out_.get(bone, 0) + np.where(i == q, 1 - g, 0) + np.where((j == q) & (j > i), g, 0)
        return out_

    def weigh(self, own):
        """For Kit.weigh: what a point has on the bones of own (the line's) is shared out by where along the line it is."""
        def f(P, W, bi):
            col = [bi[b] for b in own]; w = W[:, col].sum(1); W = W.copy(); W[:, col] = 0
            for b, q in self.share(self.k[self.near(P)[0]]).items():
                W[:, bi[b]] += w * q
            return W
        return f

    def plates(self, k, tree, name, a, c, count, tones, half=62, reach=1.25, lift=0.0085, bow=0.34, surface="shell"):
        """The belly's plates from a to c, each lapping over the next with a pale lip, laid on the skin itself (tree); half:
        how far round they reach, in degrees, one number or by the point number."""
        W = np.linspace(-1, 1, 9); q = np.cos(W * math.pi / 2)                                       # 1 down the middle, 0 at its sides
        edge = np.linspace(self.i(a), self.i(c), count + 1); step = edge[1] - edge[0]
        for n in range(count):
            t0, t1 = edge[n], edge[n + 1] + step * 0.12; rows, K = [], []
            A = np.radians(W * (half(self.k[int(t0)]) if callable(half) else half))
            for f, l in ((-0.02, -0.8), (0.12, 0.18), (0.55, 0.6), (0.9, 1.0), (1.0, 0.6), (0.97, -0.8)):
                row = []
                for w, e in zip(A, q):
                    g = np.clip(t0 + (t1 - t0) * f + step * bow * (e - 0.5), 0, self.n - 1); i = int(g); h = min(i + 1, self.n - 1); g -= i
                    p, uu, ss, r = (X[i] * (1 - g) + X[h] * g for X in (self.C, self.U, self.S, self.R))
                    d = unit(*(-uu * math.cos(w) + ss * math.sin(w)))
                    hit = tree.ray_cast(Vector(p), Vector(d))[0] if tree else None
                    far = min((np.array(hit) - p) @ d, r * reach) if hit is not None else r
                    e = min(e * 2.4, 1); row.append(p + d * (far + lift * l * e - lift * 0.7 * (1 - e)))
                    K.append(self.k[i])
                rows.append(row)
            R, N = len(rows), len(A); V = np.array(rows).reshape(-1, 3)
            F = [[u * N + v, u * N + v + 1, (u + 1) % R * N + v + 1, (u + 1) % R * N + v] for u in range(R) for v in range(N - 1)]
            F += [[u * N for u in g] for g in ((0, 1, 4, 5), (1, 2, 3, 4))] + [[u * N + N - 1 for u in g] for g in ((5, 4, 1, 0), (4, 3, 2, 1))]
            col = ramp(np.repeat([0.0, 0.0, 0.25, 0.72, 1.0, 1.0], N), tones); w = self.share(np.array(K))
            tint(k, f"{name}{n}", outward((V, F)), col, self.stops[0][1], share=lambda V, w=w: w, surface=surface)


def veil(rays, tones, cut=0.4, valley=0.2, thick=0.02, nq=11, fold=0.25):
    """
    A fin of living skin: rays, each a curve from its root to its tip, and the skin hung between them, bitten back from tip
    to tip (cut: how deep, one or one a gap), thick along each ray and thin between and at its hem, in soft folds. valley:
    where between two rays the bite is deepest: near the ray before, each tip is a flame's tongue, round on its one side
    and hollow on the other; None: an even bow, as in a bat's wing. tones: (root, middle, hem, vein). Returns the shape, its
    colours, and each point's place along the row of rays.
    """
    R = np.stack([spline(r, n=25) for r in rays]); M = len(R)
    g0 = np.array([0, 0.07, 0.22, 0.42, 0.62, 0.8, 0.93]) if valley is None else np.array([0, 0.25 * valley, 0.6 * valley, valley, 1.5 * valley, 0.45, 0.62, 0.8, 0.93])
    x = np.concatenate([j + g0 for j in range(M - 1)] + [[M - 1.0]]); i = np.minimum(x.astype(int), M - 2); g = x - i
    c = np.atleast_1d(np.array(cut, float)); cuts = np.interp(np.arange(M - 1), np.linspace(0, max(M - 2, 1), len(c)), c) if len(c) > 1 else np.full(M - 1, c[0])
    L = 1 - cuts[i] * (np.sin(np.pi * g) ** 0.85 if valley is None else np.where(g < valley, np.sin(np.pi / 2 * np.clip(g / valley, 0, 1)) ** 0.75, (1 - np.clip((g - valley) / (1 - valley), 0, 1) ** 1.25) ** 1.35))
    q = np.linspace(0, 1, nq); Q = L[:, None] * q[None] * 24
    run = lambda d: np.stack([np.stack([np.interp(Q[u], np.arange(25), R[i[u] + d][:, w]) for w in range(3)], -1) for u in range(len(x))])
    a, b = run(0), run(1)
    slim = 1 - (0.0 if valley is None else 0.8) * smoothstep(0.42, 1.0, Q / 24)[..., None]      # a tongue's skin draws in to its own ray
    g_ = g[:, None, None]; P = np.where(g_ > 0.44, b + (a - b) * (1 - g_) * slim, a + (b - a) * g_ * slim)
    D = np.gradient(R, axis=1); way = lambda d: np.stack([np.stack([np.interp(Q[u], np.arange(25), D[i[u] + d][:, w]) for w in range(3)], -1) for u in range(len(x))])
    N = np.cross(b - a, way(0) + (way(1) - way(0)) * g[:, None, None]); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    for u in np.nonzero(g == 0)[0]:                                                       # a ray's own is between those of its two sides
        if 0 < u < len(x) - 1: N[u] = N[u] + N[u - 1]
    N[-1] = N[-2]; N[:, 0] = N[:, 1]; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    ridge = np.clip(1 - np.minimum(g, 1 - g) / 0.22, 0, 1) ** 1.5
    P = P + N * (fold * thick * 2.2 * np.sin(2 * np.pi * g)[:, None] * (np.sin(np.pi * q) * smoothstep(0.1, 0.6, q))[None])[..., None]
    du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); W = np.cross(du, dv); ln = np.linalg.norm(W, axis=2)      # its true face, wherever it folds over
    for v in range(1, nq): W[:, v] = np.where((ln[:, v] < 0.04 * ln.max())[:, None], W[:, v - 1], W[:, v] / np.maximum(ln[:, v], 1e-12)[:, None])
    W[:, 0] = W[:, 1]; N = W / np.maximum(np.linalg.norm(W, axis=2, keepdims=True), 1e-12)
    h = thick * 0.5 * (0.32 + 0.68 * ridge[:, None]) * (1 - 0.88 * q[None] ** 1.3) + 0.0004
    turn = np.ones_like(h)                                                                  # where the skin turns sharply it is thin, or its sides would cross
    for ax in (0, 1):
        j = np.diff(P, axis=ax); k_ = np.diff(N, axis=ax); lim = np.linalg.norm(j, axis=2) / np.maximum(np.linalg.norm(k_, axis=2), 1e-9) * 0.7
        for sl in ((slice(None, -1), slice(1, None)) if ax == 0 else ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))): turn[sl] = np.minimum(turn[sl], lim)
    h = np.maximum(np.minimum(h, turn), 0.0013)
    lo, hi = P - N * h[..., None], P + N * h[..., None]
    c, w = len(x), nq; V = np.vstack([lo.reshape(-1, 3), hi.reshape(-1, 3)]); o = c * w
    at = lambda u, v: u * w + v
    F = []
    for u in range(c - 1):
        for v in range(w - 1):
            s = [at(u, v), at(u + 1, v), at(u + 1, v + 1), at(u, v + 1)]; F += [s, [o + z for z in s[::-1]]]
        F += [[at(u, 0), o + at(u, 0), o + at(u + 1, 0), at(u + 1, 0)], [at(u, w - 1), at(u + 1, w - 1), o + at(u + 1, w - 1), o + at(u, w - 1)]]
    for v in range(w - 1):
        F += [[at(0, v), at(0, v + 1), o + at(0, v + 1), o + at(0, v)], [at(c - 1, v), o + at(c - 1, v), o + at(c - 1, v + 1), at(c - 1, v + 1)]]
    C = ramp((L[:, None] * q[None]).ravel(), [(0, tones[0]), (0.45, tones[1]), (0.95, tones[2])])
    vein = (np.exp(-(np.minimum(g, 1 - g) / 0.075) ** 2)[:, None] * (0.75 - 0.6 * q[None])).ravel()
    lit = (np.exp(-((g - 0.8) / 0.12) ** 2)[:, None] * np.sin(np.pi * q)[None] * 0.7).ravel()
    fine = (np.exp(-((g - 0.45) / 0.05) ** 2)[:, None] * (0.45 * np.sin(np.pi * np.clip(q * 1.15, 0, 1)))[None]).ravel() * (valley is not None)
    C = mix(mix(C, tones[2], lit), tones[3], np.maximum(vein, fine))
    return outward((V, F)), np.vstack([C, C]), np.tile(np.repeat(x, w), 2)


def claw(p, d, L, r, down=0.5):
    """A hooked claw from p along d."""
    p, d = np.array(p, float), unit(*d)
    return outward(tube([p - d * r * 0.6, p + d * L * 0.45 + UPZ * L * 0.05, p + d * L - UPZ * L * down * 0.35], [r, r * 0.74, r * 0.08], seg=8, per=3))


def horn(k, name, pts, radii, base, tip, bone="head", seg=12, n=21):
    """A horn whose colour lightens to its point."""
    P = spline(pts, n=n); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    S = outward(tube(P, r, seg=seg, per=1)); j = ((S[0][:, None] - P[None]) ** 2).sum(2).argmin(1)
    tint(k, name, S, ramp(j / (n - 1), [(0, base), (0.45, base), (1, tip)]), bone, surface="shell")


# ==== the line ================================================================================================================
def at(px, py, e):
    """A place of the picture (1024 across) as the front camera sees it, e toward it."""
    return SEEN((635 - px) / 888, (905 - py) / 800, e) + (-0.02, -0.01, 0)


mid = lambda px: -0.686 * ((635 - px) / 888 - 0.1) - 0.06                                    # the depth of the body's own plane
LINE = [(404, 262, 6, -0.31), (411, 325, 12, -0.315), (401, 381, 16, -0.32), (370, 430, 20, -0.33), (318, 467, 24, -0.335), (252, 497, 29, -0.34), (198, 541, 34, -0.345), (165, 608, 38, -0.345),
        (157, 688, 43, -0.34), (186, 748, 47, -0.33), (232, 768, 49, -0.305), (290, 742, 52, None), (362, 692, 56, None), (440, 652, 56, None), (525, 684, 57, None), (605, 735, 66, None),
        (685, 760, 78, None), (753, 733, 87, None), (786, 660, 79, 0.135), (775, 580, 66, 0.155), (739, 508, 56, 0.175), (706, 442, 51, 0.19), (694, 387, 49, 0.205), (708, 337, 46, 0.215), (742, 302, 42, 0.225)]
PTS = [at(x, y, mid(x) if e is None else e) for x, y, _, e in LINE]
RADS = [r / 800 for _, _, r, _ in LINE]
BACK = {0: SEEN(-1, 0.2, 0), 5: SEEN(0.3, 1, 0.1), 7: SEEN(0.4, 0.4, 0.9), 9: SEEN(-0.6, 0.8, 0.5), 11: (0, 0, 1), 16: (0, 0, 1), 17: SEEN(0.8, 0.7, -0.3), 18: SEEN(1, 0.2, -0.6), 21: SEEN(1, 0.35, -0.45), 24: SEEN(0.5, 1, -0.3)}
STOPS = [(9.6, "tail"), (12.6, "body"), (16.2, "body"), (18.2, "neck"), (22.4, "neck"), (23.8, "head")]
CORD = Cord(PTS, RADS, BACK, STOPS)
FWD, SIDE = np.array((-0.407, -0.914, 0)), np.array((0.914, -0.407, 0))                       # the way the body faces, and its near side

HEAD = Frame(at(783, 293, 0.24), size=1.0, yaw=-33, pitch=-20)


def hz(x3, y3, x=0.0):
    """A place on the head from the enlarged picture (Stimara's, 3 to 1 from 520, 120): the level head's own measure."""
    a, b = x3 - 790, y3 - 520
    return np.array((x, -(a * 0.94 + b * 0.342) / 2180, (a * 0.342 - b * 0.94) / 2180))


hg = lambda x3, y3, x=0.0: hz(x3 - 240, y3 - 240, x)                                          # the same from Stimalaur's (from 440, 40)


def rays_on(cord, spec, back=0.35, bulge=0.5, place=None):
    """Rays of a fin that stands on the line: (point number, the tip's place in the picture, how far toward the camera)."""
    out_, K = [], []
    for k, x, y, de in spec:
        c, t, u, s, r = cord.at(k); tip = (place or at)(x, y, 0); tip = tip + CAM * ((c - tip) @ CAM / (CAM @ CAM) + de)
        d = tip - c; n = unit(*(d - t * (d @ t))); root = c + n * r * back; h = np.linalg.norm(tip - root)
        out_.append([root, root + (tip - root) * 0.3 + n * h * 0.22 * bulge, root + (tip - root) * 0.7 + n * h * 0.19 * bulge, tip]); K.append(k)
    return out_, np.array(K, float)


def add_fin(k, name, spec, pal, cord=None, cut=0.42, thick=0.024, place=None, bulge=0.5, back=0.35, **kw):
    cord = cord or CORD; rays, K = rays_on(cord, spec, place=place, bulge=bulge, back=back)
    S, C, x = veil(rays, pal, cut=cut, thick=thick, **kw)
    w = cord.share(np.interp(x, np.arange(len(K)), K))
    tint(k, name, S, C, cord.stops[0][1], share=lambda V: w, surface="skin")


# ==== the parts ===============================================================================================================
def add_legs(k, c, great):
    F0, H0 = at(735, 760, mid(735)) * (1, 1, 0), at(398, 690, mid(398)) * (1, 1, 0)
    yaw = math.degrees(math.atan2(-FWD[0], -FWD[1]))
    for g, side in ((1, "R"), (-1, "L")):
        for nm, bone, o, hip, (rx, ry, rz), path, rr, df in (
                ("fore", "leg" + side, F0, (0.0, 0.066, 0.2), (0.05, 0.075, 0.075), ((-0.012, 0.085, 0.185), (-0.055, 0.158, 0.115), (0.03, 0.168, 0.048)), (0.055, 0.041, 0.033), 0.0 if g > 0 else -0.045),
                ("hind", "hind" + side, H0, (0.005, 0.062, 0.235), (0.052, 0.088, 0.088), ((0.01, 0.075, 0.205), (0.052, 0.128, 0.13), (-0.035, 0.138, 0.078), (-0.012, 0.143, 0.04)), (0.066, 0.05, 0.034, 0.031), 0.0 if g > 0 else 0.03)):
            q = lambda p: o + FWD * (p[0] + df * (0.3 if p[2] > 0.15 else 1)) + SIDE * p[1] * g + UPZ * p[2]
            k.add(f"{nm}top{side}", ell(q(hip), (rx, ry, rz), rot=(-14 if nm == "fore" else 12, 0, -yaw)), c["blue"], bone)
            P = [q(p) for p in path]
            k.add(f"{nm}leg{side}", tube(P, rr, seg=16), c["blue"], bone)
            ank = P[-1]; a = math.radians(14 * g if nm == "fore" else 8 * g); d0 = FWD * math.cos(a) + SIDE * math.sin(a)
            palm = ank + d0 * 0.03; palm[2] = 0.026
            k.add(f"{nm}palm{side}", ell(palm, (0.036, 0.042, 0.023), rot=(0, 0, -yaw)), c["blue"], bone)
            T = []
            for i, w in enumerate((-46, -15, 15, 46)):
                w = math.radians(w); d = unit(*(d0 * math.cos(w) + np.cross(UPZ, d0) * math.sin(w))); r0 = palm + d * 0.018
                L = 0.066 if i in (1, 2) else 0.056; tip = r0 + d * L; tip[2] = 0.0135
                k.add(f"{nm}toe{side}{i}", tube([r0 + (0, 0, 0.004), (r0 + tip) / 2 + (0, 0, 0.007), tip], [0.0165, 0.0148, 0.0128], seg=10, per=3), c["blue"], bone)
                k.add(f"{nm}claw{side}{i}", claw(tip + d * 0.007 + (0, 0, 0.0015), d, 0.032, 0.0115), c["claw"], bone, fuse=False, surface="shell")
                T.append([r0 + (0, 0, -0.004), (r0 + tip) / 2 - (0, 0, 0.003), tip + d * 0.006 - (0, 0, 0.003)])
            S, C, _ = veil(T, (c["findark"], c["fin"], c["fin"], c["fin"]), cut=0.2, valley=None, thick=0.007, nq=5, fold=0)
            tint(k, f"{nm}web{side}", S, C, bone, surface="skin")
            # a fin off the elbow or the hock
            E = P[1] if nm == "fore" else P[2]; b = -d0; out_ = SIDE * g
            w = (1.55 if nm == "fore" else 1.25) if great else (1.1 if nm == "fore" else 0.85)
            rays = [[E + b * 0.012 + UPZ * z, E + b * 0.055 * w + UPZ * (z + h * 0.3) + out_ * 0.02, E + b * l * w + UPZ * (z + h * w) + out_ * 0.035] for z, l, h in ((0.036, 0.074, 0.05), (0.014, 0.104, 0.016), (-0.01, 0.1, -0.022), (-0.032, 0.066, -0.034))]
            S, C, _ = veil(rays[::-1], (c["findark"], c["fin"], c["finlit"], c["vein"]), cut=0.42, valley=0.3, thick=0.014, nq=8, fold=0.1)
            tint(k, f"{nm}fin{side}", S, C, bone, surface="skin")


def add_head(k, c):
    h = HEAD; col = c["blue"]
    rows = [(-170, 0.045, 120, 118), (-90, 0.06, 150, 160), (0, 0.066, 158, 172), (83, 0.062, 148, 171), (160, 0.051, 118, 150), (247, 0.042, 111, 111), (327, 0.038, 113, 70), (385, 0.0365, 92, 54), (424, 0.027, 55, 34)]
    k.add("skull", h.put(loft([((0, -a / 2180, 0), w, lo / 2180, up / 2180) for a, w, lo, up in rows], (0, 0, 1), sq=2.25, seg=26)), col, "head")
    for s in (1, -1):
        k.add(f"jowl{s}", h.put(ell(hz(800, 596, 0.034 * s), (0.029, 0.056, 0.031), rot=(12, 0, 0))), col, "head")
        k.add(f"brow{s}", h.put(tube([hz(790, 410, 0.044 * s), hz(890, 430, 0.056 * s), hz(985, 500, 0.047 * s), hz(1040, 560, 0.034 * s)], [0.014, 0.0185, 0.0155, 0.008], seg=12)), col, "head")
        k.add(f"nose{s}", h.put(ell(hz(1125, 628, 0.0235 * s), (0.0165, 0.03, 0.0185), rot=(-6, 0, 0))), col, "head")
    # the white of its jaw, under the line of its mouth
    J = np.array([hz(x, y) for x, y in ((1235, 672), (1165, 682), (1085, 684), (1000, 655), (900, 626), (842, 598), (800, 566), (745, 556), (690, 582), (640, 640))])[:, 1:]
    def white(P):
        q = (P - h.c) @ h.M; y, z = q[:, 1], q[:, 2]; o = np.argsort(J[:, 0])
        return inside(z - np.interp(y, J[o, 0], J[o, 1]) + 0.0035, 0.002) * (y < J[:, 0].max() - 0.004) * (np.abs(q[:, 0]) < 0.1) * (y > -0.24)
    k.paint(white, c["jaw"], on=["skull", "jowl", "nose"])

    return J


def face_lines(k, tree, J):
    """The line of the mouth and the nostrils, laid on the skin."""
    h = HEAD
    for s in (1, -1):
        def skin(y, z, lift):
            o, d = h((0.3 * s, y, z)), h.way((-s, 0, 0)); q = tree.ray_cast(Vector(o), Vector(d))[0]
            return (np.array(q) if q is not None else h((0.02 * s, y, z))) - d * lift
        L = spline([(0, y, z) for y, z in J[1:6]], n=22)
        k.add(f"mouth{s}", outward(tube([skin(p[1], p[2], 0.0) for p in L], np.interp(np.linspace(0, 1, 22), [0, 0.1, 0.8, 1], [0.0022, 0.0042, 0.0045, 0.0012]), seg=7, per=1)), INK, "head", fuse=False)
        a, b = hz(1092, 634), hz(1128, 662)
        k.add(f"nostril{s}", outward(tube([skin(a[1], a[2], -0.001), skin((a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.002, 0.0), skin(b[1], b[2], -0.001)], [0.003, 0.0068, 0.0035], seg=8, per=3)), INK, "head", fuse=False)


def add_ears(k, c):
    h = HEAD
    R = [[(668, 445, 0.05), (560, 330, 0.082), (440, 262, 0.112), (335, 215, 0.135)], [(655, 480, 0.055), (570, 440, 0.088), (490, 455, 0.112), (405, 462, 0.128)], [(660, 520, 0.052), (600, 545, 0.078), (560, 600, 0.095), (500, 622, 0.108)]]
    for s, bone in ((1, "earR"), (-1, "earL")):
        rays = [[h(hz(x, y, q * s)) for x, y, q in r] for r in R]
        S, C, _ = veil(rays, (c["ear"], c["ear"], c["ear"], c["blue"]), cut=0.44, valley=None, thick=0.011, nq=9, fold=0.1)
        tint(k, f"ear{s}", S, C, bone, surface="skin")
        for i, r in enumerate(rays):
            k.add(f"earrib{s}{i}", outward(tube(r, [0.0175, 0.0125, 0.0085, 0.0012] if i == 0 else [0.0135, 0.0095, 0.0065, 0.0012], seg=9, per=4)), c["blue"], bone, fuse=False, surface="scales")


def spikes(k, name, P, radii, tones, flat, axis, bone="head", surface="skin", seg=9):
    """A pointed lock through P whose colour runs along it."""
    S, t, _ = tress(P, radii, axis, flat, seg=seg)
    tint(k, name, S, ramp(t, tones), bone, surface=surface)


def add_horns(k, c):
    for s in (1, -1):
        for i, (r, *P) in enumerate(((0.014, (745, 585, 0.056), (690, 600, 0.066), (632, 652, 0.074)), (0.0125, (765, 620, 0.052), (722, 645, 0.062), (690, 692, 0.066)))):      # the frill behind its jaw
            spikes(k, f"frill{s}{i}", [HEAD(hz(x, y, q * s)) for x, y, q in P], [r * 0.8, r * 0.75, 0.0012], [(0, c["ear"]), (1, c["ear"])], 0.45, HEAD.way((1, 0, 0)))
        horn(k, f"horn{s}", [HEAD(hz(x, y, q * s)) for x, y, q in ((735, 380, 0.03), (640, 312, 0.045), (500, 255, 0.062), (390, 165, 0.078), (318, 80, 0.088))], [0.026, 0.0255, 0.0195, 0.0125, 0.0025], c["horn"], c["hornlit"])
        horn(k, f"bud{s}", [HEAD(hz(x, y, q * s)) for x, y, q in ((818, 395, 0.026), (802, 350, 0.031), (786, 312, 0.035))], [0.0155, 0.0115, 0.002], c["horn"], c["hornlit"], seg=10)


def add_mane(k, c):
    """The forelock between the horns and the mane that streams off the nape and down the neck, in two falls."""
    pal = (c["findark"], c["fin"], c["finlit"], c["vein"]); h = HEAD
    for i, (r, x, *pts) in enumerate(((0.021, 0.0, (985, 440), (930, 320), (872, 236), (812, 150)), (0.03, 0.006, (930, 420), (840, 285), (735, 190), (610, 140), (436, 112)), (0.031, -0.01, (900, 420), (800, 310), (690, 232), (560, 196), (440, 205)), (0.028, 0.016, (860, 420), (760, 335), (660, 275), (560, 250), (480, 268)))):      # its forelock, swept back between the horns
        n = np.linspace(0, 1, len(pts))
        spikes(k, f"forelock{i}", [h(hz(a, b, x)) for a, b in pts], list(r * np.interp(n, [0, 0.35, 0.75, 1], [0.85, 1, 0.6, 0.05])), [(0, c["findark"]), (0.45, c["fin"]), (1, c["finlit"])], 0.55, h.way((1, 0, 0)))
    near = [(24.0, 590, 190, 0.04), (23.5, 550, 228, 0.05), (22.7, 500, 385, 0.06), (21.6, 542, 500, 0.055), (20.6, 598, 548, 0.045), (19.6, 660, 584, 0.035), (18.5, 672, 628, 0.03)]
    far = [(23.8, 600, 205, -0.05), (23.0, 530, 290, -0.06), (22.1, 538, 440, -0.06), (20.9, 582, 525, -0.05), (19.8, 640, 560, -0.04), (18.8, 690, 640, -0.03)]
    add_fin(k, "mane", near, pal, cut=(0.3, 0.48, 0.55, 0.52, 0.5, 0.45), thick=0.03, bulge=1.0)
    add_fin(k, "manefar", far, (c["findark"], c["findark"], c["fin"], c["vein"]), cut=(0.4, 0.55, 0.5), thick=0.024, bulge=1.0)


def add_crest(k, c, great):
    """Down the back: from the dip behind the breast over the hump, along the tail's hollow, then over its rise."""
    pal = (c["findark"], c["fin"], c["finlit"], c["vein"])
    add_fin(k, "crest", [(17.4, 655, 652, 0.0), (16.5, 600, 622, 0.01), (15.3, 512, 530, 0.02), (14.4, 412, 500, 0.03), (13.3, 308, 548, 0.03), (12.4, 258, 630, 0.03), (11.6, 210, 668, 0.02), (10.8, 172, 676, 0.01)],
            pal, cut=(0.5, 0.42, 0.42, 0.5, 0.55, 0.5, 0.45), thick=0.03, bulge=1.0)
    def beside(K, side, high, lean):
        """Rays off the picture side of the tail, their tips drawn on toward its end."""
        rays = []
        for u, q in enumerate(K):
            p, t, _, _, r = CORD.at(q); n = unit(*(np.cross(t, CAM) * side)); h = high * (0.7, 1.0, 1.15, 1.0, 0.85, 0.7)[u % 6]
            rays.append([p + n * r * 0.6, p + n * (r + h * 0.45) - t * h * lean * 0.2, p + n * (r + h * 0.8) - t * h * lean * 0.65, p + n * (r + h * 0.95) - t * h * lean * 1.25])
        return rays, np.array(K)
    rays, K = beside((7.5, 6.9, 6.2, 5.5, 4.8, 4.0), -1, 0.05 if great else 0.04, 1.0)
    S, C, x = veil(rays, pal, cut=0.5, thick=0.022, nq=8); w = CORD.share(np.interp(x, np.arange(len(K)), K))
    tint(k, "tailcrest", S, C, "tail", share=lambda V: w, surface="skin")


def add_fan(k, c, great):
    """The tail's end: a leaf of water weed; on the great one a veil that streams."""
    pal = (c["findark"], c["fin"], c["finlit"], c["vein"]); q = lambda x, y, d=0.0: at(x, y, -0.312 + d * (1.0 if great else 0.4))
    if not great:
        A = [[q(372, 428), q(352, 380, 0.02), q(340, 335, 0.02), q(318, 290)], [q(392, 395), q(362, 330, 0.03), q(338, 285, 0.03), q(322, 240)], [q(402, 365), q(375, 290, 0.035), q(330, 225, 0.03), q(268, 184)],
             [q(408, 325), q(398, 265, 0.02), q(370, 220, 0.01), q(332, 190)], [q(406, 284), q(410, 258, 0.0), q(407, 236, 0), q(398, 212, 0)], [q(410, 292), q(424, 276, -0.015), q(431, 265, -0.02), q(434, 246, -0.02)], [q(410, 330), q(432, 318, -0.02), q(446, 305, -0.02), q(450, 286, -0.02)],
             [q(404, 372), q(436, 365, -0.02), q(458, 348, -0.02), q(476, 326, -0.02)], [q(392, 402), q(425, 402, -0.02), q(444, 392, -0.02), q(458, 376, -0.02)], [q(375, 432), q(404, 430, -0.01), q(425, 424, -0.01), q(440, 408, -0.01)]]
        cut = (0.4, 0.3, 0.05, 0.05, 0.1, 0.12, 0.35, 0.2, 0.12)
    else:
        A = [[q(372, 428), q(352, 385, 0.02), q(340, 345, 0.02), q(292, 300)], [q(392, 395), q(362, 330, 0.03), q(330, 285, 0.03), q(285, 282)], [q(402, 365), q(355, 275, 0.045), q(250, 262, 0.05), q(150, 305, 0.04), q(64, 258)],
             [q(408, 325), q(370, 235, 0.03), q(280, 215, 0.03), q(190, 262, 0.02)], [q(408, 300), q(390, 215, 0.01), q(330, 175, 0.0), q(215, 175, 0)], [q(408, 295), q(414, 225, -0.01), q(380, 180, -0.02), q(300, 135, -0.02)], [q(410, 300), q(436, 245, -0.02), q(440, 215, -0.03), q(420, 190, -0.03)], [q(410, 330), q(445, 300, -0.03), q(465, 270, -0.03), q(468, 236, -0.03)],
             [q(404, 372), q(440, 360, -0.03), q(462, 335, -0.03), q(474, 326, -0.02)], [q(392, 402), q(425, 402, -0.02), q(448, 392, -0.02), q(462, 372, -0.02)], [q(375, 432), q(404, 430, -0.01), q(425, 424, -0.01), q(445, 420, -0.01)]]
        cut = (0.4, 0.45, 0.2, 0.25, 0.3, 0.1, 0.06, 0.25, 0.2, 0.12)
    S, C, x = veil(A, pal, cut=cut, valley=None, thick=0.024, nq=12)
    tint(k, "fan", S, C, "tail", surface="skin")


SCALES = [(22.0, 62), (20.9, 55), (18.6, 60), (17.3, 66), (15.3, 58), (14.3, 48), (12.9, 38), (11.4, 50), (9.6, 48), (8.3, 60)]


def scallops(k, c, g=1.05):
    """Here and there a few great scales show, by fours: each a hem of light, lapping over the next."""
    out_ = [(-1.0, 0.75), (-0.35, 1.0), (0.35, 1.0), (1.0, 0.75), (0.92, -0.1), (0.5, -0.75), (0.0, -1.0), (-0.5, -0.75), (-0.92, -0.1)]
    lit, low = srgb(c["scale"]), srgb(c["blue"])
    def look(u, v):
        t = (smoothstep(0.62, 0.72, np.hypot(u, v)) * smoothstep(0.5, 0.1, v))[:, None]
        return low[None] * (1 - t) + lit[None] * t
    for K, a in SCALES:
        for s in (1, -1):
            for dk, da in ((2, 0.5), (1, 0), (1, 1), (0, 0.5)):                                # the hindmost first, the foremost over them
                p, t, u, sd, r = CORD.at(K); w = 0.0155 * g; q, d = CORD.on(K, (a + math.degrees(da * w * 1.75 / r)) * s); q = q - t * dk * w * 1.1
                k.decal(q, d, (w, w * 1.15), look, up=t, eps=0.0042 - 0.0011 * dk, outline=polygon(out_), rings=5, segs=18)


ALMOND = [(-1.0, -0.42), (-0.55, 0.12), (0.0, 0.5), (0.6, 0.72), (1.0, 0.62), (0.85, 0.0), (0.45, -0.55), (-0.05, -0.78), (-0.6, -0.72)]


def eye(u, v):
    """White, a slate iris with its pupil, a glint."""
    c = np.tile(srgb("#EDF3F5"), (len(u), 1)); q = np.hypot((u + 0.12) / 0.5, (v + 0.08) / 0.68)
    c[q < 1] = srgb("#4E6F80"); c[np.hypot((u + 0.14) / 0.3, (v + 0.0) / 0.44) < 1] = srgb("#142833")
    c[np.hypot((u + 0.3) / 0.15, (v - 0.22) / 0.2) < 1] = srgb("#FFFFFF")
    return c


def still(u, v):
    """Pale as the lake's own water, a slit in it."""
    c = np.tile(srgb("#D8EEF0"), (len(u), 1)); c[v < -0.25] = srgb("#A9D0D6")
    c[np.hypot((u + 0.1) / 0.17, (v + 0.02) / 0.66) < 1] = srgb("#0F2A33"); c[np.hypot((u + 0.42) / 0.15, (v - 0.2) / 0.18) < 1] = srgb("#FFFFFF")
    return c


VOXEL = 0.0092


def lake_dragon(src, out, great=False, pal=None):
    """pal: colours of its own for the tale's form."""
    c = dict(GREAT if great else PLAIN); c.update(pal or {})
    k = Kit(src, coat="scales")
    for a, b, nm, bone in ((0, 11.2, "tail", "tail"), (11.0, 17.4, "trunk", "body"), (17.2, 22.7, "neck", "neck"), (22.5, 24, "neckhead", "head")):
        k.add(nm, CORD.tube(a, b), c["blue"], bone)
    back = ["tail", "trunk", "neck", "neckhead"]
    k.paint(lambda P: 0.55 * smoothstep(75, 15, np.abs(CORD.near(P)[1])), c["deep"], on=back)
    half = lambda q: np.interp(q, [7.6, 9.5, 12, 23.6], [12, 50, 60, 62])
    k.paint(lambda P: (lambda j, a, _: inside(180 - half(CORD.k[j]) * 0.8 - np.abs(a), 3) * (CORD.k[j] > 8.4) * (CORD.k[j] < 23.6))(*CORD.near(P)), c["belly2"], on=back)
    add_legs(k, c, great)
    J = add_head(k, c)
    tree = surface_of(k, VOXEL, 4)
    CORD.plates(k, tree, "plate", 7.9, 23.7, 38, [(0, c["belly"]), (0.3, c["belly"]), (0.8, c["belly2"]), (1, c["seam"])], half=half, reach=1.07)
    face_lines(k, tree, J)
    scallops(k, c)
    add_ears(k, c); add_mane(k, c); add_crest(k, c, great); add_fan(k, c, great)
    if great:
        great_parts(k, c, tree)
    else:
        add_horns(k, c)
    k.weigh = CORD.weigh(["tail", "body", "neck"])
    build(k, voxel=VOXEL, smooth=4, band=0.006, wband=0.03)
    E = []
    for s in (1, -1):
        n = HEAD.way((0.93 * s, -0.3, 0.2))
        E.append((steady(k, HEAD(hz(884, 516, 0.055 * s)), n, reach=0.0025), n))
    k.eye_states(lambda state: lay_eyes(k, state, E, (0.034, 0.0255), ALMOND, still if great else eye, c["blue"], INK, rimwide=1.24, shut=1.0, line=0.2, rings=20, segs=60))
    k.export(out)


ANTLER = {"beam": (((985, 640, 0.026), (900, 540, 0.044), (800, 468, 0.06), (725, 432, 0.068)), (0.024, 0.0225, 0.02, 0.0135)),
          "up": (((780, 460, 0.062), (650, 385, 0.08), (560, 250, 0.098), (500, 58, 0.114)), (0.0165, 0.0155, 0.0115, 0.0018)),
          "back": (((790, 470, 0.06), (620, 470, 0.088), (470, 402, 0.108), (330, 312, 0.122), (195, 298, 0.132)), (0.0165, 0.0155, 0.0125, 0.0085, 0.0018)),
          "tine": (((830, 490, 0.056), (762, 380, 0.068), (728, 205, 0.078)), (0.0135, 0.0105, 0.0018)),
          "fore": (((968, 600, 0.032), (915, 490, 0.042), (918, 362, 0.048)), (0.0145, 0.0115, 0.0018)),
          "bud": (((1088, 628, 0.026), (1042, 560, 0.033), (1022, 488, 0.036)), (0.0145, 0.011, 0.0018))}


def great_parts(k, c, tree):
    """What makes it the spirit of the waters: its crown of ice, brows of ice, two long whiskers, tufts at its jaw, the beard
    of mist, dark flecks along its back."""
    h = HEAD; P = lambda pts, s: [h(hg(x, y, q * s)) for x, y, q in pts]; X = h.way((1, 0, 0))
    wash = [(0, "#6FA3B1"), (0.45, "#93C0CB"), (1, "#C4E2E8")]
    for s in (1, -1):
        for nm, (pts, r) in ANTLER.items():
            horn(k, f"antler{nm}{s}", P(pts, s), r, c["horn"], c["hornlit"], seg=10, n=17)
        spikes(k, f"icebrow{s}", P(((1218, 752, 0.036), (1130, 694, 0.0585), (1052, 672, 0.068), (1000, 640, 0.071), (970, 588, 0.073)), s), [0.008, 0.0155, 0.0145, 0.011, 0.0012], [(0, c["horn"]), (0.6, c["horn"]), (1, c["hornlit"])], 0.6, X, surface="shell")
        for i, pts in enumerate((((1092, 682, 0.064), (1078, 648, 0.069), (1064, 616, 0.07)), ((1168, 712, 0.05), (1155, 676, 0.055), (1140, 642, 0.056)))):
            spikes(k, f"icespur{s}{i}", P(pts, s), [0.0085, 0.006, 0.001], [(0, c["horn"]), (1, c["hornlit"])], 0.7, X, surface="shell")
        spikes(k, f"whisker{s}", P(((1262, 905, 0.012), (1215, 884, 0.047), (1135, 950, 0.062), (1050, 1085, 0.078), (960, 1150, 0.094), (850, 1162, 0.105), (700, 1090, 0.112), (560, 1012, 0.112), (420, 1000, 0.108), (300, 1060, 0.1), (200, 1190, 0.09), (110, 1282, 0.085), (20, 1312, 0.08)), s),
               [0.0085, 0.0105, 0.0105, 0.0105, 0.0105, 0.0105, 0.01, 0.01, 0.0095, 0.009, 0.008, 0.006, 0.0012], [(0, "#86B4C0"), (0.5, "#A6D0D8"), (1, "#CDEAEE")], 1.0, None, seg=7)
        for i, (r, *pts) in enumerate(((0.015, (1015, 836, 0.05), (930, 818, 0.066), (852, 812, 0.076)), (0.02, (1030, 862, 0.052), (900, 866, 0.072), (815, 900, 0.082), (735, 880, 0.088)), (0.0175, (1040, 900, 0.05), (950, 935, 0.066), (890, 950, 0.074), (830, 955, 0.078)), (0.0145, (1070, 925, 0.044), (1010, 950, 0.056), (962, 994, 0.062)))):
            spikes(k, f"tuft{s}{i}", P(pts, s), [r * 0.8, r, r * 0.6, 0.0012][:len(pts) - 1] + [0.0012], wash, 0.45, X)
    G = lambda px, py, x: h(hz((px - 520) * 3, (py - 120) * 3, x))
    for i, (r, x, *pts) in enumerate(((0.019, 0.02, (836, 350), (806, 400), (822, 446), (800, 496), (826, 540)), (0.017, -0.02, (842, 350), (820, 410), (836, 462), (816, 516), (838, 556)), (0.023, 0.012, (858, 352), (834, 420), (862, 486), (836, 548), (866, 606)), (0.021, -0.014, (868, 354), (852, 430), (884, 494), (862, 540), (892, 592)),
                                      (0.022, 0.004, (880, 356), (872, 420), (900, 470), (884, 520), (916, 566)), (0.017, 0.012, (894, 354), (904, 400), (890, 446), (918, 480), (914, 512)))):
        n = len(pts); q = np.linspace(0, 1, n)
        spikes(k, f"beard{i}", [G(a, b, x * (1 + 0.8 * t)) for (a, b), t in zip(pts, q)], list(r * np.interp(q, [0, 0.25, 0.7, 1], [1.0, 1, 0.55, 0.06])), wash, 0.4, X)
    # flecks down its back
    rs = np.random.RandomState(10182)
    for K, a in ((22.6, 40), (22.3, 58), (21.4, 44), (19.9, 52), (19.6, 38), (16.4, 52), (15.8, 44), (15.0, 58), (14.7, 40), (14.0, 62), (13.6, 30), (13.2, 48), (12.2, 34), (11.8, 54), (10.6, 40), (9.2, 60), (8.6, 40), (7.0, 60)):
        for s in (1, -1):
            q, d = CORD.on(K, a * s); w = 0.0105 + 0.006 * rs.rand()
            k.decal(q, d, (w * 0.8, w * 1.25), c["deep"], up=CORD.at(K)[1], eps=0.0024, rings=3, segs=14)


if __name__ == "__main__":
    lake_dragon(*args())
