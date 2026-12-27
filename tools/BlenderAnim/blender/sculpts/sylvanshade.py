# Sylvanshade sculpted from nothing on the skeleton and clips of the game's own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sylvanshade.py -- <the export's Sylvanshade.glb> <out.glb>
#
# Trevenant grown (trevenant.py), from our own drawing and its three views: a dark tree walking, twice as old. The trunk is
# a bundle of strands wound round one another, pinched at its waist and spreading into great roots before it and a train of
# thin roots trailing behind over the ground (here back and to +X, where both cameras see it). Where Trevenant had two
# antlers and a tuft it has a whole canopy of bare boughs, hung with torn curtains of moss that give a green light: the
# first thing to be seen. In a knot of the trunk, under the crown, a black hollow with three red eyes. Long arms with
# clawed hands of five twigs hang at its sides; moss, ivy and shelves of fungus grow on it.
# The skeleton: body (0, 0, 0.456), armR/armL (+-0.084, 0, 0.576), legR/legL (+-0.063, 0, 0.24); no head bone, so the crown,
# the canopy and the eyes are the body's. crown() turns the drawing's own pixels into places of the canopy.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, sheet, srgb, inside, smoothstep, unit, spline, frames, outward, sibling, args

gl = sibling("glacirune")
Bird, ramp = gl.Bird, gl.ramp
cutout = sibling("totemsight").cutout
caster = sibling("cerberhound").caster
ropes = sibling("tanglewood").ropes
states = sibling("raitenko").states

BARK, BARKLT, BARKDK, BARKINK = "#424138", "#5E5E50", "#2B2A25", "#1B1B17"
MOSS, MOSSDK, IVY = "#55683A", "#3F4F2A", "#2F5244"
WISP, WISPLT, WISPDK = "#5FAE7C", "#8ED2A2", "#34704C"
FUNGUS, FUNGUSDK = "#8A7868", "#5E5147"
HOLE, RED, REDLT, REDDK, PUPIL = "#0E0C0C", "#EE2B30", "#FF6E62", "#A3141C", "#2A0406"
VOXEL = 0.0078


# ==== the trunk: strands wound round a core =======================================================================================
ZS = [0.0, 0.08, 0.16, 0.24, 0.34, 0.44, 0.52, 0.6, 0.68, 0.74]
RS = [0.15, 0.118, 0.1, 0.088, 0.074, 0.067, 0.078, 0.084, 0.078, 0.05]
XS = [0.0, 0.0, 0.0, 0.002, 0.004, 0.0, -0.004, 0.0, 0.0, 0.0]
YS = [0.02, 0.018, 0.014, 0.01, 0.006, 0.004, 0.0, 0.0, 0.004, 0.01]
STRANDS = 7


def strand_at(i, z):
    """The middle and the thickness of a strand of the trunk at a height."""
    z = np.asarray(z, float); R = np.interp(z, ZS, RS); a = 2 * math.pi * (i + 0.22 * math.sin(i * 2.3)) / STRANDS + 7.5 * np.clip(z - 0.16, 0, 0.5) + 0.2 * np.sin(11 * z + i * 1.7)
    r = R * (0.37 + 0.09 * math.sin(i * 1.9 + 1)); q = R - r * 0.66
    return np.stack([np.interp(z, ZS, XS) + q * np.cos(a), np.interp(z, ZS, YS) + q * np.sin(a) * 0.94, z], -1), r


def bark(P):
    """Which strand a place lies on and how near its cleft it is: (0 on a strand's back .. 1 in a cleft)."""
    D = np.stack([np.linalg.norm((P - c)[:, :2], axis=1) / r for c, r in (strand_at(i, P[:, 2]) for i in range(STRANDS))], 1)
    D.sort(axis=1)
    return D[:, 1] - D[:, 0], D[:, 0]


def add_trunk(b):
    z = np.linspace(0.13, 0.69, 13)
    b.add("core", tube(np.stack([np.interp(z, ZS, XS), np.interp(z, ZS, YS), z], 1), np.interp(z, ZS, RS) * 0.66, seg=20, per=3), BARK, "body")
    for i in range(STRANDS):
        P, R = strand_at(i, z); b.add(f"strand{i}", tube(P, R, seg=12, per=3), BARK, "body")
    # the brow and cheeks of the knot the eyes lie in, and the shoulders the arms leave from
    for s in (1, -1):
        b.add(f"knot{s}", tube([(s * 0.05, -0.02, 0.76), (s * 0.026, -0.062, 0.698), (s * 0.052, -0.075, 0.655), (s * 0.065, -0.07, 0.6), (s * 0.046, -0.076, 0.545), (s * 0.014 + 0.006, -0.077, 0.492), (s * 0.02 + 0.034, -0.064, 0.44), (s * 0.02 + 0.06, -0.04, 0.39)],
                               [0.016, 0.022, 0.022, 0.019, 0.02, 0.018, 0.017, 0.01], seg=12, per=4), BARK, "body")
    b.add("shoulders", tube([(-0.105, 0.0, 0.565), (0, 0.012, 0.6), (0.105, 0.0, 0.565)], [0.042, 0.05, 0.042], seg=14), BARK, "body")
    # the train's mass behind: a dark skirt of root sloping to the ground, back and to +X
    b.add("train", tube([(0.0, 0.045, 0.3), (0.045, 0.085, 0.18), (0.115, 0.15, 0.08), (0.19, 0.215, 0.036), (0.25, 0.265, 0.016)], [0.05, 0.068, 0.056, 0.03, 0.012], seg=16), BARKDK, "root")
    gap = lambda P: bark(P)[0]
    up = lambda P: P[:, 1] < 0.12
    b.paint(lambda P: inside(gap(P) - 0.42, 0.16) * up(P) * (P[:, 2] < 0.71), BARKDK, on=["strand", "core"])
    b.paint(lambda P: inside(gap(P) - 0.2, 0.08) * up(P) * (P[:, 2] < 0.71), BARKINK, on=["strand", "core"])
    b.paint(lambda P: inside(0.75 - gap(P), 0.3) * inside(P[:, 1] - 0.03, 0.05) * 0.75, BARKLT, on=["strand"])
    b.paint(lambda P: inside(P[:, 1] + 0.088, 0.006) * inside(0.42 - P[:, 2], 0.02) * 0.8, BARKLT, on=["knot"])


def bough(b, name, pts, radii, bone, seed=0, n=22, seg=9, moss=0.0, tip=True, ribs=3):
    """A bare bough or root in one piece: ribbed, dark in its furrows, moss (0..1, how much of it) lying on its back."""
    rs = np.random.RandomState(seed); L = spline(pts, n=n); t = np.linspace(0, 1, n); R = np.interp(t, np.linspace(0, 1, len(radii)), radii)
    T, A, B = frames(L); an = np.arange(seg) * 2 * math.pi / seg; f = rs.uniform(0, 6); V, H, G = [], [], []
    for i in range(n):
        w = np.sin(ribs * an + 5 * t[i] + f); r = R[i] * (1 + 0.1 * w + 0.05 * math.sin(21 * t[i] + f)); o = np.outer(np.cos(an), A[i]) + np.outer(np.sin(an), B[i])
        V.append(L[i] + o * r[:, None]); H.append(w); G.append((o[:, 2] > 0.25) * (math.sin(11 * t[i] + f) + 1.2 * math.sin(4.3 * t[i] + 2 * f) > 1.3 - 2.6 * moss) * (moss > 0))
    V = np.vstack(V + [L[:1] - T[:1] * R[0] * 0.4, L[-1:] + T[-1:] * R[-1] * 1.5]); H = np.concatenate(H + [[0.0, 0.3]]); G = np.concatenate(G + [[False, False]])
    F = [[i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j] for i in range(n - 1) for j in range(seg)]
    F += [[n * seg, (j + 1) % seg, j] for j in range(seg)] + [[n * seg + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg] for j in range(seg)]
    C = ramp(H, [(-0.9, BARKDK), (-0.2, BARK), (0.4, BARK), (0.95, BARKLT)]); C[G] = np.where(H[G][:, None] > 0, srgb(MOSS), srgb(MOSSDK))
    b.add(name, outward((V, F)), None, bone, tint=C, fuse=False)
    return L, R


# ==== the canopy ==================================================================================================================
# Each bough: its places in the drawing's own pixels, its root's thickness, how far it leans back or forward. The crown is a
# fan set in the plane that both of the game's cameras see broad, each bough leaving that plane on its own side.
FAN = math.radians(27)
crown = lambda X, Y, d=0.0: np.array([(X - 455) * SPREAD * math.cos(FAN) - d * math.sin(FAN), (X - 455) * SPREAD * math.sin(FAN) + d * math.cos(FAN), (735 - Y) * 0.00133])
SPREAD = 0.00148
BOUGHS = [([(438, 262), (392, 224), (338, 206), (292, 214), (250, 192), (214, 170), (176, 168)], 0.034, -0.03), ([(436, 278), (384, 250), (334, 236), (286, 252), (246, 240), (212, 250)], 0.029, 0.09),
          ([(440, 246), (398, 188), (346, 166), (300, 156), (262, 126), (224, 100)], 0.032, 0.1), ([(444, 236), (412, 172), (370, 140), (342, 106), (322, 86), (292, 76)], 0.03, -0.12),
          ([(448, 230), (426, 164), (398, 136), (390, 96), (402, 62), (420, 28)], 0.029, 0.03), ([(455, 226), (446, 156), (426, 122), (434, 88), (428, 62)], 0.025, 0.16),
          ([(462, 226), (480, 160), (512, 116), (494, 90), (460, 56)], 0.027, -0.1), ([(468, 230), (506, 166), (536, 130), (540, 94), (566, 56)], 0.029, 0.07),
          ([(472, 240), (528, 184), (560, 140), (576, 112), (612, 92)], 0.031, 0.15), ([(474, 252), (542, 198), (592, 172), (624, 146), (640, 104)], 0.032, 0.0),
          ([(476, 268), (546, 222), (602, 212), (636, 182), (674, 170)], 0.031, -0.09), ([(474, 284), (540, 246), (592, 254), (628, 240), (662, 250)], 0.029, 0.09)]
# each curtain of moss: its bough, from where to where along it, how long, its seed
WISPS = [(0, 0.66, 0.95, 0.14, 1), (1, 0.52, 0.94, 0.17, 7), (2, 0.78, 0.98, 0.1, 3), (3, 0.6, 0.9, 0.15, 5), (4, 0.8, 1.0, 0.12, 6), (6, 0.76, 1.0, 0.1, 8), (8, 0.62, 0.92, 0.16, 9), (9, 0.72, 0.98, 0.13, 10), (10, 0.7, 0.96, 0.12, 11), (11, 0.4, 0.86, 0.19, 12)]


def add_canopy(b):
    """Twelve long boughs that thin quickly and fork again and again, each fork bent on along it and turned up at its end."""
    lines = []; rs = np.random.RandomState(2709); up = np.array([0, 0, 1.0]); low = lambda q: np.stack([(p[0], p[1], min(p[2], 0.8 + (p[2] - 0.8) * 0.54)) for p in np.array(q)])      # the top held down: what stands over it makes the eyes smaller
    for i, (P, r, lean) in enumerate(BOUGHS):
        m = len(P) - 1; Q = np.array([crown(X, Y, lean * (j / m) ** 0.8) for j, (X, Y) in enumerate(P)]); taper = np.interp(np.linspace(0, 1, m + 1), [0, 0.2, 0.45, 0.75, 1], [1, 0.66, 0.48, 0.33, 0.08])
        L, R = bough(b, f"bough{i}", low(Q), taper * r, "body", seed=i, seg=8, moss=0.42); lines.append(L)
        for j, t in enumerate((0.32, 0.52, 0.74)):
            k = int(t * 21); d = unit(*(L[k + 1] - L[k - 1])); side = np.cross(d, unit(-math.sin(FAN), math.cos(FAN), 0)); side = side * (1 if side[2] > 0 else -1) * (1 if (j + i) % 3 else -0.7); e = unit(*(d * 0.75 + side * 0.8 + np.array([0, rs.uniform(-0.5, 0.5), 0])))
            long = (0.2, 0.165, 0.11)[j] * rs.uniform(0.82, 1.12); q = [L[k], L[k] + e * long * 0.34, L[k] + (e + d * 0.5) * long * 0.56 + up * long * 0.02, L[k] + (e + d * 0.55) * long * 0.72 + up * long * 0.32]
            F, _ = bough(b, f"fork{i}_{j}", low(q), [R[k] * 0.78, max(R[k] * 0.62, 0.0068), max(R[k] * 0.46, 0.0054), 0.0022], "body", seed=40 + 4 * i + j, n=9, seg=6, ribs=2)
            if j == i % 2:                                                # and off one of them a twig, the other way
                h = unit(*(F[5] - F[4])); w = unit(*(h * 0.7 - side * 0.55 + up * 0.5)); g = long * 0.42; r_ = max(R[k] * 0.44, 0.0056)
                bough(b, f"twig{i}_{j}", low([F[4], F[4] + w * g * 0.5, F[4] + w * g + up * g * 0.18]), [r_, r_ * 0.8, 0.002], "body", seed=i + 7 * j, n=6, seg=5, ribs=2)
    # the curtains, all in one piece, since each piece of light is a material of its own
    Vs, Fs, Cs, o = [], [], [], 0
    for i, t0, t1, long, seed in WISPS:
        V, F, C = curtain(lines[i], t0, t1, long, seed); Vs.append(V); Fs += [[q + o for q in f] for f in F]; Cs.append(C); o += len(V)
    b.add("wisps", (np.vstack(Vs), Fs), None, "body", tint=np.vstack(Cs), fuse=False, glow=WISP)


def curtain(L, t0, t1, long, seed):
    """A curtain of moss hung along a stretch of a bough: draped over its back, torn below into long uneven drips."""
    rs = np.random.RandomState(seed); w = np.linalg.norm(np.diff(L, axis=0), axis=1).sum() * (t1 - t0); m = max(int(round(w / 0.019)), 4); per = 6; nu = m * per + 1; nv = 9
    S = np.stack([np.interp(np.linspace(t0, t1, nu), np.linspace(0, 1, len(L)), L[:, c]) for c in range(3)], 1)
    u = np.linspace(0, m, nu); k = np.minimum(u.astype(int), m - 1); g = u - k; tall = 0.3 + 0.55 * rs.rand(m) ** 1.7; tall[rs.randint(1, m - 1)] = 1.15; tall[rs.randint(0, m)] = 0.95
    low = np.minimum(tall[np.maximum(k - 1, 0)], tall[k]) * (g < 0.5) + np.minimum(tall[np.minimum(k + 1, m - 1)], tall[k]) * (g >= 0.5)
    drop = long * (low * 0.72 + (tall[k] - low * 0.72) * np.sin(math.pi * g) ** 2.6); drop[[0, -1]] *= 0.45
    v = np.linspace(0, 1, nv); side = unit(*np.cross(S[-1] - S[0], (0, 0, 1.0)))
    P = S[:, None] + np.array([0, 0, 1.0]) * (0.014 - (0.014 + drop[:, None]) * v[None])[..., None] + side * (0.006 * np.sin(u[:, None] * 2.1 + seed + 3 * v[None]) * v[None])[..., None]
    shape = outward(sheet(lambda a, c: P, nu, nv, 0.0085)); q = np.tile(np.tile(v, nu), 2); e = np.tile(np.repeat(np.sin(u * 2.9 + seed), nv), 2)
    return shape[0], shape[1], ramp(q + 0.09 * e, [(-0.1, WISPLT), (0.2, WISP), (0.5, WISP), (1.0, WISPDK)])


# ==== the arms ====================================================================================================================
ARM = {1: [(0.07, 0.004, 0.575), (0.12, 0.012, 0.525), (0.158, 0.016, 0.44), (0.206, 0.006, 0.372), (0.242, -0.006, 0.326)],
       -1: [(-0.07, 0.004, 0.575), (-0.13, -0.012, 0.53), (-0.17, -0.04, 0.45), (-0.182, -0.075, 0.365), (-0.196, -0.1, 0.31)]}


def add_arms(b):
    for s, bone in ((1, "armR"), (-1, "armL")):
        P = [np.array(p) for p in ARM[s]]
        L, R = bough(b, f"arm{s}", P, [0.044, 0.032, 0.023, 0.02, 0.021], bone, seed=60 + s, n=26, seg=12, moss=0.35, ribs=4)
        # the hand: no palm but the place where five long twigs part, each bowed out and hooked in at its end like a claw
        W, d = P[-1], unit(*(P[-1] - P[-2])); d = unit(*(d + (0, 0, -0.5))); wide = unit(math.cos(FAN), math.sin(FAN), 0); wide = unit(*(wide - d * (wide @ d))) * s; fwd = unit(*np.cross(wide, d)); fwd = fwd * (1 if fwd[1] < 0 else -1)
        for j, (f, long, r) in enumerate(((-1.25, 0.115, 0.0125), (-0.5, 0.165, 0.0135), (0.15, 0.18, 0.0135), (0.75, 0.165, 0.013), (1.4, 0.12, 0.012))):
            out = unit(*(d + wide * f * 0.82 + fwd * (0.1 if j in (1, 3) else 0.25))); c = -np.sign(f) * wide * min(abs(f), 1) if j != 2 else -wide * 0.3
            q = [W - d * 0.022, W + wide * f * 0.012 + out * long * 0.22, W + wide * f * 0.012 + out * long * 0.52, W + out * long * 0.76 + d * long * 0.06 + c * long * 0.05, W + out * long * 0.86 + d * long * 0.22 + c * long * 0.17]
            bough(b, f"finger{s}{j}", q, [r * 1.25, r, r * 0.86, r * 0.6, 0.0014], bone, seed=70 + j, n=12, seg=7, ribs=2)
        # forked twigs at the shoulder, the elbow and the wrist
        for j, (i, e, g) in enumerate(((5, (0.55 * s, 0.4 * s, 0.9), 1.15), (12, (0.75 * s, 0.35 * s, 0.75), 1.3), (20, (0.95 * s, 0.4 * s, 0.25), 0.9))):
            e = unit(*e); p = L[i]
            bough(b, f"armtwig{s}{j}", [p, p + e * 0.05 * g, p + e * 0.09 * g + (0.0, 0.0, 0.026 * g)], [0.0115, 0.0075, 0.0015], bone, seed=80 + j, n=7, seg=6, ribs=2)
            bough(b, f"armfork{s}{j}", [p + e * 0.04 * g, p + e * 0.056 * g + (-0.006 * s, 0.0, 0.052 * g)], [0.0072, 0.0015], bone, seed=84 + j, n=5, seg=6, ribs=2)


# ==== the roots ===================================================================================================================
FRONT = [(-150, 0.19, 0.036, -1), (-118, 0.235, 0.041, -1), (-92, 0.2, 0.038, 1), (-64, 0.225, 0.042, 1), (-32, 0.205, 0.036, 1), (172, 0.17, 0.034, -1), (138, 0.19, 0.036, -1)]


def over(tree, P, lift=0.008):
    """A line drawn out of the body wherever it runs under its skin."""
    from mathutils import Vector
    for p in P:
        q = tree.find_nearest(Vector(p)); s, n = np.array(q[0]), np.array(q[1]); h = (p - s) @ n
        yield s + n * lift if h < lift and np.linalg.norm(p - s) < 0.09 else p


def add_roots(b, tree):
    for j, (a, reach, r, s) in enumerate(FRONT):
        A = math.radians(a); d = np.array([math.cos(A), math.sin(A), 0]); e = np.array([-d[1], d[0], 0]) * (0.02 if j % 2 else -0.018)
        P = [d * 0.045 + (0, 0.01, 0.345), d * 0.068 + (0, 0.012, 0.24) + e, d * 0.112 + (0, 0.01, 0.12), d * (reach * 0.72) + e + (0, 0, 0.044), d * reach + (0, 0, 0.012)]
        bough(b, f"root{j}", P, [r * 0.7, r * 1.02, r * 0.95, r * 0.6, 0.0085], "legR" if s > 0 else "legL", seed=20 + j, n=24, seg=12, moss=0.4 if j in (0, 2, 4) else 0.0, ribs=4)
        # a toe that splits off it
        q = np.array(P[3]); f = unit(*(d + np.array([-d[1], d[0], 0]) * (0.85 if j % 2 else -0.85)))
        bough(b, f"toe{j}", [P[2] * 0.4 + q * 0.6 + (0, 0, 0.004), q + f * 0.026 - (0, 0, 0.012), q + f * 0.066 + (0, 0, 0.01 - q[2])], [r * 0.5, r * 0.4, 0.006], "legR" if s > 0 else "legL", seed=30 + j, n=9, seg=8)
    # the train: thin roots streaming down over the skirt and far out along the ground, their ends apart and lifted
    rs = np.random.RandomState(5); lines = []; n = 34
    for i in range(n):
        f = (i + 0.5) / n; w = 2 * f - 1; a = math.radians(47 + 66 * w + rs.uniform(-3, 3)); d = np.array([math.cos(a), math.sin(a), 0]); layer = i % 3; e = np.array([-d[1], d[0], 0]) * 0.026 * math.sin(i * 2.4)
        long = (0.56 - 0.27 * abs(w + 0.08) ** 1.2) * rs.uniform(0.74, 1.03); z0 = (0.33, 0.27, 0.2)[layer] + rs.uniform(-0.02, 0.02); r = (0.0125, 0.0105, 0.0135)[layer]
        P = [d * 0.068 + (0, 0.012, z0), d * 0.115 + (0, 0.012, z0 * 0.7) + e * 0.6, d * long * 0.46 + (0, 0.008, z0 * 0.26 + 0.02) - e * 0.8, d * long * 0.68 + (0, 0, 0.016 + 0.01 * layer) + e, d * long * 0.86 - e * 0.7 + (0, 0, 0.01), d * long + e * 0.9 + (0, 0, 0.012 + 0.026 * rs.rand())]
        lines.append((P, [r, r, r * 0.88, r * 0.7, r * 0.5, 0.0015]))
    lines = [([np.array(o) for o in over(tree, spline(P, n=13))], np.interp(np.linspace(0, 1, 13), np.linspace(0, 1, 6), R)) for P, R in lines]
    ropes(b, "trainroots", lines, "root", ("#474A3A", "#36382E", "#53573F"), seg=6, per=3)


# ==== what grows on it ============================================================================================================
def around(tree):
    """Places on the trunk: u metres round it from the front toward +X (at a radius of 0.09), v the height."""
    def ray(u, v):
        a = u / 0.09; d = np.array([math.sin(a), -math.cos(a), 0]); return np.array([0, 0.008, v]) + d * 0.26, -d
    return caster(tree, ray)


def add_growth(b, tree):
    at = around(tree); rs = np.random.RandomState(3)
    # moss: ragged patches running down the strands
    for i, (u, v, w, h) in enumerate(((-0.075, 0.585, 0.03, 0.05), (0.088, 0.565, 0.026, 0.045), (0.018, 0.33, 0.02, 0.055), (-0.1, 0.3, 0.022, 0.05), (0.09, 0.27, 0.022, 0.045), (0.2, 0.55, 0.045, 0.07), (-0.19, 0.5, 0.035, 0.07), (0.27, 0.42, 0.04, 0.06), (0.17, 0.36, 0.028, 0.06))):
        n = 22; O = []
        for j in range(n):
            a = 2 * math.pi * j / n; r = 1.0 if j % 2 else rs.uniform(0.8, 0.92); O.append((u + w * r * math.cos(a) + 0.35 * h * r * math.sin(a), v + h * r * math.sin(a)))
        b.add(f"moss{i}", cutout(at, O, 0.0052, 0.01, 0.014), MOSS if i % 3 else MOSSDK, "body", fuse=False, surface="leaf")
    # ivy: small dark leaves climbing it
    V, F, o = [], [], 0
    for i, (u, v, m, lean) in enumerate(((-0.036, 0.405, 9, 0.18), (-0.062, 0.24, 9, -0.12), (0.12, 0.47, 8, 0.1), (0.3, 0.52, 11, -0.3), (-0.26, 0.4, 10, 0.25))):
        for j in range(m):
            q = (u + lean * 0.013 * (j - m / 2) + rs.uniform(-0.013, 0.013), v + 0.0135 * (j - m / 2)); a = rs.uniform(-0.9, 0.9) - math.pi / 2; z = rs.uniform(0.0105, 0.014)
            O = [(q[0] + z * r * math.cos(a + t), q[1] + z * r * math.sin(a + t)) for t, r in ((0, 1.25), (0.9, 0.75), (1.5, 1.0), (2.6, 0.7), (-2.6, 0.7), (-1.5, 1.0), (-0.9, 0.75))]
            v_, f_ = cutout(at, O, 0.0075 + 0.0015 * (j % 3), 0.007, 0.05); V.append(v_); F += [[x + o for x in f] for f in f_]; o += len(v_)
    b.add("ivy", (np.vstack(V), F), IVY, "body", fuse=False, surface="leaf")
    # shelves of fungus: half discs, pale above and darker beneath
    for i, (a, z, r) in enumerate(((-72, 0.405, 0.036), (-68, 0.378, 0.03), (48, 0.3, 0.038), (52, 0.277, 0.029), (150, 0.43, 0.036), (146, 0.402, 0.028))):
        A = math.radians(a); d = np.array([math.sin(A), -math.cos(A), 0]); q = np.interp(z, ZS, RS); e = np.array([-d[1], d[0], 0]); c = d * (q - 0.006) + (0, 0.006, z); P = []
        for t in np.linspace(-1.75, 1.75, 11):
            w = d * math.cos(t) * r + e * math.sin(t) * r * 1.05; P += [c + w + (0, 0, 0.001), c + w * 0.86 + (0, 0, 0.008), c + w * 0.8 - (0, 0, 0.009)]
        H = hull(P, merge=8); b.add(f"fungus{i}", H, None, "body", tint=np.where(np.repeat([[1]], len(H[0]), 0) * (H[0][:, 2:] > z - 0.002), srgb(FUNGUS), srgb(FUNGUSDK)), fuse=False)


# ==== the eyes ====================================================================================================================
EYES = [(0.0, 0.632, 0.0275), (-0.029, 0.586, 0.0225), (0.029, 0.586, 0.0225)]
FACE = np.array([0.0, -0.092, 0.6])


def hole_at(tree):
    return caster(tree, lambda u, v: (np.array([u, -0.4, v]), np.array([0, 1.0, 0])))


def add_hole(b, tree):
    """The hollow of the knot: a black almond, ragged, running down into the bark."""
    O = [(0.0, 0.695), (0.03, 0.668), (0.058, 0.62), (0.062, 0.585), (0.045, 0.552), (0.022, 0.535), (0.008, 0.492), (-0.008, 0.51), (-0.022, 0.535), (-0.047, 0.552), (-0.062, 0.588), (-0.056, 0.626), (-0.028, 0.665)]
    O = spline([(x, z, 0.0) for x, z in O], per=3, closed=True)[:, :2]
    b.add("hole", cutout(hole_at(tree), O, 0.004, 0.008, 0.012), HOLE, "body", fuse=False)


def ball(b, name, p, n, r, outline, look, bone, glow, dome=0.42, low=0.004, fine=0.3):
    """A flat-backed dome of light: outline in shares of its radius r on the plane square to n at p, look(u, v) its colours."""
    n = unit(*n); x = unit(*np.cross((0, 0, 1.0), n)); y = np.cross(n, x); p = np.array(p, float)
    at = lambda u, v, l: p + np.outer(np.ravel(u) * r, x) + np.outer(np.ravel(v) * r, y) + np.outer(np.ravel(l) + dome * r * np.sqrt(np.clip(1 - 0.92 * (np.ravel(u) ** 2 + np.ravel(v) ** 2), 0, 1)) * (np.ravel(l) >= 0), n)
    V, F = cutout(at, outline, low, low + 0.004, fine); d = V - p
    b.add(name, (V, F), None, bone, tint=look(d @ x / r, d @ y / r), fuse=False, glow=glow)


def iris(u, v):
    r = np.hypot(u, v); C = ramp(r, [(0, REDLT), (0.45, "#FF4A44"), (0.72, RED), (0.9, RED), (1.0, REDDK)])
    C[np.hypot(u + 0.36, v - 0.4) < 0.17] = srgb("#FFD9D0")
    return C


def line_of(pts, half):
    """The outline of a line thick in its middle, through (u, v) points."""
    L = spline([(*p, 0.0) for p in pts], n=13)[:, :2]; T = np.gradient(L, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); w = half * np.sin(np.linspace(0.12, math.pi - 0.12, 13))[:, None] ** 0.5
    return np.vstack([L + N * w, (L - N * w)[::-1]])


def lay(b, state):
    ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26, endpoint=False)]; flat = lambda u, v: np.tile(srgb(RED), (len(u), 1))
    for i, (x, z, r) in enumerate(EYES):
        s = -1 if x < 0 else 1; n = (0.25 * np.sign(x), -1, 0.08); p = (x, HOLED[i] - 0.004, z)
        if state in ("Open", "Fierce"):
            slit = [(0.17 * math.cos(a), min(0.62 * math.sin(a) - 0.04, (0.3 if i else 0.1) if state == "Fierce" else 9)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            ball(b, f"slit{i}", p, n, r, slit, lambda u, v: np.tile(srgb(PUPIL), (len(u), 1)), "body", RED, low=0.0056)
        if state == "Open":
            ball(b, f"eye{i}", p, n, r, ring, iris, "body", RED)
        elif state == "Fierce":
            if i == 0:
                O = [(u, min(v, 0.12 + 0.62 * abs(u))) for u, v in ring]
            else:
                O = [(u, min(v, 0.22 + 0.5 * u * s)) for u, v in ring]
            ball(b, f"eye{i}", p, n, r * 1.06, O, iris, "body", RED)
        else:
            if state == "Squeeze":
                q = [[(-0.8, 0.5), (0, 0.1), (0.7 , 0.0)], [(-0.8, -0.5), (0, -0.1), (0.7, 0.0)]] if x < 0 else [[(0.8, 0.5), (0, 0.1), (-0.7, 0.0)], [(0.8, -0.5), (0, -0.1), (-0.7, 0.0)]]
            else:
                k = -0.42 if state == "Shut" else 0.5
                q = [[(-0.92, -k * 0.5), (-0.5, k * 0.32), (0, k * 0.62), (0.5, k * 0.32), (0.92, -k * 0.5)]]
            for j, Q in enumerate(q):
                ball(b, f"eye{i}{j}", p, n, r, line_of(Q, 0.17), flat, "body", RED, dome=0.12)


HOLED = [0.0, 0.0, 0.0]


def weights(P, W, bi):
    """The trunk's foot stands on the root; only its upper part leans with the body."""
    t = smoothstep(0.2, 0.42, P[:, 2]) * (P[:, 1] < 0.4); W = W.copy(); W[:] = 0; W[:, bi["body"]] = t; W[:, bi["root"]] = 1 - t
    return W


def sylvanshade(src, out):
    k = Kit(src, coat="fur"); b = Bird(k)
    add_trunk(b)
    tree = b.skin(VOXEL, 3)
    for i, (x, z, r) in enumerate(EYES):
        q = [(x + r * c * math.cos(a), z + r * c * math.sin(a)) for c in (0, 0.7) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
        HOLED[i] = float(np.percentile(hole_at(tree)([u for u, _ in q], [v for _, v in q], [0.004] * 16)[:, 1], 25)) - 0.001
    add_hole(b, tree); add_growth(b, tree)
    add_canopy(b); add_arms(b); add_roots(b, tree)
    k.weigh = weights
    b.build(voxel=VOXEL, smooth=3, band=0.008)
    states(b, lambda s: lay(b, s))
    k.export(out)


if __name__ == "__main__":
    sylvanshade(*args())
