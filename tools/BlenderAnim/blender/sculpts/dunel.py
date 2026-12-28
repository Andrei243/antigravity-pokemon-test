# Dunel, the little sand mound (Carpathia No. 10172), sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/dunel.py -- <the export's Dunel.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10172-Dunel.jpg) and its brief: a soft, slumped mound of golden
# sand, half as wide again as it is tall, whose ripples are real: terraces that lap over one another, each swelling to a
# rolled lip with the light on it and falling away under it into shade. They sweep right round the body, run into one
# another and part about a smooth patch, where two small dark eyes look out from under the brow the sand makes. Two
# little rounded paws in front, an apron of sand drawn out behind, and on top a tuft of dune grass that the wind has bent.
#
# The picture is seen as the game's front camera sees the model, so its lines are traced in its own pixels (Photo) and
# cast on the plain mound; behind they are carried round by hand. The mound is one skin whose rows of points run along the
# lips themselves (Dune.skin), so that every fold keeps its edge and its colours; nothing is fused and nothing is painted on.
# Dunaroi, which it grows into, is made of the same sand, grass and eyes: everything here takes its places and sizes.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from sculptkit import Kit, srgb, smoothstep, unit, outward, spline, frames, polygon, tube, ell, sibling, args

Photo = sibling("grotle").Photo

# --- the line's palette, sampled from the pictures ----------------------------------------------------------------------
SAND, LIT, SHADE, DEEP = "#E8CC8F", "#F7E4B0", "#C6A165", "#9C7846"       # its ground, the lips' light, the shade under them, their undersides
GRASS = [(0.0, "#48622A"), (0.2, "#648438"), (0.6, "#8CAC54"), (1.0, "#C2D88A")]              # a blade, from its root to its tip
GRASSDK = [(0.0, "#3A5022"), (0.3, "#4F6E2E"), (0.7, "#6E8F40"), (1.0, "#9CBA66")]             # its other half, turned from the light
EYE, EYELT, INK = "#2C1F17", "#6B5140", "#140D09"


def ramp(t, stops):
    t = np.atleast_1d(np.asarray(t, float)); C = np.array([srgb(c) for _, c in stops])
    return np.stack([np.interp(t, [s for s, _ in stops], C[:, i]) for i in range(3)], -1)


def mix(C, colour, f):
    c = srgb(colour) if isinstance(colour, str) else np.asarray(colour); f = np.clip(np.asarray(f, float), 0, 1)
    return C + (c - C) * f[..., None]


def share(**kw):
    """How a loose piece hangs on its bones: a number or a rule of the points for each."""
    def f(V, nb, bi):
        w = np.zeros((len(V), nb))
        for b, q in kw.items():
            w[:, bi[b]] += q(V) if callable(q) else q
        return w
    return f


def round_table(marks, th, soft=5.0):
    """Values given at places round a body (degrees from the front, +X first), run into one another smoothly, at each of th."""
    M = sorted((a % 360, v) for a, v in marks); a = np.array([m[0] for m in M]); v = np.array([m[1] for m in M], float); g = np.arange(720) / 2
    y = np.interp(g, np.r_[a[-1] - 360, a, a[0] + 360], np.r_[v[-1], v, v[0]]); d = np.arange(-60, 61) / 2; k = np.exp(-0.5 * (d / soft) ** 2); k /= k.sum()
    y = np.convolve(np.r_[y[-60:], y, y[:60]], k, "valid"); return np.interp(np.degrees(th) % 360, np.r_[g, 360], np.r_[y, y[0]])


class Dune:
    """
    A body of sand. base(th, t) is its plain skin, before any fold: th radians round from the front, t metres down from its
    crown to the ground at span. Its folds are lips that run right round it, each a t and a depth for every th. A limb is one
    too, round its own line from the shoulder down. inner(P, th, t): a place inside the skin for each of its points; size: how
    many times Dunel's size the body is, for its shade, its light and its rolled lips; tones: its ground, light, shade and depth.
    """

    def __init__(self, base, span, th, inner=None, size=1.0, tones=(SAND, LIT, SHADE, DEEP)):
        self.base, self.span, self.th, self.size, self.tones = base, span, np.asarray(th, float), size, tones; self.inner = inner or (lambda P, a, t: P * (0, 0, 1.0))
        T = np.linspace(0, span, 260); a = np.radians(np.arange(0, 360, 1.5)); A, B = np.meshgrid(a, T, indexing="ij")
        self.G = base(A.ravel(), B.ravel()).reshape(len(a), len(T), 3); self.a, self.T = a, T
        m, n = len(a), len(T); I = lambda i, j: (i % m) * n + j
        self.tree = BVHTree.FromPolygons(self.G.reshape(-1, 3).tolist(), [[I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)] for i in range(m) for j in range(n - 1)])

    def near(self, p):
        """The degrees round and the t of the skin nearest a place."""
        i, j = np.unravel_index(np.argmin(((self.G - np.asarray(p)) ** 2).sum(2)), self.G.shape[:2]); return math.degrees(self.a[i]), self.T[j]

    def high(self, deg, z):
        """The t of the lowest place at a height, so many degrees round."""
        Z = self.G[int(round((deg % 360) / 1.5)) % len(self.a), :, 2]; return self.T[len(Z) - 1 - int(np.argmin(np.abs(Z[::-1] - z)))]

    def traced(self, photo, front, back):
        """A lip from the picture's pixels (X, Y, depth) before and from (degrees, height, depth) behind."""
        M = []
        for X, Y, d in front:
            g, t = self.near(photo.hit(self.tree, X, Y)[0]); M.append((g, t, d))
        return M + [(g, self.high(g, z), d) for g, z, d in back]

    def lips(self, marks, gap=None, soft=5.0):
        """The lips' t and depths at every th, each kept below the one over it: where two would meet they run on together."""
        gap = 0.011 * self.size if gap is None else gap; L = [(round_table([m[:2] for m in M], self.th, soft), round_table([(m[0], m[2]) for m in M], self.th, soft * 1.4)) for M in marks]
        for i in range(1, len(L)):
            L[i] = (np.maximum(L[i][0], L[i - 1][0] + gap), L[i][1])
        return L

    def normal(self, th, t, e=1e-3):
        a = self.base(th + e, t) - self.base(th - e, t); t0, t1 = np.maximum(t - e, 0), np.minimum(t + e, self.span); n = np.cross(a, self.base(th, t1) - self.base(th, t0))
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-15); c = self.base(th, t); c = c - self.inner(c, th, t); s = np.where((n * c).sum(1) < 0, -1.0, 1.0); return n * s[:, None]

    def skin(self, lips, relief=None, tone=None, shade=0.0175, light=(0.0035, 0.0125), roll=0.007, seed=0, mid=3, crown=5, top=0.004, streaks=(3, 5, 9), edge=0.0012, full=0.012, foot=0.6, fine=0.0125):
        """
        The mound in its folds, and a colour for each of its points. Under each lip the skin starts sunk to its plain depth,
        shaded for some shade metres, and swells out to the next lip, lit from light[0] to light[1] above it in streaks
        that come and go; there it rolls over and in. fine: how far apart its rows of points may lie. relief(P, th, t): how much more it stands out; tone(P, C): the last
        word on the colours.
        """
        SAND, LIT, SHADE, DEEP = self.tones; z = self.size; shade, light, roll, top, edge, full = shade * z, (light[0] * z, light[1] * z), roll * z, top * z, edge * z, full * z; th, n = self.th, len(self.th); rows, D, C = [], [], []; one = np.ones(n); rs = np.random.RandomState(seed)
        def row(t, d, c):
            rows.append(np.broadcast_to(t, (n,)).astype(float)); D.append(np.broadcast_to(d, (n,)).astype(float)); C.append(c)
        ground = np.tile(srgb(SAND), (n, 1)); over_t, over_d = np.full(n, top), np.zeros(n)
        for i, (t, d) in enumerate(lips + [(np.full(n, self.span), np.zeros(n))]):
            last = i == len(lips); w = t - over_t; k = np.clip(over_d / full, 0, 1) if i else np.zeros(n); q = np.clip(d / full, 0, 1)
            a = np.minimum(0.42 * w, shade * (0.25 + 0.75 * k)); f = [rs.uniform(0, 6.28) for _ in streaks]
            s = sum(np.sin(o * th + p) for o, p in zip(streaks, f)) / len(streaks); s = smoothstep(-0.28, 0.12, s) * smoothstep(0.25, 0.7, q)          # the light comes and goes along a lip
            h0, h1 = np.minimum(light[0], 0.14 * w), np.minimum(light[1], 0.42 * w); c0, half = w - (h0 + h1) / 2, (h1 - h0) / 2 * s
            swell = lambda x: d * (0.45 * x / w + 0.55 * (1 - np.clip(1 - x / w, 0, 1) ** 2.2))
            dark, soft = mix(ground, SHADE, k), mix(ground, SHADE, k * 0.92); e = np.minimum(edge, 0.06 * w); lit = mix(ground, LIT, smoothstep(0.02, 0.3, s))
            if i == 0:
                for g in np.linspace(0, 1, crown + 1)[:-1]: row(over_t + w * 0.55 * g, swell(w * 0.55 * g), ground)
            else:
                for g in (0.06, 0.38, 0.72): row(over_t + a * g, swell(a * g), dark)
                row(over_t + a - e, swell(a - e), soft); row(over_t + a + e, swell(a + e), ground)
            lo = w * 0.55 if i == 0 else a + e
            for g in np.linspace(0, 1, max(mid, int(w.max() / (fine * z))) + 2)[1:-1]: x = lo + (c0 - half - e - lo) * g; row(over_t + x, swell(x), ground)
            for x, c in ((c0 - half - e, ground), (c0 - half, lit), (c0, lit), (c0 + half, lit), (c0 + half + e, ground)): row(over_t + x, swell(x), c)
            if last: row(t, d, mix(ground, SHADE, foot * one)); break
            r = roll * q; under = mix(mix(ground, SHADE, q), DEEP, q)
            row(over_t + w - 0.15 * h0, d, ground); row(t + 0.32 * r, 0.93 * d, mix(ground, SHADE, 0.35 * q)); row(t + 0.62 * r, 0.74 * d, mix(ground, SHADE, q)); row(t + 0.66 * r, 0.46 * d, under); row(t + 0.3 * r, 0.16 * d, under)
            over_t, over_d = t, d
        T, D, C = np.array(rows), np.array(D), np.array(C); m = len(T); A = np.tile(th, m); P = self.base(A, T.ravel()); N = self.normal(A, T.ravel()); d = D.ravel()
        if relief: d = d + relief(P, A, T.ravel())
        V = P + N * d[:, None]; V[:, 2] = np.maximum(V[:, 2], 0.0); C = C.reshape(-1, 3)
        if tone: C = tone(V, C, A, T.ravel())
        crownp, floor = V[:n].mean(0), V[-n:].mean(0); V = np.vstack([V, crownp[None], floor[None]]); C = np.vstack([C, C[:1], srgb(SHADE)[None]])
        F = [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(m - 1) for j in range(n)] + [[m * n, (j + 1) % n, j] for j in range(n)] + [[m * n + 1, m * n - n + j, m * n - n + (j + 1) % n] for j in range(n)]
        V, F = outward((V, F)); return V, F, C


# --- the grass ---------------------------------------------------------------------------------------------------------
def blade(line, width, look, near=GRASS, far=GRASSDK, n=8, thick=0.42, tip=1.0):
    """A blade of grass along a line: a slim leaf with a keel down each face, one half in the light and one turned from it, dark
    at its root and bright at its tip. look: the way its flat side is turned. Its shape and its colours."""
    P = spline(line, n=n); T, A, B = frames(P, face=look); t = np.linspace(0, 1, n); w = width / 2 * np.interp(t, [0, 0.12, 0.45, 0.8, 1], [0.5, 1, 0.92, 0.5, 0.05]); V, C = [], []
    g, h = ramp(t * tip, near), ramp(t * tip, far)
    for i in range(n):
        V += [P[i] - A[i] * w[i], P[i] + B[i] * w[i] * thick, P[i] + A[i] * w[i], P[i] - B[i] * w[i] * thick]; C += [g[i], (g[i] + h[i]) / 2, h[i], h[i]]
    F = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]]
    return outward((np.array(V), F)), np.array(C)


# --- the eyes ------------------------------------------------------------------------------------------------------------
def sand_eye(glint=(-0.26, 0.4, 0.24)):
    """A dark brown eye, inked at its edge, lighter low down, its glint on the viewer's left in both: u to +X, v up."""
    def look(u, v):
        r = np.hypot(u, v); C = np.tile(srgb(EYE), (len(u), 1)); C = mix(C, EYELT, smoothstep(0.62, 0.42, np.hypot((u - 0.06) / 1.05, (v + 0.5) / 0.62)) * 0.8)
        C = mix(C, INK, smoothstep(0.76, 0.86, r)); return mix(C, "#FDFBF4", smoothstep(1.12, 0.88, np.hypot((u - glint[0]) / glint[2], (v - glint[1]) / (glint[2] * 1.25))))
    return look


def lay_eyes(k, surface, eyes, outline, look, line, lift=0.0024, cut=(0.32, 0.5), wide=1.0):
    """
    The five states of a pair of eyes on a skin: eyes holds each one's middle, the way it looks and its half sizes, the +X
    one first; outline is the open eye's in shares of them, u outward. Shut, squeezed and smiling eyes are strokes of ink
    laid on the sand as it is, with no lid of their own to match.
    """
    P, F, _ = k.surfaces[surface]; tree = BVHTree.FromPolygons(P.tolist(), F)
    def clip(O, a, b):
        R, d = [], [v - a - b * u for u, v in O]
        for i in range(len(O)):
            p, q, e, f = O[i - 1], O[i], d[i - 1], d[i]
            if (e > 0) != (f > 0): s = e / (e - f); R.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
            if f <= 0: R.append(q)
        return R
    def lay(state):
        for s, (c, d, half) in zip((1, -1), eyes):
            c, d = np.array(c, float), unit(*d); x = unit(*np.cross((0, 0, 1.0), d)); y = np.cross(d, x)
            def at(u, v):
                o = c + x * (s * u * half[0]) + y * (v * half[1]); h = tree.ray_cast(Vector(o + d * 0.25), Vector(-d)); return np.array(h[0]) + np.array(h[1]) * 0.35 * line
            if state in ("Open", "Fierce"):
                O = clip(outline, *cut) if state == "Fierce" else outline; k.decal(c, d, half, look, eps=lift, rings=14, segs=48, outline=polygon([(s * u, v) for u, v in O][::s]))
                if state == "Open": continue
                S = [[(u, cut[0] + cut[1] * u + 0.03) for u in np.linspace(-1.05, 0.8, 7)]]
            elif state == "Squeeze":
                S = [[(0.85, 0.62), (0.1, 0.32), (-0.7, -0.05)], [(-0.7, -0.05), (0.1, -0.3), (0.85, -0.52)]]
            else:
                b = -0.62 if state == "Shut" else 0.75; S = [[(u, -b * 0.42 + b * (1 - (u / 1.0) ** 2)) for u in np.linspace(-1.0, 1.0, 9)]]
            for j, L in enumerate(S):
                Q = [at(u * wide, v) for u, v in L]; r = line * np.interp(np.linspace(0, 1, len(Q)), [0, 0.25, 0.75, 1], [0.55, 1, 1, 0.55]); k.add(f"lid{s}{j}", outward(tube(Q, r, seg=8, per=5)), INK, "under", fuse=False)
    k.eye_states(lay, surface=surface)


# ==== Dunel ===============================================================================================================
VIEW = Photo(31.5, 12, 0.0007, 525, 743)
PROFILE = [(0.0, 0.284), (0.03, 0.282), (0.062, 0.275), (0.098, 0.256), (0.133, 0.222), (0.158, 0.177), (0.174, 0.138), (0.187, 0.1), (0.201, 0.062), (0.213, 0.03), (0.211, 0.012), (0.2, 0.0)]
SPAN_R = spline([(r, 0, z) for r, z in PROFILE], n=300); SPAN = float(np.linalg.norm(np.diff(SPAN_R, axis=0), axis=1).sum())


def mound(th, t):
    """The plain mound: round, a little slumped to one side, its foot drawn out into an apron and, behind, a low spit for a tail."""
    f = np.clip(np.asarray(t, float) / SPAN, 0, 1) * 299; r, z = np.interp(f, np.arange(300), SPAN_R[:, 0]), np.interp(f, np.arange(300), SPAN_R[:, 2])
    a = (np.degrees(th) - 163 + 180) % 360 - 180; low = smoothstep(0.14, 0.0, z)
    r = r * (1 + 0.085 * (0.5 - 0.5 * np.cos(th - 0.35)) * np.exp(-0.5 * ((z - 0.17) / 0.055) ** 2)) * (1 + 0.18 * np.exp(-0.5 * (a / 36) ** 2) * low ** 1.3) * (1 + 0.44 * np.exp(-0.5 * (((np.degrees(th) - 200 + 180) % 360 - 180) / 14) ** 2) * smoothstep(0.10, 0.0, z) ** 1.2) * (1 + 0.022 * np.sin(2 * th + 0.9) + 0.016 * np.sin(3 * th + 2.0)); lean = -0.013 * np.sin(np.pi * np.clip(z / 0.284, 0, 1))
    return np.stack([r * np.sin(th) + lean, -r * np.cos(th) + 0.4 * lean, z], -1)


# each lip: the picture's pixels with how far it stands out, then its way round behind in degrees, height and depth
LIPS = [
    ([(400, 395, .007), (460, 408, .004), (507, 449, .004), (570, 470, .010), (620, 480, .011), (660, 472, .009), (690, 440, .005)], [(-62, .243, .005), (126, .238, .004), (150, .216, .010), (176, .206, .012), (202, .226, .007), (228, .248, .002), (265, .240, .003)]),
    ([(380, 432, .010), (435, 438, .008), (465, 460, .003), (544, 502, .006), (590, 527, .013), (645, 542, .014), (685, 537, .011)], [(-58, .211, .008), (105, .190, .006), (122, .198, .008), (145, .172, .012), (164, .162, .009), (186, .180, .002), (210, .206, .004), (236, .192, .012), (258, .172, .014), (282, .186, .009)]),
    ([(322, 510, .012), (355, 490, .016), (395, 480, .017), (450, 490, .015), (510, 530, .008), (580, 565, .005), (625, 597, .008), (685, 590, .008), (730, 560, .004)], [(-60, .152, .007), (125, .146, .003), (148, .116, .007), (172, .108, .014), (196, .132, .016), (220, .160, .012), (246, .148, .003), (270, .136, .003), (285, .136, .005)]),
    ([(322, 534, .0), (355, 514, .0), (395, 504, .0), (450, 514, .0), (510, 553, .0), (580, 592, .0), (630, 622, .003), (690, 615, .007), (735, 578, .008)], [(-62, .134, .0), (125, .130, .007), (148, .098, .003), (172, .088, .010), (196, .104, .012), (220, .131, .005), (246, .132, .009), (268, .116, .006), (286, .118, .001)]),
    ([(290, 660, .013), (330, 690, .011), (390, 705, .009), (460, 695, .009), (530, 660, .012), (595, 640, .015), (655, 649, .015), (710, 625, .015), (740, 585, .014)], [(-62, .078, .013), (125, .112, .015), (148, .080, .013), (170, .062, .010), (194, .070, .004), (216, .100, .011), (242, .116, .015), (272, .088, .014)]),
    ([(270, 695, .009), (305, 730, .010), (370, 747, .010), (430, 742, .008), (475, 735, .003), (520, 720, .005), (580, 700, .010), (655, 712, .010), (710, 700, .007)], [(-60, .046, .010), (105, .074, .009), (122, .064, .005), (145, .044, .002), (170, .030, .006), (194, .042, .012), (218, .062, .013), (244, .060, .006), (272, .040, .007)]),
    ([(330, 780, .004), (400, 790, .004), (480, 785, .003), (540, 765, .005), (600, 750, .008), (660, 755, .007), (740, 740, .006)], [(125, .030, .004), (150, .020, .007), (180, .016, .006), (210, .022, .003), (240, .030, .006), (275, .018, .006)]),
]
EYES = [((457, 580), 15, (0.0118, 0.0150)), ((335, 566), -23, (0.0112, 0.0150))]
# the tuft, blade by blade as it is drawn: from its root to its tip, and how far this side of the tuft's middle its tip stands
TUFT = [([(462, 374), (440, 330), (414, 308), (398, 326), (391, 355)], .03), ([(458, 372), (440, 316), (404, 265)], .0), ([(472, 372), (462, 290), (435, 212)], -.03), ([(478, 378), (460, 318), (437, 268)], .04),
        ([(486, 374), (482, 280), (479, 203)], -.01), ([(497, 384), (494, 306), (496, 235)], .03), ([(500, 392), (488, 336), (468, 288)], .055), ([(506, 372), (508, 262), (526, 174)], .0),
        ([(516, 392), (534, 262), (595, 135)], .02), ([(526, 388), (538, 276), (577, 198)], .05), ([(540, 372), (578, 224), (663, 122)], -.02), ([(552, 380), (582, 284), (637, 193)], .02),
        ([(566, 376), (618, 250), (708, 196)], .0), ([(576, 366), (606, 270), (648, 198)], -.05), ([(584, 380), (622, 298), (674, 238)], .035), ([(594, 372), (640, 296), (686, 244)], -.03),
        ([(600, 384), (650, 310), (714, 271)], .01), ([(534, 396), (556, 300), (606, 214)], .06), ([(544, 402), (570, 330), (612, 288)], .075), ([(606, 388), (660, 338), (738, 319)], -.01),
        ([(556, 410), (598, 336), (664, 314), (714, 340), (755, 385)], .07), ([(586, 384), (644, 372), (690, 346)], .045), ([(594, 388), (650, 378), (706, 388)], .055),
        ([(520, 368), (530, 250), (556, 160)], -.05), ([(558, 368), (596, 256), (626, 160)], -.055), ([(546, 366), (548, 270), (530, 200)], -.06), ([(490, 366), (470, 290), (452, 236)], -.055), ([(610, 376), (672, 330), (728, 300)], -.06),
        ([(590, 366), (640, 260), (690, 214)], -.06), ([(470, 366), (430, 312), (408, 296)], -.05), ([(574, 392), (604, 340), (650, 292)], .08), ([(528, 404), (532, 338), (548, 268)], .085)]


def tuft(k, name, photo, blades, root, width, bone, deep=0.036, look=None, ground=None):
    """The blades of a tuft drawn in a picture's pixels, set about root (the tuft's middle) on the plane the camera sees; each
    stands in the sand of ground (a skin's tree)."""
    d, look = photo.d, photo.d if look is None else look; level = unit(d[0], d[1], 0); a0, c0 = photo.r @ root, photo.u @ root
    for i, (L, off) in enumerate(blades):
        n = len(L); g = np.linspace(0, 1, n); start = deep * np.clip(off / 0.06, -1, 1); P = []
        for (X, Y), q in zip(L, g):
            a, c = photo.plane(X, Y); y = start * (1 - q) + (start + off) * q; p = np.array(root, float) + photo.r * (a - a0) + level * y; p[2] = root[2] + (c - c0 - y * (photo.u @ level)) / photo.u[2]; P.append(p)
        h = ground.ray_cast(Vector((P[0][0], P[0][1], 9.0)), Vector((0, 0, -1.0)))[0] if ground else None
        if h is not None: P[0][2] = h[2]
        P[0] = P[0] - unit(*(P[1] - P[0])) * 1.5 * width; w = width * (0.86 + 0.28 * ((i * 7) % 5) / 4); turn = unit(*(look + 0.5 * photo.r * (((i * 5) % 7) / 3 - 1))); (V, F), C = blade(P, w, turn, tip=0.86 + 0.14 * ((i * 3) % 4) / 3, n=8 if n < 4 else 13); k.add(f"{name}{i}", (V, F), C, bone, fuse=False, surface="leaf")


def clump(k, name, root, r, bone, seed=1, colours=("#33471F", "#4C6829")):
    """The dark heart of a tuft, where the blades stand too thick to tell apart."""
    V, F = ell((0, 0, 0), (1, 1, 1), sub=3); a = np.arctan2(V[:, 1], V[:, 0]); V = V * (1 + 0.1 * np.sin(7 * a + seed)[:, None] * (1 - V[:, 2:] ** 2)); C = ramp((V[:, 2] + 0.2) / 1.1, [(0, colours[0]), (1, colours[1])])
    k.add(name, (V * np.array(r) + np.array(root, float), F), C, bone, fuse=False, surface="leaf")


def face_relief(P, th, t):
    """The hollow under the brow, the cheeks under the eyes and the slight brow over each."""
    d = np.zeros(len(P)); out = P[:, 1] < 0.02
    for g, z, wx, wz, h in ((-4, 0.156, 0.075, 0.026, -0.006), (-26, 0.112, 0.04, 0.024, 0.006), (16, 0.114, 0.045, 0.024, 0.006), (-4, 0.128, 0.022, 0.012, 0.004)):
        q = np.stack([P[:, 0] - math.sin(math.radians(g)) * 0.17, (P[:, 2] - z)], 1); d += h * np.exp(-0.5 * ((q[:, 0] / wx) ** 2 + (q[:, 1] / wz) ** 2)) * out
    return d


def dunel(src, out):
    k = Kit(src, coat="skin"); th = np.radians(np.r_[np.arange(-54, 48, 1.3), np.linspace(48, 306, 98)[:-1]]); D = Dune(mound, SPAN, th)
    L = D.lips([D.traced(VIEW, a, b) for a, b in LIPS])
    eyes = []
    for (X, Y), g, half in EYES:
        p, n = VIEW.hit(D.tree, X, Y); eyes.append((p, unit(math.sin(math.radians(g * 0.9)), -math.cos(math.radians(g * 0.9)), 0.16), half))
    def tone(P, C, A, T):
        # the hollow round the eyes lies in the brow's shade, its lower edge a slow wave between the cheeks; a ring of it about each eye
        X = (np.degrees(A) + 180) % 360 - 180; w = 0.142 + 0.005 * np.cos(np.radians((X + 4) * 9)) + 0.022 * smoothstep(22, 52, np.abs(X + 4)); brow = np.interp(A, D.th, L[2][0], period=2 * np.pi)
        C = mix(C, SHADE, 0.72 * smoothstep(60, 44, np.abs(X + 5)) * (T > brow + 0.004) * smoothstep(-0.0035, 0.0035, P[:, 2] - w))
        for c, _, h in eyes: C = mix(C, SHADE, 0.85 * smoothstep(1.75, 1.35, np.linalg.norm((P - c) / (h[0] * 1.02, 0.03, h[1]), axis=1)))
        return C
    V, F, C = D.skin(L, relief=face_relief, tone=tone, seed=4, fine=0.0065)
    k.add("mound", (V, F), C, "body", fuse=False)
    W = np.zeros((len(V), len(k.bones))); W[:, k.bones.index("body")] = 1; k.surfaces["mound"] = (V, F, W)
    # the paws: two smooth nubs of sand at its front
    for s, (x, y), turn in ((1, (0.136, -0.188), -24), (-1, (-0.15, -0.166), 34)):
        V, F = ell((0, 0, 0), (1, 1, 1), sub=4); V = V * (1 + 0.12 * V[:, 1:2]); q = V.copy(); V = V * (0.034, 0.05, 0.029); a = math.radians(turn); V = np.stack([V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a), V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a), V[:, 2]], 1) + (x, y, 0.026); V[:, 2] = np.maximum(V[:, 2], 0)
        C = mix(np.tile(srgb(SAND), (len(V), 1)), SHADE, smoothstep(-0.25, -0.5, q[:, 2])); C = mix(C, LIT, smoothstep(1.1, 0.85, np.hypot((q[:, 0] + 0.2 * s) / 0.3, (q[:, 1] + 0.35) / 0.42)) * (q[:, 2] > 0)); k.add(f"paw{s}", (V, F), C, share(**{"legR" if s > 0 else "legL": 0.6, "body": 0.4}), fuse=False)
    root = np.array([0.012, -0.022, 0.276]); sway = lambda V: 0.85 * smoothstep(root[2] - 0.01, root[2] + 0.075, V[:, 2]); hold = share(grass=sway, body=lambda V: 1 - sway(V))          # the roots stay in the sand
    clump(k, "heart", root + (0.004, 0, 0.002), (0.058, 0.04, 0.034), hold); tuft(k, "blade", VIEW, TUFT, root, 0.0158, hold, ground=D.tree)
    k.build(); lay_eyes(k, "mound", eyes, [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], sand_eye(), 0.0022); k.export(out)


if __name__ == "__main__":
    dunel(*args())
