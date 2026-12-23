# Filuta, the loose page (Carpathia No. 10224), sculpted from nothing on the skeleton and clips of the game's own export of
# it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/filuta.py -- <the export's Filuta.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10224-Filuta.jpg) and its brief (CP-dex-4b-towns-more.md, "224.
# Filuta: a loose page"), Psychic: one old page out of a book of tales, caught in the middle of a gust. The wind stands
# behind it: its upper half is blown full, a head with two ink eyes, soft brows and a small smile; its top corner has
# rolled over and shows the pale back, its lower corner is rolling up, its left corner is lifted to a thin curl, and its
# far side streams away in a waving flap. A red rule and a green vine with red and violet flowers run round it, the ink of
# an old hand is under the face, its edge is browned and torn in a few places. Its back has the rule, the vine, a red
# initial and the writing, and no face.
#
# The paper of this line is here; carturel.py takes it through sibling("filuta"): Stand (the picture's pixels as places on
# the model, turned by a yaw of its own), Leaf (one sheet of paper: an outline drawn flat on the picture, bent by a depth
# and by curls that roll a corner over, on both of whose faces marks are laid that go with every bend), border, writing.
#
# Skeleton: body (0, 0, 0.349), pageL (-0.2, 0, 0.139), pageR (0.2, 0, 0.519). It hovers: lowest 0.068.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, srgb, smoothstep, spline, outward, sibling, args

cl = sibling("clopotel")
fr, u_, m, mix, flat, noise = cl.fr, cl.u_, cl.m, cl.mix, cl.flat, cl.noise

PAPER, PAPERLT, PAPERDK, AGED, BROWNED = "#EAD6AC", "#F6EACC", "#CFB07C", "#B58E58", "#8A6638"
BACK, BACKLT, BACKDK = "#F4E8CA", "#FBF4E0", "#D2B584"
RULE, VINE, LEAFC, FLOWER, VIOLET, HEART = "#B23E38", "#5E8450", "#74985C", "#C4392F", "#7A4C9A", "#F0C75E"
HAND, INK, BROW, BLUSH = "#6E563E", "#1B1512", "#3A2A1E", "#E8B896"


# ==== the paper ====================================================================================================================
class Stand(u_.Place):
    """ursivia's Place, its plane turned by yaw degrees from square to the front (31.5 is square to the game's camera)."""

    def __init__(self, mid, floor, U, z0, yaw=31.5):
        super().__init__(mid, floor, U, z0); t = math.radians(yaw); self.T, self.R = np.array([math.sin(t), -math.cos(t), 0]), np.array([math.cos(t), math.sin(t), 0])

    def __call__(self, px, py, t=0.0):
        px, py, t = (np.asarray(v, float)[..., None] for v in (px, py, t)); return (self.R * (px - self.mid) + self.T * t + u_.UP * (self.floor - py)) * self.U + u_.UP * self.z0

    def back(self, P):
        P = np.asarray(P, float); return P @ self.R / self.U + self.mid, self.floor - (P[..., 2] - self.z0) / self.U, P @ self.T / self.U


def curl(c, n, r, most=200.0, where=None):
    """A roll of the paper toward the viewer: past the line through c square to n it winds round a rod of radius r, for most
    degrees, and runs straight on from there. where(x, y): 0 to 1, how far it is taken there."""
    n = np.array(n, float) / np.hypot(*n); a = math.radians(most)
    def f(x, y):
        s = np.maximum((x - c[0]) * n[0] + (y - c[1]) * n[1], 0); w = 1.0 if where is None else where(x, y); q = np.minimum(s / r, a * w); b = s - q * r
        t = r * np.sin(q) + b * np.cos(q); return x + n[0] * (t - s), y + n[1] * (t - s), r * (1 - np.cos(q)) + b * np.sin(q)
    return f


def polyline(pts, n, soft=True, per=8):
    """n places evenly set out along a line through pts (px, py)."""
    Q = spline([(a, b, 0) for a, b in pts], per=per)[:, :2] if soft and len(pts) > 2 else np.asarray(pts, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])], 1)


class Leaf(fr.Face):
    """One sheet of paper. sides: its top, bottom (both left to right), left and right edges (both downward) as they lie flat
    on the picture; deep(px, py) how far each place stands toward the viewer; curls its rolled corners, in turn. Marks are
    laid on it in the flat picture's own pixels: face(+1) its front, face(-1) its back."""

    def __init__(self, k, at, sides, deep, curls=(), thick=10.0, bone="body", share=None, tag="page", size=(96, 72), tears=()):
        self.stand, self.deep, self.curls, self.thick, self.size = at, deep, curls, thick, size; self.tears = tears
        self.sides = [polyline(s, 201, soft) for s, soft in ((s if isinstance(s, tuple) else (s, True)) for s in sides)]
        super().__init__(k, self.surface, (0, 0, 0), bone, share, step=0.6, lift=thick * at.U / 2 + 0.0011, tag=tag)

    def surface(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); d = self.deep(x, y); h = 0.0
        for c in self.curls:
            x, y, e = c(x, y); h = h + e
        return self.stand(x, y, d + h)

    def put(self, Q, lift=None):
        Q = np.asarray(Q, float); a, b, e = Q[..., 0], Q[..., 1], self.step; n = np.cross(self.surface(a, b + e) - self.surface(a, b - e), self.surface(a + e, b) - self.surface(a - e, b)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); n = n * self.flip
        return self.surface(a, b) + n * (self.lift if lift is None else lift), n

    def flat(self, a, b):
        """The flat place at a of its breadth and b of its height: the four edges, evened out between."""
        T, B, L, R = self.sides; u = np.linspace(0, 1, 201); at = lambda S, t: np.stack([np.interp(t, u, S[:, i]) for i in range(2)], -1); a_, b_ = a[..., None], b[..., None]
        P = (1 - b_) * at(T, a) + b_ * at(B, a) + (1 - a_) * at(L, b) + a_ * at(R, b); return P - ((1 - a_) * (1 - b_) * T[0] + a_ * (1 - b_) * T[-1] + (1 - a_) * b_ * B[0] + a_ * b_ * B[-1])

    def rim(self):
        T, B, L, R = self.sides; return np.vstack([T[:-1], R[:-1], B[::-1][:-1], L[::-1][:-1]])

    def edge(self, X, Y):
        """How far, in pixels, places lie from its nearest edge."""
        E = self.rim()[::4]; x, y = X.ravel(), Y.ravel(); return np.min(np.hypot(x[:, None] - E[None, :, 0], y[:, None] - E[None, :, 1]), axis=1).reshape(X.shape)

    def make(self, front, back, rim=AGED, name="sheet"):
        """The sheet itself: front(px, py, e) and back(px, py, e) its colours, e the distance from its edge."""
        nu, nv = self.size; g = lambda n: 0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, n)) * 0.35 - 0.5 * (1 - 2 * np.linspace(0, 1, n)) * 0.65; A, B = np.meshgrid(g(nu), g(nv), indexing="ij"); Q = self.flat(A, B)
        for c, r, d in self.tears:                                                                                # a tear: the edge drawn in
            w = np.clip(1 - np.hypot(Q[..., 0] - c[0], Q[..., 1] - c[1]) / r, 0, 1)[..., None]; Q = Q + np.asarray(d, float) * w
        X, Y = Q[..., 0], Q[..., 1]; E = self.edge(X, Y); h = self.thick / 2 * self.stand.U; flip, self.flip = self.flip, 1; F_, _ = self.put(Q, h); K_, _ = self.put(Q, -h); M_, _ = self.put(Q, 0.0); self.flip = flip
        n = nu * nv; ix = np.arange(n).reshape(nu, nv); V = [F_.reshape(-1, 3), K_.reshape(-1, 3)]; C = [front(X.ravel(), Y.ravel(), E.ravel()), back(X.ravel(), Y.ravel(), E.ravel())]
        q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); F = q.tolist() + (q[:, ::-1] + n).tolist()
        ring = np.concatenate([ix[:, 0], ix[-1, 1:], ix[-2::-1, -1], ix[0, -2:0:-1]]); N = len(ring); o = M_.reshape(-1, 3)[ring]; inn = self.put(self.flat(*(np.clip(t, 0.02, 0.98) for t in (A, B))), 0.0)[0].reshape(-1, 3)[ring]; w = o - inn; w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
        V += [F_.reshape(-1, 3)[ring], o + w * h * 0.8, K_.reshape(-1, 3)[ring]]; C += [flat(rim, N)] * 3; r = 2 * n                       # its browned rim, a little rounded
        for i in (0, 1):
            F += [[r + i * N + j, r + (i + 1) * N + j, r + (i + 1) * N + (j + 1) % N, r + i * N + (j + 1) % N] for j in range(N)]
        a = np.vstack(V); f0 = F[len(q) * 2]; c = a[f0].mean(0); nn = np.cross(a[f0[1]] - a[f0[0]], a[f0[2]] - a[f0[0]])
        if nn @ w[0] < 0:
            F[len(q) * 2:] = [f[::-1] for f in F[len(q) * 2:]]
        m.tint(self.k, self.tag + name, (a, F), np.vstack(C), self.bone, share=self.share, surface="cloth")

    def face(self, side):
        import copy
        q = copy.copy(self); q.flip = side; q.tag = self.tag + ("" if side > 0 else "back"); return q


def vine(f, name, pts, flowers, half=3.6, wave=5.0, long=52.0, leaves=11.0, r=13.0, colours=(VINE, LEAFC), lift=None):
    """A painted vine along pts of a leaf: a waving stem, a leaf in every bend, flowers (share of its length, which of the
    colours, size) set on it."""
    Q = polyline(pts, 400); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], 1); W = Q + o * (np.sin(s / long * 2 * math.pi) * wave)[:, None]; n = max(8, int(s[-1] / 7)); i = np.linspace(0, 399, n).astype(int)
    f.band(name, W[i], [half * 0.6, half, half, half * 0.6], colours[0], raw=True, lift=lift); up = f.lift if lift is None else lift
    at = [q[0] * s[-1] for q in flowers]
    for j in range(int(s[-1] / long * 2)):
        t = (j + 0.5) * long / 2
        if leaves and min([abs(t - a) for a in at] or [99]) > r * 1.25:
            i = np.searchsorted(s, t); c = W[i]; g = 1 if j % 2 else -1; e = o[i] * -g; h = d[i]; a = np.linspace(0, 2 * math.pi, 10, endpoint=False); b = c + e * leaves * 0.75
            f.patch(f"{name}l{j}", [tuple(b + (e * 0.9 + h * 0.45) * math.cos(t_) * leaves * 0.85 + (h * 0.9 - e * 0.45) * math.sin(t_) * leaves * 0.42) for t_ in a], colours[1], lift=up + 0.0002, centre=b, rings=1)
    for j, (q, col, g) in enumerate(flowers):
        c = W[np.searchsorted(s, q * s[-1])]; bloom(f, f"{name}f{j}", c, r * g, (FLOWER, VIOLET)[col], up + 0.0006)


def bloom(f, name, c, r, colour, lift):
    a = np.linspace(0, 2 * math.pi, 20, endpoint=False); q = r * (0.86 + 0.2 * np.cos(a * 5)); f.patch(name, [(c[0] + x * math.cos(t), c[1] + x * math.sin(t)) for x, t in zip(q, a)], colour, lift=lift, centre=c, rings=1); f.disc(name + "h", c, r * 0.3, HEART, lift=lift + 0.0004, n=8, rings=1)


def writing(f, name, lines, half=3.0, colour=HAND, seed=1, tall=7.0, lift=None):
    """An old hand: lines (from, to) broken into words, each a running stroke of loops."""
    rs = np.random.RandomState(seed)
    for i, (a, b) in enumerate(lines):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; o = np.array([-d[1], d[0]]); s, j = 0.0, 0
        while s < L - 14:
            w = min(rs.uniform(34, 74), L - s); t = np.linspace(0, w, max(5, int(w / 3.3))); y = np.sin(t / 13.0 * 2 * math.pi + rs.uniform(0, 6)) * tall * 0.42 + np.sin(t / 31.0 * 2 * math.pi + rs.uniform(0, 6)) * tall * 0.3
            f.band(f"{name}{i}_{j}", [tuple(a + d * (s + q) + o * v) for q, v in zip(t, y)], [half * 0.5, half, half * 0.9, half, half * 0.5], colour, raw=True, across=2, lift=lift); s += w + rs.uniform(12, 17); j += 1


def ink_eye(u, v):
    """A drop of black ink, its light high on the picture's left, a softer one low."""
    C = np.tile(srgb(INK), (len(u), 1)); C[((u + 0.24) / 0.34) ** 2 + ((v - 0.36) / 0.27) ** 2 < 1] = (1, 1, 1); C[((u - 0.3) / 0.17) ** 2 + ((v + 0.42) / 0.15) ** 2 < 1] = srgb("#8A7A66"); return C


WAYS = {"Smile": [(-1, 0.62), (-0.62, -0.25), (0, -0.66), (0.62, -0.25), (1, 0.62)], "Fierce": [(-1, 0.5), (0, 0.12), (1, -0.42)], "Shut": [(-1, -0.2), (-0.5, 0.4), (0, 0.58), (0.5, 0.4), (1, -0.2)], "Squeeze": [(1, -0.72), (-0.75, 0), (1, 0.72)]}


def eyes(f, E, r, look, ink, w=5.0, glow=None, shape=None, lift=0.0006, arcs=None, n=52, rings=16):
    """Two eyes in the five states on a surface f, at E (px, py), r their half sizes. Open they are patches coloured by look(u,
    v) (u to the picture's right on both), in fierceness the same with the top cut off on a slope down to the nose; shut,
    pinched and smiling they are strokes of ink, half w broad, and nothing covers what they are painted on. shape: an outline
    in u (away from the nose) and v (up) in place of an oval. glow: the light they give. look None: always strokes, shut in
    laughter while they are open. arcs: the strokes' half sizes."""
    mid = np.mean([e[0] for e in E]); arcs = arcs or (r[0] * 1.12, r[0] * 0.92)
    def lay(state):
        for i, c in enumerate(E):
            s = 1 if c[0] > mid else -1
            if look is not None and state in ("Open", "Fierce"):
                t = np.linspace(0, 2 * math.pi, n, endpoint=False); o = np.stack([np.cos(t), np.sin(t)], 1) if shape is None else np.asarray(shape, float); m_ = (0.0, 0.0)
                if state == "Fierce":
                    m_ = (0.1, -0.32); m = np.array(m_); over = lambda q: q[..., 1] - 0.18 - 0.52 * q[..., 0]; o = m + (o - m) * np.minimum(1.0, -over(m) / np.maximum(over(o) - over(m), 1e-6))[:, None]   # cut along the rays from its middle, so it never folds
                f.patch(f"eye{i}", [(c[0] + s * a * r[0], c[1] - b * r[1]) for a, b in o], lambda Q, c=c: look((Q[:, 0] - c[0]) / r[0], -(Q[:, 1] - c[1]) / r[1]), lift=f.lift + lift, centre=(c[0] + s * m_[0] * r[0], c[1] - m_[1] * r[1]), rings=rings)
            else:
                q = state == "Squeeze"; L = [(c[0] + s * a * arcs[0], c[1] + b * arcs[1]) for a, b in WAYS.get(state, WAYS["Smile"])]
                if q:
                    L = [tuple(np.array(L[j]) + (np.array(L[j + 1]) - np.array(L[j])) * h / 6) for j in (0, 1) for h in range(6)] + [L[2]]   # each leg in short lengths, or it cuts under a round surface
                f.band(f"eye{i}", L, [w * (0.45 + 0.55 * (1 - abs(j - 6) / 6)) for j in range(13)] if q else [w * 0.35, w * 0.9, w, w * 0.9, w * 0.35], ink, lift=f.lift + lift, raw=q)
            if glow:
                f.k.parts[-1]["glow"] = glow
    cl.eye_states(f.k, lay)


# ==== Filuta =======================================================================================================================
AT = Stand(522, 765, 0.00112, 0.085, yaw=7)
TOP = [(392, 262), (440, 248), (520, 243), (597, 250), (680, 262), (760, 282)]
LEFT = [(392, 262), (358, 325), (332, 400), (316, 482), (276, 540), (226, 592), (168, 626), (116, 668), (66, 722)]
RIGHT = [(760, 282), (752, 340), (744, 390), (738, 450), (716, 540), (690, 612), (680, 690), (688, 746), (704, 806)]
BOTTOM = [(66, 722), (134, 709), (196, 690), (262, 684), (326, 714), (410, 750), (500, 770), (600, 782), (704, 806)]
CURLS = (curl((672, 296), (0.72, -0.69), 22, 156), curl((606, 712), (0.74, 0.67), 20, 172), curl((168, 642), (-0.62, 0.78), 13, 152))
WING = ([(712, 376), (752, 394), (800, 410), (824, 402), (844, 374)], [(712, 556), (736, 516), (770, 492), (800, 498), (836, 510)], [(712, 376), (710, 460), (712, 556)], [(844, 374), (856, 432), (836, 510)])          # its far side, streaming away behind the curl
ROLLED = (curl((800, 456), (0.04, 1.0), 12, 172, lambda x, y: smoothstep(742, 800, x)),)
G = lambda x, y, c, r: np.exp(-((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2)
CREASES = (((598, 246), (524, 366), 11), ((744, 402), (640, 520), 12), ((312, 486), (408, 468), 8), ((690, 612), (596, 588), 8), ((460, 545), (392, 660), 10))


def crease(x, y, a, b, w):
    """1 along a fold of the paper from a to b, dying away toward b, w pixels to each side."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); d = d / L; s = ((x - a[0]) * d[0] + (y - a[1]) * d[1]) / L; q = (x - a[0]) * -d[1] + (y - a[1]) * d[0]; return np.exp(-(q / w) ** 2) * smoothstep(-0.12, 0.02, s) * smoothstep(1.0, 0.2, s), q


def deep(x, y):
    """How the wind stands in it."""
    d = 62 * G(x, y, (520, 410), (190, 150)) - 46 * smoothstep(340, 236, y) + 46 * smoothstep(560, 760, y) * smoothstep(250, 420, x)
    d = d - 34 * smoothstep(330, 200, x) * smoothstep(500, 580, y) + 26 * np.sin((x * 0.8 + y * 0.45 - 560) / 62.0) * smoothstep(500, 600, y) * smoothstep(720, 620, x)
    d = d - 40 * smoothstep(690, 770, x) * smoothstep(340, 390, y) + 27 * np.sin((x - 740) / 30.0) * smoothstep(730, 790, x) * smoothstep(350, 390, y)
    for a, b, w in CREASES:
        d = d - 9 * crease(x, y, a, b, w)[0]
    return d


def share(P):
    x, y, _ = AT.back(P); l = smoothstep(345, 190, x) * smoothstep(480, 585, y) * 0.9; r = smoothstep(705, 850, x) * smoothstep(335, 372, y) * 0.95; return {"pageL": l, "pageR": r, "body": 1 - l - r}


STAIN = noise(3, 0.16, 0.05)


def paper(base, light, dark):
    def tone(x, y, e):
        C = mix(flat(base, len(x)), light, G(x, y, (500, 400), (150, 110)) * 0.95); C = mix(C, dark, smoothstep(0.1, 0.9, STAIN(x * 0.0011, y * 0.0011)) * 0.38 + 0.55 * smoothstep(560, 760, y + 0.25 * (x - 450)) * smoothstep(300, 420, x) + 0.6 * smoothstep(700, 760, x) * smoothstep(350, 390, y))
        for a, b, w in CREASES:
            c, q = crease(x, y, a, b, w * 1.7); C = mix(C, dark, c * (q > 0) * 0.9); C = mix(C, light, c * (q <= 0) * 0.8)
        C = mix(C, AGED, smoothstep(30, 6, e + 9 * STAIN(x * 0.0016, y * 0.0016)) * 0.62); return mix(C, BROWNED, smoothstep(9, 3, e) * 0.7)
    return tone


def border(f):
    """The rule and the vine, as the picture has them."""
    for i, L in enumerate(([(222, 646), (262, 604), (306, 556), (336, 492), (350, 420), (374, 344), (418, 283), (500, 266), (590, 266), (650, 284)], [(222, 646), (268, 660), (330, 690), (430, 734), (560, 768)], [(730, 412), (724, 470), (698, 542), (670, 604), (656, 672)])):
        f.band(f"rule{i}", L, 2.9, RULE, across=2)
    vine(f, "vineA", [(262, 622), (330, 558), (362, 488), (374, 420), (398, 354), (440, 304), (520, 292), (640, 304)], ((0.1, 0, 1.05), (0.24, 1, 0.9), (0.46, 0, 1.0), (0.6, 1, 0.9), (0.76, 0, 1.15), (0.93, 1, 0.9)))
    vine(f, "vineB", [(300, 654), (370, 690), (450, 724), (520, 738)], ((0.3, 1, 1.0), (0.76, 0, 1.1)))
    vine(f, "vineC", [(704, 446), (680, 520), (650, 588), (632, 656)], ((0.1, 0, 1.1), (0.55, 1, 1.0), (0.96, 0, 1.0)))


def trail(f):
    """The same on the flap."""
    f.band("rule", [(746, 412), (800, 428), (830, 420), (850, 402)], 2.9, RULE, across=2); vine(f, "vine", [(748, 446), (800, 448), (842, 440)], ((0.22, 1, 0.95), (0.8, 0, 1.0)), wave=3)


def filuta(src, out):
    k = Kit(src, coat="cloth")
    page = Leaf(k, AT, (TOP, BOTTOM, LEFT, RIGHT), deep, CURLS, thick=10, share=share, size=(120, 84), tears=(((597, 250), 15, (-4, 17)), ((350, 340), 13, (13, 2)), ((316, 484), 14, (14, -3)), ((230, 588), 12, (8, 8)), ((296, 698), 14, (3, -13)), ((692, 612), 14, (-14, -2))))
    page.make(paper(PAPER, PAPERLT, PAPERDK), paper(BACK, BACKLT, BACKDK))
    wing = Leaf(k, AT, WING, lambda x, y: deep(x, y) - 7 * smoothstep(752, 736, x), ROLLED, thick=10, share=share, tag="wing", size=(44, 26), tears=(((824, 404), 11, (0, 11)),)); wing.make(paper(PAPER, PAPERLT, PAPERDK), paper(BACK, BACKLT, BACKDK))
    f, b = page.face(1), page.face(-1); w, z = wing.face(1), wing.face(-1)
    border(f); border(b); trail(w); trail(z)
    writing(f, "hand", (((352, 520), (588, 560)), ((340, 552), (580, 594)), ((326, 584), (566, 628)), ((336, 622), (560, 662)), ((392, 662), (540, 690))), half=3.0)
    writing(b, "handb", (((440, 352), (600, 352)), ((440, 388), (640, 392)), ((400, 428), (650, 434)), ((392, 468), (640, 474)), ((380, 508), (630, 516)), ((360, 548), (600, 558)), ((340, 588), (590, 600)), ((330, 628), (560, 644))), half=3.0, seed=5)
    b.patch("initial", [(596, 322), (652, 326), (648, 384), (592, 380)], RULE, n=16, rings=2, lift=b.lift + 0.0004); b.disc("initialh", (622, 353), 13, HEART, lift=b.lift + 0.0008, n=12)
    # the face: brows, a blush, a small open smile; the eyes in their five states
    for s, c in ((-1, (434, 384)), (1, (556, 386))):
        f.band(f"brow{s}", [(c[0] - 21, c[1] + (6 if s < 0 else -3)), (c[0] - 5, c[1] - 6), (c[0] + 8, c[1] - 6), (c[0] + 21, c[1] + (-3 if s < 0 else 7))], [1.6, 4.4, 4.6, 1.6] if s < 0 else [1.6, 4.6, 4.4, 1.6], BROW)
        c = (396, 468) if s < 0 else (594, 472); f.patch(f"blush{s}", cl.oval(c, (24, 12), 24, -4), BLUSH, centre=c, rings=2)
    f.patch("lip", [(474, 474), (482, 477), (492, 478), (502, 476), (499, 486), (490, 490), (480, 486)], "#C98272", centre=(490, 481), rings=2); f.band("smile", [(462, 466), (471, 474), (482, 477), (496, 477), (507, 473), (516, 465)], [1.2, 3.0, 3.0, 3.0, 3.0, 1.2], INK, lift=f.lift + 0.0006)
    u_.build(k, None)
    eyes(f, ((436, 428), (550, 432)), (17, 25), ink_eye, INK, w=4.6)
    k.export(out)


if __name__ == "__main__":
    filuta(*args())
