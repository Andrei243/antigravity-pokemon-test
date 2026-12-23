# Dochita (Carpathia No. 10205) sculpted from nothing on the skeleton and clips of the game's own export of it:
#   blender --background --factory-startup --python sculpts/dochita.py -- <the export's Dochita.glb> <out.glb>
# From its picture (docs/art/reference/gemini/carpathia/10205-Dochita.jpg) and its brief (CP-dex-4-folk-and-legends.md,
# 205): the cold's little old woman, a bundle of sheepskins with only a frosty nose and two dark eyes between them. A great
# white shawl goes over the head as a hood, comes round from the shoulder, crosses the breast and hangs its end; inside it a
# roll of cream fleece is a fringe over the brow and a muffler over the chin; under it three cream coats, one over the
# other, icicles at their hems; a wide sleeve with a blue hand in it, and a crooked staff grown with frost in the other.
#
# The old women's frame is here (babadochia.py through sibling("dochita")): Puffed, a skin of fleece over any ring-shaped or
# rolled form, its curls a shallow relief that breaks the outline in scallops and leaves the middle calm; coat, roll, arch,
# icicle, crook. All places are Dochita's and grow by S.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, srgb, smoothstep, unit, spline, frames, outward, sibling, args

la = sibling("lanita")
ie, lu, mix, tint, tress, smooth2 = la.ie, la.lu, la.mix, la.tint, la.tress, la.smooth2

# light, half tone, shade, crease
SNOW = ("#E6F0F8", "#CDDEEE", "#A9C1DD", "#7893BC")
CREAM = ("#F1E9D8", "#E4D8C2", "#C7B9A4", "#978873")
DEEP = ("#DDD6CA", "#CBC5BD", "#A9A5A6", "#7D7A82")
SKIN, SKIN2, NOSE, HAND, HOOF = "#C6DAF0", "#A9C6E8", "#5D8FCB", "#B4CCE8", "#8FB0D8"
ICE, ICE2, FROST = "#8FC6E8", "#D8F0FA", "#EDF6FB"
WOOD, WOODD = "#8B7A69", "#5C4F45"
INK, LID = "#1B2B3C", "#8FA9CC"


# ==== fleece in curls ===========================================================================================================
class Puffed:
    """Fleece on a grid of places G (round x along), closed round: curls of radius r set about it, amp high, their outline
    scalloped and the creases between them faint; darker underneath and toward low (shares along from which it shades)."""

    def __init__(self, G, r, amp, seed, tones, crease=0.55, under=0.6, dark=None, ends=(True, True), hem=0.0, rim=0.0):
        nu, nv = G.shape[:2]; Q = np.concatenate([G[-2:], G, G[:2]]); N = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))[2:-2]; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
        ax = G.mean(0)[None]; N *= 1 if ((G - ax) * N).sum(2).mean() > 0 else -1; N = np.stack([smooth2(N[..., i], 3, 2) for i in range(3)], -1); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
        # the curls' middles: spread by chance, none nearer another than a radius and a bit
        rs = np.random.RandomState(seed); P = G.reshape(-1, 3); order = rs.permutation(len(P)); S = np.zeros((0, 3))
        for i in order:
            if not len(S) or ((S - P[i]) ** 2).sum(1).min() > (r * 1.5) ** 2:
                S = np.vstack([S, P[i]])
        R = r * rs.uniform(1.05, 1.4, len(S)); D = np.linalg.norm(P[:, None] - S[None], axis=2) / R[None]; H = np.clip(1 - D ** 2, 0, 1) ** 0.8; o = np.sort(H, axis=1)
        h, m = o[:, -1].reshape(nu, nv), (o[:, -1] - o[:, -2]).reshape(nu, nv); h = smooth2(h, 0.6, 0.6); T = [srgb(c) for c in tones]
        O = G + N * (h * amp)[..., None]; C = np.tile(T[0], (nu * nv, 1)); f = lambda z: np.asarray(z).ravel(); nz = N[..., 2]
        t = np.linspace(0, 1, nv)[None] * np.ones((nu, 1)); C = mix(C, T[1], f(smoothstep(0.15, -0.25, nz) * under + (dark(t) if dark else 0)))
        some = smooth2(rs.uniform(0, 1, (nu, nv)), nu * 0.05, nv * 0.06); some = (some - some.min()) / np.ptp(some)                      # only some creases are drawn, in runs
        line = smoothstep(0.3, 0.08, smooth2(m, 0.6, 0.6)) * smoothstep(0.3, 0.55, some) * crease; C = mix(C, T[2], f(np.maximum(line, smoothstep(-0.2, -0.6, nz) * under)))
        if rim:                                                              # a roll is shaded where it goes down beside its neighbour
            x = np.abs(np.cos(np.linspace(0, 2 * math.pi, nu, endpoint=False)))[:, None] * np.ones((1, nv)); C = mix(C, T[2], f(smoothstep(0.7, 0.88, x)) * rim); C = mix(C, T[3], f(smoothstep(0.9, 0.97, x)) * rim)
        C = mix(C, T[3], f(np.maximum(line * smoothstep(0.62, 0.8, some), hem * smoothstep(0.965, 1.0, t)))); C = C.reshape(nu, nv, 3)
        self.O, self.N, self.G = O, N, G; X, K = [O], [C]
        for j, side in ((0, -1), (nv - 1, 1)):
            c = O[:, j].mean(0)[None]; E = np.repeat(c, nu, 0) + (O[:, j] - c) * 0.02; X.insert(0 if side < 0 else len(X), E[:, None]); K.insert(0 if side < 0 else len(K), C[:, j:j + 1])
        X, K = np.concatenate(X, 1), np.concatenate(K, 1); nn = X.shape[1]; idx = np.arange(nu * nn).reshape(nu, nn); A = np.roll(idx, -1, 0)
        F = np.stack([idx[:, :-1], idx[:, 1:], A[:, 1:], A[:, :-1]], -1).reshape(-1, 4).tolist(); V = X.reshape(-1, 3); V = np.vstack([V, X[:, 0].mean(0), X[:, -1].mean(0)]); K = np.vstack([K.reshape(-1, 3), K[0, 0], K[0, -1]]); z = nu * nn
        F += [[z, idx[i, 0], A[i, 0]] for i in range(nu)] + [[z + 1, A[i, -1], idx[i, -1]] for i in range(nu)]
        self.shape, self.C = outward((V, F)), K

    def lay(self, k, name, bone="body", share=None):
        tint(k, name, self.shape, self.C, bone, share=share, surface="fur"); return self


def rings(rows, nu, nv, sq=2.0):
    """A grid over rows of (x, y, z, half width, reach ahead, reach behind), smooth from one to the next, evenly by length."""
    R = spline(np.array(rows, float)[:, :3], per=12); W = spline(np.array(rows, float)[:, 3:6], per=12); s = np.concatenate([[0], np.cumsum(np.hypot(np.linalg.norm(np.diff(R, axis=0), axis=1), np.abs(np.diff(W[:, 0]))))]); q = np.linspace(0, s[-1], nv)
    R = np.stack([np.interp(q, s, R[:, i]) for i in range(3)], 1); W = np.stack([np.interp(q, s, W[:, i]) for i in range(3)], 1); a = np.linspace(0, 2 * math.pi, nu, endpoint=False); S, C = np.sin(a), np.cos(a); S, C = np.sign(S) * np.abs(S) ** (2 / sq), np.sign(C) * np.abs(C) ** (2 / sq)
    return R[None] + np.stack([S[:, None] * W[None, :, 0], -np.where(C > 0, 1, 0)[:, None] * C[:, None] * W[None, :, 1] - np.where(C > 0, 0, 1)[:, None] * C[:, None] * W[None, :, 2], np.zeros((nu, nv))], -1)


def rolled(path, wide, thick, nu, nv, face=(0, -1, 0), o=None):
    """A grid round a roll of cloth along path: wide across and thick toward face at shares along it (its ends drawn round);
    face a direction, or o a place it turns its back on."""
    P = spline(path, n=nv); q = np.linspace(0, 1, nv); I = lambda v: np.interp(q, np.linspace(0, 1, len(v)), v) if np.ndim(v) else np.full(nv, float(v)); W, H = I(wide), I(thick)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); e = np.minimum(L, L[-1] - L); g = np.sqrt(np.clip(1 - np.clip(1 - e / (np.maximum(W, H) * 0.9), 0, 1) ** 2, 0.0004, 1))
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); B = P - np.array(o, float) if o is not None else np.tile(np.array(face, float), (nv, 1)); B = B - T * (B * T).sum(1)[:, None]; B /= np.linalg.norm(B, axis=1, keepdims=True); A = np.cross(B, T)
    a = np.linspace(0, 2 * math.pi, nu, endpoint=False)[:, None, None]; return P[None] + np.cos(a) * A[None] * (W * g)[None, :, None] + np.sin(a) * B[None] * (H * g)[None, :, None]


# ==== the old women's things ====================================================================================================
def icicle(top, L, r, seed=0):
    """An icicle: a drop of ice with a swollen root, drawn out crooked to a point."""
    rs = np.random.RandomState(seed); p = np.array(top, float); b = rs.uniform(-0.06, 0.06, 2) * L; q = np.array([0, 0.25, 0.5, 0.75, 1.0])
    return tress([p + (b[0] * t * t, b[1] * t * t, r * 0.7 - (L + r * 0.7) * t) for t in q], [r, r * 0.92, r * 0.66, r * 0.4, 0.0012], None, 1.0, seg=8, per=2)


def ice(k, name, spots, bone="body", share=None):
    """Icicles run into one piece: spots of (top, length, radius)."""
    S, C = [], []
    for i, (p, L, r) in enumerate(spots):
        (V, F), t, u = icicle(p, L, r, i); S.append((V, F)); C.append(mix(mix(np.tile(srgb(ICE), (len(V), 1)), ICE2, smoothstep(0.35, 0.05, t)), "#C9E9F8", smoothstep(0.55, 0.95, u)))
    tint(k, name, lu.mu.join(S), np.concatenate(C), bone, share=share, surface="shell")


def under(p, a, lift=0.0):
    """The lowest place of a coat's hem at angle a (degrees, 0 the front, 90 the +X side)."""
    d = np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))]); nu, nv = p.O.shape[:2]; O = p.O[:, int(nv * 0.6):].reshape(-1, 3); c = p.G.mean((0, 1)); w = (O - c)[:, :2]; w = w / np.linalg.norm(w, axis=1, keepdims=True); near = O[(w @ d) > 0.996]
    far = near[((near - c)[:, :2] @ d) > ((near - c)[:, :2] @ d).max() * 0.93]; return far[far[:, 2].argmin()] + (0, 0, lift)


def crook(k, P, r, share, cap, drips, S=1.0, bone="armR"):
    """The shepherd's staff: a crooked bough, frost on its hook, icicles under it."""
    Q = spline(P, n=70); q = np.linspace(0, 1, 70); R = r * (1 + 0.13 * np.sin(q * 41) + 0.1 * np.sin(q * 17 + 1))
    (V, F), t, u = tress(Q, R, None, 1.0, seg=10, per=1); C = np.tile(srgb(WOOD), (len(V), 1)); C = mix(C, WOODD, smoothstep(0.35, 0.8, np.sin(u * 5.2 + t * 9)) * 0.8); C = mix(C, "#B9C6D2", smoothstep(0.55, 0.8, np.sin(t * 37 + u * 2)) * 0.6)
    tint(k, "staff", (V, F), C, bone, share=share, surface="shell"); a, b = cap; i0, i1 = int(a * 69), int(b * 69); L = Q[i0:i1:3]; n = len(L); up = np.array([0, 0, r * 0.75])
    Pf = Puffed(rolled([p + up for p in L], r * 1.5, r * 1.2, 16, 30, face=(0, 0, 1)), r * 1.1, r * 0.35, 2, (FROST, "#DDEBF5", "#B4D2E8", "#8DB6D8"), crease=0.3); Pf.lay(k, "hookfrost", bone, share=share)
    ice(k, "hookice", [(Q[int(g * 69)] - (0, 0, r * 0.7), L_ * S, 0.0085 * S) for g, L_ in drips], bone, share=share)


ROUND = [(math.cos(t) * (1.0 if math.cos(t) > 0 else 1.05), math.sin(t) * (1.08 if math.sin(t) > 0 else 1.0)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]


def frost_eye(u, v):
    """The open eye: deep sea-blue, paler below, two round glints."""
    c = mix(np.tile(srgb("#12222E"), (len(u), 1)), "#2F6A7C", smoothstep(0.1, -0.85, v)); c = mix(c, "#0C1820", smoothstep(0.86, 0.96, np.hypot(u, v)))
    c[np.hypot((u + 0.3) / 0.3, (v - 0.36) / 0.32) < 1] = (0.97, 0.98, 1.0); c[np.hypot((u - 0.32) / 0.16, (v + 0.36) / 0.16) < 1] = (0.8, 0.92, 0.97)
    return c


class Woman:
    """The places of both old women, grown by S: the coats, the shawl and the fleece round the face, with their tones."""

    def __init__(self, k, S, seed=0, nod=0.5):
        self.k, self.S, self.nod = k, S, nod
        self.head = lambda P: {"head": np.full(len(P), nod), "body": np.full(len(P), 1 - nod)}

    def p(self, *a):
        return np.array(a, float) * self.S

    def coat(self, name, rows, tones, r=0.036, amp=0.019, seed=1, nu=128, nv=36, **kw):
        G = rings(np.array(rows, float) * self.S, nu, nv); return Puffed(G, r * self.S, amp * self.S, seed, tones, hem=0.7, **kw).lay(self.k, name)

    def roll(self, name, path, wide, thick, tones, r=0.033, amp=0.017, seed=1, nu=34, nv=70, bone="body", share=None, face=(0, -1, 0), o=None, **kw):
        G = rolled(np.array(path, float) * self.S, np.array(wide) * self.S, np.array(thick) * self.S, nu, nv, face, None if o is None else np.array(o) * self.S); return Puffed(G, r * self.S, amp * self.S, seed, tones, **{"rim": 0.85, **kw}).lay(self.k, name, bone, share)

    def coats(self, tones=(DEEP, CREAM, CREAM)):
        """Three coats, the lowest first, each hem over the one below."""
        a = self.coat("skirt", [(0, 0.012, 0.2, 0.1, 0.1, 0.1), (0, 0.012, 0.18, 0.165, 0.15, 0.15), (0, 0.012, 0.13, 0.186, 0.166, 0.166), (0, 0.012, 0.075, 0.184, 0.164, 0.164), (0, 0.012, 0.045, 0.168, 0.148, 0.148), (0, 0.012, 0.047, 0.13, 0.11, 0.11)], tones[1], seed=3)
        b = self.coat("coat", [(0, 0.01, 0.29, 0.1, 0.1, 0.1), (0, 0.01, 0.262, 0.172, 0.155, 0.158), (0, 0.01, 0.2, 0.203, 0.18, 0.186), (0, 0.01, 0.145, 0.207, 0.185, 0.19), (0, 0.01, 0.112, 0.196, 0.174, 0.178), (0, 0.01, 0.112, 0.16, 0.14, 0.14)], tones[0], seed=5)
        c = self.coat("cape", [(0, 0.015, 0.37, 0.09, 0.09, 0.09), (0, 0.015, 0.345, 0.15, 0.13, 0.145), (0, 0.012, 0.29, 0.193, 0.166, 0.18), (0, 0.01, 0.235, 0.21, 0.182, 0.194), (0, 0.01, 0.206, 0.203, 0.176, 0.188), (0, 0.01, 0.206, 0.165, 0.14, 0.15)], tones[2], seed=7)
        self.hems = (a, b, c); return self.hems

    def hood(self, tones=SNOW):
        """The shawl over the head: the crown and nape as a dome, its thick rim an arch round the face."""
        k, S = self.k, self.S
        G = rings(np.array([(0, 0.03, 0.532, 0.03, 0.03, 0.03), (0, 0.03, 0.52, 0.085, 0.07, 0.085), (0, 0.03, 0.48, 0.138, 0.105, 0.135), (0, 0.03, 0.42, 0.163, 0.115, 0.158), (0, 0.03, 0.355, 0.17, 0.11, 0.165), (0, 0.03, 0.3, 0.16, 0.09, 0.158), (0, 0.03, 0.29, 0.12, 0.07, 0.12)]) * S, 96, 40)
        Puffed(G, 0.04 * S, 0.018 * S, 11, tones).lay(k, "hood", "body", self.head)
        arc = lambda a, x, z, y, c: (math.sin(math.radians(a)) * x, y + 0.03 * (1 - math.cos(math.radians(a))) * 0.5, c + math.cos(math.radians(a)) * z)
        self.roll("rim", [arc(a, 0.138, 0.118, -0.085, 0.395) for a in range(-128, 129, 16)], 0.044, 0.05, tones, seed=13, nv=80, share=self.head, bone="body")

    def shawl(self, tones=SNOW):
        """The shawl from behind the -X shoulder, down across the breast, round the +X arm to the back, and its end in front."""
        self.roll("shawl", [(0.03, 0.18, 0.345), (-0.07, 0.165, 0.375), (-0.165, 0.07, 0.4), (-0.185, -0.055, 0.352), (-0.135, -0.15, 0.292), (-0.04, -0.198, 0.248), (0.065, -0.192, 0.23), (0.15, -0.135, 0.245), (0.188, -0.03, 0.285), (0.17, 0.09, 0.31), (0.08, 0.175, 0.325)],
                  (0.05, 0.062, 0.066, 0.06, 0.057, 0.054, 0.05, 0.05, 0.05, 0.045), (0.034, 0.046, 0.05, 0.046, 0.044, 0.042, 0.04, 0.038, 0.036, 0.03), tones, seed=17, nu=34, nv=110, o=(0, 0.0, 0.24))
        self.cloth(tones)

    def cloth(self, tones, nu=40, nv=34, thick=0.0075):
        """The shawl's hanging end, out from under the crossing: a flat cloth lying down over the coats, a little wider at its
        hem, in two folds, the hem uneven, with ice on it."""
        S = self.S; O = np.concatenate([h.O.reshape(-1, 3) for h in self.hems]) / S; c = np.array([0, 0.01]); g = np.degrees(np.arctan2(O[:, 0], c[1] - O[:, 1])); r = np.hypot(O[:, 0], O[:, 1] - c[1])
        A, Z = np.linspace(-10, 80, 46), np.linspace(0.27, 0.05, 45); R = np.array([[(lambda m: r[m].max() if m.any() else 0.15)((np.abs(g - a) < 5) & (np.abs(O[:, 2] - z) < 0.01)) for z in Z] for a in A])
        for j in range(1, len(Z)):                                            # it hangs from where the coats stand out furthest
            R[:, j] = np.maximum(R[:, j], R[:, j - 1] - 0.0022)
        R = smooth2(R, 2.5, 1.2); u, v = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); U, V = np.meshgrid(u, v, indexing="ij"); half = 0.034 + 0.015 * V ** 0.8
        a = 26 + 13 * V + np.degrees(half * U / 0.2); hem = 0.076 - 0.008 * np.sin(2.6 * U + 0.5) + 0.0045 * np.cos(7.5 * U) + 0.006 * U ** 2; z = 0.252 + (hem - 0.252) * V
        ia, iz = np.interp(a, A, np.arange(len(A))), np.interp(-z, -Z, np.arange(len(Z))); i, j = np.clip(ia.astype(int), 0, len(A) - 2), np.clip(iz.astype(int), 0, len(Z) - 2); p, q = ia - i, iz - j; rad = (R[i, j] * (1 - p) + R[i + 1, j] * p) * (1 - q) + (R[i, j + 1] * (1 - p) + R[i + 1, j + 1] * p) * q
        w = U + 0.16 * V - 0.1; fold = (0.5 + 0.5 * np.cos(w * math.pi * 1.72)) ** 0.8; deep = 0.0035 + 0.0125 * V ** 0.7; edge = np.sqrt(np.clip(1 - U ** 4, 0, 1)); rad = rad + 0.003 + deep * fold
        at = lambda y: np.stack([c[0] + np.sin(np.radians(a)) * y, c[1] - np.cos(np.radians(a)) * y, z], -1) * S
        X, B = at(rad + thick * (0.35 + 0.65 * edge)), at(rad - thick * 0.6); G = np.concatenate([X, B[::-1]]); n = 2 * nu; idx = np.arange(n * nv).reshape(n, nv); N = np.roll(idx, -1, 0); F = np.stack([idx[:, :-1], idx[:, 1:], N[:, 1:], N[:, :-1]], -1).reshape(-1, 4).tolist()
        for e, t in ((0, 1), (nv - 1, -1)):
            F += [[idx[i, e], idx[i + 1, e], idx[n - 2 - i, e], idx[n - 1 - i, e]][::t] for i in range(nu - 1)]
        T = [srgb(x) for x in tones]; f = lambda x: x.ravel(); C = np.tile(T[0], (nu * nv, 1)); C = mix(C, T[1], f(smoothstep(0.75, 0.3, fold)) * 0.8); C = mix(C, T[2], f(np.maximum(smoothstep(0.3, 0.06, fold) * smoothstep(0.05, 0.3, V), smoothstep(0.3, 0.12, V)))); C = mix(C, T[3], f(np.maximum(smoothstep(0.1, 0.0, fold) * smoothstep(0.2, 0.6, V) * 0.8, smoothstep(0.965, 0.995, V) * 0.7)))
        tint(self.k, "tail", outward((G.reshape(-1, 3), F)), np.concatenate([C, np.tile(T[2], (nu * nv, 1))]), "body", surface="fur")
        ice(self.k, "tailice", [(X[int((s + 1) / 2 * (nu - 1)), -1] + (0, 0, 0.003 * S), L * S, q * S) for s, L, q in ((-0.72, 0.034, 0.0075), (-0.42, 0.022, 0.006), (0.12, 0.04, 0.008), (0.66, 0.028, 0.007))])

    def fringe(self, tones=CREAM, low=0.0):
        """Cream fleece inside the hood: over the brow, down the cheeks, and the muffler crossed over the chin."""
        sh = self.head
        arc = lambda a, x, z: (math.sin(math.radians(a)) * x, -0.122 + 0.02 * (1 - math.cos(math.radians(a))), 0.368 + math.cos(math.radians(a)) * z)
        self.roll("fringe", [arc(a, 0.098, 0.078 + low) for a in range(-112, 113, 16)], (0.034, 0.04, 0.044, 0.044, 0.044, 0.04, 0.034), 0.042, tones, seed=23, nv=64, share=sh, bone="body")

    def muffler(self, tones=CREAM):
        sh = self.head
        self.roll("mufflerb", [(0.115, -0.1, 0.375), (0.105, -0.145, 0.335), (0.06, -0.176, 0.298), (0.0, -0.186, 0.276)], (0.034, 0.042, 0.042, 0.034), 0.034, tones, seed=29, nv=40, share=sh, bone="body")
        self.roll("mufflera", [(-0.125, -0.08, 0.385), (-0.115, -0.138, 0.346), (-0.066, -0.184, 0.309), (0.005, -0.2, 0.28), (0.08, -0.182, 0.262)], (0.032, 0.042, 0.043, 0.04, 0.03), 0.036, tones, seed=31, nv=52, share=sh, bone="body")

    def sleeve(self, s, path, r, tones, hand, seed, share=None):
        """A wide sleeve along path, r at its places, a cloven hand in its cuff."""
        b = "armR" if s > 0 else "armL"; self.roll(f"sleeve{s}", path, r, r, tones, seed=seed, nu=34, nv=40, bone=b, r=0.033, amp=0.016, share=share, face=(0.2, -1, 0.2))

    def feet(self, colour=SKIN, trouser=(SNOW[1], "#BACDE2", "#98B0CE", "#7F9AC0"), y=-0.045, toes=2):
        k, S = self.k, self.S
        for s, b, dy in ((1, "legR", 0.012), (-1, "legL", -0.012)):
            Puffed(rings(np.array([(0.072 * s, 0.0, 0.085, 0.03, 0.03, 0.03), (0.072 * s, 0.0, 0.07, 0.052, 0.052, 0.052), (0.074 * s, 0.0, 0.045, 0.054, 0.056, 0.054), (0.074 * s, 0.0, 0.03, 0.04, 0.042, 0.04)]) * S, 36, 14), 0.02 * S, 0.007 * S, 41, trouser, crease=0.2).lay(k, f"cuff{s}", b)
            c = np.array([0.076 * s, y + dy, 0.0]) * S; r = 0.031 * S
            for g in (1, -1):
                R = [((c[0] + g * r * a, c[1] - r * l, z * 0.036 * S), r * w, r * f, r * h) for a, l, z, w, f, h in ((0.52, 0.12, 0.0, 0.56, 1.1, 1.1), (0.5, 0.1, 0.4, 0.55, 1.02, 1.1), (0.44, 0.0, 0.85, 0.48, 0.8, 1.0), (0.4, -0.1, 1.05, 0.36, 0.5, 0.8))]
                V, F = la.loft(R, (0, 1, 0), per=3, seg=18, sq=2.3); V[:, 2] = np.maximum(V[:, 2], 0); k.add(f"foot{s}{g}", (V, F), colour, b, fuse=False, surface="skin")


# ==== Dochita ====================================================================================================================
# Skeleton: body (0, 0, 0.25), head (0, -0.06, 0.29), arms (+-0.161, -0.03, 0.26), legs (+-0.07, 0, 0.06).
VOXEL, SMOOTH = 0.0046, 3
STAFF = [(0.272, -0.052, 0.004), (0.272, -0.052, 0.1), (0.266, -0.05, 0.2), (0.274, -0.046, 0.275), (0.264, -0.05, 0.325), (0.262, -0.052, 0.37), (0.276, -0.044, 0.408), (0.305, -0.028, 0.418), (0.326, -0.014, 0.398), (0.324, -0.015, 0.365), (0.308, -0.024, 0.345)]
HELD = lambda P: {"armR": np.full(len(P), 0.45), "body": np.full(len(P), 0.55)}


def add_ice(W, name="hemice", more=0):
    a, b, c = W.hems; S = W.S; I = []
    for coat, spots in ((a, ((-64, 0.05), (-58, 0.032), (-38, 0.066), (-31, 0.036), (-6, 0.036), (14, 0.062), (20, 0.036), (56, 0.062), (76, 0.04), (110, 0.06), (117, 0.036), (150, 0.05), (182, 0.064), (189, 0.036), (222, 0.05), (258, 0.064), (265, 0.04))),
                        (b, ((-78, 0.045), (-44, 0.034), (-24, 0.056), (-17, 0.032), (66, 0.056), (73, 0.032), (128, 0.045), (166, 0.056), (173, 0.032), (206, 0.045), (240, 0.056)))):
        for g, L in spots:
            I.append((under(coat, g, 0.004 * S), min(L * S, under(coat, g)[2] - 0.004 * S), (0.0085 if L > 0.04 else 0.0065) * S))
    ice(W.k, name, I)


def dochita(src, out):
    k = Kit(src, coat="fur"); W = Woman(k, 1.0)
    W.coats(); W.hood(); W.shawl(); W.fringe(); W.muffler(); W.feet(); add_ice(W)
    W.sleeve(-1, [(-0.17, -0.02, 0.265), (-0.186, -0.08, 0.235), (-0.178, -0.135, 0.19), (-0.158, -0.162, 0.15)], (0.045, 0.056, 0.062, 0.056), CREAM, HAND, 37)
    W.sleeve(1, [(0.17, -0.03, 0.262), (0.212, -0.06, 0.24), (0.245, -0.075, 0.222)], (0.045, 0.052, 0.048), CREAM, HAND, 39)
    for i, x in enumerate((-0.016, 0.004, 0.022)):
        k.add(f"finger{i}", outward(ell((-0.15 + x, -0.176 + 0.004 * i, 0.112), (0.0135, 0.016, 0.026), sub=2)), HAND, "armL", fuse=False, surface="skin")
    crook(k, STAFF, 0.0108, HELD, (0.72, 0.93), ((0.7, 0.04), (0.68, 0.028), (0.985, 0.055), (0.965, 0.034), (0.86, 0.022)))
    for i, z in enumerate((0.0, 0.017)):
        k.add(f"grip{i}", outward(ell((0.268, -0.062, 0.226 + z), (0.021, 0.022, 0.0125), rot=(0, 8, 28), sub=3)), HAND, "armR", fuse=False, surface="skin")
    # the face between the rolls
    F = lu.Frame(k, (0.0, -0.118, 0.364), 0.066, yaw=6, pitch=-3); F.add("face", ell((0, 0, 0), (1.35, 0.9, 1.0)), SKIN); F.add("muzzle", ell((0, -0.72, -0.34), (0.44, 0.36, 0.32)), SKIN); F.add("bridge", tube([(0, -0.7, 0.35), (0, -0.92, -0.1)], [0.26, 0.26]), SKIN)
    fur = lu.Fur(k, VOXEL, SMOOTH, 1); G = lambda P: 1
    F.add("nose", outward(ell((0, -1.1, -0.2), (0.24, 0.1, 0.13), sub=3, deform=lambda V: V * np.stack([1 + 0.6 * V[:, 2], np.ones(len(V)), np.ones(len(V))], 1))), NOSE, fuse=False, surface="skin")
    k.add("lip", tube([ie.cast(fur.tree, F, 0, z) for z in (-0.32, -0.42, -0.5)], [0.026 * F.g] * 3, seg=6, per=3), "#4B6FA0", "head", fuse=False)
    k.weigh = lambda P, w, b: nodding(P, w, b, W.nod)
    def skin(P, C):
        q = F.back(P); return mix(mix(C, SKIN2, smoothstep(0.5, 0.2, np.hypot(q[:, 0], q[:, 2] + 0.1)) * 0.7), LID, smoothstep(0.85, 1.15, np.hypot(q[:, 0] / 1.2, q[:, 2] / 0.85)) * 0.8)
    la.build(k, skin, voxel=VOXEL, smooth=SMOOTH, band=0.004, wband=0.03)
    lu.eyes(k, F, (0.62, -0.74, 0.14), (0.42, -0.9, 0.08), (0.335, 0.35), ROUND, frost_eye, SKIN, INK, rim="#5F86B4", up=(0, 0, 1), line=0.17, rimwide=1.14, lift=0.003)
    k.export(out)


def nodding(P, w, b, nod):
    """The face nods with the fleece round it: nod of the head's bone, the rest the body's."""
    h = w[:, b["head"]].copy(); w[:, b["head"]] = h * nod; w[:, b["body"]] += h * (1 - nod); return w


if __name__ == "__main__":
    dochita(*args())
