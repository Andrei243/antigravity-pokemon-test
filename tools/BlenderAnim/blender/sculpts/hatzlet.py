# Hatzlet (Hațeglet, Carpathia No. 10141), sculpted from nothing on the skeleton and clips of the game's own export of it
# (sculptkit.py):
#   blender --background --factory-startup --python sculpts/hatzlet.py -- <the export's Hatzlet.glb> <out.glb>
#
# From its picture (docs/art/reference/gemini/carpathia/10141-Hatzlet.jpg) and its brief (CP-dex-3, "141. Hatzlet: a fossil
# pterosaur chick"): a young pterosaur that walks on its folded wings as on crutches. A great round head on a wrinkled
# neck, a long pale toothless beak that slopes down from under the eyes, a broken wall of stone for a crest down the back
# of the skull; a small sandy body, high at the shoulders; stout arms bent at the elbow and planted wide on clawed hands,
# and from each wrist the long wing finger thrown up behind, with the wing's skin hung in folds from it to the flank;
# short bent hind legs, a stub of a tail; flat pale stones set in the skin of head, shoulders and back.
#
# The line's frame is here; hatzegon.py takes it through sibling("hatzlet"), and the bats their wings: web (a wing's skin
# between its fingers, a colour for every point of either face), hand, pebble and boulder (stones), crease (a fold drawn on
# the skin), Beast (the two pterosaurs, built from a table of their own measures).
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, spline, outward, sibling, args

lu = sibling("lupling")
m = lu.mu
Frame, Fur, loft, mix, ramp, build, tint, tress = lu.Frame, lu.Fur, m.loft, m.mix, m.ramp, m.build, m.tint, m.tress
Turn = sibling("iepurel").Turn

COAT, SHADE, LIT, UNDER = "#B48C5E", "#85633F", "#C49E70", "#9A754C"
BEAK, BEAKD, STONE, STONED, PATCH, PATCHD = "#B5A48A", "#9A886F", "#AD9A81", "#867561", "#C8B9A0", "#B7A78F"
WEB, WEBD, WEBL, CLAW, LINE = "#8A6E50", "#5F4936", "#A5875F", "#94836A", "#5B4333"
IRIS, INK = "#7D7560", "#17130F"


# ==== the frame ==============================================================================================================
def web(rays, billow=0.0, hem=0.0, per=10, nu=26, thick=0.008, soft=False, start=0.03, way=None, ripple=None):
    """
    A wing's skin over rays (each a curve from the wrist or the arm out to the hem): billow: how far it bellies between two
    of them (one number, or one a gap) along way or its own normal; hem: how deep the hem is drawn in between them, a share
    of their length; soft: the rays are no fingers but lines a loose skin passes through; ripple(u, g): folds, how far each
    place stands off. Gives the shape and, for each point, how far out it lies, over which gap (0 to rays - 1) and which face.
    """
    R = np.stack([spline(r, n=61) for r in rays]); n = len(R); nv = per * (n - 1) + 1
    g = np.linspace(0, n - 1, nv); i = np.minimum(g.astype(int), n - 2); f = g - i
    each = lambda v: (np.full(n - 1, float(v)) if np.ndim(v) == 0 else np.array(v, float))[i]
    h, b = each(hem), each(billow); U = np.linspace(start, 1, nu); G = np.zeros((nu, nv, 3))
    for a, u in enumerate(U):
        q = u * (1 - h * np.sin(np.pi * f) ** 0.75)
        S = np.stack([np.stack([np.interp(q * 60, np.arange(61), r[:, c]) for c in range(3)], -1) for r in R])       # rays x nv x 3
        if soft:
            L = spline(np.stack([r[int(round(u * 60))] for r in R]), per=per); G[a] = L
        else:
            G[a] = S[i, np.arange(nv)] * (1 - f)[:, None] + S[i + 1, np.arange(nv)] * f[:, None]
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    W = N if way is None else np.broadcast_to(np.array(way, float), N.shape)
    G = G + W * (b * np.sin(np.pi * f))[None, :, None] * np.sin(np.pi * np.clip(U * 0.62 + 0.08, 0, 1))[:, None, None]
    uu, gg = np.meshgrid(U, g, indexing="ij")
    if ripple is not None:
        G = G + N * ripple(uu, gg)[..., None]
    V, F = sheet(lambda a, c: G, nu, nv, thick)
    return outward((V, F)), np.tile(uu.ravel(), 2), np.tile(gg.ravel(), 2), np.repeat([1, -1], nu * nv)


def side(shape, s):
    """A shape drawn on +X, or turned over for the other side."""
    V, F = shape
    return (V, F) if s > 0 else (np.asarray(V) * (-1, 1, 1), [list(f)[::-1] for f in F])


def crease(k, tree, name, pts, r, colour, bone, out=0.0004, reach=0.06, d=None, n=13):
    """A fold drawn on the skin: a thin dark line through places near it, fading at both ends."""
    P = []
    for p in spline(pts, n=n):
        if d is None:
            q, nr, _, _ = tree.find_nearest(Vector(p)); q, nr = np.array(q), np.array(nr)
        else:
            h = tree.ray_cast(Vector(np.array(p) + np.array(d) * reach), Vector(-np.array(d, float)))
            if h[0] is None:
                continue
            q, nr = np.array(h[0]), np.array(h[1])
        P.append(q + nr * out)
    w = np.sin(np.linspace(0.12, math.pi - 0.06, len(P))) ** 0.6 * r
    k.add(name, tube(P, w, seg=6, per=1), colour, bone, fuse=False)


def pebble(p, n, w, h, t, seed, up=(0, 0, 1)):
    """A flat stone set in the skin at p, looking along n: seven uneven corners, a bevelled rim, a plain face."""
    rs = np.random.RandomState(seed); n = unit(*n); u = np.array(up, float); u = unit(*(u - n * (u @ n) + 1e-6)); x = np.cross(u, n); V = []
    for i in range(7):
        a = 2 * math.pi * (i + rs.uniform(-0.28, 0.28)) / 7; o = (x * math.cos(a) * w + u * math.sin(a) * h) * rs.uniform(0.8, 1.12)
        V += [np.array(p) + o - n * t, np.array(p) + o * 0.98 + n * t * 0.3, np.array(p) + o * 0.72 + n * t]
    return hull(V, merge=8)


def boulder(c, r, seed, axes=None, n=20, cut=0.22):
    """A broken block of stone about c, r its three half sizes along axes (rows)."""
    rs = np.random.RandomState(seed); D = rs.normal(size=(n, 3)); D /= np.abs(D).max(1, keepdims=True) ** 0.75 * np.linalg.norm(D, axis=1, keepdims=True) ** 0.25
    A = np.eye(3) if axes is None else np.array(axes, float)
    return hull(np.array(c, float) + (D * (1 - cut * rs.rand(n))[:, None] * np.array(r, float)) @ A, merge=9)


def wall(outline, origin, ex, ez, t, seed, inset=0.12):
    """A broken slab of stone standing in the plane of ex and ez: its outline kept whole through the middle, both faces drawn
    in a little and dressed unevenly."""
    rs = np.random.RandomState(seed); p = np.array(outline, float); q = p.mean(0); n = np.cross(ex, ez); o = np.array(origin, float); N = len(p)
    p = p if (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum() > 0 else p[::-1]
    from sculptkit import earclip
    at = lambda P, d: o + P[:, :1] * ex + P[:, 1:] * ez + n * np.asarray(d, float).reshape(-1, 1)
    a = np.roll(p, 1, 0) - p; b = np.roll(p, -1, 0) - p; bis = a / np.linalg.norm(a, axis=1, keepdims=True) + b / np.linalg.norm(b, axis=1, keepdims=True)
    inn = p + (q - p) * inset; rings = [at(inn, t * rs.uniform(0.75, 1.1, N)), at(p, t * 0.5), at(p, -t * 0.5), at(inn, -t * rs.uniform(0.75, 1.1, N))]
    V, F = [], []
    def face(P):
        F.append(list(range(len(V), len(V) + len(P)))); V.extend(P)
    for x, y, z in earclip(p):
        face([rings[0][x], rings[0][y], rings[0][z]]); face([rings[3][z], rings[3][y], rings[3][x]])
    for u in range(3):
        for i in range(N):
            j = (i + 1) % N; A, B, C, D = rings[u][i], rings[u + 1][i], rings[u + 1][j], rings[u][j]; face([A, B, C]); face([A, C, D])
    return outward((np.array(V), F))


def hand(k, tag, c, f, w, L, r, h, colour, claw, bone, splay=(-46, -16, 12, 40), clawl=0.5, knuckle=1.12, drop=0.0):
    """A hand or a foot set flat at c, looking along f (on the ground): a palm w wide, a toe to each angle of splay, L long
    and r thick, arched over its knuckle, each with a curved claw."""
    f = unit(f[0], f[1], 0); c = np.array(c, float); x = np.array([-f[1], f[0], 0.0])
    k.add(tag, ell(c + (0, 0, h * 0.52), (w, w * 1.05, h * 0.62), rot=(0, 0, math.degrees(math.atan2(f[0], -f[1])))), colour, bone)
    for i, a in enumerate(splay):
        q = math.radians(a); d = f * math.cos(q) + x * math.sin(q); b = c + d * w * 0.62; g = L * (1.0 if abs(a) < 30 else 0.86)
        P = [b + (0, 0, h * 0.52), b + d * g * 0.5 + (0, 0, h * 0.62), b + d * g + (0, 0, r * 0.82)]
        k.add(f"{tag}toe{i}", tube(P, [r * 1.05, r * knuckle, r * 0.8], seg=12, per=4), colour, bone)
        e = P[2]; k.add(f"{tag}claw{i}", outward(tube([e - d * r * 0.2 + (0, 0, r * 0.2), e + d * L * clawl * 0.5 + (0, 0, r * 0.3), e + d * L * clawl * 0.95 - (0, 0, r * 0.72)], [r * 0.7, r * 0.56, r * 0.06], seg=9, per=4)), claw, bone, fuse=False, surface="shell")


# ==== the beast ==============================================================================================================
# Skeleton: body (0, 0, 0.36), neck and head (0, -0.15, 0.46), wing-arms legR/L (+-0.11, -0.1, 0.42), hind legs
# (+-0.08, 0.08, 0.3), tail (0, 0.15, 0.36).
class Chick:
    """Hatzlet's measures."""
    K, YAW, VOXEL, SEED = 1.0, -19, 0.0066, 5
    COLOURS = dict(coat=COAT, shade=SHADE, lit=LIT, under=UNDER, beak=BEAK, beakd=BEAKD, web=WEB, webd=WEBD, webl=WEBL, claw=CLAW, line=LINE)
    TRUNK = ((-0.172, 0.418, 0.074, 0.088, 0.09), (-0.13, 0.415, 0.1, 0.12, 0.116), (-0.06, 0.412, 0.104, 0.118, 0.122), (0.03, 0.402, 0.094, 0.1, 0.108), (0.1, 0.392, 0.084, 0.086, 0.096), (0.155, 0.386, 0.062, 0.064, 0.072), (0.19, 0.384, 0.038, 0.04, 0.045))
    BREAST = ((0, -0.142, 0.425), (0.088, 0.078, 0.105))
    NECK = (((0, -0.085, 0.45), 0.09, 0.09, 0.095), ((-0.002, -0.145, 0.53), 0.083, 0.088, 0.083), ((-0.008, -0.185, 0.585), 0.08, 0.086, 0.078), ((-0.012, -0.2, 0.65), 0.086, 0.09, 0.082))
    HEAD, SIZE, HYAW, HPITCH = (-0.014, -0.225, 0.692), 0.162, -6, 0
    SHOULDER = ((0.1, -0.1, 0.445), (0.062, 0.078, 0.082))
    ARM = (((0.1, -0.105, 0.44), 0.056, 0.062, 0.066), ((0.15, -0.075, 0.375), 0.052, 0.054, 0.056), ((0.195, -0.035, 0.305), 0.045, 0.047, 0.046), ((0.213, -0.07, 0.215), 0.045, 0.047, 0.044), ((0.222, -0.125, 0.12), 0.035, 0.036, 0.035), ((0.225, -0.155, 0.06), 0.031, 0.031, 0.032))
    STEP = (-0.0, -0.05)                                     # how far ahead the near and the far hand are set
    HAND = dict(w=0.041, L=0.062, r=0.0175, h=0.054)
    HIP = ((0.082, 0.105, 0.365), (0.05, 0.078, 0.088))
    SHANK = (((0.088, 0.085, 0.335), 0.05, 0.056, 0.062), ((0.108, 0.045, 0.255), 0.048, 0.049, 0.053), ((0.118, 0.095, 0.17), 0.037, 0.038, 0.04), ((0.12, 0.135, 0.105), 0.03, 0.031, 0.033), ((0.12, 0.118, 0.045), 0.032, 0.033, 0.03))
    HSTEP = (0.03, -0.035)
    FOOT = dict(w=0.036, L=0.05, r=0.016, h=0.046)
    TAIL = ([(0, 0.165, 0.4), (0.01, 0.21, 0.392), (0.026, 0.252, 0.402), (0.038, 0.278, 0.43)], [0.05, 0.036, 0.026, 0.013])
    FINGER = [(0, 0, 0), (0.07, 0.13, 0.062), (0.132, 0.245, 0.19), (0.172, 0.335, 0.35), (0.182, 0.375, 0.53)]      # from the wrist
    EDGE = [((0.142, 0.27, 0.37), (0.088, 0.13, 0.12)), ((0.055, 0.25, 0.3), (0.05, 0.12, 0.115))]                       # the hem's lowest places, and where the skin passes on its way
    FLANK = [(0.108, 0.125, 0.395), (0.1, 0.03, 0.34), (0.108, -0.045, 0.375)]
    # the head, in measures of its own (the skull about 1 in radius, looking along -y)
    SKULL = (("skull", (0, 0.06, 0.05), (0.84, 1.0, 0.86), (0, 0, 0)), ("cheek", (0.4, -0.3, -0.42), (0.42, 0.5, 0.42), (0, 0, 0)), ("brow", (0.6, -0.44, 0.4), (0.15, 0.32, 0.1), (-4, 0, -24)))
    BILL = (((0, -0.35, -0.12), 0.64, 0.7, 0.6), ((0, -0.8, -0.38), 0.52, 0.56, 0.56), ((0, -1.4, -0.84), 0.38, 0.41, 0.42), ((0, -2.05, -1.36), 0.265, 0.28, 0.3), ((0, -2.55, -1.78), 0.155, 0.16, 0.17), ((0, -2.76, -1.97), 0.065, 0.06, 0.065))
    HORN = (-0.84, 0.42, 0.12)                               # where the horn begins on the brow, how it falls back at the sides and over what height
    TONGUE = ((-1.2, -0.75, -0.3, -0.12), (-0.66, -0.44, -0.33, -0.27), 0.105)                                      # the horn that runs back along the mouth: y, z, half its breadth
    LIP = ((-0.08, -0.26), (-0.32, -0.33), (-0.75, -0.52), (-1.3, -0.95), (-1.9, -1.45), (-2.4, -1.83), (-2.72, -2.03))    # (y, z)
    NOSTRIL = ((-1.05, -0.42), (-1.2, -0.44), (-1.36, -0.55))
    BROWLINE = ((-0.92, 0.42), (-0.72, 0.56), (-0.42, 0.56), (-0.2, 0.42))


class Beast:
    def __init__(self, src, S):
        self.S = S; self.k = k = Kit(src, coat="scales"); self.T = Turn(S.YAW); self.C = S.COLOURS; self.K = S.K
        k.SCALE = S.K
        S_ = S; self.F = Frame(k, self.p(S.HEAD), S.SIZE * S.K, yaw=S.HYAW + S.YAW, pitch=S.HPITCH, roll=0)

    def p(self, q, s=1, dy=0.0):
        """A place in the chick's measures, on side s, set ahead by dy, on the model."""
        q = np.array(q, float) * (s, 1, 1) + (0, dy, 0)
        return self.T(*(q * self.K))

    def rows(self, R, s=1, dy=(0, 0)):
        """A limb's rows, its foot end dy ahead of its root."""
        n = len(R); return [(self.p(r[0], s, dy[0] + (dy[1] - dy[0]) * smoothstep(0, 1, i / (n - 1))), *(np.array(r[1:4]) * self.K)) for i, r in enumerate(R)]

    def body(self):
        k, S, C, K = self.k, self.S, self.C, self.K; up, back = (0, 0, 1), self.T.way(0, 1, 0); X = tuple(self.T.way(1, 0, 0))
        k.add("trunk", loft([(self.p((0, y, z)), w * K, lo * K, hi * K) for y, z, w, lo, hi in S.TRUNK], up, sq=2.15, seg=28, side=X), C["coat"], "body")
        c, r = S.BREAST; k.add("breast", self.T.put(ell(np.array(c) * K, np.array(r) * K)), C["coat"], "body")
        N = self.rows(S.NECK); k.add("neck", loft(N, back, side=X, seg=26), C["coat"], "head")
        k.add("neckroot", loft([(q, a * 0.92, b * 0.92, c * 0.92) for q, a, b, c in N[:3]], back, side=X), C["coat"], "body")            # so that the breast doesn't gape when the head goes back
        for s, b in ((1, "R"), (-1, "L")):
            st = S.STEP[s < 0]; hs = S.HSTEP[s < 0]
            c, r = S.SHOULDER; k.add(f"shoulder{b}", self.T.put(ell(np.array(c) * (s, 1, 1) * K, np.array(r) * K, rot=(-14, 0, 12 * s))), C["coat"], f"leg{b}")
            k.add(f"arm{b}", loft(self.rows(S.ARM, s, (0, st)), back, side=X, seg=20), C["coat"], f"leg{b}")
            w = self.p(S.ARM[-1][0], s, st); hd = {q: v * K for q, v in S.HAND.items()}
            hand(k, f"hand{b}", (w[0], w[1], 0) + self.T.way(0.12 * s, -1, 0) * 0.022 * K, self.T.way(0.2 * s, -1, 0), colour=C["coat"], claw=C["claw"], bone=f"leg{b}", splay=[a * s for a in (-48, -16, 14, 44)], **hd)
            c, r = S.HIP; k.add(f"hip{b}", self.T.put(ell((np.array(c) * (s, 1, 1) + (0, hs * 0.3, 0)) * K, np.array(r) * K, rot=(26, 0, 0))), C["coat"], f"hind{b}")
            k.add(f"shank{b}", loft(self.rows(S.SHANK, s, (0, hs)), back, side=X, seg=18), C["coat"], f"hind{b}")
            w = self.p(S.SHANK[-1][0], s, hs); fd = {q: v * K for q, v in S.FOOT.items()}
            hand(k, f"foot{b}", (w[0], w[1], 0) + self.T.way(0, -1, 0) * 0.02 * K, self.T.way(0.25 * s, -1, 0), colour=C["coat"], claw=C["claw"], bone=f"hind{b}", splay=[a * s for a in (-40, -13, 13, 40)], **fd)
        P, R = S.TAIL; k.add("tail", tube([self.p(q) for q in P], np.array(R) * K, seg=16), C["coat"], "tail")

    def wings(self):
        k, S, C, K = self.k, self.S, self.C, self.K
        for s, b in ((1, "R"), (-1, "L")):
            st = S.STEP[s < 0]; W = np.array(S.ARM[-1][0]) + (0.004, 0.022, 0.014)
            q = lambda o: W + np.array(o, float)
            to = lambda P: [self.p(x, s, st * (1 - smoothstep(0.0, 0.3, np.linalg.norm(np.array(x) - W)))) for x in P]
            half = lambda e, lift=0.0: [W, (W + np.array(e)) / 2 + (0, 0, lift), np.array(e, float)]
            E, H = [q(e) for e, _ in S.EDGE], [q(h) for _, h in S.EDGE]
            elbow = np.array(S.ARM[2][0]) + (0.0, 0.03, 0.012)
            rays = [[q(f) for f in S.FINGER]] + [[W, h, e] for e, h in zip(E, H)] + [half(f, -0.004) for f in S.FLANK] + [half(elbow)]
            amp = 0.0085 * K; fold = lambda u, g: amp * np.sin(2 * np.pi * (g * 1.5 + 0.15)) * smoothstep(0.05, 0.6, u) * smoothstep(0, 0.4, g) * smoothstep(len(rays) - 1, len(rays) - 1.6, g)
            (V, Q), u, g, f = web([to(r) for r in rays], per=14, nu=26, thick=0.0085 * K, soft=True, ripple=fold)
            if s < 0:
                pass
            w = np.sin(2 * np.pi * (g * 1.5 + 0.15)) * (f if s > 0 else -f)
            c = np.tile(srgb(C["web"]), (len(V), 1)); a = smoothstep(0.05, 0.45, u)
            c = mix(c, C["webd"], smoothstep(-0.1, -0.85, w) * a * 0.85); c = mix(c, C["webl"], smoothstep(0.3, 0.95, w) * a * 0.7)
            c = mix(c, C["webd"], 0.45 * smoothstep(1.8, 3.2, g))                                              # the shade under the arm
            hold = np.clip(1 - 0.9 * smoothstep(1.6, 3.4, g) * smoothstep(0.35, 0.9, u) * (1 - smoothstep(4.6, 6.0, g)), 0, 1)
            tint(k, f"web{b}", (V, Q), c, f"leg{b}", share=lambda P, h=hold, b=b: {f"leg{b}": h, "body": 1 - h}, surface="leather")
            L = spline(to([q(x) for x in S.FINGER]), n=31); r = np.interp(np.linspace(0, 1, 31), [0, 0.12, 0.5, 0.85, 1], [0.024, 0.021, 0.0165, 0.011, 0.003]) * K
            k.add(f"finger{b}", outward(tube(L, r, seg=12, per=1)), C["edge"] if "edge" in C else C["coat"], f"leg{b}", fuse=False)

    def head(self):
        """In its own measures: the skull about 1 in radius, looking along -y."""
        k, F, C, S = self.k, self.F, self.C, self.S
        for nm, c, r, rot in S.SKULL:
            F.add(nm, ell(c, r, rot=rot), C["coat"], both=c[0] > 0)
        F.add("beak", loft(S.BILL, (0, 0, 1), seg=24, sq=2.3), C["beak"])

    def beakzone(self, q):
        """How far in front of the horn's edge a place of the head's own measures lies (over nought: horn)."""
        x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; a, b, h = self.S.HORN; ty, tz, tw = self.S.TONGUE
        front = a - y - b * x - 0.9 * np.maximum(z - h, 0)
        tongue = tw - np.abs(z - np.interp(y, ty, tz)) * 0.9 - 0.16 * smoothstep(ty[-1] - 0.43, ty[-1] + 0.02, y)
        return np.maximum(front, np.where((y < ty[-1] + 0.06) & (x > 0.2), tongue, -1))

    def cast(self, tree, y, z, s, lift=0.006):
        F = self.F; w = F.way((s, 0, 0)); h = tree.ray_cast(Vector(F.at((0, y, z)) + w * F.g * 2), Vector(-w))
        return np.array(h[0]) + np.array(h[1]) * lift * F.g if h[0] is not None else None

    def face(self, tree):
        k, F, C = self.k, self.F, self.C
        for s in (1, -1):
            for nm, L, r in (("lip", self.S.LIP, 0.034), ("nostril", self.S.NOSTRIL, 0.06)):
                P = [p for p in (self.cast(tree, y, z, s) for y, z, _ in spline([(y, z, 0) for y, z in L], n=17)) if p is not None]
                w = np.interp(np.linspace(0, 1, len(P)), [0, 0.12, 0.7, 1], [0.75, 1, 1, 0.5] if nm == "lip" else [0.35, 1, 0.9, 0.4]) * r * F.g
                k.add(f"{nm}{s}", tube(P, w, seg=6, per=1), C["line"], "head", fuse=False)
            if not self.S.BROWLINE:
                continue
            P = [self.cast(tree, y, z, s) for y, z, _ in spline([(y, z, 0) for y, z in self.S.BROWLINE], n=9)]
            k.add(f"browline{s}", tube([p for p in P if p is not None], np.array([0.012, 0.024, 0.028, 0.03, 0.03, 0.028, 0.024, 0.018, 0.008])[:sum(p is not None for p in P)] * F.g, seg=6, per=1), C["shade"], "head", fuse=False)

    def skin(self, P, C0):
        C, F, K = self.C, self.F, self.K; q = F.back(P); t = self.T.back(P) / K; x, y, z = np.abs(t[:, 0]), t[:, 1], t[:, 2]
        hd = inside(np.linalg.norm(q * (1, 0.9, 1) - (0, 0, 0), axis=1) - 1.35, 0.08); front = smoothstep(-0.6, -0.9, q[:, 1])
        body = 1 - np.maximum(hd, front)
        A = np.tile(srgb(C["coat"]), (len(P), 1))
        A = mix(A, C["under"], body * smoothstep(0.35, 0.27, z + 0.2 * np.clip(-y - 0.02, 0, 0.2)) * smoothstep(0.13, 0.09, x) * 0.85)                 # the belly, in its own shade
        A = mix(A, C["lit"], body * smoothstep(0.47, 0.54, z) * 0.55)
        A = mix(A, C["shade"], (1 - front) * 0.6 * smoothstep(-0.45, -0.8, q[:, 2]) * hd)                                                             # under the jaw
        e = self.beakzone(q); near = (np.abs(q[:, 0]) < 0.95) * (q[:, 2] < 0.6)
        A = mix(A, C["beak"], smoothstep(-0.02, 0.02, e) * near)
        lip = np.interp(q[:, 1], [y for y, _ in self.S.LIP[::-1]], [z for _, z in self.S.LIP[::-1]])
        A = mix(A, C["beakd"], smoothstep(-0.02, 0.02, e) * near * smoothstep(0.05, -0.1, q[:, 2] - lip) * 0.42)
        return mix(A, C["beakd"], smoothstep(self.S.LIP[-1][0] + 0.3, self.S.LIP[-1][0] - 0.2, q[:, 1]) * 0.35)

    def folds(self, tree, lines, r=0.0036):
        """Folds drawn on both flanks: (bone, places) each."""
        for s, B in ((1, "R"), (-1, "L")):
            for j, (bone, L) in enumerate(lines):
                crease(self.k, tree, f"fold{B}{j}", [self.p(q, s) for q in L], r * self.K, self.C["shade"], bone.format(s=B))

    def stones(self, fur, places, seed, t=0.0085):
        """Flat stones set in the hide: (bone, place, half width, half height) each, each snapped to the skin."""
        G = {}
        for i, (bone, q, w, h) in enumerate(places):
            c = self.F.at(q) if bone == "head" else self.p(q); p, n = fur.near(c)
            G.setdefault((bone, i % 3 == 1), []).append(pebble(p, n, w * self.K, h * self.K, t * self.K, seed + i, up=(0.2, 0.1, 1)))
        for (bone, d), S in G.items():
            self.k.add(f"stone{bone}{int(d)}", m.join(S), PATCHD if d else PATCH, bone, fuse=False, surface="shell")

    def eye(self):
        I, W, K_ = srgb(self.C.get("iris", IRIS)), srgb("#F8F6EE"), srgb(INK)
        def look(u, v):
            c = np.tile(I, (len(u), 1)); r = np.hypot(u, v)
            c = mix(c, "#5A5340", smoothstep(0.1, 0.8, v))
            c[r > 0.88] = K_
            c[np.hypot((u + 0.04) / 0.44, (v - 0.02) / 0.5) < 1] = K_
            c[np.hypot((u + 0.32) / 0.23, (v - 0.34) / 0.25) < 1] = W
            return c
        return look

    ALMOND = [(-1.0, -0.42), (-0.62, 0.34), (-0.1, 0.9), (0.45, 0.94), (0.92, 0.5), (1.08, -0.05), (0.8, -0.62), (0.25, -0.95), (-0.45, -0.88)]



def hatzlet(src, out):
    b = Beast(src, Chick); k, F, C = b.k, b.F, b.C
    b.body(); b.head()
    fur = Fur(k, Chick.VOXEL, 4, 3)
    b.wings(); b.face(fur.tree)
    # the neck's wrinkles: rings of loose skin under the jaw and at its root
    for i, (z, a0, a1, y0) in enumerate(((0.565, 10, 118, -0.18), (0.548, -110, -20, -0.17), (0.535, 28, 100, -0.165), (0.525, -60, 22, -0.158), (0.508, 40, 125, -0.14), (0.505, -120, -45, -0.14))):
        L = [b.p((0.085 * math.sin(math.radians(a)), y0 - 0.085 * math.cos(math.radians(a)), z + 0.03 * (1 - math.cos(math.radians(a))))) for a in np.linspace(a0, a1, 9)]
        crease(k, fur.tree, f"wrinkle{i}", L, 0.0036, SHADE, "head" if i < 3 else "body", n=17)
    # and folds at the shoulder, the breast and the thigh
    b.folds(fur.tree, (("body", ((0.03, -0.215, 0.44), (0.05, -0.2, 0.4), (0.065, -0.18, 0.36))), ("leg{s}", ((0.135, -0.14, 0.44), (0.155, -0.12, 0.405), (0.17, -0.09, 0.36))), ("hind{s}", ((0.12, 0.06, 0.4), (0.13, 0.035, 0.35), (0.13, 0.03, 0.3)))))
    # the crest: a wall of broken stone from the crown down the back of the skull, cracked across
    ex, ez, O = F.way((0, 1, 0)) * F.g, F.way((0, 0, 1)) * F.g, F.at((0, 0, 0)); on = lambda y, z, x=0.0: F.at((x, y, z))
    for i, (L, t, col, x) in enumerate((([(-0.34, 0.66), (-0.36, 0.86), (-0.2, 1.17), (0.06, 1.12), (0.12, 1.24), (0.3, 1.4), (0.56, 1.38), (0.82, 1.17), (0.96, 1.12), (0.93, 0.86), (1.0, 0.66), (0.7, 0.5), (0.2, 0.6)], 0.2, STONE, 0.0), ([(0.78, 0.42), (0.86, 0.72), (1.1, 0.7), (1.08, 0.5), (1.17, 0.4), (1.1, 0.1), (0.96, 0.02), (0.88, 0.2)], 0.15, STONED, 0.03))):
        k.add(f"crest{i}", wall(np.array(L) * F.g, O, ex / F.g, ez / F.g, t * F.g, 41 + i), col, "head", fuse=False, surface="shell")
    for i, L in enumerate((((-0.02, 1.1), (0.12, 0.98), (0.08, 0.86), (0.22, 0.74)), ((0.52, 1.34), (0.48, 1.16), (0.6, 1.04), (0.55, 0.9), (0.62, 0.78)), ((0.88, 1.1), (0.76, 0.98), (0.8, 0.84)))):
        for s in (1, -1):
            k.add(f"crack{i}{s}", tube([on(y, z, 0.212 * s) for y, z in L], np.linspace(0.02, 0.008, len(L)) * F.g, seg=5, per=1), "#5E5144", "head", fuse=False)
    H = "head"
    b.stones(fur, ((H, (0.4, -0.62, 0.7), 0.017, 0.02), (H, (0.2, -0.6, 0.76), 0.011, 0.011), (H, (0.62, -0.2, 0.78), 0.015, 0.012), (H, (0.84, 0.2, 0.0), 0.031, 0.036), (H, (0.66, 0.45, 0.56), 0.02, 0.022), (H, (0.8, 0.52, -0.1), 0.016, 0.025), (H, (0.8, 0.3, -0.42), 0.011, 0.013),
                   (H, (-0.7, 0.2, 0.3), 0.026, 0.03), (H, (-0.72, 0.5, -0.1), 0.02, 0.022), (H, (0.2, 1.0, -0.2), 0.024, 0.03), (H, (-0.3, 0.95, 0.0), 0.018, 0.02), (H, (-0.5, -0.6, 0.66), 0.016, 0.018),
                   ("legR", (0.14, -0.13, 0.485), 0.032, 0.028), ("legR", (0.15, -0.165, 0.44), 0.014, 0.018), ("legR", (0.158, -0.085, 0.44), 0.013, 0.014), ("legL", (-0.14, -0.13, 0.485), 0.03, 0.026), ("legL", (-0.155, -0.15, 0.44), 0.015, 0.018),
                   ("body", (0.06, -0.09, 0.54), 0.023, 0.017), ("body", (0.075, -0.02, 0.51), 0.03, 0.026), ("body", (0.0, -0.05, 0.54), 0.03, 0.024), ("body", (0.03, 0.03, 0.515), 0.032, 0.026), ("body", (0.085, 0.04, 0.46), 0.02, 0.017), ("body", (0.05, 0.1, 0.485), 0.028, 0.022), ("body", (0.09, 0.12, 0.43), 0.012, 0.012),
                   ("body", (-0.06, -0.06, 0.525), 0.027, 0.022), ("body", (-0.06, 0.05, 0.49), 0.03, 0.024), ("body", (-0.075, 0.12, 0.45), 0.018, 0.016), ("body", (0.0, 0.125, 0.485), 0.022, 0.018)), 60)
    build(k, b.skin, voxel=Chick.VOXEL, smooth=4, band=0.006, wband=0.03)
    lu.eyes(k, F, (0.74, -0.44, 0.14), (0.92, -0.38, 0.08), (0.27, 0.235), Beast.ALMOND, b.eye(), COAT, INK, rim=INK, rimwide=1.14, line=0.17, lift=0.0044, shut=1.14)
    k.export(out)


if __name__ == "__main__":
    hatzlet(*args())
