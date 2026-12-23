# Locustorm (No. 2920 of our own, grown from Lokix) sculpted from nothing on the skeleton and clips of the game's own
# export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/locustorm.py -- <the export's Locustorm.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/paldea/2920-Locustorm.jpg) and its three views: Lokix grown tall, a masked
# fighter in grey plate. Its visor is a red mask with two black eyes, its shanks are banded red and black over clawed
# feet, a scythe lies along each forearm, a torn cloak of wing-cases hangs from its shoulders, and from under the cloak
# two long smoky wings, the wings it crosses countries with.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mathutils import Vector
from sculptkit import Kit, ell, tube, slab, hull, srgb, inside, unit, spline, frames, outward, smoothstep, sibling, args

g = sibling("glacirune"); Bird, ramp = g.Bird, g.ramp
cutout = sibling("totemsight").cutout
ex = sibling("excavabbit")
so = sibling("somnarna")
states = sibling("raitenko").states

PLATE = ("#292C31", "#43474D", "#70757E")
DARK = ("#17181C", "#26282E", "#434750")
RED = ("#521118", "#861C24", "#AE373C")
CLOAK = ("#14161A", "#25282E", "#3A3E46")
GLASS, VEIN, RIM = ("#4A4038", "#7A6A56"), "#2A2420", "#25272C"
HC = np.array([0, -0.030, 0.800])


# ==== shapes ===================================================================================================================
def limb(b, name, P, R, bone, bands, flat=1.0, face=(0, -1, 0.1), n=40, m=18, mirror=True, surface="shell"):
    """A lofted limb: R its half breadths at its points, flat its depth against them; bands is [(share, tones)...], each
    colour held up to the next share, with a crisp edge between them."""
    cuts = [q for q, _ in bands[1:]]; t = np.unique(np.concatenate([np.linspace(0, 1, n), [c - 1e-4 for c in cuts], [c + 1e-4 for c in cuts]])); L0 = spline(P, n=160); s = np.linspace(0, 1, 160)
    L = np.stack([np.interp(t, s, L0[:, i]) for i in range(3)], 1); T = np.gradient(L0, axis=0); T = np.stack([np.interp(t, s, T[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1, keepdims=True)
    f = np.array(face, float); A = np.cross(f, T); A /= np.linalg.norm(A, axis=1, keepdims=True); B = np.cross(T, A); r = np.interp(t, np.linspace(0, 1, len(R)), R); a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    V, F = ex.solid(L[:, None] + A[:, None] * (np.cos(a)[None] * r[:, None])[..., None] + B[:, None] * (np.sin(a)[None] * r[:, None] * flat)[..., None])
    k = np.concatenate([np.repeat(t, m), [0, 1]]); C = np.zeros((len(V), 3))
    for i, (q, tones) in enumerate(bands):
        w = (k >= q) & (k <= (bands[i + 1][0] if i + 1 < len(bands) else 2)); C[w] = ex.lit(V, F, tones)[w]
    b.add(name, (V, F), None, bone, tint=C, fuse=False, mirror=mirror, surface=surface)


def edge(b, name, O, o, x, y, thick, bone, tones, mirror=True, surface="metal", swell=1.0):
    """A blade of any flat outline, ridged along its middle: its rim is thin and its heart thick."""
    x, y = unit(*x), unit(*y); n = np.cross(x, y); O = np.array(O, float); c = O.mean(0); P = [np.array(o) + x * u + y * v for u, v in O]
    m = len(O); I = c + (O - c) * 0.55; Q = [np.array(o) + x * u + y * v for u, v in I]; V = np.array(P + [q + n * thick * swell for q in Q] + [q - n * thick * swell for q in Q])
    F = []
    from sculptkit import earclip
    fl = O if (O[:, 0] * np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1) * O[:, 1]).sum() > 0 else None
    for i in range(m):
        j = (i + 1) % m; F += [[i, j, m + j, m + i], [j, i, 2 * m + i, 2 * m + j]]
    idx = list(range(m)); tri_ = earclip(I if fl is not None else I[::-1]); mp = idx if fl is not None else idx[::-1]
    for t in tri_:
        t = [mp[i] for i in t]; t = t if fl is not None else t[::-1]; F += [[m + i for i in t], [2 * m + i for i in t[::-1]]]
    W, G = [], []
    for f in F:
        G.append(list(range(len(W), len(W) + len(f)))); W += [V[i] for i in f]
    W = np.array(W); W, G = outward((W, G)); b.add(name, (W, G), None, bone, tint=ex.lit(W, G, tones), fuse=False, mirror=mirror, surface=surface)


def cloth(b, name, at, hem, holes, tones, nu=61, nv=24, thick=0.010, bone="body"):
    """A torn sheet: at(u, v) its places, hem(u) how far down each part of it hangs, holes [(u, v, ru, rv)...] burnt right
    through it, with their edges closed."""
    k, h = np.linspace(0, 1, nu), np.linspace(0, 1, nv); U, W = np.meshgrid(k, h, indexing="ij"); V_ = W * hem(k)[:, None]; drop = np.zeros((nu - 1, nv - 1), bool)
    for hu, hv, ru, rv in holes:
        du, dv = (U - hu) / ru, (V_ - hv) / rv; r = np.sqrt(du * du + dv * dv) + 1e-9; near = (r > 0.45) & (r < 1.55); U = np.where(near, hu + du / r * ru, U); V_ = np.where(near, hv + dv / r * rv, V_)
        cu, cv = [(q[:-1, :-1] + q[1:, :-1] + q[:-1, 1:] + q[1:, 1:]) / 4 for q in (U, V_)]; drop |= ((cu - hu) / ru) ** 2 + ((cv - hv) / rv) ** 2 < 0.72
    G = at(U, V_); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    A, B = (G + N * thick / 2).reshape(-1, 3), (G - N * thick / 2).reshape(-1, 3); o = nu * nv; q = lambda i, j: i * nv + j; keep = ~drop; F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            if keep[i, j]:
                c = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]; F += [c, [o + x for x in c[::-1]]]
                for (x, y), (di, dj) in zip(((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])), ((0, -1), (1, 0), (0, 1), (-1, 0))):
                    if not (0 <= i + di < nu - 1 and 0 <= j + dj < nv - 1 and keep[i + di, j + dj]):
                        F.append([y, x, o + x, o + y])
    V, F = outward((np.vstack([A, B]), F)); u, v = np.tile(U.ravel(), 2), np.tile(V_.ravel(), 2)
    C = ramp(0.45 + 0.35 * np.sin(u * 31) + 0.15 * v, [(0, tones[0]), (0.5, tones[1]), (1, tones[2])]); b.add(name, (V, F), None, bone, tint=C, fuse=False, surface="cloth")


def torn(seed, teeth, deep, base=1.0):
    """A torn hem: long ragged tongues unlike one another."""
    rs = np.random.RandomState(seed); m = teeth * 2 + 1; ku = np.linspace(0, 1, m); ku[1:-1] += rs.uniform(-0.3, 0.3, m - 2) / m
    kv = np.where(np.arange(m) % 2 == 0, 1 - 0.35 * deep * rs.rand(m), 1 - deep * (0.6 + 0.4 * rs.rand(m))) * base; return lambda u: np.interp(u, ku, kv)


# ==== the fused trunk and head =================================================================================================
def add_trunk(b):
    A = lambda n, c, r, bone="body", col=DARK[1], **kw: b.add(n, ell(c, r, **kw), col, bone)
    A("chest", (0, 0.000, 0.655), (0.092, 0.066, 0.062)); A("waist", (0, 0.004, 0.560), (0.061, 0.049, 0.075)); A("hips", (0, 0.010, 0.468), (0.074, 0.056, 0.048))
    b.add("neck", tube([(0, 0.004, 0.690), (0, -0.012, 0.765)], [0.037, 0.034]), DARK[1], "head")


def add_head(b):
    A = lambda n, c, r, **kw: b.add(n, ell(c, r, **kw), PLATE[1], "head")
    A("skull", HC + (0, 0.004, 0.012), (0.075, 0.084, 0.058)); A("jaw", HC + (0, -0.030, -0.036), (0.047, 0.050, 0.054)); A("chin", HC + (0, -0.045, -0.076), (0.022, 0.026, 0.024))
    b.add("crest", tube([HC + (0, 0.030, 0.030), HC + (0, 0.080, 0.045), HC + (0, 0.124, 0.062)], [0.040, 0.030, 0.008]), PLATE[1], "head")
    b.add("crestside", tube([HC + (0.032, 0.026, 0.020), HC + (0.034, 0.066, 0.034), HC + (0.014, 0.112, 0.055)], [0.036, 0.026, 0.008]), PLATE[1], "head", mirror=True)


def round_head(tree):
    """The head as angle (degrees from the face, to +X) and height."""
    def at(a, z, l):
        R = []
        for q, h, e in zip(np.ravel(a), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(a)))):
            w = math.radians(q); d = np.array([math.sin(w), -math.cos(w), 0]); o = np.array([0, HC[1], h]); t = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); R.append((np.array(t[0]) if t[0] is not None else o) + d * e)
        return np.array(R)
    return at


def add_mask(b, tree):
    at = round_head(tree); z = HC[2]
    for s in (1, -1):
        O = [(0, z - 0.014), (9, z - 0.022), (24, z - 0.026), (44, z - 0.020), (62, z - 0.008), (84, z + 0.004), (108, z + 0.016), (124, z + 0.026), (137, z + 0.045), (124, z + 0.046), (110, z + 0.044), (101, z + 0.034), (86, z + 0.040), (74, z + 0.026), (58, z + 0.034), (44, z + 0.020), (28, z + 0.022), (14, z + 0.008), (0, z + 0.004)]
        V, F = cutout(at, [(a * s, h) for a, h in O], 0.0038, 0.007, 9.0); b.add(f"mask{s}", (V, F), None, "head", tint=ex.lit(V, F, RED), fuse=False, surface="shell")
        O = [(46, z - 0.030), (66, z - 0.022), (78, z - 0.040), (62, z - 0.062), (44, z - 0.074), (40, z - 0.056)]; V, F = cutout(at, [(a * s, h) for a, h in O], 0.0030, 0.006, 9.0); b.add(f"mandible{s}", (V, F), DARK[0], "head", fuse=False, surface="shell")
        V, F = cutout(at, [(q * s, h) for q, h in ((25, z - 0.029), (31, z - 0.027), (22, z - 0.066), (6, z - 0.084), (5, z - 0.077), (16, z - 0.062))], 0.0016, 0.005, 7.0); b.add(f"jawline{s}", (V, F), DARK[0], "head", fuse=False, surface="shell")
        # the feelers: two dark blades swept back, each with a barb
        P = np.array([(0.026, -0.050, z + 0.060), (0.036, -0.020, z + 0.105), (0.055, 0.050, z + 0.142), (0.078, 0.135, z + 0.150)]) * (s, 1, 1)
        L = spline(P, n=14); w = np.interp(np.linspace(0, 1, 14), [0, 0.12, 0.45, 0.62, 0.64, 1], [0.0062, 0.0075, 0.0125, 0.0135, 0.0095, 0.0010]); T, X, Y = frames(L, face=(0.6 * s, -0.6, 0.5)); a = np.linspace(0, 2 * math.pi, 8, endpoint=False)
        V, F = ex.solid(L[:, None] + X[:, None] * (np.cos(a)[None] * w[:, None])[..., None] + Y[:, None] * (np.sin(a)[None] * np.maximum(w[:, None] * 0.55, 0.001))[..., None]); b.add(f"feeler{s}", (V, F), None, "head", tint=ex.lit(V, F, DARK), fuse=False, surface="shell")
        b.add(f"socket{s}", outward(ell(P[0] - (0, 0, 0.002), (0.0125, 0.0125, 0.0085), sub=2)), DARK[1], "head", fuse=False, surface="shell")


EYE = [(-1.0, -0.62), (-0.40, -0.10), (0.25, 0.42), (0.98, 0.95), (1.0, 0.35), (0.62, -0.42), (0.05, -0.85), (-0.55, -0.88)]


def add_eyes(b, tree, G):
    a, h = 0.0325, 0.0235; E = [so.Face(tree, G(HC + (0.046, -0.070, 0.001)), unit(0.58, -0.81, 0.05), s) for s in (1, -1)]; big = lambda O, m: [(u * a * m, v * h * m) for u, v in O]
    def lay(state):
        for f, s in zip(E, (1, -1)):
            L = [(big(EYE, 1.0), "#0C0C10", None, 0.0068), ([(0.10 * a, -0.30 * h), (0.42 * a, 0.02 * h), (0.55 * a, -0.22 * h), (0.22 * a, -0.58 * h)], "#E9A9A2", None, 0.0080)]
            so.eye(b, _up(f), "eye" + "LR"[s > 0], state, L, (a, h), "#0C0C10", brow=(-0.10, 0.62), line=0.34, fine=0.010)
    states(b, lay)


class _up:
    """A place on the mask: the skin's own, lifted over the red."""

    def __init__(self, f):
        self.p, self.n, self.x, self.y = f.p, f.n, f.x, f.y; self.at = lambda u, v, l: f.at(u, v, np.maximum(np.asarray(l), 0.0062))


# ==== the plates ===============================================================================================================
def add_plates(b, tree):
    def at(u, z, l):
        R = []
        for x, h, e in zip(np.ravel(u), np.ravel(z), np.ravel(np.broadcast_to(l, np.shape(u)))):
            w = x / 0.085; d = np.array([math.sin(w), -math.cos(w), 0]); o = np.array([0, 0.004, h]); t = tree.ray_cast(Vector(o + d * 0.4), Vector(-d)); R.append((np.array(t[0]) if t[0] is not None else o + d * 0.05) + d * e)
        return np.array(R)
    def lay(nm, O, tones, lift, both=True):
        for s in (1, -1) if both else (1,):
            V, F = cutout(at, [(x * s, z) for x, z in O], lift, 0.010, 0.022); b.add(f"{nm}{s}", (V, F), None, "body", tint=ex.lit(V, F, tones), fuse=False, surface="shell")
    lay("pec", [(0.004, 0.700), (0.034, 0.712), (0.082, 0.706), (0.112, 0.680), (0.116, 0.648), (0.090, 0.622), (0.050, 0.614), (0.004, 0.632)], PLATE, 0.0100)
    lay("oblique", [(0.056, 0.604), (0.092, 0.612), (0.120, 0.636), (0.122, 0.596), (0.098, 0.545), (0.086, 0.514), (0.056, 0.520), (0.050, 0.560)], PLATE, 0.0050)
    for i, (z, w, h) in enumerate(((0.620, 0.046, 0.036), (0.578, 0.042, 0.036), (0.536, 0.036, 0.040))):
        lay(f"belly{i}", [(-w, z - 0.008), (0, z - 0.018 if i else z - 0.006), (w, z - 0.008), (w * 0.86, z - h * 0.75), (0, z - h - 0.012), (-w * 0.86, z - h * 0.75)], (DARK[1], "#3C4048", "#646974"), 0.0065, False)
    lay("belt", [(0, 0.470), (0.040, 0.490), (0.080, 0.518), (0.128, 0.512), (0.128, 0.488), (0.074, 0.466), (0.030, 0.426), (0, 0.418)], PLATE, 0.0085)
    # the collar, standing open round the neck
    a = np.radians(np.linspace(38, 322, 40)); G = []
    for q in a:
        d = np.array([math.sin(q), -math.cos(q), 0]); up = 0.5 - 0.5 * math.cos(q); r0 = np.array([0.056, 0.050]); o = np.array([0, 0.012, 0])
        G.append([o + d * (0.062, 0.050, 0) + (0, 0, 0.690), o + d * (0.069, 0.062, 0) + (0, 0.004, 0.722 + 0.010 * up), o + d * (0.075, 0.074, 0) + (0, 0.010, 0.734 + 0.050 * up), o + d * (0.068, 0.066, 0) + (0, 0.010, 0.736 + 0.050 * up), o + d * (0.060, 0.052, 0) + (0, 0.004, 0.718), o + d * (0.052, 0.042, 0) + (0, 0, 0.690)])
    V, F = ex.solid(np.array(G)); b.add("collar", (V, F), None, "body", tint=ex.lit(V, F, PLATE), fuse=False, surface="shell")
    # the abdomen, ringed, hanging behind the thighs toward +X
    limb(b, "abdomen", [(0.004, 0.024, 0.480), (0.022, 0.052, 0.420), (0.044, 0.074, 0.330), (0.062, 0.090, 0.215)], [0.050, 0.050, 0.043, 0.030, 0.004], "body", [(0, PLATE), (0.24, DARK), (0.27, PLATE), (0.43, DARK), (0.46, PLATE), (0.61, DARK), (0.64, PLATE)], 0.86, (0, -1, -0.4), mirror=False)


def add_arms(b):
    sh, el, wr = np.array([0.108, 0.006, 0.672]), np.array([0.150, 0.012, 0.545]), np.array([0.140, -0.082, 0.448])
    limb(b, "upper", [sh, (sh + el) / 2 + (0.006, 0, 0), el + (0, 0, 0.004)], [0.030, 0.032, 0.026, 0.022], "arm{s}", [(0, PLATE), (0.88, DARK)])
    b.add("elbow", outward(ell(el, (0.0225, 0.0225, 0.0225), sub=2)), DARK[1], "arm{s}", fuse=False, mirror=True, surface="shell")
    limb(b, "fore", [el, el + (wr - el) * 0.45 + (0.006, 0.006, 0), wr], [0.021, 0.031, 0.027, 0.017], "arm{s}", [(0, DARK), (0.10, PLATE), (0.92, DARK)])
    d = unit(*(wr - el)); x = np.cross(d, (1.0, 0, 0)); x = unit(*x)
    b.add("palm", outward(ell(wr + d * 0.020, (0.0165, 0.0190, 0.0230), sub=2)), DARK[1], "arm{s}", fuse=False, mirror=True, surface="shell")
    for i, (dx, l) in enumerate(((-0.0150, 0.046), (0.0, 0.052), (0.0140, 0.046))):
        q = wr + d * 0.028 + np.array([dx, 0, 0]); P = [q, q + d * l * 0.45 + np.array([dx * 0.4, -0.006, 0]), q + d * l * 0.9 + np.array([dx * 0.3, 0.004, -0.014])]
        limb(b, f"finger{i}", P, [0.0092, 0.0088, 0.0068, 0.0010], "arm{s}", [(0, DARK), (0.52, RED)], n=9, m=8)
    q = wr + d * 0.010 + np.array([-0.016, 0, 0]); limb(b, "thumb", [q, q + d * 0.018 + np.array([-0.014, 0, 0]), q + d * 0.040 + np.array([-0.012, 0, -0.006])], [0.0090, 0.0080, 0.0010], "arm{s}", [(0, DARK), (0.5, RED)], n=8, m=8)
    # the scythe along the forearm: a long blade below and a short one above, red within
    c = el + (wr - el) * 0.42 + np.array([0.030, 0.006, 0]); y = unit(-0.03, 0.42, 0.90); xx = unit(0.80, -0.55, 0.28); xx = unit(*(xx - y * (xx @ y)))
    O = [(-0.006, 0.020), (0.012, 0.030), (0.006, 0.060), (0.014, 0.105), (0.036, 0.165), (0.043, 0.112), (0.038, 0.060), (0.034, 0.028), (0.052, 0.020), (0.046, -0.050), (0.026, -0.120), (-0.012, -0.196), (-0.006, -0.120), (0.002, -0.060), (-0.004, -0.018)]
    edge(b, "scythe", O, c, xx, y, 0.0075, "arm{s}", PLATE)
    for i, O in enumerate(([(0.011, 0.040), (0.008, 0.060), (0.016, 0.102), (0.032, 0.146), (0.032, 0.104), (0.026, 0.058)], [(0.004, -0.020), (0.012, -0.034), (0.019, -0.070), (0.010, -0.118), (-0.008, -0.172), (-0.004, -0.120), (0.0035, -0.066)])):
        edge(b, f"blood{i}", O, c, xx, y, 0.0105, "arm{s}", RED, surface="shell", swell=1.0)


def add_legs(b):
    hip, kn, hk, an = np.array([0.058, 0.008, 0.452]), np.array([0.108, -0.052, 0.300]), np.array([0.112, 0.058, 0.205]), np.array([0.120, 0.004, 0.062])
    limb(b, "thigh", [hip, (hip + kn) / 2 + (0.014, -0.006, 0.008), kn], [0.044, 0.053, 0.046, 0.032], "leg{s}", [(0, PLATE)], 0.98, n=22)
    b.add("cuisse", outward(ell(hip + (0.022, 0.004, 0.006), (0.040, 0.046, 0.046), sub=3)), DARK[1], "leg{s}", fuse=False, mirror=True, surface="shell")
    limb(b, "shank", [kn + (0, 0.010, 0.004), (kn + hk) / 2 + (0, 0, 0.006), hk], [0.030, 0.029, 0.026, 0.024], "leg{s}", [(0, RED), (0.36, DARK), (0.62, RED)], n=20)
    b.add("hock", outward(ell(hk, (0.0265, 0.0265, 0.0255), sub=2)), DARK[1], "leg{s}", fuse=False, mirror=True, surface="shell")
    limb(b, "tarsus", [hk, (hk + an) / 2 + (0, 0.006, 0), an], [0.022, 0.0235, 0.0245, 0.0300], "leg{s}", [(0, DARK), (0.10, RED), (0.44, DARK), (0.66, RED), (0.99, DARK)], n=20)
    # the knee's guard, a point over the shank
    f = unit(0.12, -0.93, -0.30); K = kn + np.array([0.002, -0.004, 0.004]); r = lambda x, z, y: K + np.array([x, 0, z]) + f * y
    V, F = hull([r(-0.030, 0.034, 0.012), r(0.030, 0.034, 0.012), r(0, 0.050, 0.022), r(-0.034, 0.004, 0.018), r(0.034, 0.004, 0.018), r(0, 0.006, 0.040), r(0, -0.058, 0.026), r(-0.026, 0.020, -0.012), r(0.026, 0.020, -0.012), r(-0.016, -0.026, 0.004), r(0.016, -0.026, 0.004)]); b.add("knee", (V, F), None, "leg{s}", tint=ex.lit(V, F, PLATE), fuse=False, mirror=True, surface="metal")
    # the foot: three jointed toes ahead, one behind, each with a hook
    o = np.array([0.120, -0.002, 0.034]); b.add("foot", outward(ell(o, (0.032, 0.036, 0.030), sub=3)), DARK[1], "leg{s}", fuse=False, mirror=True, surface="shell")
    for i, (w, l) in enumerate(((-34, 0.092), (2, 0.104), (38, 0.092), (176, 0.066))):
        d = np.array([math.sin(math.radians(w)), -math.cos(math.radians(w)), 0]); P = [o + d * 0.012, o + d * l * 0.45 + (0, 0, 0.004), o + d * l * 0.82 + (0, 0, -0.012), o + d * l * 1.12 + (0, 0, -0.031)]
        limb(b, f"toe{i}", P, [0.0190, 0.0185, 0.0165, 0.0150, 0.0015], "leg{s}", [(0, DARK), (0.70, PLATE)], face=(0, 0, 1), n=14, m=10)
    # the spur, a blade up the back of the shank
    edge(b, "spur", [(0.0, 0.0), (0.022, 0.006), (0.044, 0.040), (0.056, 0.098), (0.034, 0.066), (0.016, 0.044), (0.004, 0.034)], an + (0.004, 0.018, 0.012), (0.34, 0.94, 0), (0, 0, 1), 0.0060, "leg{s}", PLATE)


# ==== the cloak and the wings ==================================================================================================
def add_cloak(b):
    # the great cloak, down the back to the shins, wider as it falls
    def back(u, v):
        w = (u - 0.5) * 2; sp = 0.096 + 0.066 * v; fold = 0.010 * np.sin(u * 19 + 0.6) * np.clip(v * 1.6, 0, 1)
        return np.stack([w * sp + 0.012 * v, 0.068 + 0.105 * v ** 0.9 - 0.050 * w ** 2 * (1 - 0.3 * v) + fold, 0.712 - 0.575 * v], -1)
    cloth(b, "cloak", back, torn(20, 5, 0.38), [(0.27, 0.56, 0.036, 0.060), (0.64, 0.62, 0.044, 0.062), (0.50, 0.42, 0.026, 0.046), (0.83, 0.52, 0.026, 0.050)], CLOAK, nu=73, nv=30, thick=0.0105)
    # the capelet over each shoulder and its two plates
    for s in (1, -1):
        def cape(u, v, s=s):
            a = np.radians(-6 + 158 * u); r = 0.034 + 0.058 * np.clip(v, 0, 1) ** 0.7; c = np.array([0.090 * s, 0.014, 0])
            x = c[0] + s * r * np.sin(a) * 1.0 + s * 0.004; y = c[1] - r * np.cos(a) * 0.98; return np.stack([x, y, 0.724 - 0.132 * v ** 1.25], -1)
        cloth(b, f"cape{s}", cape, torn(31 + s, 6, 0.34), [(0.42, 0.66, 0.026, 0.07)], CLOAK, nu=49, nv=13, thick=0.0095)
        for i, (r, z, k) in enumerate(((0.064, 0.688, 1.0), (0.053, 0.703, 0.80))):
            th, ph = np.meshgrid(np.radians(np.linspace(-18, 150, 19)), np.linspace(0, 1, 8), indexing="ij"); R = r * np.sin(ph * 1.48) * (1 + 0.30 * np.maximum(np.cos(th - 1.35), 0) ** 3 * ph); lift = lambda h: np.stack([0.086 * s + s * (R + h) * np.sin(th) * 1.02 + 0 * h, 0.012 - (R + h) * np.cos(th), z + (0.052 * k + h) * np.cos(ph * 1.48) - 0.012 * ph ** 3], -1)
            G = np.concatenate([lift(0.006), lift(-0.003)[:, ::-1]], 1); V, F = ex.solid(G); b.add(f"pauldron{i}{s}", (V, F), None, "body", tint=ex.lit(V, F, ("#1B1D22", "#33363D", "#5E636D")), fuse=False, surface="shell")


def add_wings(b):
    """Long smoky panes from between the shoulders, swept out and back, broad to whoever stands before or behind it."""
    for s, sd in ((1, "R"), (-1, "L")):
        o = np.array([0.052 * s, 0.056, 0.668]); d = unit(0.50 * s, 0.20, -0.84); n = np.array([-0.38 * s, 0.90, 0.16]); n = unit(*(n - d * (n @ d))); e = np.cross(n, d) * s; e = e * np.sign(e[0] * s); L = 0.640
        t = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 26)); up = np.interp(t, [0, 0.2, 0.6, 0.85, 0.95, 1], [0.010, 0.022, 0.036, 0.034, 0.022, 0.002]); dn = np.interp(t, [0, 0.15, 0.4, 0.7, 0.88, 0.96, 1], [0.012, 0.040, 0.078, 0.092, 0.074, 0.044, 0.003])
        O = [(L * x, u) for x, u in zip(t, up)] + [(L * x, -v) for x, v in list(zip(t, dn))[::-1][1:-1]]; b.add("wingrim" + sd, outward(slab(O, o, d, e, 0.0095)), RIM, "body", fuse=False, surface="skin")
        O = [(L * (0.015 + 0.970 * x), u * 0.62) for x, u in zip(t, up)] + [(L * (0.015 + 0.970 * x), -v * 0.94) for x, v in list(zip(t, dn))[::-1][1:-1]]; V, F = outward(slab(O, o, d, e, 0.0125)); k = np.clip((V - o) @ d / L, 0, 1); h = (V - o) @ e
        b.add("wing" + sd, (V, F), None, "body", tint=np.clip(ramp(k, [(0, "#2E2A28"), (0.25, GLASS[0]), (0.75, GLASS[1]), (1, "#8C7B63")]) * (0.92 + 0.10 * np.sin(k * 14 + h * 60))[:, None], 0, 1), fuse=False, surface="skin")
        for i, Q in enumerate(([(0.0, 0.0), (0.4, 0.004), (0.97, 0.006)], [(0.05, -0.006), (0.35, -0.030), (0.62, -0.048), (0.90, -0.050)], [(0.08, -0.012), (0.28, -0.046), (0.46, -0.076)], [(0.36, -0.030), (0.52, -0.062), (0.66, -0.086)], [(0.55, 0.004), (0.70, -0.022), (0.88, -0.026)])):
            P = [o + d * L * a + e * c for a, c in Q]; q = spline(P, n=9); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.cross(n, T); w = np.interp(np.linspace(0, 1, 9), [0, 1], [0.0034, 0.0018])
            G = np.stack([q + A * w[:, None] + n * 0.0083, q - A * w[:, None] + n * 0.0083, q - A * w[:, None] - n * 0.0083, q + A * w[:, None] - n * 0.0083], 1); V, F = ex.solid(G); b.add(f"vein{sd}{i}", (V, F), VEIN, "body", fuse=False, surface="skin")


def locustorm(src, out):
    k = Kit(src, coat="shell"); b = Bird(k)
    add_trunk(b); trunk = b.skin(0.0085); add_plates(b, trunk)
    add_head(b); tree = b.skin(0.0070); add_mask(b, tree)
    G = b.grow((0, -0.010, 0.745), 1.13, keep=("neck",)); tree = b.skin(0.0070)
    add_arms(b); add_legs(b); add_cloak(b); add_wings(b)
    b.build(voxel=0.0070, smooth=4, band=0.006, wband=0.04)
    add_eyes(b, tree, G)
    k.export(out)


if __name__ == "__main__":
    locustorm(*args())
