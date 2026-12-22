# Stiucuta (Carpathia No. 10151, Water) sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/stiucuta.py -- <the export's Stiucuta.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10151-Stiucuta.jpg) and its brief (CP-dex-3b, "151"): a young pike
# hanging nose down in the reeds: a long body, deepest behind the head, that slims to the root of a forked tail; the head a
# long wedge that runs out into a flat duck's bill; one round golden eye a side under a green lid; a clean cream belly under
# a green back with pale bars that run down it like drips; soft fins set far back. The drops and sprigs drawn round it are
# scenery and are left out.
#
# What the swimmers of the river and the sea share is here (stiucon, belugrand, somnoros, delfinora, calutmar and calutregal
# take it through sibling): Swim lays the picture's own pixels over a body that lies some way off the skeleton's line, as
# the game's front camera sees it, and puts marks from the picture on the skin of both its sides.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, srgb, inside, smoothstep, unit, spline, polygon, outward, sibling, args

b = sibling("stimara"); at_size = sibling("speleurs").at_size
Cord, veil, ramp, mix, loft, tint, build, tress, surface_of, steady, lay_eyes = b.Cord, b.veil, b.ramp, b.mix, b.loft, b.tint, b.build, b.tress, b.surface_of, b.steady, b.lay_eyes
UPZ = np.array([0, 0, 1.0])
R, K = np.array((0.8525, 0.5227, 0)), np.array((0.5227, -0.8525, 0))                          # the front camera's right, and the way toward it along the ground
C10, S10 = math.cos(math.radians(10)), math.sin(math.radians(10))                             # it looks down ten degrees
EYE = K * C10 + UPZ * S10


class Swim:
    """
    A picture (1024 across, facing left) laid over a body as the front camera sees it. Its own measure is (side, along, up):
    along the way the body faces, yaw degrees off the skeleton's -Y, side toward the camera's side of it. (cx, cy) is the
    picture's place that comes at off (x, y, z), px its pixels to a unit. bend: how far to the side the middle of the body
    lies, by how far along it is. tilt: the picture turned about that place, its left end down (degrees).
    """

    def __init__(self, cx, cy, px, yaw, off=(0, 0, 0), bend=None, tilt=0.0):
        a = math.radians(yaw); self.cx, self.cy, self.px, self.o, self.t = cx, cy, px, np.array(off, float), math.radians(tilt)
        self.F, self.N = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
        self.bend = bend or (lambda f: 0.0)

    def own(self, x, y, side=0.0):
        """The body's own measure of a place of the picture, so far to the side of its middle."""
        r, v = (x - self.cx) / self.px, (self.cy - y) / self.px; r, v = r * math.cos(self.t) - v * math.sin(self.t), v * math.cos(self.t) + r * math.sin(self.t)
        rf, rn = R @ self.F, R @ self.N; f = r / rf
        for _ in range(12): f = (r - (side + self.bend(f)) * rn) / rf
        s = side + self.bend(f); e = f * (self.F @ K) + s * (self.N @ K)
        return np.array((s, f, (v + e * S10) / C10))

    def put(self, p):
        p = np.asarray(p, float); return self.o + p[..., :1] * self.N + p[..., 1:2] * self.F + p[..., 2:] * UPZ

    def at(self, x, y, side=0.0):
        return self.put(self.own(x, y, side))

    def deep(self, x, y, e=0.0):
        """A place of the picture as the camera sees it, so far toward the camera along the ground from off's own plane."""
        r, v = (x - self.cx) / self.px, (self.cy - y) / self.px; r, v = r * math.cos(self.t) - v * math.sin(self.t), v * math.cos(self.t) + r * math.sin(self.t)
        return self.o + R * r + K * e + UPZ * (v + e * S10) / C10

    def turned(self, x, y, e, yaw):
        """A part turned another way than the rest (a head): the same picture laid over it about a place so far to the camera."""
        return Swim(x, y, self.px, yaw, off=self.deep(x, y, e), tilt=math.degrees(self.t))

    def back(self, P):
        """Places in space in the body's own measure."""
        q = np.asarray(P, float) - self.o; return np.stack([q @ self.N, q @ self.F, q[..., 2]], -1)

    def flip(self, P):
        """The same places on the body's other side."""
        q = self.back(P); m = np.vectorize(self.bend)(q[..., 1]) if q.ndim > 1 else self.bend(q[1])
        q[..., 0] = 2 * m - q[..., 0]; return self.put(q)

    def way(self, d, side=1):
        """A direction of the body's own as one in space; side -1: on its other side."""
        return unit(*(d[0] * side * self.N + d[1] * self.F + d[2] * UPZ))

    # ---- form ----
    def form(self, rows, sq=2.1, seg=30, per=5):
        """A closed form through sections given by the picture's (x, y) of its top and of its bottom, and half its width (px)."""
        out_ = []
        for x0, y0, x1, y1, w in rows:
            a, c = self.at(x0, y0), self.at(x1, y1); h = np.linalg.norm(a - c) / 2; out_.append(((a + c) / 2, w / self.px, h, h))
        return loft(out_, UPZ, sq=sq, seg=seg, per=per, side=self.N)

    def hold(self, stops):
        """What hangs on which bone, by how far along the body it is: stops [(picture x on its middle line, bone)...]."""
        s = sorted((self.own(x, self.cy)[1], n) for x, n in stops); F, N = [q for q, _ in s], [n for _, n in s]
        def f(P):
            v = self.back(P)[:, 1]; out_ = {}
            i = np.clip(np.searchsorted(F, v, side="right") - 1, 0, len(F) - 1); j = np.minimum(i + 1, len(F) - 1)
            g = np.where(j > i, (v - np.take(F, i)) / np.maximum(np.take(F, j) - np.take(F, i), 1e-9), 0); g = np.clip(g, 0, 1); g = g * g * (3 - 2 * g)
            for q, n in enumerate(N): out_[n] = out_.get(n, 0) + np.where(i == q, 1 - g, 0) + np.where((j == q) & (j > i), g, 0)
            return out_
        return f

    @staticmethod
    def weigh(own, hold):
        """For Kit.weigh: what a point has on the bones of own is shared out by hold."""
        def f(P, W, bi):
            col = [bi[n] for n in own]; w = W[:, col].sum(1); W = W.copy(); W[:, col] = 0
            for n, q in hold(P).items(): W[:, bi[n]] += w * q
            return W
        return f

    # ---- marks ----
    def cast(self, tree, x, y, side=1, lift=0.0):
        """The skin under a place of the picture, and its way out there; side -1: the same place of the other side. Past the
        edge of the body: the skin nearest to it."""
        p, e = self.at(x, y), EYE
        if side < 0: q = self.back(p + EYE) - self.back(p); p, e = self.flip(p), q[0] * -self.N + q[1] * self.F + q[2] * UPZ
        h = tree.ray_cast(Vector(p + e * 3), Vector(-e))
        if h[0] is None: h = tree.find_nearest(Vector(p + e * 0.02))
        if h[0] is None: return None, None
        return np.array(h[0]) + np.array(h[1]) * lift, np.array(h[1])

    def patch(self, k, tree, name, outline, colour, bone, share=None, rings=5, n=40, lift=0.0032, sides=(1, -1), smooth=True, surface=None, sink=0.0025):
        """A mark with a clean edge laid on the skin: outline (px, about its middle), smooth or with its own corners."""
        O = np.array(outline, float); Q = spline(np.c_[O, np.zeros(len(O))], closed=True, n=n)[:, :2] if smooth else np.vstack([O[i] + (O[(i + 1) % len(O)] - O[i]) * t for i in range(len(O)) for t in np.linspace(0, 1, max(n // len(O), 2), endpoint=False)])
        n = len(Q); c = O.mean(0); q = np.concatenate([[0.0], np.linspace(1 / rings, 1, rings), [1.02]])
        for s in sides:
            V, ok = [], True
            for g in q:
                for p in ([c] if g == 0 else c + (Q - c) * g):
                    h, _ = self.cast(tree, *p, side=s, lift=lift if g <= 1 else -sink)
                    if h is None: ok = False; break
                    V.append(h)
                if not ok: break
            if not ok: print("DBG patch", name, s, "missed the skin"); continue
            V = np.array(V); F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
            F += [[1 + r * n + i, 1 + (r + 1) * n + i, 1 + (r + 1) * n + (i + 1) % n, 1 + r * n + (i + 1) % n] for r in range(len(q) - 2) for i in range(n)]
            _, m = self.cast(tree, *c, side=s); A = sum(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in F)
            if A @ m < 0: F = [f[::-1] for f in F]
            C = np.tile(srgb(colour), (len(V), 1)) if isinstance(colour, str) else colour(V)
            tint(k, f"{name}{'n' if s > 0 else 'f'}", (V, F), C, bone, share=share, surface=surface)

    def bar(self, k, tree, name, path, colour, bone, share=None, lift=0.0032, sides=(1, -1), per=6, surface=None):
        """A stroke of the picture (x, y, half its width) laid on the skin."""
        q = spline(path, per=per); P, W = q[:, :2], np.maximum(q[:, 2], 0.8); W[0] *= 0.7; W[-1] *= 0.6
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]
        U = ((-1.12, -0.0025), (-0.85, lift), (0, lift), (0.85, lift), (1.12, -0.0025)); m = len(U)
        for s in sides:
            V = [self.cast(tree, *(p + n * w * u), side=s, lift=l)[0] for p, n, w in zip(P, N, W) for u, l in U]
            if any(v is None for v in V): print("DBG bar", name, s, "missed the skin"); continue
            V = np.array(V); F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(len(P) - 1) for j in range(m - 1)]
            _, q = self.cast(tree, *P[len(P) // 2], side=s); A = sum(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in F)
            if A @ q < 0: F = [f[::-1] for f in F]
            tint(k, f"{name}{'n' if s > 0 else 'f'}", (V, F), np.tile(srgb(colour), (len(V), 1)), bone, share=share, surface=surface)

    def line(self, k, tree, name, path, radii, colour, bone, lift=0.0, sides=(1, -1), n=22, surface=None, share=None):
        """A drawn line (a mouth, a nostril, a fold) as a fine cord on the skin; radii in px."""
        L = spline([(x, y, 0) for x, y in path], n=n)[:, :2]; r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii) / self.px
        for s in sides:
            P = [self.cast(tree, x, y, side=s, lift=lift)[0] for x, y in L]; keep = [i for i, p in enumerate(P) if p is not None]
            if len(keep) < 4: print("DBG line", name, s, "missed the skin"); continue
            k.add(f"{name}{'n' if s > 0 else 'f'}", outward(tube([P[i] for i in keep], r[keep], seg=7, per=1)), colour, bone, fuse=False, surface=surface)
            if share: k.parts[-1]["share"] = share

    def under(self, tree, path):
        """A mask for paint: 1 below a line of the picture that runs along the flank (its places cast on the skin)."""
        q = np.array([self.back(p) for p in (self.cast(tree, x, y)[0] for x, y, _ in spline([(x, y, 0) for x, y in path], per=6)) if p is not None]); o = np.argsort(q[:, 1]); f, z = q[o, 1], q[o, 2]
        return lambda P, edge=0.0035: (lambda w: inside(w[:, 2] - np.interp(w[:, 1], f, z), edge))(self.back(P))

    def shown(self, P):
        """Where the picture has places in space (x, y), each looked at on the near side whichever it is on."""
        q = self.back(P); m = np.array([self.bend(f) for f in q[:, 1]]); t = np.abs(q[:, 0] - m) + m; r = q[:, 1] * (R @ self.F) + t * (R @ self.N); e = q[:, 1] * (self.F @ K) + t * (self.N @ K); v = q[:, 2] * C10 - e * S10
        r, v = r * math.cos(self.t) + v * math.sin(self.t), v * math.cos(self.t) - r * math.sin(self.t); return np.stack([self.cx + r * self.px, self.cy - v * self.px], -1)

    def region(self, outline, edge=2.5, smooth=True):
        """A mask for paint: 1 inside an outline of the picture, on both flanks (px, and how soft its edge is)."""
        O = np.array(outline, float); O = spline(np.c_[O, np.zeros(len(O))], per=6, closed=True)[:, :2] if smooth else O; B = np.roll(O, -1, axis=0)
        def f(P):
            q = self.shown(P); d = np.full(len(q), 1e9); hit = np.zeros(len(q), int)
            for a, b_ in zip(O, B):
                u = b_ - a; t = np.clip(((q - a) @ u) / max(u @ u, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - t[:, None] * u, axis=1))
                up = (a[1] > q[:, 1]) != (b_[1] > q[:, 1]); hit += up & (q[:, 0] < u[0] * (q[:, 1] - a[1]) / (u[1] if abs(u[1]) > 1e-9 else 1e-9) + a[0])
            return inside(np.where(hit % 2 == 1, -d, d), edge)
        return f

    def fin(self, k, name, rays, tones, bone, pair=None, share=None, thick=0.01, **kw):
        """A webbed fin from the picture's rays, each of (x, y, side) places; pair: the bone of its twin on the other side."""
        L = [[self.at(*p) for p in r] for r in rays]
        for nm, bn, S in ((name, bone, L),) + (((name + "far", pair, [[self.flip(p) for p in r] for r in L]),) if pair else ()):
            V, C, _ = veil(S, tones, thick=thick, **kw); tint(k, nm, V, C, bn, share=share, surface="skin")

    def eyes(self, k, x, y, side, n, reach=0.0018):
        """The places of a pair of eyes for lay_eyes, on the skin already built: (x, y) in the picture, n the way each looks."""
        E = []
        for s in (1, -1):
            p = self.at(x, y, side); p = p if s > 0 else self.flip(p); w = self.way(n, s); E.append((steady(k, p, w, reach=reach), w))
        return E


# ---- long bodies (stimara's Cord) ----
def rope(k, name, cord, tones, bone, a=None, z=None, step=1, swell=None, share=None, surface="scales", seam=1.3):
    """The skin of a long body with its own colours round it: tones [(degrees from the middle of its back, colour)...] with a
    clean edge at each, or tones(k, angles) for one that changes along it. swell(k, angles): how far out it stands (1: its radius)."""
    edges = [q for q, _ in tones[1:]] if not callable(tones) else tones.edges
    A = sorted({0.0, 180.0, *np.arange(12, 180, 12).tolist(), *[q + d for q in edges for d in (-seam, seam)]}); A = [q for q in A if all(abs(q - e) >= seam for e in edges)]
    A = np.array(A + [-q for q in A[-2:0:-1]]); m = len(A); a0, z0 = cord.i(a) if a is not None else 0, cord.i(z) if z is not None else cord.n - 1
    i = np.unique(np.append(np.arange(a0, z0, step), z0)); n = len(i); w = np.radians(A)
    g = np.ones((n, m)) if swell is None else np.array([swell(cord.k[q], A) for q in i])
    V = cord.C[i][:, None] + (cord.R[i][:, None] * g)[..., None] * (cord.U[i][:, None] * np.cos(w)[None, :, None] + cord.S[i][:, None] * np.sin(w)[None, :, None])
    V = np.vstack([V.reshape(-1, 3), cord.C[i[0]] - cord.T[i[0]] * cord.R[i[0]] * 0.6, cord.C[i[-1]] + cord.T[i[-1]] * cord.R[i[-1]] * 0.6])
    F = [[u * m + v, u * m + (v + 1) % m, (u + 1) * m + (v + 1) % m, (u + 1) * m + v] for u in range(n - 1) for v in range(m)]
    F += [[n * m, (v + 1) % m, v] for v in range(m)] + [[n * m + 1, (n - 1) * m + v, (n - 1) * m + (v + 1) % m] for v in range(m)]
    if callable(tones): C = np.vstack([tones(cord.k[q], np.abs(A)) for q in i])
    else:
        pick = np.array([srgb(c) for _, c in tones])[np.searchsorted([q for q, _ in tones], np.abs(A) + 1e-6, side="right") - 1]; C = np.tile(pick, (n, 1))
    h = share or cord.share(np.append(np.repeat(cord.k[i], m), [cord.k[i[0]], cord.k[i[-1]]]))
    tint(k, name, outward((V, F)), np.vstack([C, C[:1], C[-1:]]), bone, share=lambda P: h, surface=surface)


def flesh(cord, a, z, wide, seg=28, step=5):
    """A long body as one closed form to be fused with others; wide(k): its breadth to its depth."""
    i = np.unique(np.append(np.arange(cord.i(a), cord.i(z), step), cord.i(z))); t = np.linspace(0, 2 * math.pi, seg, endpoint=False); G = np.array([wide(cord.k[q]) for q in i])
    ring = lambda q, g, h, off: cord.C[q] + cord.T[q] * cord.R[q] * off + cord.R[q] * h * (cord.U[q][None] * np.cos(t)[:, None] + cord.S[q][None] * g * np.sin(t)[:, None])
    L = [ring(i[0], G[0], 0.8, -0.4)] + [ring(q, g, 1.0, 0.0) for q, g in zip(i, G)] + [ring(i[-1], G[-1], 0.8, 0.4)]; n = len(L)
    V = np.vstack(L + [cord.C[i[0]] - cord.T[i[0]] * cord.R[i[0]] * 0.65, cord.C[i[-1]] + cord.T[i[-1]] * cord.R[i[-1]] * 0.65])
    F = [[u * seg + v, u * seg + (v + 1) % seg, (u + 1) * seg + (v + 1) % seg, (u + 1) * seg + v] for u in range(n - 1) for v in range(seg)]
    return outward((V, F + [[n * seg, (v + 1) % seg, v] for v in range(seg)] + [[n * seg + 1, (n - 1) * seg + v, (n - 1) * seg + (v + 1) % seg] for v in range(seg)]))


def dots(k, name, cord, spots, colour, bone, lift=0.0022, surface=None, seg=14):
    """Spots on a long body: (place along it, degrees round, half as long, half as wide) each, in one piece."""
    V, F, Q = [], [], []; th = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    step = lambda q: float(np.interp(q, cord.k, np.linspace(0, cord.L, cord.n)))
    for q, a, l, w in spots:
        o = len(V); s = step(q); r = cord.at(q)[4]
        for f, h in ((0, 1), (0.55, 1), (0.9, 0.8), (1.05, -1)):
            for t in ((0,) if f == 0 else th):
                kk = float(np.interp(s + f * l * math.cos(t), np.linspace(0, cord.L, cord.n), cord.k)); V.append(cord.on(kk, a + math.degrees(f * w * math.sin(t) / r), h * lift)[0]); Q.append(kk)
        f = [[o, o + 1 + j, o + 1 + (j + 1) % seg] for j in range(seg)] + [[o + 1 + seg * g + j, o + 1 + seg * (g + 1) + j, o + 1 + seg * (g + 1) + (j + 1) % seg, o + 1 + seg * g + (j + 1) % seg] for g in range(2) for j in range(seg)]
        X = np.array(V[o:]); n = np.cross(X[1] - X[0], X[1 + seg // 4] - X[0]); F += f if n @ cord.on(q, a)[1] > 0 else [g[::-1] for g in f]
    h = cord.share(np.array(Q)); tint(k, name, (np.array(V), F), np.tile(srgb(colour), (len(V), 1)), bone, share=lambda P: h, surface=surface)


def ropefin(k, W, name, cord, spec, tones, bone=None, bow=0.12, sink=0.4, share=None, **kw):
    """A fin that stands on a long body: rays of (place along it, the tip in the picture x, y, how far nearer the camera)."""
    rays, Q = [], []
    for q, x, y, de in spec:
        c, t, _, _, r = cord.at(q); e = (c - W.o) @ K; tip = W.deep(x, y, e + de); d = tip - c; n = unit(*(d - t * (d @ t))); root = c + n * r * (1 - sink); h = np.linalg.norm(tip - root)
        rays.append([root, root + (tip - root) * 0.33 + n * h * bow, root + (tip - root) * 0.7 + n * h * bow * 0.8, tip]); Q.append(q)
    V, C, x = veil(rays, tones, **{**dict(thick=0.016, nq=9), **kw}); h = share or cord.share(np.interp(x, np.arange(len(Q)), Q))
    tint(k, name, V, C, bone or cord.stops[0][1], share=lambda P: h if isinstance(h, dict) else h(P), surface="skin")


def soft(outline, n=48):
    """An eye's outline from a few points, run smooth."""
    return [tuple(p) for p in spline([(u, v, 0) for u, v in outline], closed=True, n=n)[:, :2]]


def disc(n=28):
    return [(math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


INK = "#16251D"
SKIN = dict(back="#2F774A", flank="#5B8F5D", face="#4F8456", cheek="#74A06D", bar="#CFDF9F", belly="#F4EED0", low="#D8CDA6", lid="#5C9560")
FINS = ("#2F6B52", "#5FA58B", "#9AD0BC", "#3D7F68")
W = Swim(530, 670, 1290, -25, off=(0.0, -0.005, 0.058), tilt=7)
SIZE = 1.05
# the body and the head as one: the picture's top and bottom of each section, half its width
ROWS = [(90, 645, 104, 679, 31), (112, 636, 143, 690, 43), (140, 616, 188, 688, 47), (172, 566, 240, 674, 58), (212, 508, 300, 664, 74), (275, 470, 385, 652, 84), (345, 430, 455, 632, 87), (430, 394, 530, 595, 84), (520, 378, 595, 545, 76),
        (620, 374, 655, 505, 60), (720, 378, 735, 464, 42), (795, 385, 800, 447, 25), (828, 396, 832, 432, 14)]


def gold(u, v):
    """A golden iris in a dark ring, a tall pupil, a glint."""
    c = np.tile(srgb("#EFC865"), (len(u), 1)); q = np.hypot(u, v); c[v > 0.42] = srgb("#C7983F"); c[q > 0.86] = srgb("#7E5A22")
    c[np.hypot((u + 0.04) / 0.44, (v - 0.02) / 0.68) < 1] = srgb("#14231B"); c[np.hypot((u + 0.3) / 0.24, (v - 0.36) / 0.24) < 1] = srgb("#FFFFFF")
    return c


def pike(src, out):
    k = Kit(src, coat="scales"); c = SKIN; hold = W.hold([(330, "head"), (430, "body"), (640, "body"), (800, "tail")]); own = ["head", "body", "tail"]
    k.add("trunk", W.form(ROWS, sq=2.15), c["flank"], "body")
    for s in (1, -1):
        eye = W.at(272, 586, 0.049); q = eye if s > 0 else W.flip(eye)
        k.add(f"socket{s}", ell(q - W.way((1, 0.1, 0), s) * 0.012, (0.027, 0.034, 0.031)), c["lid"], "head")
        B = [W.at(x, y, d) for x, y, d in ((228, 574, 0.043), (246, 551, 0.053), (278, 544, 0.058), (318, 562, 0.06))]
        k.add(f"brow{s}", tube(B if s > 0 else [W.flip(p) for p in B], [0.006, 0.0095, 0.0105, 0.006], seg=10), c["lid"], "head")
        g = W.at(338, 590, 0.052); k.add(f"gill{s}", ell(g if s > 0 else W.flip(g), (0.024, 0.05, 0.05)), c["flank"], "head")
    tree = surface_of(k, 0.004, 4)
    BELLY = [(84, 668), (130, 683), (200, 657), (262, 644), (300, 640), (350, 612), (386, 580), (440, 578), (500, 566), (560, 520), (610, 480), (660, 455), (720, 440), (780, 424), (840, 408)]
    face = W.back(W.at(372, 560))[1]
    up = lambda P: W.back(P)
    top = W.under(tree, [(180, 562), (240, 520), (300, 505), (360, 478), (440, 455), (520, 440), (620, 432), (700, 425), (780, 412), (830, 402)])
    k.paint(lambda P: (1 - top(P, 0.006)) * smoothstep(face + 0.16, face + 0.08, up(P)[:, 1]), c["back"])
    k.paint(lambda P: 0.7 * smoothstep(face - 0.01, face + 0.03, up(P)[:, 1]) * (1 - top(P, 0.02)), c["back"])
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - W.at(352, 598, 0.07)) / (0.045, 0.045, 0.05), axis=1) - 1, 0.3), c["cheek"])
    k.paint(lambda P: 0.75 * inside(np.linalg.norm((P - W.flip(W.at(352, 598, 0.07))) / (0.045, 0.045, 0.05), axis=1) - 1, 0.3), c["cheek"])
    belly = W.under(tree, BELLY); k.paint(lambda P: belly(P), c["belly"])
    low = W.under(tree, [(x, y + d) for (x, y), d in zip(BELLY, (6, 8, 20, 18, 16, 30, 46, 42, 34, 34, 24, 18, 12, 10, 8))]); k.paint(lambda P: 0.6 * low(P, 0.006), c["low"])
    # the bars, dripping down from its back
    for i, path in enumerate(([(338, 440, 5), (368, 455, 9), (392, 480, 7), (405, 516, 6), (404, 522, 2)], [(402, 420, 6), (432, 444, 10), (450, 480, 9), (456, 520, 7), (462, 553, 3)], [(484, 392, 6), (506, 412, 10), (522, 446, 10), (530, 480, 8), (532, 500, 2)],
                              [(514, 388, 5), (530, 408, 8), (540, 435, 3)], [(616, 377, 8), (632, 400, 9), (638, 440, 3)], [(480, 440, 5), (492, 466, 9), (490, 484, 3)], [(576, 438, 4), (582, 465, 6), (580, 488, 2)], [(678, 396, 5), (683, 414, 8), (680, 434, 2)],
                              [(722, 384, 6), (730, 402, 6), (730, 420, 2)], [(772, 388, 5), (776, 400, 5), (775, 410, 2)], [(480, 508, 3), (482, 524, 6), (484, 536, 2)], [(416, 538, 5), (418, 546, 4), (419, 550, 2)], [(518, 503, 4), (520, 520, 6), (519, 535, 2)], [(664, 428, 3), (662, 440, 5), (658, 449, 2)])):
        W.bar(k, tree, f"bar{i}", path, c["bar"], "body", share=hold, lift=0.0024)
    W.line(k, tree, "lips", [(84, 660), (104, 670), (140, 677), (190, 660), (246, 648), (272, 640), (280, 634)], [2.2, 3.6, 3.8, 3.4, 3.8, 1.2], INK, "head")
    W.line(k, tree, "gillline", [(328, 505), (362, 522), (381, 560), (380, 600), (356, 632)], [0.8, 3.0, 4.2, 3.8, 1.0], "#2A5238", "head")
    W.line(k, tree, "nostril", [(139, 655), (146, 652), (153, 655)], [1.6, 4.0, 1.6], INK, "head")
    fin = lambda *a, **kw: W.fin(k, *a, **{**dict(cut=0.06, valley=None, thick=0.0105, nq=9), **kw})
    fin("dorsalfin", [[(588, 392, 0), (640, 332, 0.01), (724, 291, 0.03)], [(632, 392, 0), (686, 330, 0.01), (738, 308, 0.03)], [(676, 394, 0), (722, 346, 0.01), (751, 345, 0.03)], [(716, 396, 0), (735, 374, 0.005), (741, 372, 0.01)]], FINS, "dorsal")
    fin("anal", [[(652, 498, 0), (690, 532, 0.012), (738, 541, 0.03)], [(680, 482, 0), (724, 512, 0.012), (772, 530, 0.03)], [(712, 468, 0), (744, 484, 0.01), (764, 494, 0.02)], [(735, 456, 0), (746, 468, 0.005), (754, 474, 0.01)]], FINS, "body", share=hold)
    fin("pelvic", [[(556, 575, 0.03), (594, 595, 0.05), (650, 604, 0.075)], [(560, 565, 0.032), (604, 568, 0.054), (646, 586, 0.075)], [(566, 556, 0.032), (600, 552, 0.052), (628, 560, 0.066)]], FINS, "body", pair="body", share=hold)
    fin("pectoral", [[(392, 632, 0.05), (440, 685, 0.075), (534, 697, 0.105)], [(396, 622, 0.052), (456, 648, 0.08), (524, 672, 0.106)], [(404, 614, 0.052), (456, 624, 0.076), (494, 640, 0.094)]], FINS, "finR", pair="finL")
    q = lambda x, y, s=0.0: (x, y, s)
    fin("tailup", [[q(800, 400), q(868, 322), q(980, 262)], [q(812, 404), q(884, 332), q(952, 306)], [q(822, 410), q(882, 360), q(926, 344)], [q(828, 414), q(862, 398), q(888, 404)]], FINS, "tailFin", cut=(0.05, 0.22, 0.12))
    fin("taillow", [[q(828, 412), q(862, 410), q(888, 404)], [q(824, 418), q(876, 440), q(914, 466)], [q(814, 424), q(888, 476), q(962, 517)], [q(800, 430), q(850, 486), q(918, 515)]], FINS, "tailFin", cut=(0.1, 0.06, 0.05))
    k.weigh = W.weigh(own, hold)
    build(k, voxel=0.004, smooth=4, band=0.006, wband=0.02)
    E = W.eyes(k, 272, 586, 0.06, (0.93, 0.32, 0.16))
    k.eye_states(lambda st: lay_eyes(k, st, E, (0.0245, 0.0265), disc(), gold, c["lid"], INK, rimwide=1.16, shut=1.0, line=0.17, rings=24, segs=60))
    at_size(k, SIZE); k.export(out)


if __name__ == "__main__":
    pike(*args())
