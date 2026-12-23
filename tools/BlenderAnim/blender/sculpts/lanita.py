# Lanita (Carpathia No. 10023) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/lanita.py -- <the export's Lanita.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10023-Lanita.jpg) and its brief (CP-dex-1-plateau.md, 23): a small
# mountain lamb under a fleece too long for it. The wool parts along its back and hangs down flank, rump and breast in
# broad waved locks that end in round tongues, a second fall of it from neck to shoulders, a mop whose fringe hangs to
# the eyes; a round black face with a soft muzzle, eyes half under the fringe; black ears that hang out sideways and a
# small ringed horn curled over each; a bronze sheep bell at the throat; four short black legs, shaggy at the hoof.
#
# The lot's fleece is here, for Turcanica, Dochita, Babadochia and Mascaron through sibling("lanita"): Fleece, one closed
# skin over rows of rings on which locks are raised as a relief and coloured by their depth, so that wool reads by a few
# long creases and by its hem and never by loose sheets. Also leg, bell, ram (a ringed horn) and black_eye.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, lathe, srgb, smoothstep, unit, spline, outward, sibling, args

ie = sibling("iepurel")
lu, mu = ie.lu, ie.lu.mu
Frame, loft, mix, tint, build, tress = lu.Frame, lu.loft, lu.mix, lu.mu.tint, lu.build, lu.mu.tress

# the wool: its light, its half tone low on the flanks, its shade beside a crease, the crease itself
WOOL = ("#F0E8D3", "#E3D6BA", "#CDBB99", "#9C8765")
FACE, FACE2, LEG, HOOF = "#2F2D31", "#3D3A3E", "#2C2A2D", "#5C524C"
HORN, HORND, EARIN, NOSE, LINE = "#575053", "#2B282A", "#4A4246", "#625A5C", "#7C7470"
BRONZE, BRONZE2, BELLIN, STRAP = "#A9774A", "#C99761", "#33241A", "#4A3A30"


# ==== the fleece =================================================================================================================
def smooth2(A, ru, rv, closed=True):
    """A grid averaged over a window ru by rv cells, round the ring and down it."""
    for r, ax in ((ru, 0), (rv, 1)):
        r = int(round(r))
        if r < 1:
            continue
        B = np.concatenate([A[-r:], A, A[:r]]) if ax == 0 and closed else np.concatenate([A[:, :1]] * r + [A] + [A[:, -1:]] * r, 1)
        c = np.cumsum(np.insert(B, 0, 0, axis=ax), axis=ax); n = 2 * r + 1
        A = (c[n:] - c[:-n]) / n if ax == 0 else (c[:, n:] - c[:, :-n]) / n
    return A


class Lock:
    """One lock of wool: where round the ring it hangs (degrees: 0 the front, 90 the +X side, 180 behind), from q0 to q1 of
    the way down, w half its width, h how thick, waved by wave over a length of long, drifting by lean on its way; round
    (0.5) or drawn out (1) at its end, over the last tip of its length. over: how high it lies on the locks below."""

    def __init__(self, a, q0, q1, w, h, over=0.0, wave=0.0, long=0.2, phase=0.0, lean=0.0, tip=0.09, end=0.55, tone=0.0, curl=0.0):
        self.__dict__.update(locals())


def fall(n, q0, q1, w, h, seed, a0=0.0, a1=360.0, jit=0.22, **kw):
    """n locks set round the ring from a0 to a1 with a little chance in each. q0, q1, w, h: numbers, (low, high) or functions of
    the angle."""
    rs = np.random.RandomState(seed); L = []; step = (a1 - a0) / n
    pick = lambda v, a: v(a) if callable(v) else rs.uniform(*v) if isinstance(v, tuple) else v
    for i in range(n):
        a = a0 + (i + 0.5 + rs.uniform(-jit, jit)) * step
        k = {x: pick(y, a) for x, y in kw.items()}
        k.setdefault("phase", rs.uniform(0, 2 * math.pi)); k.setdefault("tone", rs.uniform(-1, 1))
        L.append(Lock(a % 360, pick(q0, a), pick(q1, a), pick(w, a), pick(h, a), **k))
    return L


class Fleece:
    """A closed skin of wool over rows of rings, from the parting at its top to its hem: rows of (x, y, z, half width, reach to
    the front, reach to the back, how many degrees the ring's front hangs), smooth from row to row. The locks are raised on it
    as one relief, and the hem is cut to the ends of those that hang lowest. put: how its own measures come to the model's."""

    def __init__(self, rows, locks, nu=220, nv=80, sq=2.15, qmin=0.7, put=None, warp=None, tones=WOOL, occ=0.02, low=0.35, floor=0.72, crisp=1.0, ref=None, line=1.0):
        R = np.array([list(r) + [0] * (7 - len(r)) for r in rows], float); m = 97
        t = np.linspace(0, 1, len(R)); tt = np.linspace(0, 1, m); S = spline(np.concatenate([R], 1)[:, :3], n=None, per=16)
        S = np.stack([np.interp(tt, np.linspace(0, 1, len(S)), S[:, i]) for i in range(3)], 1)
        G = []
        for i in (3, 5):
            q = spline(np.stack([R[:, i], R[:, 4 if i == 3 else 6], t], 1), per=16); G.append(np.stack([np.interp(tt, np.linspace(0, 1, len(q)), q[:, j]) for j in range(2)], 1))
        hx, fr, bk, tl = G[0][:, 0], G[0][:, 1], G[1][:, 0], np.radians(G[1][:, 1])
        def ring(a, i):
            """Places at angles a (radians) on the fine row i, both arrays of one shape."""
            s, c = np.sin(a), np.cos(a); s, c = np.sign(s) * np.abs(s) ** (2 / sq), np.sign(c) * np.abs(c) ** (2 / sq)
            f = np.interp(i, np.arange(m), fr); b = np.interp(i, np.arange(m), bk); T = np.interp(i, np.arange(m), tl); d = np.where(c > 0, f, b) * c
            P = np.stack([np.interp(i, np.arange(m), S[:, j]) for j in range(3)], -1)
            P = P + np.stack([np.interp(i, np.arange(m), hx) * s, -d * np.cos(T), -d * np.sin(T)], -1)
            return warp(P) if warp else P
        # the ring's own measure: lengths round its widest row, the columns evenly on it
        w = int(np.argmax(hx + (fr + bk) / 2)) if ref is None else ref; a = np.linspace(0, 2 * math.pi, 1441); L = ring(a, np.full(a.shape, float(w)))
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); self.per = s[-1]
        self._a, self._s = a, s
        sj = (np.arange(nu) + 0.5) / nu * self.per; aj = np.interp(sj, s, a)
        # each column's length down it
        fine = np.arange(m, dtype=float); C = ring(np.repeat(aj[:, None], m, 1), np.repeat(fine[None], nu, 0))
        D = np.concatenate([np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(C, axis=1), axis=2), 1)], 1); self.len = D[:, -1]
        lj = smooth2(self.len[:, None], 6, 0)[:, 0]
        def field(q, sj=sj, lj=lj):
            """At shares q (nu x any) down the columns: height, how far over the next lock (a crease is where two are level), tone,
            and whether any lock is there."""
            H = np.zeros(q.shape); H2 = np.zeros(q.shape); X = np.zeros(q.shape); K = np.zeros(q.shape); on = np.zeros(q.shape, bool)
            for k in locks:
                d0 = k.q1 - k.q0; t = (q - k.q0) / d0; c = np.interp(math.radians(k.a), a, s); y = q * lj[:, None]
                x = sj[:, None] - (c + k.lean * t + k.wave * np.sin(y / k.long * 2 * math.pi + k.phase) + k.curl * np.clip(1 - (k.q1 - q) * lj[:, None] / max(k.tip * 1.4, 1e-6), 0, 1) ** 2); x = (x + self.per / 2) % self.per - self.per / 2
                e = np.clip((k.q1 - q) * lj[:, None] / k.tip, 0, 1); W = k.w * np.where(e < 1, np.sin(e * math.pi / 2) ** (k.end * 2 if k.end > 0.5 else 1) if k.end > 0.5 else np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)), 1.0)
                z = np.abs(x) / np.maximum(W, 1e-9); ok = (t >= 0) & (e > 0) & (z < 1); p = np.where(ok, 1 - z ** 2, 0) ** 0.55
                h = np.where(ok, k.over + k.h * p * (0.45 + 0.55 * np.clip(t, 0, 1)), 0); new = ok & (h > H)
                H2 = np.where(new, H, np.maximum(H2, h)); H = np.where(new, h, H); X = np.where(new, k.h, X); K = np.where(new, k.tone, K); on |= ok
            return H, np.where(on, np.clip((H - H2) / np.maximum(X, 1e-9) + 1.2 * line * smoothstep(0.16, 0.05, q), 0, 1), 0), K, on
        qs = np.linspace(0, 1, 260); on = field(np.repeat(qs[None], nu, 0))[3]
        qe = np.where(on.any(1), qs[259 - on[:, ::-1].argmax(1)], qmin); qe = np.maximum(qe, qmin); qe = smooth2(qe[:, None], 1, 0)[:, 0]
        v = np.linspace(0, 1, nv); q = qe[:, None] * v[None]
        I = np.stack([np.interp(q[j] * D[j, -1], D[j], fine) for j in range(nu)]); P = ring(np.repeat(aj[:, None], nv, 1), I)
        # which way the skin faces, smoothed so that the relief stands straight
        Q = np.concatenate([P[-2:], P, P[:2]]); N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[2:-2]
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); mid = P.mean((0, 1)); N *= 1 if (((P - mid) * N).sum(2)).mean() > 0 else -1
        N = np.stack([smooth2(N[..., i], 4, 2) for i in range(3)], -1); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
        # the relief asked three times as finely each way and brought down, so that no crease breaks into steps
        g = 3; sf = (np.arange(nu * g) + 0.5) / (nu * g) * self.per; z = lambda y: np.interp(sf, np.concatenate([[sj[-1] - self.per], sj, [sj[0] + self.per]]), np.concatenate([[y[-1]], y, [y[0]]]))
        vf = np.clip((np.arange(nv * g) - (g - 1) / 2) / g / (nv - 1), 0, 1); Hf, Xf, Kf, _ = field(z(qe)[:, None] * vf[None], sf, z(lj)); down = lambda A: A.reshape(nu, g, nv, g).mean((1, 3))
        H, X, K = down(Hf), down(np.minimum(Xf, 1)), down(Kf); cu, cv = self.per / nu, lj.mean() * qe.mean() / nv
        H = smooth2(H, 0.6 / crisp, 0.6 / crisp); hem = np.clip((1 - v) * nv / 2.5, 0, 1)[None]; H = H * (0.35 + 0.65 * hem)
        deep = np.clip((smooth2(H, occ / cu, occ / cv) - H) / max(k.h for k in locks) * 2.2, 0, 1)
        self.P, self.N, self.H, self.q, self.sj, self.aj, self.qe = P, N, H, q, sj, aj, qe
        O = P + N * H[..., None]
        T = [srgb(c) for c in tones]; big = v[None] * np.ones(q.shape)
        c = np.tile(T[0], (nu * nv, 1)); f = lambda z: z.ravel()
        c = mix(c, T[1], f(np.clip(0.28 + 0.34 * K, 0, 1) * 0.6 + 0.75 * smoothstep(1 - low, 1.0, big)))
        c = mix(c, T[2], f(np.maximum(smoothstep(0.62 * line, 0.3 * line, X), smoothstep(0.18, 0.5, deep)) * floor)); c = mix(c, T[3], f(np.maximum(smoothstep(0.32 * line, 0.14 * line, X), smoothstep(0.5, 0.95, deep)) * 0.95))
        # closed below: turned in at the hem, up inside it, and across; closed above across the parting
        ax = P.mean(0)[None]; inn = P[:, -1] - N[:, -1] * 0.5 * max(k.h for k in locks) + (0, 0, 0.0); j = int(nv * 0.8); up = ax[:, -1] + (P[:, j] - ax[:, j]) * 0.86; up[:, 2] = P[:, j, 2]; mid_ = ax[:, j] + (up - ax[:, j]) * 0.05
        X_ = np.concatenate([O, inn[:, None], up[:, None], mid_[:, None]], 1); nn = nv + 3; idx = np.arange(nu * nn).reshape(nu, nn); c = np.concatenate([c.reshape(nu, nv, 3), np.tile(T[2], (nu, 1, 1)) * 0.9, np.tile(T[3] * 0.6, (nu, 2, 1))], 1).reshape(-1, 3)
        A = np.roll(idx, -1, 0); F = np.stack([idx[:, :-1], idx[:, 1:], A[:, 1:], A[:, :-1]], -1).reshape(-1, 4).tolist(); h = nu // 2
        for z, turn in ((0, 1), (nn - 1, -1)):
            F += [[idx[i, z], idx[i + 1, z], idx[nu - 2 - i, z], idx[nu - 1 - i, z]][::turn] for i in range(h - 1)]
        V = X_.reshape(-1, 3); self.put = put or (lambda V: V)
        self.shape, self.C = outward((self.put(V), F)), c

    def at(self, a, q, lift=0.0, soft=2):
        """The place on the wool at angle a (degrees) and share q of the way down, lift over the ridges round it."""
        a, q = np.broadcast_arrays(np.radians(np.asarray(a, float)) % (2 * math.pi), np.asarray(q, float)); nu, nv = self.q.shape; H = self.H
        for _ in range(soft):
            H = np.maximum.reduce([H, np.roll(H, 1, 0), np.roll(H, -1, 0)])
        if soft:
            H = smooth2(H, soft + 1, soft + 1)
        o = []
        for x, y in zip(a.ravel(), q.ravel()):
            i = np.interp(x, self.aj, np.arange(nu)); i0 = int(i) % nu; i1 = (i0 + 1) % nu; g = i - int(i); w = []
            for j in (i0, i1):
                z = np.clip(np.interp(y, self.q[j], np.arange(nv)), 0, nv - 1.001); k = int(z); e = z - k; O = self.P[j] + self.N[j] * (H[j] + lift)[:, None]; w.append(O[k] * (1 - e) + O[k + 1] * e)
            o.append(w[0] * (1 - g) + w[1] * g)
        return self.put(np.array(o)).reshape(a.shape + (3,))

    def lay(self, k, name, bone, share=None, surface="fur"):
        tint(k, name, self.shape, self.C, bone, share=share, surface=surface); return self


# ==== the sheep's own parts =====================================================================================================
def leg(k, T, name, s, rows, r, foot, bone, colour=LEG, hoof=HOOF, tufts=True, h=0.05):
    """A leg: rows of (x, y, z, half width, ahead, behind) down to the fetlock, the fur hanging over a cloven hoof at foot."""
    k.add(name, T.put(loft([((x * s, y, z), w, a, b) for x, y, z, w, a, b in rows], (0, 1, 0))), colour, bone)
    x, y = foot; g = r / 0.043
    for i in (1, -1):
        R = [((x * s + i * r * a, y - r * l, z * h), r * w, r * f, r * b) for a, l, z, w, f, b in ((0.56, 0.24, 0.0, 0.53, 1.14, 0.9), (0.54, 0.15, 0.4, 0.5, 1.0, 0.86), (0.48, 0.02, 0.8, 0.43, 0.82, 0.8), (0.46, -0.02, 1.0, 0.4, 0.76, 0.76))]
        V, F = loft(R, (0, 1, 0), per=3, seg=18, sq=2.5); V[:, 2] = np.clip(V[:, 2], 0, h); k.add(f"{name}hoof{i}", T.put((V, F)), hoof, bone, fuse=False, surface="shell")
    if tufts:
        for i, a in enumerate((-70, -25, 20, 65, 120, 180, 240)):
            d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a)), 0]); p = np.array([x * s, y + r * 0.1, h * 1.25]) + d * r * 0.55
            k.add(f"{name}tuft{i}", T.put(tress([p + (0, 0, h * 0.4), p + d * r * 0.25, p + d * r * 0.5 - (0, 0, h * (0.62 + 0.14 * (i % 2)))], [r * 0.34, r * 0.42, r * 0.1], d, 0.6, seg=8, per=3)[0]), colour, bone)


def bell(k, name, top, down, h, r, bone, colours=(BRONZE, BRONZE2, BELLIN), share=None, band=None):
    """A sheep bell hanging from top along down: a shouldered body flared to a rolled lip, a loop above it, its tongue below."""
    d = unit(*down); c = np.array(top, float); seg = 22
    V, F = lathe(c, d, [(0, 0), (r * 0.42, 0.0), (r * 0.62, h * 0.07), (r * 0.7, h * 0.22), (r * 0.76, h * 0.55), (r * 0.9, h * 0.82), (r * 1.04, h * 0.95), (r * 1.02, h), (r * 0.84, h), (r * 0.74, h * 0.8), (0, h * 0.74)], seg=seg)
    z = (V - c) @ d; rad = np.linalg.norm((V - c) - z[:, None] * d, axis=1); C = np.tile(srgb(colours[0]), (len(V), 1)); C = mix(C, colours[1], ((z > h * 0.93) | (z < h * 0.1)) * 1.0); C[(z > h * 0.72) & (rad < r * 0.86) & ((z < h * 0.815) | (rad < r * 0.845) & (z > h * 0.99))] = srgb(colours[2])
    tint(k, name, (V, F), C, bone, share=share, surface="metal"); a = unit(*np.cross(d, (0.8, 0.5, 0.1)))
    for tag, shp, col in ((("loop"), tube([c + a * r * 0.24 + d * h * 0.03, c + a * r * 0.24 - d * h * 0.12, c - d * h * 0.2, c - a * r * 0.24 - d * h * 0.12, c - a * r * 0.24 + d * h * 0.03], [r * 0.12] * 5, seg=7, per=3), colours[0]), ("tongue", ell(c + d * h * 1.04, (r * 0.26,) * 3, sub=2), colours[0])):
        V, F = outward(shp); tint(k, name + tag, (V, F), np.tile(srgb(col), (len(V), 1)), bone, share=share, surface="metal")


def ram(k, name, P, R, bone, rings=9, flat=0.82, colours=(HORN, HORND), upto=0.8, axis=None, share=None):
    """A ram's horn along P: heavy at its root, ringed across by painted grooves, drawn to a point."""
    V, t, u = tress(P, np.interp(np.linspace(0, 1, 61), np.linspace(0, 1, len(R)), R), axis, flat, seg=16, per=8)
    w = np.abs(((t / upto * rings) % 1.0) - 0.5) * 2; g = smoothstep(0.66, 0.86, w) * (t < upto) * (t > 0.02); C = mix(np.tile(srgb(colours[0]), (len(t), 1)), colours[1], np.maximum(g, smoothstep(0.86, 1.0, t) * 0.6))
    tint(k, name, V, C, bone, surface="shell", share=share)


def black_eye(iris, irisd, pupil="#151214", white=None):
    """An eye on a black face, u outward: a warm iris, a round pupil, one glint high toward the nose."""
    I, D, B = srgb(iris), srgb(irisd), srgb(pupil)
    def look(u, v):
        c = mix(np.tile(I, (len(u), 1)), D, smoothstep(-0.75, 0.1, v)); c = mix(c, B, np.maximum(smoothstep(0.86, 0.95, np.hypot(u, v)), smoothstep(0.05, 0.6, v)))
        if white:
            c = mix(c, white, smoothstep(0.02, -0.02, v + 0.62 - 0.5 * np.abs(u)) * (np.hypot(u, v) < 0.94))
        c[np.hypot((u + 0.04) / 0.56, (v - 0.08) / 0.62) < 1] = B
        c[np.hypot((u + 0.28) / 0.23, (v - 0.34) / 0.25) < 1] = (0.97, 0.96, 0.93)
        return c
    return look


ROUND = [(math.cos(t) * (1.0 if math.cos(t) > 0 else 1.1), math.sin(t) * (0.92 if math.sin(t) > 0 else 0.96)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def lips(k, F, tree, r=0.03, split=(-0.6, -0.68, -0.76), line=((0.0, -0.76), (0.12, -0.84), (0.27, -0.86), (0.4, -0.78)), ink="#5A5455"):
    """The split under the nose and the mouth's two quiet curves."""
    k.add("split", tube([ie.cast(tree, F, 0, z) for z in split], [r * F.g] * 3, seg=6, per=3), ink, "head", fuse=False)
    L = spline([(x, 0, z) for x, z in line], n=11)[:, [0, 2]]
    for s in (1, -1):
        k.add(f"mouth{s}", tube([ie.cast(tree, F, s * x, z) for x, z in L], [r * F.g] * (len(L) - 1) + [r * F.g * 0.5], seg=6, per=1), ink, "head", fuse=False)


# ==== Lanita =====================================================================================================================
# Skeleton: body (0, 0.01, 0.28), head (0, -0.15, 0.32), ears (+-0.07, -0.2, 0.34), legs (+-0.075, -0.1 and 0.1, 0.17).
VOXEL, SMOOTH, YAW = 0.0058, 3, -6


def fleece(k, T, tones=WOOL):
    rows = [(0, 0.03, 0.372, 0.01, 0.12, 0.13), (0, 0.03, 0.366, 0.055, 0.16, 0.165), (0, 0.03, 0.335, 0.108, 0.195, 0.198), (0, 0.03, 0.28, 0.142, 0.215, 0.216), (0, 0.03, 0.2, 0.156, 0.222, 0.222), (0, 0.03, 0.12, 0.154, 0.218, 0.218), (0, 0.03, 0.05, 0.148, 0.21, 0.21)]
    L = fall(17, 0.0, (0.86, 0.97), 0.052, 0.021, 3, wave=(0.008, 0.014), long=(0.17, 0.24), tip=0.05, end=0.62)
    L += fall(12, 0.0, (0.55, 0.76), 0.05, 0.02, 5, a0=8, a1=368, over=0.014, wave=(0.01, 0.017), long=(0.14, 0.2), tip=0.05, end=0.62, lean=(-0.03, 0.03))
    L += fall(8, 0.0, (0.34, 0.5), 0.05, 0.019, 8, a0=20, a1=380, over=0.026, wave=(0.01, 0.016), long=(0.14, 0.2), tip=0.06, end=0.62, lean=(-0.04, 0.04))
    Fleece(rows, L, nu=224, nv=76, qmin=0.8, put=lambda V: T.put((V, 0))[0], tones=tones).lay(k, "fleece", "body")
    # the neck's own fall, over shoulders and breast
    rows = [(0, -0.13, 0.43, 0.03, 0.03, 0.03, 0), (0, -0.135, 0.415, 0.085, 0.08, 0.085, 8), (0, -0.142, 0.365, 0.122, 0.112, 0.125, 14), (0, -0.142, 0.3, 0.142, 0.132, 0.14, 14), (0, -0.135, 0.225, 0.157, 0.142, 0.15, 10), (0, -0.125, 0.14, 0.166, 0.142, 0.15, 5)]
    L = fall(12, 0.0, lambda a: 0.93 - 0.1 * abs(math.sin(math.radians(a))) - 0.14 * (math.cos(math.radians(a)) < -0.2), 0.05, 0.019, 11, wave=(0.007, 0.012), long=(0.17, 0.22), tip=0.05, end=0.5)
    L += fall(9, 0.0, lambda a: 0.62 - 0.08 * (math.cos(math.radians(a)) < 0), 0.047, 0.018, 13, a0=20, a1=380, over=0.012, wave=(0.007, 0.012), long=(0.16, 0.2), tip=0.05, end=0.62)
    neck = Fleece(rows, L, nu=170, nv=66, qmin=0.6, put=lambda V: T.put((V, 0))[0], tones=tones, low=0.25)
    neck.lay(k, "ruff", "body", share=lambda P: (lambda w: {"head": 0.55 * w, "body": 1 - 0.55 * w})(smoothstep(0.28, 0.42, P[:, 2])))
    return neck


def lanita(src, out, tones=WOOL):
    k = Kit(src, coat="fur"); T = ie.Turn(YAW)
    # the legs, one of each pair ahead
    for s, b, fy, hy in ((1, "R", 0.012, -0.012), (-1, "L", -0.022, 0.024)):
        for tag, y, d in (("leg", -0.115, fy), ("hind", 0.13, hy)):
            x = 0.074
            leg(k, T, f"{tag}{b}", s, [(x, y, 0.19, 0.04, 0.045, 0.045), (x, y + d * 0.4, 0.13, 0.034, 0.036, 0.038), (x + 0.002, y + d * 0.8, 0.085, 0.029, 0.031, 0.032), (x + 0.003, y + d, 0.055, 0.028, 0.029, 0.029)], 0.032, (x + 0.003, y + d), f"{tag}{b}", h=0.036)
    F = Frame(k, T(0.0, -0.21, 0.366), 0.074, yaw=-15, pitch=-2)
    F.add("skull", ell((0, 0.1, 0.05), (0.98, 1.0, 1.0)), FACE)
    F.add("neck", tube([(0, 0.3, -0.2), (0, 1.0, -0.9)], [0.8, 0.9]), FACE)
    F.add("bridge", loft([((0, -0.55, 0.05), 0.62, 0.6, 0.42), ((0, -0.95, -0.12), 0.52, 0.5, 0.34), ((0, -1.3, -0.3), 0.47, 0.42, 0.3), ((0, -1.5, -0.42), 0.4, 0.34, 0.24)], (0, 0, 1)), FACE)
    F.add("cheek", ell((0.42, -0.42, -0.34), (0.46, 0.5, 0.42)), FACE, both=True)
    F.add("lip", ell((0.17, -1.5, -0.62), (0.25, 0.24, 0.19)), FACE2, both=True)
    F.add("chin", ell((0, -1.36, -0.78), (0.26, 0.26, 0.16)), FACE2)
    fur = lu.Fur(k, VOXEL, SMOOTH, 1)
    F.add("nose", outward(ell((0, -1.75, -0.36), (0.23, 0.1, 0.13), sub=3, deform=lambda V: V * np.stack([1 + 0.5 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    lips(k, F, fur.tree)
    # ears that hang out sideways, a ringed horn curled over each
    for s in (1, -1):
        A = [(s * x, y, z) for x, y, z in ((1.0, 0.0, 0.12), (1.5, -0.1, 0.1), (2.0, -0.18, -0.1), (2.36, -0.22, -0.34))]; n = F.way((s * 0.1, -0.9, 0.35)); b = "earR" if s > 0 else "earL"
        k.add(f"ear{s}", tress([F.at(p) for p in A], [q * F.g for q in (0.2, 0.36, 0.34, 0.03)], n, 0.42, seg=14)[0], FACE, b, fuse=False)
        k.add(f"earin{s}", tress([F.at(p) + n * 0.075 * F.g for p in A], [q * F.g for q in (0.1, 0.23, 0.2, 0.01)], n, 0.42, seg=12)[0], EARIN, b, fuse=False)
        P = [(s * (1.12 + 0.5 * u + 0.08 * math.sin(3 * u)), 0.12 - 0.62 * (1 - 0.35 * u) * math.sin(th), 0.62 + 0.62 * (1 - 0.35 * u) * math.cos(th)) for u, th in ((u, math.radians(35 - 330 * u)) for u in np.linspace(0, 1, 12))]
        ram(k, f"horn{s}", [F.at(p) for p in P], [q * F.g for q in (0.3, 0.31, 0.28, 0.22, 0.13, 0.03)], "head", rings=9)
    # the mop: short over the brow, long over the cheeks
    def end(a):
        c = math.cos(math.radians(a)); return 0.46 + 0.0 * c if c > 0.86 else 0.5 if c > 0.62 else 0.86 if c > -0.3 else 0.9
    rows = [(0, 0.1, 1.62, 0.12, 0.1, 0.1), (0, 0.08, 1.56, 0.55, 0.5, 0.55), (0, 0.08, 1.3, 1.04, 0.98, 1.06), (0, 0.1, 0.86, 1.32, 1.28, 1.3), (0, 0.14, 0.3, 1.38, 1.3, 1.32), (0, 0.2, -0.35, 1.3, 1.12, 1.2), (0, 0.24, -0.9, 1.16, 0.98, 1.05)]
    L = [Lock(a, 0.0, q, w, 0.2, wave=0.05, long=1.4, phase=p, tip=0.5, end=0.7, tone=t, lean=l) for a, q, w, p, t, l in
         ((-57, 0.8, 0.5, 0, 0.1, 0.0), (-41, 0.62, 0.36, 0, 0.4, 0.0), (-23, 0.535, 0.36, 1, -0.6, 0.0), (-6, 0.55, 0.34, 2, 0.3, 0.04), (10, 0.5, 0.33, 3, -0.4, 0.0), (26, 0.56, 0.38, 4, 0.5, -0.0), (43, 0.6, 0.38, 5, -0.2, 0.0), (58, 0.76, 0.4, 0, 0.1, 0.0))]
    L += [Lock(a, 0.0, q, 0.5, 0.2, wave=0.07, long=1.5, phase=a, tip=0.6, end=0.6, tone=t) for a, q, t in ((72, 0.88, 0.2), (92, 0.93, -0.5), (118, 0.86, 0.4), (143, 0.92, -0.2), (168, 0.88, 0.5), (192, 0.92, -0.6), (217, 0.88, 0.1), (242, 0.92, 0.6), (268, 0.87, -0.3), (294, 0.88, 0.3))]
    L += [Lock(a, 0.0, q, 0.42, 0.17, over=0.13, wave=0.06, long=1.3, phase=a, tip=0.5, end=0.7, tone=t, lean=l) for a, q, t, l in ((-16, 0.36, 0.7, -0.1), (18, 0.38, 0.0, 0.12), (75, 0.42, -0.4, 0.1), (130, 0.5, 0.4, 0), (182, 0.46, 0.0, 0), (232, 0.5, 0.6, 0), (288, 0.42, -0.2, -0.1))]
    Fleece(rows, L, nu=150, nv=52, qmin=0.5, put=lambda V: V * F.g @ F.M.T + F.c, tones=tones, occ=0.25, low=0.1, line=0.55).lay(k, "mop", "head")
    neck = fleece(k, T, tones)
    # the strap low on the breast, its ends gone under the cheek's locks, and the bell on it
    wool = lambda Q: (lambda w: {"head": 0.55 * w, "body": 1 - 0.55 * w})(smoothstep(0.28, 0.42, Q[:, 2]))      # as the ruff they lie on
    down = lambda a: 0.76 - (0.15 if a < 0 else 0.2) * abs(a / 42) ** 1.7
    P = [neck.at(a, down(a), 0.004 - 0.02 * smoothstep(36, 44, abs(a))) for a in range(-40, 45, 4)]
    for i, (a, w) in enumerate(((-43, 0.03), (44, 0.034))):
        Q = [neck.at(a, down(a) + d, l) for d, l in ((-0.2, -0.008), (-0.11, 0.004), (-0.01, 0.01), (0.08, 0.009), (0.13, 0.004))]; n = unit(*(Q[2] - neck.at(a, down(a), -0.05)))
        V, t, u = tress(Q, [w * 0.7, w, w * 1.05, w * 0.72, 0.003], n, 0.42, seg=14); tint(k, f"tuck{i}", V, mix(mix(np.tile(srgb(tones[0]), (len(t), 1)), tones[1], smoothstep(0.55, 1.0, t) * 0.8), tones[2], smoothstep(0.82, 1.0, np.abs(u)) * 0.6), "body", share=wool, surface="fur")
    SV, SF = outward(tube(P, [0.0085] * len(P), seg=8, per=2))
    tint(k, "strap", (SV, SF), np.tile(srgb(STRAP), (len(SV), 1)), "body", share=wool, surface="skin")
    c = neck.at(2, 0.77, 0.014); bell(k, "bell", c, unit(*T.way(0, -0.12, -1)), 0.066, 0.029, "body", share=wool)
    build(k, None, voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.03)
    lu.eyes(k, F, (0.5, -0.82, 0.02), (0.55, -0.83, 0.1), (0.29, 0.27), ROUND, black_eye("#A87C66", "#5E4034"), FACE, LINE, up=(0, 0, 1), line=0.17, lift=0.003)
    k.export(out)


if __name__ == "__main__":
    lanita(*args())
