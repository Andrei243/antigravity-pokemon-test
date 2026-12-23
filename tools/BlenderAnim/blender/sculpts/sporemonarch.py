# Sporemonarch (No. 2591 of our own, grown from Amoonguss) sculpted from nothing on the skeleton and clips of the game's
# own export of it (sculptkit.py):
#   blender --background --factory-startup --python sculpts/sporemonarch.py -- <the export's Sporemonarch.glb> <out.glb>
# From its drawing (docs/art/reference/gemini/unova/2591-Sporemonarch.jpg): Amoonguss grown into a toadstool king: a cap
# as wide as it is tall, dark red with pale blots, tipped back over its brow, its front brim rolled up in great scallops
# and full of purple gills; under it a frowning lump of a face with lit yellow eyes in dark hollows beneath a magenta
# fringe; a frilled ruff; a round pale body on two stumps of feet, long heavy arms of the same grooved stalk; and round
# its feet the fairy ring: a hoop of root with moss and lit toadstools standing on it.
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import Kit, ell, tube, hull, srgb, unit, spline, loop, axes, outward, inside, smoothstep, sibling, args

sy = sibling("simisylvan")
line, front_of, round_limb = sy.line, sy.front_of, sy.round_limb
gl = sibling("glacirune")
Bird, ramp, steady, lay_eyes = gl.Bird, gl.ramp, gl.steady, gl.lay_eyes
cutout = sibling("totemsight").cutout
states = sibling("raitenko").states
blot = sibling("meganeuron").blot
moss = sibling("crinolith").moss

CAP, CAPDK, CAPLT, BLOT = "#A4223A", "#641529", "#BC3348", "#F0CFCC"
GILL, GILLDK, GILLPK, FRINGE, FRINGELT = "#6E2C74", "#401A48", "#A23C80", "#8C2659", "#C04482"
STALK, STALKDK, GREEN, GROOVE, NAIL = "#E6E2CF", "#B9B7A2", "#A3B189", "#8F937A", "#C8BE9E"
RUFF, RUFFDK, SOCKET, EYE = "#DCCFC0", "#A77D84", "#2A1424", "#FFE24A"
HOOP, HOOPLT, MOSS = "#6B4A3C", "#8A6450", "#4E6E48"

CC, TILT, ROLL = np.array([0.0, -0.012, 0.336]), math.radians(22), math.radians(4)
RX, RY, TALL = 0.228, 0.198, 0.176


# ==== shapes that run right round ===============================================================================================
def girdle(G, thick):
    """A thick sheet closed round in its first direction: G is nu x nv places. Gives the shape, its first half the side
    the faces of du x dv look to."""
    nu, nv = G.shape[:2]; du = np.roll(G, -1, 0) - np.roll(G, 1, 0); dv = np.gradient(G, axis=1); N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); A, B = (G + N * thick / 2).reshape(-1, 3), (G - N * thick / 2).reshape(-1, 3)
    o = nu * nv; q = lambda i, j: (i % nu) * nv + j; F = []
    for i in range(nu):
        for j in range(nv - 1):
            F += [[q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], [o + q(i, j), o + q(i, j + 1), o + q(i + 1, j + 1), o + q(i + 1, j)]]
        F += [[q(i, 0), o + q(i, 0), o + q(i + 1, 0), q(i + 1, 0)], [q(i, nv - 1), q(i + 1, nv - 1), o + q(i + 1, nv - 1), o + q(i, nv - 1)]]
    return outward((np.vstack([A, B]), F))


def frill(b, name, at, n, stops, hem, bone, thick=0.008, roll=0.005, nu=143, nv=5, fold=lambda a: 0 * a):
    """A flounce right round a neck or a brow: at(a, v) its places (a 0 is straight ahead), fold(a) how dark its folds are."""
    a, v = np.meshgrid(np.linspace(0, 2 * math.pi, nu, endpoint=False), np.linspace(0, 1, nv), indexing="ij"); G = at(a, v)
    C = ramp(v.ravel(), stops) * (1 - fold(a.ravel()) * (0.35 + 0.65 * v.ravel()))[:, None]
    b.add(name, girdle(G, thick), None, bone, tint=np.vstack([C, C]), fuse=False, surface="skin")
    b.add(name + "hem", loop(G[:, -1], roll, seg=6, per=1), hem, bone, fuse=False, surface="skin")


# ==== the cap ===================================================================================================================
def tilt(P):
    """From the cap's own upright measures to its place: tipped back, and lifted a little at +X."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; c, s = math.cos(TILT), math.sin(TILT); y, z = y * c + z * s, z * c - y * s
    c, s = math.cos(ROLL), math.sin(ROLL); x, z = x * c - z * s, z * c + x * s
    return CC + np.stack([x, y, z], -1)


def scallops(a):
    """Where the rolled brim's upper edge stands (a share of the way to the rim) and how thick it is, round from the front."""
    f = smoothstep(2.05, 1.1, np.abs((a + math.pi) % (2 * math.pi) - math.pi))
    return 0.745 + 0.1 * np.cos(4.3 * ((a + math.pi) % (2 * math.pi) - math.pi) + 0.25), f


PROFILE = np.array([(0, 1), (0.15, 0.985), (0.32, 0.93), (0.5, 0.82), (0.66, 0.67), (0.8, 0.475), (0.9, 0.29), (0.965, 0.13), (1.0, 0.0)])


def cap_at(a, f, lift=0.0):
    """The cap's top at the angle a from straight ahead and the share f of the way down to its rim, lift clear of it."""
    a, f = np.broadcast_arrays(np.asarray(a, float), np.asarray(f, float))
    def raw(a, f):
        S = spline([(*p, 0) for p in PROFILE], per=6); h = np.interp(f, S[:, 0], S[:, 1]); g = 1 + 0.03 * f ** 3 * np.cos(9 * a)
        e, w = scallops(a); out = 0.031 * w * smoothstep(e - 0.03, e + 0.022, f) * (1 - 0.25 * smoothstep(0.93, 1.0, f))
        n = np.stack([np.sin(a) * h.clip(0.1) ** 0 * f, -np.cos(a) * f, 0.75 * np.sqrt(np.clip(1 - f * f, 0, 1)) + 0.12], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return np.stack([RX * f * g * np.sin(a), -RY * f * g * np.cos(a), TALL * h], -1) + n * out[..., None]
    P = raw(a, f); e = 0.012; N = np.cross(raw(a, np.clip(f + e, 0, 1)) - raw(a, np.clip(f - e, 0, 1)), raw(a + e, f) - raw(a - e, f)); L = np.linalg.norm(N, axis=-1, keepdims=True)
    N = np.where(L > 1e-9, N / np.maximum(L, 1e-9), np.array([0, 0, 1.0])); N = N * np.where((N * (P - np.array([0, 0, 0.02]))).sum(-1, keepdims=True) < 0, -1, 1)
    return tilt(P + N * np.asarray(lift, float)[..., None])


def add_cap(b):
    nu = 120; A = np.linspace(0, 2 * math.pi, nu, endpoint=False); f = np.concatenate([[0.001, 0.12, 0.25, 0.38, 0.5, 0.58], np.linspace(0.63, 0.95, 15), [0.98, 1.0]])
    a, F_ = np.meshgrid(A, f, indexing="ij"); G = cap_at(a, F_); e, w = scallops(a)
    C = ramp(F_.ravel(), [(0, CAPLT), (0.35, CAP), (0.75, CAP), (0.93, "#8E1D33"), (1, CAPDK)]).reshape(nu, len(f), 3)
    crease = smoothstep(e - 0.17, e - 0.03, F_) * smoothstep(e + 0.02, e - 0.012, F_) * w; C = C * (1 - 0.72 * crease[..., None]); lip = np.exp(-((F_ - (e + 0.055)) / 0.035) ** 2) * w; C = C + (srgb("#D04A5C") - C) * 0.85 * lip[..., None]
    # under the brim: a lip, then the gills in ruffled leaves up to the neck
    q = np.array([1.0, 0.985, 0.955, 0.93, 0.9, 0.82, 0.72, 0.62, 0.52, 0.42, 0.32]); hz = np.array([-0.03, -0.075, -0.1, -0.09, -0.02, 0.09, 0.18, 0.25, 0.3, 0.34, 0.36]) * TALL
    aa, qq = np.meshgrid(A, q, indexing="ij"); g = 1 + 0.03 * qq ** 3 * np.cos(9 * aa); w1 = scallops(aa)[1]; inn = smoothstep(0.92, 0.85, qq)
    leaf = np.sin(24 * aa + 2.2 * np.sin(5 * qq + 3 * aa)) * inn; z = np.interp(qq, q[::-1], hz[::-1]) + 0.0085 * leaf
    grow = 1 + 0.085 * w1 * smoothstep(0.88, 0.99, qq); U = tilt(np.stack([RX * qq * g * grow * np.sin(aa), -RY * qq * g * grow * np.cos(aa), z], -1))
    D = ramp((leaf * 0.5 + 0.5).ravel(), [(0, GILLPK), (0.3, GILL), (0.75, "#552463"), (1, GILLDK)]).reshape(nu, len(q), 3); D = D * (0.72 + 0.28 * smoothstep(0.35, 0.85, qq))[..., None]
    k = smoothstep(0.93, 0.915, qq)[..., None]; D = srgb(CAPDK) * (1 - k) + D * k
    H = np.concatenate([G, U], 1); K = np.concatenate([C, D], 1); m = H.shape[1]; V = np.vstack([H.reshape(-1, 3), [H[:, 0].mean(0), H[:, -1].mean(0)]]); t = nu * m
    F = [[i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + j + 1, i * m + j + 1] for i in range(nu) for j in range(m - 1)] + [[t, ((i + 1) % nu) * m, i * m] for i in range(nu)] + [[t + 1, i * m + m - 1, ((i + 1) % nu) * m + m - 1] for i in range(nu)]
    b.add("cap", outward((V, F)), None, "head", tint=np.vstack([np.clip(K, 0, 1).reshape(-1, 3), [srgb(CAPLT), srgb(GILLDK)]]), fuse=False, surface="skin")
    # its pale blots: great ones on the dome, a run of them over the rolled brim, small ones between
    S = [(-0.62, 0.42, 0.03, 0.024), (0.05, 0.36, 0.026, 0.019), (0.6, 0.45, 0.034, 0.026), (-0.2, 0.55, 0.015, 0.011), (-1.05, 0.5, 0.02, 0.016), (0.32, 0.56, 0.013, 0.01), (1.2, 0.48, 0.024, 0.02),
         (-0.78, 0.86, 0.026, 0.024), (-0.3, 0.87, 0.033, 0.026), (-0.02, 0.92, 0.014, 0.012), (0.26, 0.88, 0.032, 0.024), (0.72, 0.87, 0.034, 0.028), (1.05, 0.9, 0.017, 0.016), (1.4, 0.87, 0.026, 0.026), (-1.2, 0.88, 0.022, 0.024), (-0.53, 0.93, 0.013, 0.012), (0.5, 0.93, 0.013, 0.011),
         (1.75, 0.62, 0.032, 0.026), (1.95, 0.86, 0.02, 0.024), (2.2, 0.45, 0.022, 0.024), (2.5, 0.8, 0.034, 0.03), (2.95, 0.62, 0.036, 0.034), (2.85, 0.88, 0.017, 0.014), (3.3, 0.86, 0.028, 0.02), (3.65, 0.62, 0.028, 0.028), (3.85, 0.86, 0.036, 0.034), (4.3, 0.66, 0.034, 0.03),
         (4.45, 0.89, 0.02, 0.02), (4.95, 0.6, 0.016, 0.018), (3.15, 0.3, 0.032, 0.026), (2.62, 0.3, 0.016, 0.014), (3.95, 0.36, 0.024, 0.022), (3.32, 0.68, 0.012, 0.012), (2.3, 0.73, 0.013, 0.012), (4.08, 0.72, 0.012, 0.012), (1.5, 0.38, 0.018, 0.016), (4.7, 0.36, 0.024, 0.018)]
    for i, (a0, f0, ru, rv) in enumerate(S):
        P = cap_at(np.array([a0, a0 + 0.05]), np.array([f0, f0])); per_a = np.linalg.norm(P[1] - P[0]) / 0.05; Q = cap_at(np.array([a0, a0]), np.array([f0 - 0.03, f0 + 0.03])); per_f = np.linalg.norm(Q[1] - Q[0]) / 0.06
        z = 0.82 if 1.6 < a0 < 4.7 else 1.0; o = spline([(*p, 0) for p in blot(0, 0, ru * z, rv * z, turn=37 * i, seed=i + 3, n=12, wild=0.2 if ru > 0.024 else 0.08)], per=3, closed=True)[:, :2]
        b.add(f"blot{i}", cutout(lambda u, v, l, a0=a0, f0=f0, pa=per_a, pf=per_f: cap_at(a0 + u / pa, np.clip(f0 + v / pf, 0.01, 0.995), l), o, 0.0028, 0.007, 0.017), BLOT if not 1.6 < a0 < 4.7 else "#F2C3C6", "head", fuse=False, surface="skin")


# ==== the stalk: head, body, limbs ===============================================================================================
HC = np.array([0.0, -0.04, 0.287])


def add_body(b):
    b.add("trunk", ell((0, 0.0, 0.147), (0.102, 0.096, 0.088), sub=5), STALK, "body")
    b.add("chest", ell((0, 0.004, 0.213), (0.086, 0.066, 0.042)), STALK, "body")
    b.add("rump", ell((0, 0.034, 0.118), (0.088, 0.07, 0.058)), STALK, "body")
    for s, t in ((1, "R"), (-1, "L")):
        b.add("leg" + t, tube([(0.05 * s, 0.006, 0.1), (0.062 * s, 0.0, 0.062), (0.068 * s, -0.004, 0.043)], [0.046, 0.044, 0.041], seg=20), STALK, "body")
        b.add("foot" + t, ell((0.07 * s, -0.028, 0.0235), (0.043, 0.048, 0.022)), STALK, "body")
        for i, (x, y, r) in enumerate(((0.042, -0.066, 0.0165), (0.074, -0.078, 0.0185), (0.106, -0.058, 0.0165))):
            b.add(f"toe{i}{t}", ell((x * s, y, r * 0.95), (r, r * 1.25, r * 0.93), sub=3), NAIL, "body")
    b.add("neck", tube([(0, 0.0, 0.23), (0, -0.01, 0.29), (0, 0.0, 0.36)], [0.06, 0.064, 0.05]), STALK, "head")
    b.add("skull", ell(HC, (0.082, 0.071, 0.062), sub=5), STALK, "head")
    b.add("jowl", ell(HC + (0, -0.014, -0.028), (0.076, 0.066, 0.036)), STALK, "head")
    b.add("lip", ell(HC + (0, -0.053, -0.009), (0.054, 0.025, 0.019)), STALK, "head")
    b.paint(lambda P: smoothstep(0.332, 0.34, P[:, 2]), GILLDK)
    low = lambda P: smoothstep(0.17, 0.05, P[:, 2]) * 0.95
    b.paint(low, GREEN)
    for s in (1, -1):
        b.paint(lambda P, s=s: smoothstep(0.03, 0.016, np.linalg.norm((P - np.array([0.04 * s, -0.1, 0.301])) * (0.75, 0.6, 1.0), axis=1)) * 0.8 * (P[:, 1] < -0.05), "#A7AE92", on=["skull", "lip"])
    b.paint(lambda P: inside(np.array(P[:, 2]) - 0.245, 0.01) * inside(0.215 - P[:, 2], 0.01) * 0.6, STALKDK, on=["trunk", "chest", "neck"])
    b.paint(lambda P: inside(P[:, 2] - 0.036 + 0.0 * P[:, 0], 0.004) * inside(P[:, 1] + 0.058 + 0.1 * np.abs(np.abs(P[:, 0]) - 0.074), 0.004), NAIL, on=["toe", "foot"])


def add_arms(b):
    for s, t in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0])
        b.add("upper" + t, tube([np.array(p) * m for p in ((0.074, 0.004, 0.218), (0.115, -0.002, 0.185), (0.143, -0.01, 0.148), (0.149, -0.022, 0.118))], [0.03, 0.039, 0.0365, 0.034], seg=20), STALK, "arm" + t)
        b.add("palm" + t, ell(np.array([0.149, -0.03, 0.107]) * m, (0.028, 0.036, 0.028)), STALK, "arm" + t)
        for i, (o, d, L, r) in enumerate((((0.133, -0.056, 0.107), (-0.22, -0.35, -1), 0.046, 0.0125), ((0.15, -0.05, 0.095), (0.05, -0.2, -1), 0.052, 0.0135), ((0.161, -0.026, 0.093), (0.12, 0.0, -1), 0.05, 0.0135), ((0.155, 0.0, 0.097), (0.08, 0.2, -1), 0.04, 0.012))):
            o = np.array(o) * m; d = unit(*d) * m
            b.add(f"finger{i}{t}", tube([o, o + d * L * 0.55, o + d * L + np.array([-0.004 * s, -0.003, 0])], [r, r * 1.02, r * 0.72], seg=12), STALK, "arm" + t)
    b.paint(lambda P: smoothstep(0.2, 0.075, P[:, 2]), GREEN)


def add_ruff(b):
    n = 13
    def at(a, v):
        w = np.sin(n * a + 0.7 * np.sin(2 * a)); r = 0.056 + 0.066 * v + 0.007 * v * np.cos(n * a); x, y = r * 1.08 * np.sin(a), -r * np.cos(a)
        return np.stack([x, y - 0.014 * (1 - v) + 0.002, 0.249 - 0.03 * v ** 1.6 + 0.0125 * v * w - 0.012 * v * np.cos(a)], -1)
    frill(b, "ruff", at, n, [(0, RUFFDK), (0.35, "#C9ACA6"), (0.75, RUFF), (1, "#E6DAC6")], RUFFDK, "body", fold=lambda a: 0.42 * (0.5 - 0.5 * np.sin(n * a + 0.7 * np.sin(2 * a))), roll=0.0052)


def add_fringe(b):
    """The magenta skirt that hangs from the gills over the brow, lowest between the eyes and at the temples."""
    n = 11
    def at(a, v):
        q = (a + math.pi) % (2 * math.pi) - math.pi; dip = 0.009 * np.exp(-(q / 0.22) ** 2) + 0.024 * smoothstep(0.8, 1.35, np.abs(q)); w = np.sin(n * a + 0.4)
        r = 0.05 + 0.041 * v ** 0.75 + 0.005 * v * w
        return HC + np.stack([r * 1.0 * np.sin(a), 0.006 - r * 0.94 * np.cos(a), 0.072 - (0.0425 + dip) * v + 0.0015 * v * np.cos(2 * n * a)], -1)
    frill(b, "fringe", at, n, [(0, GILLDK), (0.3, FRINGE), (0.8, "#A43168"), (1, FRINGELT)], FRINGELT, "head", fold=lambda a: 0.3 * (0.5 - 0.5 * np.sin(n * a + 0.4)), roll=0.0036, thick=0.007)


def add_lines(b, tree):
    """The frown, and the grooves of an old stalk."""
    f = front_of(tree, HC[1], 0.078); kw = dict(surface="skin", fine=0.009)
    line(b, f, "mouth", [(-0.072, 0.2595), (-0.058, 0.2715), (-0.032, 0.2765), (0.0, 0.2745), (0.03, 0.2735), (0.056, 0.2625), (0.072, 0.268)], 0.0036, "#3E3A34", "head", n=26, lift=0.0032, **kw)
    line(b, f, "chin", [(-0.019, 0.2565), (0.0, 0.2605), (0.021, 0.2555)], 0.002, GROOVE, "head", lift=0.0028, **kw)
    for i, p in enumerate(([(-0.076, 0.27), (-0.071, 0.258), (-0.074, 0.246)], [(0.076, 0.278), (0.0745, 0.264), (0.078, 0.25)], [(-0.05, 0.25), (-0.044, 0.236)], [(0.044, 0.25), (0.038, 0.236)], [(-0.014, 0.289), (-0.017, 0.281)], [(0.016, 0.289), (0.017, 0.28)])):
        line(b, f, f"crease{i}", p, 0.0019, GROOVE, "head", lift=0.0028, **kw)
    g = front_of(tree, 0.0, 0.095)
    for i, p in enumerate(([(-0.075, 0.2), (-0.088, 0.17), (-0.082, 0.135)], [(-0.045, 0.21), (-0.054, 0.185)], [(-0.06, 0.13), (-0.045, 0.108), (-0.02, 0.098)], [(0.028, 0.212), (0.036, 0.18)], [(0.068, 0.205), (0.086, 0.172), (0.084, 0.13)], [(0.05, 0.135), (0.06, 0.115)], [(0.005, 0.2), (0.0, 0.178)])):
        line(b, g, f"groove{i}", p, 0.0021, GROOVE, "body", lift=0.0026, fine=0.012, surface="skin")
    h = front_of(tree, 0.01, -0.1)
    back = lambda u, v, l: h(math.pi * -0.1 + u, v, l)
    for i, p in enumerate(([(0.0, 0.14), (0.0, 0.11), (0.0, 0.088)], [(-0.05, 0.19), (-0.07, 0.17)], [(0.05, 0.19), (0.07, 0.17)], [(-0.035, 0.118), (-0.055, 0.105)], [(0.035, 0.118), (0.055, 0.105)])):
        line(b, back, f"backline{i}", p, 0.0022, GROOVE, "body", lift=0.0026, fine=0.012, surface="skin")


def arm_lines(b, tree):
    for s, t in ((1, "R"), (-1, "L")):
        m = np.array([s, 1, 1.0]); r = round_limb(tree, np.array([0.112, 0.0, 0.195]) * m, np.array([0.149, -0.018, 0.118]) * m, (s, -0.5, 0.0), reach=0.09)
        for i, p in enumerate(([(-28, 0.0), (-16, 0.4), (-24, 0.95)], [(8, 0.2), (16, 0.6), (8, 1.0)], [(44, -0.05), (38, 0.4)], [(-70, 0.3), (-62, 0.8)])):
            line(b, lambda u, v, l, r=r: r(np.asarray(u) * 1000.0, np.asarray(v) * 10.0, l), f"armline{i}{t}", [(u / 1000.0, v / 10.0) for u, v in p], 0.0032, GROOVE, "arm" + t, lift=0.0026, fine=0.015, surface="skin")


# ==== the fairy ring =============================================================================================================
def toadstool(b, i, c, R, tall, lean, pink):
    """A lit toadstool: a stem that bends a little and a bell of a cap, paler at its crown, spotted, with dark gills."""
    c = np.array(c, float); top = c + np.array([lean[0], lean[1], tall]); hi, mid, lo = ("#FFB6E6", "#F56FCB", "#C84BB0") if pink else ("#DFA4F6", "#B45CDC", "#8440BC")
    b.add(f"stem{i}", outward(tube([c, c + np.array([lean[0] * 0.25, lean[1] * 0.25, tall * 0.5]), top], [R * 0.24, R * 0.2, R * 0.2], seg=8, per=3)), "#E6B4EA", "root", fuse=False, glow=(0.5, 0.2, 0.5), surface="skin")
    up = unit(*(top - c) * (1.6, 1.6, 1)); x, y = axes(up); seg = 18; P = [(0.0, 1.0), (0.3, 0.95), (0.58, 0.78), (0.8, 0.5), (0.94, 0.2), (1.0, -0.02), (0.9, -0.12), (0.5, 0.05), (0.2, 0.1)]
    V, C = [top + up * R * 0.86], [srgb(hi)]; cols = [hi, hi, mid, mid, mid, lo, lo, "#7A2E86", "#7A2E86"]
    for (r, h), k in zip(P[1:], cols[1:]):
        for j in range(seg):
            q = 2 * math.pi * j / seg; V.append(top + (x * math.cos(q) + y * math.sin(q)) * r * R + up * R * (h * 0.98 - 0.12)); C.append(srgb(k) * (0.75 if r == 0.5 and j % 2 else 1))
    V.append(top); C.append(srgb("#7A2E86")); m = len(P) - 1; e = len(V) - 1
    F = [[0, 1 + j, 1 + (j + 1) % seg] for j in range(seg)] + [[1 + r * seg + j, 1 + (r + 1) * seg + j, 1 + (r + 1) * seg + (j + 1) % seg, 1 + r * seg + (j + 1) % seg] for r in range(m - 1) for j in range(seg)] + [[e, 1 + (m - 1) * seg + (j + 1) % seg, 1 + (m - 1) * seg + j] for j in range(seg)]
    b.add(f"bell{i}", outward((np.array(V), F)), None, "root", tint=np.array(C), fuse=False, glow=(0.6, 0.15, 0.5), surface="skin")
    for j, (q, f) in enumerate(((0.3 + i, 0.45), (2.2 + i, 0.62), (4.3 + i, 0.55), (5.4 + i, 0.8))):
        d = (x * math.cos(q) + y * math.sin(q)) * f + up * np.interp(f, [0.3, 0.58, 0.8, 0.94], [0.95, 0.78, 0.5, 0.2]) * 0.98
        b.add(f"fleck{i}_{j}", ell(top + (d - up * 0.12) * R, (R * 0.13,) * 3, sub=1), "#FFE0F4", "root", fuse=False, glow=(0.5, 0.4, 0.5), surface="skin")


def add_ring(b):
    R = 0.2; th = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    P = [np.array([R * (1 + 0.018 * math.sin(3 * t + 1)) * math.sin(t), -R * (1 + 0.018 * math.sin(3 * t + 1)) * math.cos(t), 0.0085 + 0.002 * math.sin(5 * t)]) for t in th]
    b.add("hoop", loop(P, [0.0072 + 0.0012 * math.sin(4 * t) for t in th], seg=8, per=3), HOOP, "root", fuse=False, surface="leaf")
    # clumps of them: the angle from the front, how large, how tall, its lean, pink or purple, small ones beside it
    T = [(8, 0.03, 0.05, 1, ((-7, 0.016, 0.026), (17, 0.018, 0.03))), (45, 0.028, 0.046, 1, ((55, 0.017, 0.03),)), (78, 0.031, 0.056, 0, ((67, 0.016, 0.026),)), (112, 0.027, 0.046, 1, ((122, 0.017, 0.03),)), (150, 0.029, 0.05, 0, ((160, 0.016, 0.026),)),
         (186, 0.03, 0.052, 1, ((197, 0.017, 0.028),)), (225, 0.027, 0.044, 0, ((215, 0.016, 0.026),)), (262, 0.031, 0.054, 1, ((272, 0.017, 0.032),)), (296, 0.028, 0.044, 0, ()), (330, 0.027, 0.046, 0, ((340, 0.016, 0.026),))]
    i = 0
    for n, (a, r, h, pk, small) in enumerate(T):
        for j, (g, q, l) in enumerate(((a, r, h),) + small):
            t = math.radians(g); d = np.array([math.sin(t), -math.cos(t), 0]); s = 1.0 + 0.05 * (1 if j else 0)
            toadstool(b, i, d * R * s + (0, 0, 0.0135), q, l, d * 0.012 + np.array([0.004 * (-1) ** i, 0, 0]), bool(pk) != bool(j)); i += 1
        t = math.radians(a + 3); d = np.array([math.sin(t), -math.cos(t), 0])
        b.add(f"moss{n}", moss(d * R + (0, 0, 0.0145), (0, 0, 1), 0.026, n, flat=0.42), MOSS, "root", fuse=False, surface="leaf")
        for j in range(5):
            q = t + (j - 2) * 0.07; e = np.array([math.sin(q), -math.cos(q), 0]); o = e * (R + 0.012 * (-1) ** j) + (0, 0, 0.012); w = unit(*(e * 0.7 * (-1) ** j + (0, 0, 1))); u = np.cross(w, e) * 0.006; L = 0.024 + 0.006 * ((j * 7 + n) % 3)
            b.add(f"blade{n}_{j}", hull([o + u, o - u, o + e * 0.004, o - e * 0.004, o + w * L * 0.5 + u, o + w * L * 0.5 - u, o + w * L], merge=0), "#64875A" if j % 2 else MOSS, "root", fuse=False, surface="leaf")


ALMOND = [(-1.0, -0.22), (-0.62, 0.2), (0.0, 0.66), (0.62, 0.86), (1.0, 0.5), (0.86, -0.25), (0.3, -0.78), (-0.4, -0.72)]


def look(u, v):
    r = np.sqrt((u + 0.08) ** 2 + ((v + 0.02) * 0.8) ** 2); C = np.tile(srgb(SOCKET), (len(u), 1)); C[r < 0.46] = srgb("#C98A1E"); C[r < 0.38] = srgb(EYE)
    return C


def sporemonarch(src, out):
    k = Kit(src, coat="skin"); b = Bird(k); VOX = 0.0054
    add_body(b)
    tree = b.skin(VOX, 4)
    add_lines(b, tree); add_ruff(b); add_fringe(b); add_cap(b); add_ring(b)
    b.build(voxel=VOX, smooth=4, band=0.005, wband=0.03)
    E = []
    for s in (1, -1):
        n = unit(0.36 * s, -0.93, 0.05); E.append((steady(k, HC + np.array([0.0405 * s, -0.06, 0.0165]), n, reach=0.0022), n))
    P, F, _ = k.surfaces[k.name]
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    body = BVHTree.FromPolygons(P.tolist(), F)
    def lay(state):
        lay_eyes(k, state, E, (0.0245, 0.0195), ALMOND, look, "#A7AE92", SOCKET, rimwide=1.16, shut=1.0, line=0.24, rings=20, segs=72)
        if state in ("Open", "Fierce"):
            for s, (p, n) in zip((1, -1), E):
                x = unit(*np.cross((0, 0, 1.0), n)); q = p - x * 0.0016 * s; h = body.ray_cast(Vector(q + n * 0.3), Vector(-n)); q = np.array(h[0]) + n * 0.0056
                M = np.stack([x, np.cross(n, x), n]); V, G = ell((0, 0, 0), (0.0098, 0.0102, 0.004), sub=2)
                b.add(f"lamp{s}", outward((V @ M + q, G)), EYE, "head", fuse=False, glow=(0.9, 0.7, 0.2)); V, G = ell((0, 0, 0), (0.005, 0.0053, 0.0024), sub=2)
                b.add(f"spark{s}", outward((V @ M + q + n * 0.0026, G)), "#FFF8C8", "head", fuse=False, glow=(0.9, 0.7, 0.2))
    states(b, lay)
    add_arms(b)
    arm_lines(b, b.skin(VOX, 4))
    b.build(voxel=VOX, smooth=4, band=0.005, wband=0.02, name="arms")
    k.export(out)


if __name__ == "__main__":
    sporemonarch(*args())
